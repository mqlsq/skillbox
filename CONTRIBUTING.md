# Contributing to skillbox

This is a personal collection, but issues and PRs are welcome — especially
"this skill breaks on host X".

## Adding a skill

Read [docs/adding-a-skill.md](docs/adding-a-skill.md). The short version:

```bash
mkdir -p skills/my-skill
# write skills/my-skill/SKILL.md
python3 bin/validate.py --strict
python3 bin/validate.py --write-index
./bin/skillbox install my-skill --host claude --dry-run
```

## What gets rejected

- Skills copied from another repository without its license and attribution
- Anything containing employer names, internal domains, customer data, or
  secrets
- Absolute paths (`/Users/<you>/…`)
- A skill you have not used yourself at least once

## What gets accepted

- A skill that solves a recurring problem you can describe in one sentence
- A fix that makes an existing skill work on another host
- Improvements to `bin/validate.py` — new checks need a failing case in CI

## Commits

Conventional Commits, one line, Chinese or English:

```text
feat: add xcode-disk-cleanup
fix: handle symlinked install on WorkBuddy
docs: explain hosts field
```

## Before opening a PR

- [ ] `python3 bin/validate.py --strict` passes
- [ ] `python3 bin/validate.py --check-index` passes
- [ ] `bash -n bin/skillbox` passes if you touched it
- [ ] README index regenerated
- [ ] No secrets, personal paths, or employer markers

## License

Contributions are licensed under the [MIT License](LICENSE).
