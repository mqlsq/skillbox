#!/usr/bin/env python3
"""Validate the skills in this repository, and keep the README index honest.

Checks, in order of how often they actually catch something:

* every directory under ``skills/`` has a ``SKILL.md`` with usable frontmatter
* ``name`` matches the directory and is a lowercase hyphenated slug
* ``description`` is long enough to trigger, short enough to read
* no absolute personal paths, no secrets, no employer markers
* referenced files exist, scripts compile, nothing is enormous

Run with ``--strict`` in CI. ``--write-index`` regenerates the README table.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Sequence

NAME_RE = re.compile(r"^[a-z][a-z0-9-]{1,63}$")
VERSION_RE = re.compile(r"^\d+\.\d+\.\d+$")
KNOWN_HOSTS = {"claude", "codex", "pi", "workbuddy"}

MIN_DESCRIPTION = 20
MAX_DESCRIPTION = 1024
MAX_FILE_BYTES = 200_000

ABSOLUTE_PATH_RE = re.compile(r"/(?:Users|home)/[A-Za-z0-9._-]+")
SECRET_RES = (
    re.compile(r"\bsk-[A-Za-z0-9]{20,}"),
    re.compile(r"\bghp_[A-Za-z0-9]{20,}"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
)
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)")

# Employer and customer markers are deliberately *not* listed here: this file is
# public, and a hard-coded deny list would publish the very words it exists to
# keep out. They live in .skillbox-deny.txt, which is git-ignored.
DEFAULT_DENY: Sequence[str] = ()

INDEX_START = "<!-- skills:start -->"
INDEX_END = "<!-- skills:end -->"


@dataclass
class Issue:
    level: str  # "error" | "warning"
    where: str
    message: str

    def __str__(self) -> str:
        return f"{self.level}: {self.where}: {self.message}"


@dataclass
class Skill:
    name: str
    path: Path
    meta: Dict[str, str]


def split_frontmatter(text: str):
    """Return (meta, body). Tolerates a missing frontmatter block."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text
    end = None
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            end = index
            break
    if end is None:
        return {}, text

    meta: Dict[str, str] = {}
    key: Optional[str] = None
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line[:1] in (" ", "\t") and key:
            meta[key] = (meta[key] + " " + line.strip()).strip()
            continue
        if ":" not in line:
            continue
        raw_key, raw_value = line.split(":", 1)
        key = raw_key.strip()
        value = raw_value.strip()
        if value in (">", "|", ">-", "|-"):
            value = ""
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        meta[key] = value
    return meta, "\n".join(lines[end + 1:])


def iter_text_files(root: Path):
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        if path.name == ".DS_Store":
            continue
        yield path


def load_deny_words(root: Path) -> List[str]:
    words = list(DEFAULT_DENY)
    extra = root / ".skillbox-deny.txt"
    if extra.is_file():
        for line in extra.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                words.append(line)
    return words


def check_frontmatter(skill_dir: Path, issues: List[Issue]) -> Dict[str, str]:
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        issues.append(Issue("error", skill_dir.name, "missing SKILL.md"))
        return {}

    text = skill_md.read_text(encoding="utf-8", errors="replace")
    meta, _body = split_frontmatter(text)
    where = f"{skill_dir.name}/SKILL.md"

    if not meta:
        issues.append(Issue("error", where, "no YAML frontmatter (must start with ---)"))
        return {}

    name = meta.get("name", "")
    if not name:
        issues.append(Issue("error", where, "frontmatter is missing 'name'"))
    elif name != skill_dir.name:
        issues.append(
            Issue("error", where, f"name '{name}' does not match directory '{skill_dir.name}'")
        )
    elif not NAME_RE.match(name):
        issues.append(Issue("error", where, f"name '{name}' is not a lowercase-hyphen slug"))

    description = meta.get("description", "")
    if not description:
        issues.append(Issue("error", where, "frontmatter is missing 'description'"))
    else:
        if len(description) < MIN_DESCRIPTION:
            issues.append(
                Issue("error", where, f"description is {len(description)} chars, need >= {MIN_DESCRIPTION}")
            )
        if len(description) > MAX_DESCRIPTION:
            issues.append(
                Issue("error", where, f"description is {len(description)} chars, max {MAX_DESCRIPTION}")
            )

    version = meta.get("version", "")
    if version and not VERSION_RE.match(version):
        issues.append(Issue("error", where, f"version '{version}' is not semver (x.y.z)"))

    hosts = meta.get("hosts", "")
    if hosts:
        for host in re.split(r"[,\s]+", hosts.strip()):
            if host and host not in KNOWN_HOSTS:
                issues.append(
                    Issue("error", where, f"unknown host '{host}' (known: {', '.join(sorted(KNOWN_HOSTS))})")
                )
    return meta


def check_files(skill_dir: Path, deny_words: Sequence[str], issues: List[Issue]) -> None:
    for path in iter_text_files(skill_dir):
        rel = f"{skill_dir.name}/{path.relative_to(skill_dir)}"
        size = path.stat().st_size
        if size > MAX_FILE_BYTES:
            issues.append(Issue("error", rel, f"{size} bytes, max {MAX_FILE_BYTES}"))
            continue

        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            issues.append(Issue("warning", rel, "not valid UTF-8, skipped content checks"))
            continue

        match = ABSOLUTE_PATH_RE.search(text)
        if match:
            issues.append(Issue("error", rel, f"absolute personal path: {match.group(0)}"))

        for pattern in SECRET_RES:
            found = pattern.search(text)
            if found:
                issues.append(Issue("error", rel, f"possible secret: {found.group(0)[:12]}…"))

        lowered = text.lower()
        for word in deny_words:
            if word.lower() in lowered:
                issues.append(Issue("error", rel, f"deny-listed term: {word}"))
                break  # one report per file is enough to get it fixed

        if path.suffix == ".md":
            check_links(path, rel, issues)


