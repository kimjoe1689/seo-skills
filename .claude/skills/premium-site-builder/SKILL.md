---
name: premium-site-builder
description: 精品级静态站批量建站（视频/漫画/AI短剧）：按关键词原行取词、套用独立模板、写原创内容、首页皮肤组合（8 骨架×10 配色×细节变体）、首屏视频与封面跨站不重复、多 C 段 IP 分配、门禁验收，经授权后部署到宝塔/nginx 服务器并闭环验收。用户说"建站/精品建站/按词库建站/开新批/做样例/部署第N批/返工/换图/换皮肤/分配IP"时使用。已上线站的内容更新、推送、接 CF、体检分别用 site-content-update、site-push-bing、site-cloudflare、site-audit。
---

# 精品级静态站建站（Claude Code 入口）

建站正文在仓库里，以仓库为准：
1. 先读 `skill/premium-site-builder/SKILL.md`（建站规则、内容最低标准、单站流程、批量流水线），按它执行。
2. 再读 `START_HERE.md` 和 `docs/00_铁律.md`；批量流程 `docs/01_新建站流程.md`，内容与图片 `docs/02_内容与图片规则.md`，部署 `docs/03_服务器部署.md`。
3. 细节按需读 `skill/premium-site-builder/references/`。

本目录 `scripts/` 是在原链路之外**加挂**的增强工具（只用标准库，Windows 可直接跑），不改引擎和门禁：

| 脚本 | 作用 |
|---|---|
| `ip_pool.py` | 探测服务器已用 IP，多 C 段轮询打散分配独立 IP，输出 DNS 记录 |
| `media_manifest.py` | 首屏视频/封面强制校验 + 跨站不重复分配（`media_manifest.json`） |
| `apply_skin.py` + `skins.py` | 首页皮肤组合引擎，分配记录在 `skin_registry.json` |
| `normalize_text.py` | 上传前统一 UTF-8（无 BOM）+ LF |
| `verify_live.py` | 部署后闭环验收：nginx -t、（授权时）平滑重载、200、标题精确匹配、媒体 200 且 >0 字节 |
| `_common.py` | 公共：Windows 路径、`config.json`/`SEO_CONFIG`、单连接 SSH |

## 每次都要守住的节奏（冲突时以 docs/00_铁律.md 为准）
- 先做 1~3 个样例给操作员看，同意后再批量。
- 构建 ≠ 部署 ≠ 推送：操作员说"部署"才部署，说"推送"才推送；门禁 0 错误才部署。
- 完成指定范围就停，按 已完成 / 进行中 / 没做 / 失败 汇报。
- 凭据只从 `config.json`（已 gitignore）或环境变量读，不写进日志、输出或公开文件。

## 一批的顺序（$PY 取 config.json 的 local.python；S = .claude/skills/premium-site-builder/scripts）
```powershell
# 0. IP：探测一次 → 分配 → 操作员按 dns_records.txt 改解析
& $PY $S\ip_pool.py probe --save 建站批量\ip_probe.json
& $PY $S\ip_pool.py allocate --pool-file 建站批量\ip_pools.txt --hosts 建站批量\new_hosts.txt --probe-file 建站批量\ip_probe.json --existing-domains data\domains.txt --dns-out 建站批量\dns_records.txt
# 1. 规划（解析生效后）
& $PY scripts\batch_run.py --batch NN --dry-run
# 2. 素材：校验素材池 → 按 plan 分配
& $PY $S\media_manifest.py validate --pool D:\素材池\batchNN
& $PY $S\media_manifest.py allocate --pool D:\素材池\batchNN --manifest 建站批量\media_manifest.json --plan 建站批量\batch_NN\plan.json
# 3. 皮肤：整批预分配（幂等）
& $PY $S\apply_skin.py assign --plan 建站批量\batch_NN\plan.json --registry 建站批量\skin_registry.json
# 4. 每站：build_site → fix_h1 → apply_skin apply → check_site（0 错误）→ normalize_text
& $PY $S\apply_skin.py apply --build <站>\build --content <站>\content.json --type drama --site-key <key> --manifest 建站批量\media_manifest.json --registry 建站批量\skin_registry.json
& $PY $S\normalize_text.py <站>\build
# 5. 截图抽检（qa_shots.py）→ 操作员授权部署（deploy_batch_par.py）
# 6. 部署后闭环验收（--reload 只在操作员授权部署时加）
& $PY $S\verify_live.py --batch NN --reload --wait 300
```

