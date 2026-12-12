# Host compatibility

`skillbox` installs the same directory into different agent hosts. The
directory format is shared; the frontmatter dialects are not.

## Where skills go

| Host | Directory | Env override | Notes |
| --- | --- | --- | --- |
| Claude Code | `~/.claude/skills` | `SKILLBOX_CLAUDE_DIR` | follows symlinks |
| Codex | `~/.codex/skills` | `SKILLBOX_CODEX_DIR` | follows symlinks |
| pi | `~/.pi/skills` | `SKILLBOX_PI_DIR` | follows symlinks |
| WorkBuddy | `~/.workbuddy/skills` | `SKILLBOX_WORKBUDDY_DIR` | third-party app; verify your version follows links |

`--copy` exists for hosts that do not follow symlinks. With `--copy` you must
re-run `skillbox install` after `git pull`.

## Symlink or copy?

| | Symlink (default) | Copy |
| --- | --- | --- |
| `git pull` updates hosts | yes | no |
| survives the repo moving | no | yes |
| works with sandboxed hosts | mostly | always |

If a host reports "skill not found" after a symlink install, its sandbox is
probably resolving real paths outside the allowed root. Use `--copy`.

## Frontmatter dialects

Each host accepts its own extras — Claude Code has `allowed-tools`, others have
their own. **Do not use them in this repository.** A skill here sticks to:

```yaml
name: ...
description: ...
version: ...
hosts: ...
```

Anything host-specific belongs in the body as an instruction ("use only the
read-only tools") so the skill degrades instead of breaking.

## Declaring support

`hosts` is documentation, not enforcement:

```yaml
hosts: claude, codex
```

`skillbox list` shows it, and the README table renders it. If a skill needs a
host feature that does not exist elsewhere, say so in the body as well — someone
will install it anyway.

## When a skill misbehaves on one host

1. `skillbox install <name> --host <h> --copy` — rule out symlink resolution.
2. Check the host's own skill log or diagnostics.
3. If the skill relies on a tool the host lacks, add a guard at the top of the
   body: "If `foo` is unavailable, stop and tell the user."