def check_links(path: Path, rel: str, issues: List[Issue]) -> None:
    text = path.read_text(encoding="utf-8", errors="replace")
    for target in LINK_RE.findall(text):
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        clean = target.split("#", 1)[0].split("?", 1)[0]
        if not clean:
            continue
        resolved = (path.parent / clean).resolve()
        if not resolved.exists():
            issues.append(Issue("error", rel, f"broken relative link: {target}"))


def check_scripts(skill_dir: Path, issues: List[Issue]) -> None:
    for path in iter_text_files(skill_dir):
        rel = f"{skill_dir.name}/{path.relative_to(skill_dir)}"
        if path.suffix == ".py":
            try:
                compile(path.read_text(encoding="utf-8"), str(path), "exec")
            except SyntaxError as exc:
                issues.append(Issue("error", rel, f"python syntax error: {exc.msg} (line {exc.lineno})"))
        elif path.suffix == ".sh":
            proc = subprocess.run(
                ["bash", "-n", str(path)], capture_output=True, text=True
            )
            if proc.returncode != 0:
                detail = (proc.stderr or "").strip().splitlines()
                issues.append(Issue("error", rel, f"shell syntax error: {detail[0] if detail else 'unknown'}"))


def discover(skills_dir: Path) -> List[Skill]:
    skills: List[Skill] = []
    if not skills_dir.is_dir():
        return skills
    for entry in sorted(skills_dir.iterdir()):
        if not entry.is_dir() or entry.name.startswith("."):
            continue
        meta, _ = split_frontmatter(
            (entry / "SKILL.md").read_text(encoding="utf-8", errors="replace")
            if (entry / "SKILL.md").is_file()
            else ""
        )
        skills.append(Skill(entry.name, entry, meta))
    return skills


def render_index(skills: Sequence[Skill]) -> str:
    if not skills:
        return "_No skills yet._"
    lines = [
        "| Skill | Version | Hosts | Description |",
        "| --- | --- | --- | --- |",
    ]
    for skill in skills:
        description = skill.meta.get("description", "").replace("|", "\\|").strip()
        if len(description) > 120:
            description = description[:117].rstrip() + "…"
        lines.append(
            f"| [`{skill.name}`](skills/{skill.name}/) "
            f"| {skill.meta.get('version') or '—'} "
            f"| {skill.meta.get('hosts') or 'all'} "
            f"| {description or '—'} |"
        )
    return "\n".join(lines)


def read_index(readme: Path) -> Optional[str]:
    if not readme.is_file():
        return None
    text = readme.read_text(encoding="utf-8")
    start = text.find(INDEX_START)
    end = text.find(INDEX_END)
    if start == -1 or end == -1 or end < start:
        return None
    return text[start + len(INDEX_START):end].strip()


def write_index(readme: Path, block: str) -> None:
    text = readme.read_text(encoding="utf-8")
    start = text.find(INDEX_START)
    end = text.find(INDEX_END)
    if start == -1 or end == -1:
        raise SystemExit(f"error: {readme} is missing the {INDEX_START} / {INDEX_END} markers")
    updated = text[: start + len(INDEX_START)] + "\n" + block + "\n" + text[end:]
    readme.write_text(updated, encoding="utf-8")


def main(argv: Optional[Sequence[str]] = None) -> int:
    repo = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Validate skillbox skills.")
    parser.add_argument("--skills-dir", type=Path, default=repo / "skills")
    parser.add_argument("--readme", type=Path, default=repo / "README.md")
    parser.add_argument("--strict", action="store_true", help="treat warnings as errors")
    parser.add_argument("--check-index", action="store_true", help="fail if the README table is stale")
    parser.add_argument("--write-index", action="store_true", help="regenerate the README table")
    args = parser.parse_args(argv)

    skills = discover(args.skills_dir)
    deny_words = load_deny_words(repo)

    issues: List[Issue] = []
    for skill in skills:
        check_frontmatter(skill.path, issues)
        check_files(skill.path, deny_words, issues)
        check_scripts(skill.path, issues)

    block = render_index(skills)

    if args.write_index:
        write_index(args.readme, block)
        print(f"README index updated ({len(skills)} skill(s))")

    if args.check_index:
        current = read_index(args.readme)
        if current is None:
            issues.append(Issue("error", args.readme.name, "missing skills:start / skills:end markers"))
        elif current != block.strip():
            issues.append(
                Issue("error", args.readme.name, "skill index is stale; run bin/validate.py --write-index")
            )

    errors = [issue for issue in issues if issue.level == "error"]
    warnings = [issue for issue in issues if issue.level == "warning"]

    for issue in issues:
        print(issue, file=sys.stderr)

    print(f"checked {len(skills)} skill(s): {len(errors)} error(s), {len(warnings)} warning(s)")
    if errors or (args.strict and warnings):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
