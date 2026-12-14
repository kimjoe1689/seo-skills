---
name: premium-site-builder
description: 精品级静态站批量建站（视频/漫画/AI短剧）：按关键词原行取词、套用独立模板、写原创内容、门禁验收，经授权后部署到宝塔/nginx 服务器。用户说"建站/精品建站/按词库建站/开新批/做样例/部署第N批/返工/换图"时使用。已上线站的内容更新、推送、接 CF、体检分别用 site-content-update、site-push-bing、site-cloudflare、site-audit。
---

# 精品级静态站建站（Claude Code 入口）

本文件只是 Claude Code 的发现入口，**正文在仓库里，以仓库为准**：

1. 先读 `skill/premium-site-builder/SKILL.md`（建站规则、内容最低标准、单站流程、批量流水线），按它执行。
2. 再读仓库根目录 `START_HERE.md` 和 `docs/00_铁律.md`；批量流程看 `docs/01_新建站流程.md`，内容与图片规则看 `docs/02_内容与图片规则.md`，部署看 `docs/03_服务器部署.md`。
3. 需要细节时按需读 `skill/premium-site-builder/references/` 下的文件（content-schema / content-rules / writer-brief / templates / deploy）。

## 每次都要守住的节奏（摘自铁律，冲突时以 docs/00_铁律.md 为准）
- 先做 1~3 个样例给操作员看，同意后再批量。
- 构建 ≠ 部署 ≠ 推送：先 `scripts/batch_run.py --batch NN --dry-run`，再 `--local-only`；**操作员说"部署"才部署，说"推送"才推送**。门禁 0 错误才部署。
- 完成指定范围就停，按 已完成 / 进行中 / 没做 / 失败 汇报，不自动开下一批。
- 凭据只从 `config.json`（已 gitignore）或环境变量读，不写进日志、输出或公开文件。
- 脚本入口只用 `skill/premium-site-builder/scripts/` 和 `scripts/batch_run.py`、`scripts/preflight_check.py`；`scripts/build/` 是历史批次对照，不当主入口。

Python 路径取 `config.json` 的 `local.python`；Windows 下命令写法见 `START_HERE.md`。
