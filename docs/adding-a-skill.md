# Adding a skill

A skill is a directory under `skills/` with a `SKILL.md` at its root. That is
the whole contract — the validator and the installer key off it.

## 1. Create the directory

```bash
mkdir -p skills/my-skill
$EDITOR skills/my-skill/SKILL.md
```

Name it the way you would type it: lowercase, hyphenated, no version number
(`xcode-disk-cleanup`, not `XcodeDiskCleanup-v2`). The directory name **is** the
skill name; `skillbox install` uses it verbatim.

## 2. Write the frontmatter

```yaml
---
name: my-skill
description: One or two sentences describing when to use this, including the words a user would actually say. This is the trigger surface, not a title.
version: 0.1.0
hosts: claude, codex
---
```

| Field | Required | Rules |
| --- | --- | --- |
| `name` | yes | lowercase-hyphen, must equal the directory name |
| `description` | yes | 20–1024 chars; write it as "use when…" with real trigger words |
| `version` | no | `x.y.z` |
| `hosts` | no | subset of `claude, codex, pi, workbuddy`; omit for "all" |

Keep to this subset. Host-specific fields (`allowed-tools` and friends) are not
portable — put the equivalent instruction in the body instead. See
[host-compatibility.md](host-compatibility.md).

## 3. Write the body

Short. A skill is loaded into a context window, not read like a manual.

- Start with what the skill does and when it applies.
- Then the steps, in order.
- Put long reference material in `references/` and link it.
- Put executable helpers in `scripts/` and call them by relative path.
- State the failure modes you actually hit — that is the part nobody else can
  write.

## 4. Sanitise

The validator blocks these, but fix them before you run it:

| Do not include | Why |
| --- | --- |
| `/Users/<you>/…`, `/home/<you>/…` | does not exist on anyone else's machine |
| API keys, tokens, `BEGIN PRIVATE KEY` | a published prompt is permanent |
| employer names, internal domains | this is a personal repository |
| real customer or colleague names | same |
| absolute paths to your tools | use `command -v`, `$HOME`, or a flag |

Use `~`, `$HOME`, `${XDG_CONFIG_HOME:-$HOME/.config}`, or a documented
environment variable instead of an absolute path.

Employer and customer markers are read from `.skillbox-deny.txt` at the repo
root. That file is git-ignored on purpose — this repository is public, so the
deny list must not publish the words it exists to keep out. Add your own terms
there; they are picked up on every run, locally and in CI.

## 5. Validate

```bash
python3 bin/validate.py --strict          # structure, safety, scripts
python3 bin/validate.py --write-index     # update the README table
python3 bin/validate.py --check-index     # what CI runs
```

## 6. Try it

```bash
./bin/skillbox list
./bin/skillbox install my-skill --host claude --dry-run
./bin/skillbox install my-skill --host claude
```

Then actually use it for a week. If you never reach for it, it is not a skill
worth publishing — delete it.

## Checklist

- [ ] `skills/<name>/SKILL.md` with valid frontmatter
- [ ] `description` contains the words a user would say
- [ ] No absolute personal paths, secrets, or employer markers
- [ ] Every relative link resolves
- [ ] Scripts compile (`python -m py_compile` / `bash -n`)
- [ ] `bin/validate.py --strict` passes
- [ ] README index regenerated
- [ ] Used it yourself at least once