## 1. 首页皮肤组合引擎（防同质化）
- 维度：**8 骨架** × **10 配色** × 圆角 3 × 按钮 3 × 背景纹理 4 = **2880 种组合**，另有 16 套精选预设。`apply_skin.py list` 打印全部。
  - 骨架：cinema 居中 16:9 宽屏+双列大卡｜cardflow 浅色圆角容器+左竖屏视频右文+频道网格｜arch 左文右拱形视频+胶囊导航+非对称主推｜sidebar 左边栏导航+右瀑布流海报墙｜banner 沉浸式通栏 Hero+4 列紧凑网格｜magazine 杂志编辑风刊头+分割线导航+非对称图文｜split 顶部频道条+左大卡右列表｜gallery 大留白+3:4 人像卡+悬浮播放按钮。
  - 配色：inkgreen 深墨绿霓虹｜paper 浅灰极简白｜ember 暗黑橙撞色｜abyss 午夜深海蓝｜wine 酒红暗夜｜beige 暖米色纸感｜cyber 赛博紫粉｜goldnoir 黑金奢华｜mint 薄荷清新｜graphite 石墨灰极简（正文对比度均 ≥ 7:1，按钮 ≥ 4.5:1）。
  - 变体：圆角 直角/微圆/大圆角，按钮 实心/描边/胶囊，背景 纯色/渐变/微网格/光晕。
- `skin_id` 例：`cinema-inkgreen-r2b2t3`。分配规则：整库不重复；与上一个站骨架、配色、变体全不同；骨架和配色按使用次数均衡。记录在 `skin_registry.json`，重跑不变；`--skin` 可指定，但仍拒绝与别站重复。
- 每站的 class 名（`k_xxxxxx`）和 CSS 变量名（`--qxxxxx`）按 域名+skin_id 哈希生成，站与站源码不共享同一套命名。
- 只替换首页首屏（含 H1 的 section），H1 文本原样保留；频道模块、FAQ、阅读与观看说明、页头页脚、内页都不动（内页沿用引擎 50 套独立模板）。改完必须重跑 `check_site.py`，0 错误才算完成。
- 所有样式按文字描述原创，不抓取、不复制任何现有站点的代码、品牌或素材。

## 2. 媒体素材规范（强制，`media_manifest.py validate` 不过就不分配）
- 素材池目录放 `pool.json`，每个文件一条：`file`、`kind`（hero_video / cover）、`poster`（视频必填）、`subject: "adult_portrait"`、`adult_verified: true`、`explicit: false`、`license: "own"` 或 `"licensed:<授权编号>"`、`look`（光影风格，如 霓虹夜景 / 室内冷调 / 窗边晨光）。
- 主题：**成年**女性人像，年轻、有魅力、电影级光影。硬性底线：出镜者须确认已满 18 周岁并有肖像授权；不收裸露或性暗示露骨内容；不用真实明星/名人肖像；不冒称实拍/原片/正版；不收抽象色块、纯色占位、无人物风景/静物。人物是否合规靠人工审核，脚本只认 `pool.json` 的标注，审核结论由操作员负责。
- 首屏视频：`.mp4`、H.264（avc1/avc3）、8~12 秒、短边 ≥ 720、moov 在前（faststart），必须配高清 poster（≥ 720）。页面上的 `<video>` 固定带 `poster controls playsinline preload="metadata"`。
- 封面：WebP 或 JPG，短边 ≥ 600，≤ 900KB；压缩后每像素 < 0.04 字节（或装了 Pillow 时灰度方差过低）判为纯色/色块。
- 去重：按 sha256 判重（改名复制也算重复）；每站的首屏视频、poster、主推封面在全部站之间互不重复；素材不够直接报错，不复用。
- 所有媒体复制进各站 `build/assets/media/`，同域引用；验收时发现外站 URL 记为盗链。

## 3. 多 C 段 IP 池
- `probe` 一次 SSH：网卡已绑定 IPv4、nginx `listen`/caddy 配置里显式写的 IP、80/443 监听地址。
- `allocate` 跳过：没绑在网卡上的池 IP、nginx/caddy 已占用、服务器主 IP、`--used-file`/`--exclude`、`--existing-domains` 解析到的 IP、状态文件里已分给别站的 IP。
- 每次选已分配最少的 C 段，相邻新站不落同一 C 段；结果记在 `建站批量/ip_alloc.json`（幂等），输出 `dns_records.txt`（主机|IP）。
- 现有 `deploy_remote.sh` 的 vhost 监听所有 IP，站点用哪个 IP 由 DNS A 记录决定，所以先改解析再跑 `plan_batch.py`。改 DNS 影响线上，先给操作员看清单。

## 4. Windows 兼容与闭环验收
- 路径：`D:\Study\SEO\...`、`D:/...`、`~`、`%USERPROFILE%` 都可以；SSH 密钥取 `config.json` 的 `server.ssh_key`，或用 `server.ssh_host` 指向 `~/.ssh/config` 里的别名。
- 所有脚本读文件容忍 BOM，写文件一律 UTF-8 无 BOM + LF；远程脚本经 stdin 发给 `bash -s`，发送前去掉 CRLF；多条命令合并在一次 SSH 里。
- `verify_live.py`：先 `nginx -t`，失败就停；带 `--reload` 才向 nginx master 发一次 HUP（不重复发），`--wait` 内轮询等新 worker；默认在服务器上经 127.0.0.1 + SNI 直连源站检查（`--from local` 可从本机查）。结果写 `verify_live.json`，有任何一站不过就退出码 1，如实汇报。
