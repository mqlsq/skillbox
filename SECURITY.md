# Security Policy

## Scope

A skill is a prompt plus, often, executable scripts. Installing one runs code
on your machine with your permissions. Treat a skill exactly like a shell script
you found online.

## What this repository guarantees

- Every skill is validated in CI for absolute personal paths, secret patterns,
  broken links, and script syntax.
- No skill here requires network credentials.
- Nothing is auto-installed: `skillbox install` is explicit, and `--dry-run`
  shows what would change.

These checks reduce accidents. They are not a sandbox and not a security audit.

## Reporting

If you find a skill that leaks data, executes something unexpected, or embeds a
credential:

- Open a private advisory at
  <https://github.com/mqlsq/skillbox/security/advisories/new>
- Or email <mqlsq@users.noreply.github.com>

Please do not open a public issue for a live credential. Include the skill name,
the version, and what you observed. You will get an acknowledgement within 72
hours.

## If a credential was committed

Assume it is public the moment it lands. Rotate it first, then open the report.
Removing the file does not remove it from history.
