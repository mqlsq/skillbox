# AGENTS.md

个人 Agent Skills 集合 + 安装器。纯 bash + python3 标准库：**无依赖、无包管理、无测试框架**。
新增技能前先读 [docs/adding-a-skill.md](docs/adding-a-skill.md)，改安装器行为先读 [docs/host-compatibility.md](docs/host-compatibility.md)。

## 回答与提交

- 回答、注释、AI 生成的 commit message 一律用中文。
- Commit 用 Conventional Commits，单行、带类型前缀（`feat:` / `fix:` / `docs:` / `refactor:` / `chore:`），内容简练。
- 不要自动 `git commit` / `git push`，改动留在工作区等用户决定。

## 改完必须跑的校验

```bash
bash -n bin/skillbox                     # 只在改了 bin/skillbox 时
python3 bin/validate.py --strict         # 结构 + 安全 + 脚本语法
python3 bin/validate.py --write-index    # 增删/改动 skills/ 后重建 README 表
python3 bin/validate.py --check-index    # CI 真正跑的那条
```

`--strict` 把 warning 也当 error。CI 在 Ubuntu + Python 3.12 上用 `python` 执行，本地用 `python3`。

## skills/ 契约（校验器强制）

- 目录名 **就是** 技能名，必须匹配 `^[a-z][a-z0-9-]{1,63}$`（2–64 字符、字母开头、小写连字符），且等于 frontmatter 的 `name`。
- `description` 20–1024 字符，按 "use when…" 写真实触发词；`version` 可选 `x.y.z`；`hosts` 只能是 `claude,codex,pi,workbuddy` 的子集。
- frontmatter 只允许这四个字段。host 专属字段（`allowed-tools` 等）写进正文当指令，否则换 host 就坏。
- 扫描范围是技能目录下**所有文件**，不只是 `SKILL.md`：`/Users/<x>`、`/home/<x>`、`sk-…`/`ghp_…`/`AKIA…`/`BEGIN … PRIVATE KEY`、deny 词一律报错。
- 非 UTF-8 文件（图片、zip）只记 warning，但 `--strict` 下等于失败 —— 别把二进制放进 `skills/<name>/`；单文件超过 200KB 直接报错。
- `.md` 里的相对链接必须存在；链接检查只覆盖 `skills/` 下的 `.md`（`docs/`、根 README 不在检查范围），`http(s)`/`mailto`/`#` 跳过。

## 容易踩的坑

- README 的技能表在 `<!-- skills:start -->` / `<!-- skills:end -->` 之间自动生成，手改会被覆盖；改过 description/version/hosts 也要重新 `--write-index`，否则 `--check-index` 失败。
- `.skillbox-deny.txt` 被 gitignore，本地和 CI 里都不存在 —— 雇主/客户标记扫描目前实际是空集，不能靠它兜底。
- `bin/validate.py` **不检查** `bin/skillbox` 的语法，CI 单独跑 `bash -n`；它也检查不到 `docs/` 与根目录文件。
- 验证器的正/反用例内联写在 `.github/workflows/ci.yml`（`/tmp` fixture + `--skills-dir`）。新增校验规则必须同时补一个失败用例，否则等于没测。
- 想试安装而不污染 `~/.claude/skills`：用 `SKILLBOX_SKILLS_DIR` 与 `SKILLBOX_CLAUDE_DIR`（或 CI 的 `HOME=/tmp/...` 写法）指到临时目录，再加 `--dry-run`。
- `bin/skillbox install` 默认 host 是 `claude`，默认建符号链接（`git pull` 即对全部 host 生效）；`--copy` 之后每次 `git pull` 都要重装。
- 目标已存在时被移到 `<name>.bak.<timestamp>`，不会覆盖；`*.bak.*` 已 gitignore。
- `uninstall` 只删指向本仓库 `skills/` 的符号链接，其它一律跳过 —— 删不掉是设计如此，不是 bug。
- 只有 `main` 分支，CI 在 push `main` 与 PR 触发；没有 tag，版本只记在 `CHANGELOG.md`（Keep a Changelog，未发布内容写在 `[Unreleased]`）。
