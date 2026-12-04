# 本地模板库

位置：仓库根目录 `templates/独立模板_300/`（由 `config.json` → `paths.templates` 指定）
- 当前仓库：仅有 `AI短剧精品独立站/drama_001..050`（50 套）；视频/漫画模板待补齐
- 构建引擎实际读取 `skill/premium-site-builder/scripts/engine/specs_*.json`，不依赖模板目录里的 HTML；模板目录主要用于预览与 `instantiate_template.py`
- 总清单：`模板清单.csv`（若尚未放入本仓库，以 specs JSON 为准）

每套含 index/list/detail 三页、style.css、app.js、img/、template.json（内部元数据，**不得进入公开包**，实例化脚本会自动剔除）。

## 占位符

`{{SITE_NAME}}` `{{SITE_DESC}}` `{{SITE_KEYWORDS}}` `{{DOMAIN}}` `{{YEAR}}`
- SITE_NAME：站名（可用完整原行的主词）
- SITE_DESC：以完整原行开头的描述
- SITE_KEYWORDS：原行全部字段，逗号分隔

## 内容丰富型视频模板（2026-11-18 新增，视频类共120套）

`video_1001`~`video_1020`：首页 8~12 个内容区、60~90 张图，积木组合式（引擎 `scripts/engine/rich.py`，参数 `macro_rich.json` / `specs_rich_video.json` / `dialect_rich.json`），已写入 `模板清单.csv`（320 行，原300行备份为 `模板清单_备份_300套.csv`）。
- 仅视频站可用（5频道×4条内容）；`build_site.py --type video --template-index 1001..1020`；check_site 已验证 20 套 0 错误。
- 播放器不固定在首屏：4 套首屏(缩小)、3 套宫格小块、4 套侧栏、5 套中部区块、4 套页面下方。
- 结构相似度（4-gram 标签 Jaccard）：20 套两两最高 0.175，对 17c8x.cn 最高 0.036，对原100套视频模板最高约 0.15。
- 抽取时未使用过的模板优先，新20套会先被抽到；若要控制比例，在 plan_batch 的候选里过滤 idx>1000。

## 选择规则（随机抽取）

- 类型对应：www/@/hk/zh → video；mh/wap → comic；ai → drama
- **从该类型的100套里随机抽取**（用 random.SystemRandom），不要按主题或个人喜好手挑
- 只加底线约束：同一批站点的布局(A-O)不重复、视觉风格不重复；已用过的模板编号不再抽（记录到台账）
- 图片比例兼容：竖图站(人像/短剧/漫画)排除 16/9 比例的模板，避免人脸被裁坏
- zh/m/wap 这类移动端站优先抽导航为 n4(底部Tab)或 n3(抽屉)的模板（仍然在这个子集里随机）
- 抽到后直接用，不满意才重抽；每次重抽也要随机

## 用法

不再手工改模板。`scripts/build_site.py` 读取 content.json，按所选模板的布局、风格、导航、卡片、页脚重新渲染整站（模板里的示例内容不会出现在成品里）。
`scripts/instantiate_template.py` 只用于临时复制模板看样板，不用于建真站。
模板 CSS 类名是随机硬编码，渲染器会保证 HTML 与 CSS 类名精确匹配，不要手改 HTML 结构；要改样式改 style.css。
