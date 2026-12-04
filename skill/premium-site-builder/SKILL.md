---
name: premium-site-builder
description: 精品级静态站批量建站（视频/漫画/AI短剧）。按关键词原行创作内容、套用本地独立模板（当前仓库优先 AI短剧 50 套）、每个频道至少4条真实内容、门禁验收后部署到 Linux/宝塔/nginx 服务器。用户说"建站/精品建站/按词库建站/开新批"时使用。完整流程见仓库根目录 START_HERE.md 和 docs/。
---

# 精品级静态站建站

先读仓库根目录的 `START_HERE.md` 和 `docs/00_铁律.md`。本文件只讲建站本身；批量流程见 `docs/01_新建站流程.md`。
**唯一脚本入口**：`skill/premium-site-builder/scripts/`（含 `pipeline/`）。`scripts/build/` 仅为历史批次对照。

## 触发后先确认的输入（缺啥问啥，已有就直接干）
1. 域名表（每行：域名 + 关键词整行），域名已解析到服务器
2. 关键词词库（视频/漫画/短剧各一个，一行一条）
3. 百度统计 ID
4. 范围（哪些域名/多少站）和是否需要部署
5. 服务器：已在仓库根目录 `config.json` 里配置（本地样例可先不填真 IP）

## 硬规则
- **词库**：按非空物理行原顺序取，不随机/排序/筛选/改写；`|` 左侧第一字段 = 主词，其余 = 配词；一行词只给一个站；游标记在台账 `build-site-state/allocation.json`，重试恢复原计划，不多读一行。
- **域名**：`@|根域` 与 `www|www.根域` 是同一个站（站点 www.根域，根域 301 到 www）；解析不在服务器 IP 段的先跳过并报告。
- **标题** = `完整原行-简短主题`（半角 -），列表、频道、标签、详情、章节/分集页的 title 和 H1 都执行；**描述**以完整原行开头。
- **内容只用 AI 原创**（子代理按素材图和原行逐站撰写），图片取自操作员的素材池。
- **模板**：只用 `独立模板_300`（见 references/templates.md），同类型里随机抽，同批布局/风格不重复。
- 不编造播放量、授权、官方关系、评价；不冒称实拍/原片/既有漫画原章。
- 凭据不进日志、输出、公开文件；SSL 失败如实记录，不装假证书。
- 对外通知（IndexNow 等）只在部署验收通过且操作员同意之后。
- 完成指定范围后立即停，保留游标，等新指令。

## 内容最低标准（详见 references/content-rules.md）

| 对象 | 最低要求 |
|------|----------|
| 每个频道 | **至少4条**，每条有封面、独立标题、独立正文、可点击详情页 |
| 站点频道数 | 至少4个（视频站建议5~6个），全站至少16条 |
| 每个标签页/专题 | 至少4条真实条目，空标签页不生成 |
| 每篇详情页 | 相关推荐至少4条，含上一篇/下一篇 |
| 漫画 | 每部至少4个有页面的章节 |
| 短剧 | 每部至少4个分集/片段 |
| 首页 | 每个频道模块至少4条；导语≥150字 |
| 详情正文 | 原创 380~480 字（门禁下限 380），结合全部配词 |

## 单站流程
1. 规划：读台账 → 取词 → 随机抽模板 → 先看图再定主题和频道
2. 写 `content.json`（结构见 references/content-schema.md，写法见 references/writer-brief.md）
3. 构建：`python scripts/build_site.py --content ... --type video|comic|drama --template-index N --out ...`
4. 首屏修复：`scripts/build/fix_h1.py`（技能包根目录）
5. 门禁：`python scripts/check_site.py --site ... --line "<完整原行>" --type ...`，必须 0 错误
6. 截图：桌面 + 手机 390px，无横向溢出、首屏标题不压视频
7. 部署（操作员授权后）：references/deploy.md
8. 汇报：站点、模板编号、频道数×条数、门禁结果、部署状态

## 页面与关键词规范
- 相关搜索 = 原行字段 + 频道名 + 画面话题词；顶部导航取前4个；每条 tags = 原行字段 + 频道名 + 1~2 个画面词；meta keywords 只放原行字段。
- 标题：首页/详情 `原行-主题`；频道页 `原行-频道名｜站名`；标签页 `原行-专题｜标签`；分集/章节 `原行-作品名｜第N集`。
- 网址：`/channel/<slug>/`、`/tag/<标签>/`、`/video|comic|drama/<id>/`、`/drama/<id>/episode/chapter-01/`、`/comic/<id>/chapter/chapter-1/`、`/sitemap.html`、`/sitemap.xml`、`/robots.txt`（屏蔽 AI 爬虫）。
- CSS/JS 文件名带内容指纹；同站内相似图不重复。

## 批量流水线（scripts/pipeline/）
`plan_batch.py` 规划 → `pick_assets.py` 选图 → `render_media.py` 封面短片 → `make_brief.py` 任务书 + 子代理写作 → `deploy_batch_par.py` 部署 → `verify_batch.py` 验收 → `indexnow.py` 推送（等指令）。
路径配置在 `scripts/pipeline/config.py`，从仓库根目录 `config.json` 读取（见 `config.example.json`）。
仓库入口脚本：`scripts/preflight_check.py`（上线前自检）、`scripts/batch_run.py`（`--dry-run` / `--local-only`，默认不部署）。
`west_dns.py` 是西部数码 DNS 接口（可选），凭据读 config.json；`spider_pool_add.py` 是对接自有蜘蛛池的示例，没有就不用。
