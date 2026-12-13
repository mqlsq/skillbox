# Changelog

All notable changes to this project are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- CI: `actions/checkout` v4 → v7 and `actions/setup-python` v5 → v7, both on
  Node 24. Clears the Node 20 deprecation warning GitHub started emitting.

## [0.1.0] - 2026-12-12

Scaffold release. No skills yet — this is the frame they will hang on.

### Added

- `bin/skillbox` — `list`, `install`, `uninstall`; symlink by default, `--copy`,
  `--dry-run`, `--host`, `--all`; backs up existing directories instead of
  overwriting.
- `bin/validate.py` — frontmatter and naming checks, absolute-path / secret /
  deny-list scanning, broken relative link detection, `py_compile` and `bash -n`
  on scripts, and README index generation (`--write-index`, `--check-index`).
- `docs/adding-a-skill.md` — the contract for a skill in this repository.
- `docs/host-compatibility.md` — host directories, symlink vs copy, frontmatter
  dialects.
- CI: shell syntax, validation, index freshness, and positive/negative validator
  fixtures plus an install/uninstall round trip.

[Unreleased]: https://github.com/mqlsq/skillbox/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/mqlsq/skillbox/releases/tag/v0.1.0
