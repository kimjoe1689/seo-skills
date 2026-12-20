---
name: premium-site-builder
description: 精品级静态站批量建站（视频/漫画/AI短剧），以及播放器/直播类单页官网（landing_page）：按关键词原行取词、写原创内容、6 套完全独立的整站 DOM/CSS 骨架×10 配色（render_site）、穿帮词黑名单拦截、独立 FAQ 页与 VideoObject 真实时长、正式 Let's Encrypt 证书与 301 规范域、首屏视频与封面跨站不重复、多 C 段 IP 分配、门禁验收，经授权后原子发布到宝塔/nginx 服务器（高并发 vhost 模板、nginx -t 失败自动回滚、上线异常自动回滚）并闭环验收（含 Range、死链、压测）。用户说"建站/单页官网/落地页/单页落地站/直播官网/精品建站/按词库建站/开新批/做样例/部署第N批/返工/换图/换皮肤/分配IP"时使用。已上线站的内容更新、推送、接 CF、体检分别用 site-content-update、site-push-bing、site-cloudflare、site-audit。
---

# 精品级静态站建站（Claude Code 入口）

建站正文在仓库里，以仓库为准：
1. 先读 `skill/premium-site-builder/SKILL.md`（建站规则、内容最低标准、单站流程、批量流水线），按它执行。
2. 再读 `START_HERE.md` 和 `docs/00_铁律.md`；批量流程 `docs/01_新建站流程.md`，内容与图片 `docs/02_内容与图片规则.md`，部署 `docs/03_服务器部署.md`。
3. 细节按需读 `skill/premium-site-builder/references/`。

本目录 `scripts/` 是在原链路之外**加挂**的增强工具（只用标准库，Windows 可直接跑），不改引擎和门禁：

| 脚本 | 作用 |
|---|---|
| `render_site.py` + `sitekit/` | **新建站渲染器（推荐）**：6 套整站独立骨架（每套独立 DOM + 独立 CSS 文件），文案黑名单、FAQ 题库、发布台账日期、题材标签与长尾词、VideoObject 时长，一次生成整站 |
| `seo_gate.py` | 发布前 SEO/文案门禁（静态）：黑名单与旧梗、邮箱、首页与 /faq/ FAQPage 逐条一致、VideoObject.duration、题材标签 ≥3、规范域、未来日期、播放器位置、同站图片/视频不重复（sha256）、no-transform、/about/ 与 favicon.ico、非漫画站无「延伸阅读」、标题叠词病句、非漫画站首页播放器、黄金 100 字、H2 带作品名、Meta 80–150 字且全站不重复、堆词、标题党情绪词、无意义锚文本 |
| `rewrite_synopsis.py` + `sitekit/story.py` | 剧情简介生成与跨站查重：按题材 × 站点主题（动作/科幻/港片/日韩/欧美/动漫/AI 脑洞/漫画…）× 叙事视角组合，只改简介不增删作品；任意两篇 4 字片段 Jaccard ≤0.25（人名地点遮掉）才写入 |
| `landing_page.py` + `landing_gate.py` | **播放器/直播类单页官网**：一个品牌词生成一个单文件 `index.html`（导航/Hero/功能/统计/更新动态/轮播/使用场景/FAQ/CTA/页脚），随机组合按品牌种子固定、同批不重复；`landing_gate.py` 逐页验收（见第 11 节） |
| `onepage_build.py` | **单页落地站生成器**（第 13 节）：读 `site.json`（域名、关键词、content.json 手写文案、素材池）出一个 `index.html` + `img/*.webp`；标题/描述先按 `onepage` 规则自检，每张图只用一次，配色/首屏左右/页尾摆法批内轮换，视频类装饰播放器（短剧竖屏）、漫画等书架首屏；`--stage bare` 不写统计 |
| `tools/onepage_v2/`（仓库根目录） | **单页站 V2 拼站程序（Node.js，批量默认）**：@/www 双站、自动 https、体检、推 TG，见第 13.1 节 |
| `onepage.py` | **内容型单页落地站**（2026-12-11 规则，见第 13 节）：`plan` 预查关键词（类型/品牌/短品牌/未成年红线/博主待确认），`gate` 逐页验收 + 跨站 6 字片段重复率 |
| `layout_check.py` + `layout_check.mjs` | 无头浏览器版面验收（本机 Chrome + Node，零依赖）：PC 1440×900 / 手机 390×844，播放器 ≥640、16:9、控制条无遮挡、零重叠、零 JS 报错 |
| `ip_pool.py` | 探测服务器已用 IP，多 C 段轮询打散分配独立 IP，输出 DNS 记录 |
| `media_manifest.py` | 首屏视频/封面强制校验 + 跨站不重复分配（`media_manifest.json`） |
| `apply_skin.py` + `skins.py` | 首页皮肤组合引擎，分配记录在 `skin_registry.json` |
| `normalize_text.py` | 上传前统一 UTF-8（无 BOM）+ LF |
| `nginx_conf.py` | 生产级 vhost 模板（sendfile/tcp_nopush/keepalive/open_file_cache、gzip+按需 brotli、媒体 30d immutable + Range、柔和限流）+ 离线结构检查 |
| `stage_check.py` | 发布前自检（本机和服务器暂存目录各跑一次）：死链、媒体存在且 >0、无盗链、video 属性、HTML/CSS 结构、上传完整性 |
| `deploy_atomic.py` + `remote/atomic_deploy.sh` | 原子发布：默认只预演；`--apply` 才连服务器。逐站换 vhost 并 nginx -t（失败只回滚该站），目录原子交换，统一 HUP 一次，上线后非 200 自动回滚 |
| `synopsis_check.py` + `apply_synopsis.py` | 逐篇手写作品文案（`建站批量/synopsis/out/<域名>.json`：summary 含《作品名》、body ≥380 字、2 句看点 hl、1 句观看/阅读建议 tip、分集/章节 beats）的检查与合并：先 `synopsis_check.py` 0 问题（字数、禁用词、漫画站不许影视词、与全部已写文案无连续 10 字重复），再 `apply_synopsis.py --content <content.json…>` 写进内容文件（留 .bak_handwritten）。有手写文案时作品页导语直接用 summary、看点/观看说明用 hl/tip，不再套共用句式 |
| `dup_check.py` | 重复度门禁（同站 + 跨站，每次建完必跑）：作品页正文按段落去掉作品名/频道名/站名后，两部作品有连续 ≥10 个相同汉字即算重复片段（换人名也查得出）；封面按 sha256 + ffmpeg dHash（重新压缩/缩放也查得出），同一张图出现在两部作品上即不通过。`--sites 建站批量/batch_NN/sites --json out.json`，默认 0 容忍，退出码 1 不得部署 |
| `publish_log.py` | 发布记录 + 24h/72h/7d 复盘表（`batch_NN/publish_log.csv`，每个 sitemap URL 一行，只追加、不改首次上线时间）；`deploy_atomic.py` 上线后自动调用 |
| `noad_hosts.py` | 服务器 s2s 免广告名单：查（是否在名单、手机页是否与电脑页一致）/ `--apply` 补名单 + nginx -t + reload + 复查；给以前部署的站补漏用 |
| `verify_live.py` | 部署后闭环验收：nginx -t、（授权时）平滑重载、200、标题精确匹配、媒体 200 且 >0、MP4 Range 206、JS/CSS 200 与内联脚本/JSON-LD 语法、死链抽查、`--load` 并发压测无 5xx |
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
# 4. 每站：render_site（整站渲染，骨架/配色自动分配）→ check_site → seo_gate → layout_check，三项 0 错误
& $PY $S\render_site.py --content <站>\content.json --assets <站>\assets --type drama --out <站>\build --site-key <key> --registry 建站批量\site_registry.json --manifest 建站批量\media_manifest.json --release 3
& $PY skill\premium-site-builder\scripts\check_site.py --site <站>\build --line "<原行>" --type drama
& $PY $S\seo_gate.py --site <站>\build --host www.<根域>
& $PY $S\layout_check.py --site <站>\build
#    （旧链路 build_site → apply_skin 仍可用，但它的页脚邮箱、首页 FAQ 不符合第 8 节，seo_gate 会拦下，不能再发布）
# 5. 截图抽检（qa_shots.py）→ 发布预演（本地门禁+自检+vhost 检查，不连服务器）
& $PY $S\deploy_atomic.py --batch NN
# 6. 操作员明确说"部署"后：原子发布（缺证书先签 Let's Encrypt；重载前自动加入 s2s 免广告名单并核对手机页），结束时自动调用 verify_live（服务器端）
& $PY $S\deploy_atomic.py --batch NN --apply
#    解析还没指过来、HTTP-01 过不了时用 DNS-01：--acme-dns dns_ali --acme-env D:\密钥\ali.env
# 7. 需要时单独复验/压测（--reload 只在授权部署时加）
& $PY $S\verify_live.py --batch NN --links 40 --load 200
```

## 1. 首页皮肤组合引擎（防同质化）
- 维度：**8 骨架** × **10 配色** × 圆角 3 × 按钮 3 × 背景纹理 4 = **2880 种组合**，另有 16 套精选预设。`apply_skin.py list` 打印全部。
  - 骨架：cinema 居中 16:9 宽屏+双列大卡｜cardflow 浅色圆角容器+左竖屏视频右文+频道网格｜arch 左文右拱形视频+胶囊导航+非对称主推｜sidebar 左边栏导航+右瀑布流海报墙｜banner 沉浸式通栏 Hero+4 列紧凑网格｜magazine 杂志编辑风刊头+分割线导航+非对称图文｜split 顶部频道条+左大卡右列表｜gallery 大留白+3:4 人像卡+悬浮播放按钮。
  - 配色：inkgreen 深墨绿霓虹｜paper 浅灰极简白｜ember 暗黑橙撞色｜abyss 午夜深海蓝｜wine 酒红暗夜｜beige 暖米色纸感｜cyber 赛博紫粉｜goldnoir 黑金奢华｜mint 薄荷清新｜graphite 石墨灰极简（正文对比度均 ≥ 7:1，按钮 ≥ 4.5:1）。
  - 变体：圆角 直角/微圆/大圆角，按钮 实心/描边/胶囊，背景 纯色/渐变/微网格/光晕。
- `skin_id` 例：`cinema-inkgreen-r2b2t3`。分配规则：整库不重复；与上一个站骨架、配色、变体全不同；骨架和配色按使用次数均衡。记录在 `skin_registry.json`，重跑不变；`--skin` 可指定，但仍拒绝与别站重复。
- 每站的 class 名（`k_xxxxxx`）和 CSS 变量名（`--qxxxxx`）按 域名+skin_id 哈希生成，站与站源码不共享同一套命名。
- 只替换首页首屏（含 H1 的 section），H1 文本原样保留；频道模块、FAQ、首页品类说明（观看说明/追番与观看说明/短剧观看说明/漫画阅读说明）、页头页脚、内页都不动（内页沿用引擎 50 套独立模板）。改完必须重跑 `check_site.py`，0 错误才算完成。
- 所有样式按文字描述原创，不抓取、不复制任何现有站点的代码、品牌或素材。

## 2. 媒体素材规范（强制，`media_manifest.py validate` 不过就不分配）
- 素材池目录放 `pool.json`，每个文件一条：`file`、`kind`（hero_video / cover）、`poster`（视频必填）、`subject: "adult_portrait"`、`adult_verified: true`、`explicit: false`、`license: "own"` 或 `"licensed:<授权编号>"`、`look`（光影风格，如 霓虹夜景 / 室内冷调 / 窗边晨光）。
- 主题：**成年**女性人像，年轻、有魅力、电影级光影。硬性底线：出镜者须确认已满 18 周岁并有肖像授权；不收裸露或性暗示露骨内容；不用真实明星/名人肖像；不冒称实拍/原片/正版；不收抽象色块、纯色占位、无人物风景/静物。人物是否合规靠人工审核，脚本只认 `pool.json` 的标注，审核结论由操作员负责。
- 首屏视频：`.mp4`、H.264（avc1/avc3）、8~12 秒、短边 ≥ 720、moov 在前（faststart），必须配高清 poster（≥ 720）。页面上的 `<video>` 固定带 `poster controls playsinline preload="metadata"`。
- 封面：WebP 或 JPG，短边 ≥ 600，≤ 900KB；压缩后每像素 < 0.04 字节（或装了 Pillow 时灰度方差过低）判为纯色/色块。
- 去重：按 sha256 判重（改名复制也算重复）；每站的首屏视频、poster、主推封面在全部站之间互不重复；素材不够直接报错，不复用。
- **同站不重复（硬性，`seo_gate` 第 10 项拦截）**：站内每部作品一张自己的封面，漫画每一话一张自己的画面，视频站每部作品、短剧每一集一个自己的视频；不允许用取模、轮换把 5~6 张图铺满 16 部作品，也不允许所有作品页共用首屏预告片（首页预告片除外）。素材数量按 作品数 + 章节数 + 分集数 准备，不够就补生成，不许复用。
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

## 5. 高可用、高并发部署基线（`deploy_atomic.py`，旧 `deploy_batch_par.py` 保留但不再推荐）
- **vhost 模板**（`nginx_conf.py render` 可预览）：`sendfile/tcp_nopush/tcp_nodelay on`、`keepalive_timeout 65`、`open_file_cache`、`server_tokens off`；gzip 压缩 HTML/CSS/JS/SVG/XML/JSON，nginx 编译了 brotli 才开 brotli；图片和 MP4 `expires 30d` + `Cache-Control: public, immutable`，MP4 原生支持 Range（206）；带指纹的 `style.<hash>.css` 缓存一年；HTML `no-cache`，换版立即生效；`site.json`、隐藏文件一律 403；根域 301 到 www，80 跳 443。
- **限流**：http 级 `0.seo_limits.conf` 定义 `limit_req 20r/s burst 60` 和 `limit_conn 40`，超限返回 429 而不是 5xx；只对真正来自 Cloudflare 网段的请求才按 `CF-Connecting-IP` 计数，本机 127.0.0.1 豁免（验收、压测不被误伤）。限流配置本身不过 nginx -t 就自动撤回，本次不启用限流，不影响发布。
- **探测后再启用**：nginx ≥ 1.25.1 用 `http2 on;`，更老版本自动改成 `listen 443 ssl http2;`；名单 `/root/no_ad_1000.txt` 内的根域才加 `sub_filter` 标记（旧服务器的旧机制，对 Lua 注入无效）。
- **免广告名单（必做，否则手机端自动跳转）**：131 服务器 `nginx.conf` 全局 `include s2s_sub_filter.conf`，用 Lua 给所有手机 UA 的 HTML 在 `</body>` 前注入全屏广告脚本并跳走；只有 Host 写在 `/www/server/nginx/conf/s2s_no_ad_hosts.txt`（一行一个主机名，根域和 www 都要写）里的站才跳过。名单由 `init_by_lua` 读取，**改完必须 reload 才生效**。`deploy_atomic.py --apply` 默认在唯一一次 HUP 之前把本批切换成功的站（`www.<根域>` + `<根域>`）追加进名单（先备份，只追加不删除），上线后再用 iPhone UA 和电脑 UA 各取一次首页，两者必须逐字节一致，否则该站打印 `免广告=FAIL`，整次部署退出码为 1。`verify_live.py` 也做同样的手机/电脑一致性检查。名单路径可在 `config.json` 的 `server.noad_hosts` 改；确实要给某批站留广告时才加 `--no-noad`。旧站补名单：`noad_hosts.py --batch NN`（只查），加 `--apply` 补上并 reload。
- **Fail-Closed**：发布前服务器现有配置必须先过 nginx -t，否则一个站都不动（`##FATAL`）。每站单独放入新 vhost 并跑 nginx -t；失败就原样还原该站配置（新站则删除），继续下一个。缺证书且签发失败的站直接跳过，不改动。
- **原子切换**：站点先在服务器暂存目录复检（文件清单与本机一致、无死链、媒体 > 0），再用 `renameat2(RENAME_EXCHANGE)` 一次系统调用交换目录，访客只会看到旧版或新版。服务器上独有的文件（`.well-known`、IndexNow key、`BingSiteAuth.xml`、`.user.ini`）自动带到新版。旧版本保留在 `/www/wwwroot/.seo_releases/<目录>/`，默认留最近 3 份（按版本名清理，刚退役的回滚目标始终保留）。
- **一次重载 + 自动回滚**：全部站切换后只发一次 HUP，并等旧 worker 全部退出（大内存 nginx 可能要几分钟，`--wait` 默认 300 秒），避免旧配置答复检查。随后每站首页必须 200，否则自动换回上一版目录和配置并再 HUP 一次。每站结果为 `OK / FAIL / SKIP / ROLLBACK`，写入 `atomic_deploy_<时间>.json`。
- 不要在服务器上导出名为 `NGINX` 的环境变量：nginx 会把它当作继承的监听 socket，启动或重载会出错；脚本里用 `NGINX_BIN`。
- 上线验收（每站，TLS 校验开启、不加 -k）：`https://www.<根域>/` 200；`http://<根域>`、`http://www.<根域>`、`https://<根域>` 各自**一跳 301** 到 `https://www.<根域>/` 并保留路径；任何一项不过就自动回滚该站。
- 验证记录：WSL 内真实 nginx 1.24 端到端 50 项（持续请求下换版 0 失败、坏 vhost 只回滚本站、上线 503 自动回滚、根域 302 自动回滚、基线配置坏则不动、缺证书跳过、自签名/7 天内过期证书拒收、三条 301 一跳、ACME 路径 80 端口可达、Range 206、gzip、缓存头、限流 429 无 5xx、300 并发压测 0 个 5xx、verify_live 证书链/内容全项）。

## 6. 正式 HTTPS（只用 Let's Encrypt，严禁自签名）
- 规范主机固定 `https://www.<根域>`（ai./mh. 等前缀站就是 `https://<主机>`）。canonical、og:url、sitemap.xml、robots.txt 的 Sitemap 全部用它，`seo_gate` 和 `verify_live` 都逐项比对。
- 证书判定（`atomic_deploy.sh has_cert`）：叶子证书 issuer ≠ subject（非自签名）、`openssl verify` 能链到系统受信 CA、私钥与证书匹配、SAN 同时含 `www.<根域>` 和 `<根域>`、剩余有效期 > `--cert-min-days`（默认 7 天）。任一不满足就重新签发；签不下来该站 SKIP，一个文件都不动。
- 签发：acme.sh `--server letsencrypt`，默认 HTTP-01 webroot（80 端口 vhost 不绑 IP，`/.well-known/acme-challenge/` 在 301 之前单独放行，多 IP、多 C 段都能过验证）；`--acme-dns dns_xx --acme-env 凭据文件` 走 DNS-01，凭据文件以 0600 随包上传，脚本退出即删除，不进日志。`--install-cert` 带 `--reloadcmd "nginx -t && nginx -s reload"`，到期自动续签后安全重载。没有 acme.sh 时，只有配置了 `CERTBOT_EMAIL` 才用 certbot。
- 本 skill 的任何脚本都不生成自签名证书（e2e 第 13 项静态扫描保证）。`verify_live.py` 默认开启完整证书校验（等同 curl 不加 -k），并报告签发机构与剩余天数；`--insecure` 只给本地测试，而且会被记为不通过。

## 7. 内容文案：穿帮词拦截、自然文案、FAQ、真实日期
- **黑名单**（`sitekit/copy.py`）：生图提示词和自检话术（「是一张人物封面」「成年女性」「画面上没有字幕/台标/水印」「另外三张不是同一张脸」、prompt/8k/seed 等）、写作指令残留（「需要写清楚」「避免空泛口号」「测试导览」「待运营者替换」等）、AI 助手口吻；以及不实宣称（正版、官方授权、院线原片、全网首发…）。`render_site.py` 在读 content.json 时和生成后各扫一次，`seo_gate.py` 再扫一次成品（正文、标题、meta、alt、JSON-LD），命中即报错、不发布。
- **暧昧词**（`copy.SUGGESTIVE`，运营要求 2026-12-16）：全站任何位置（频道名、作品名、简介、FAQ、meta、alt）不得出现「深夜、午夜、半夜、夜色、私密、私人、私藏、私房、暧昧、撩、偷拍、裸、成人、情色、色情、诱惑、性感、约炮、激情、寂寞、福利」。唯一例外是站点自己的关键词原行/品牌名（如「午夜视频」「私人影视」），门禁会先把它们遮掉再扫。写夜间场景用「夜里、晚上、很晚」；场景名用中性词（如「书房灯角」「街角便利店」「金厅灯影」「蓝窗晚景」）。`synopsis_check.py` 对手写简介同样拦截。已上线数据批量清理可参考 `建站批量/word_clean/clean_words.py`。
- **剧情简介**：一律由 `sitekit/story.py` 生成（`prep45.py content` 结束时自动调 `rewrite_synopsis.py`；已上线站只改简介用 `rewrite_synopsis.py --content …`）。旧的“换人名换地点”剧情库已废弃，「匿名电话」「十年前的秘密」「准备了一整晚的告白」「外婆（的老）唱片店」列入 `copy.STALE_TROPES`，渲染和门禁命中即拒绝出站。依赖某个开端的转折/结局写进 `story_banks.LINKS`，只跟那个开端一起出现。
- **作品页**：剧情简介 + 看点 + 画质与播放（漫画为阅读说明）三段，按站点定位（影院/剧集/短剧/动漫/vlog）和题材，从多组句式里按作品种子选取，同站作品之间不重复；时长、分辨率取自真实文件。
- **FAQ**：第一条固定是如实的“内容形式”说明（虚构/原创短片，不是院线原片）；其余从 找内容/设备/画质/更新/续看/反馈 题库里每站抽 4–6 条，带站名、频道、题材、集数改写，合计 5–7 条。独立 `/faq/` 页的 FAQPage JSON-LD 与可见问答逐字一致；首页渲染**完整** FAQ（与 /faq/ 逐条相同，标题按品类：观看说明/追番与观看说明/短剧观看说明/漫画阅读说明），首页和 /faq/ 都带 FAQPage，`seo_gate` 核对两边一致且首页可见。
- **日期不造假**：不回填过去的日期。`publish_ledger.json` 记录每个作品第一次真正发布的日期，内容变了才更新 dateModified；`--release N` 每次只放出 N 个新作品（首发保底每频道 4 个），按真实节奏发布，日期自然分散；sitemap lastmod 与台账一致，禁止未来日期。

## 8. 6 套独立骨架与版面红线
| 骨架 | 结构 |
|---|---|
| theater | 宽屏顶部影院流：顶栏 + 全宽黑色放映区（16:9 最宽 1100px）+ 横向海报带；作品页播放器在上、信息与相关推荐两栏在下 |
| rail | 左侧固定边栏 + 瀑布流：250px 粘性侧栏放 Logo/主导航/频道，主区 CSS 多列瀑布流；手机端侧栏变普通流的换行胶囊 |
| journal | 浅色杂志非对称分栏：衬线刊头 + 细线导航，主文 + 300px 侧栏；作品页 820px 文章栏内嵌播放器 |
| ledger | 暗黑网格多列影单：搜索框页头 + 页签导航，编号行式影单三列；作品页 2/3 播放器 + 1/3 信息表 |
| marquee | 顶部通栏 Hero + 4 列紧凑网格：通栏视频，文字在视频**下方**（不叠在画面上）；作品页播放器整宽 |
| folio | 极简竖版画廊流：居中 760px 单栏，3:4 竖版双列画廊；作品页播放器与栏同宽 |
- 每套骨架是独立的 Python 模块 + 独立 CSS 文件，class 名按 域名+皮肤 哈希；`<skeleton>-<palette>-r<圆角>` 整库不重复、相邻站骨架和配色都不同（`render_site.py list` 查看）。
- 红线（`layout_check.py` 在真实 Chrome 中断言，`seo_gate.py` 做静态部分）：PC 作品页播放器在 `<main>` 内、渲染宽度 ≥ 640px、16:9；播放器底部控制条上方不能有任何元素（不允许斜切、负 margin 叠层）；文字不压图片/视频，卡片不重叠，页面无横向溢出；手机导航和标签用普通流 + flex-wrap；手机底部不许有 fixed/sticky 悬浮气泡；同源零 JS 异常、零 console.error。

## 9. SEO 细节
- 页脚邮箱固定 `contact@<根域>`（不带 www）。页脚固定有「关于本站」链接，`/about/` 由站名、定位、频道、题材和 `contact@<根域>` 生成（不写“院线原片/正版”之类，连否定句也不写）。
- 每站根目录生成自己的 `favicon.ico`（16+32px，按域名哈希的 5×5 图案 + 本站配色，互不相同），`<head>` 引用 `/favicon.ico` 和 `/img/logo.svg`。
- 每个 HTML `<head>` 带 `<meta http-equiv="Cache-Control" content="no-transform" />` 和 `no-siteapp`；nginx 所有 `Cache-Control` 响应头都含 `no-transform`（`nginx_conf.py`），防移动搜索转码。
- 「延伸阅读」只给漫画站用；影视/视频/短剧/动漫站的侧栏推荐叫「相关影片」，正文推荐叫「相关推荐」。
- 短剧站（作品只有分集视频）首页播放器取最新作品第 1 集，同样带 poster/controls/playsinline/preload=metadata 和 VideoObject。
- 标题/H1/keywords 不允许「免费观看在线观看」「在线视频在线观看」「下载在线观看」这类叠词（`copy.AWKWARD_RE`）；拼「…在线看」长尾词时先用 `copy.core_name()` 去掉站名里的“免费观看/下载/在线”。同名站（如两个「345影院」）要在原行里区分品牌后缀与副标题，数据源和 content.json 一起改。
- 作品页/分集页 `VideoObject` 含 `duration`（ISO 8601，如 `PT10S`），用 ffprobe 读真实 mp4，没装 ffprobe 时解析 mp4 的 mvhd；`seo_gate` 再用文件实测核对（误差 ≤ 1 秒）。
- 每站 3–5 个题材标签（每个 ≥ 4 部作品才建专题页），meta keywords 由 站名 + 定位 + 题材长尾词组成。长尾词是按模板拼的，搜索量需另用百度指数/站长工具核实。

## 10. 站内 SEO 规则（参考《SEO 实战教材》，`seo_gate.py` 第 20–25 项强制）
教材讲的是“热点文章站”，搬过来的是通用的站内基本功；其中与本仓库规则冲突或不合规的部分不采用（见末尾）。
- **黄金 100 字**：作品页 H1 之后正文前 100 字内必须出现作品名。由 `copy.lead()` 生成导语：「《作品名》是<站名>「<频道>」频道的一部<题材><作品类型>。<一句剧情>。本页整理了…」，作品类型由 `copy.work_noun()` 按站点定位给出（电影短片/剧集短片/短剧/动画短片/Vlog 短片/漫画）。六套骨架的作品页都显示导语（`it['dek']`），列表卡片仍用剧情摘要。
- **H2 承接搜索意图**：作品页至少 3 个 H2，「剧情」和「怎么看/怎么读」两个 H2 带作品名（`copy.item_heads()`），「看点」H2 保持原样，避免每个 H2 都硬塞作品名。
- **Meta 描述**：作品/频道/专题页 80–150 字（`render_site.meta_desc()`：先完整原行，再写本页专属的一句话，频道/专题页列出 3 部代表作品）；任何页面不得与 title 相同，全站不得重复。
- **不堆词**：meta keywords 去重且 ≤12 个（`skeletons/base.py` 统一处理）；作品页 `<main>` 里作品名 ≤8 次、单段 ≤2 次。
- **不当标题党**：title/H1/H2 禁用「震惊/疯传/太绝了/炸裂/塌房/惊呆/速看/必看/不看后悔」等情绪词（`seo_gate.CLICKBAIT`）。
- **锚文本**：站内链接不用「点这里/点击这里/点此」，锚文本写目标页的核心词（作品名、频道名、专题名）。
- **发布后闭环**：`deploy_atomic.py` 上线后写 `publish_log.csv`（URL、主词、首次上线、三引擎提交状态、24h/72h/7d 复盘日期 + 待填的 收录/曝光/点击/CTR/平均排名/结论）。Google 靠 robots.txt 里的 Sitemap + GSC 手动提交站点地图；Bing/Yandex 用 `site-push-bing`（IndexNow），只在操作员说“推送”时执行。
- **复盘顺序（填表时照做）**：24h 看收录（GSC 编入索引）→ 72h 看曝光/CTR（CTR < 2% 只改标题和描述；查询词跑偏改首段和 H2）→ 7d 看排名（卡第 2 页补内容、补内链、补长尾 H2；完全没起色进“旧文维护池”）。永远先查收录；没有数据依据不改 TDK，改了要等一个周期再看。
- **不采用的部分**：评论区“分时段维护、每条配 3 条评论”（自刷评论属于伪造用户互动）；“去掉来源站水印”（违反不去除提供方水印的底线）；地域/学校/真实身份等可识别信息做关键词（隐私风险）；强冲突、刺激词标题。
- **标题顺序（操作员已定，2026-12-16）**：内页 title/H1 仍以完整原行开头（`原行｜作品名`），不改成教材的“核心词前置”。核心词（作品名）靠黄金 100 字导语、带作品名的 H2 和 Meta 描述来承接；不要再提议把作品名挪到标题最前。

## 11. 播放器/直播类单页官网（`landing_page.py` → `landing_gate.py`）
用户给的是“品牌词 + 单页落地页提示词”这类需求时，不要每次手写或让模型自由输出，用脚本生成，门禁 0 错误才算完成：
```powershell
& $PY $S\landing_page.py --keys 建站批量\landing_keys.txt --out 建站批量\landing_out   # 每行 品牌词[<Tab>域名]
& $PY $S\landing_gate.py 建站批量\landing_out
```
- **固定结构**：fixed 透明导航（无边框、无阴影；滚动 40px 后才加半透明白底，防止导航字压在深色区块上看不清）→ Hero（`bg-<THEME>-50` + `pt-32`，与导航同底色、无白色断层）→ 功能 → 统计 → 更新动态 → 轮播 → 评价位（使用场景）→ FAQ 4 条 → CTA → 页脚（Logo + 品牌词 + 版权，**不写备案**）。
- **随机项**（按品牌词 + `--salt` 播种，重跑结果不变；同一批的版式组合和 SEED 互不重复，标题/H1/CTA 句式按使用次数均衡分配）：功能 3 或 4 列；统计 A 独立卡片 / B 渐变横条；导航 3–5 个直播行业四字词（开播/画质/互动/回放/答疑方向），居中或靠右；favicon 加或不加；Hero 图左/图右/居中；渐变角度；CTA 渐变底或白卡；更新动态时间线/标签/列表；轮播 3–5 张。
- **配色**：主色、次色由 HSL 随机生成 HEX（不从固定色板挑），两者白字对比度都 ≥ 4.6；THEME 取离主色色相最近的 Tailwind 色名，只用于 `bg-THEME-50`、`selection:` 和 `--v-theme`。主按钮、渐变一律用 `--my-primary` / `--my-secondary` / `--my-grad`。
- **Logo**：品牌词第一个汉字的拼音首字母（标准库 GB2312 区位表，二级字查 `_PY_EXTRA`，新字遇到再补）+ 一个随机大写字母，只用 ASCII，放进 `placehold.co/<6位HEX>/white?text=XX`。
- **资源**：只引 `cdn.tailwindcss.com` 脚本 + FontAwesome 6.4.2；`cdn.jsdelivr.net/npm/tailwindcss@3.4.1` 禁止引入（提示词里前后矛盾，以“不允许”为准）。Hero 图 `picsum.photos/seed/品牌词-THEME-4字母/800/450`，轮播同格式 1200×520。这些是外链占位图，属于单页官网的特例，不适用多页站“媒体同域、无盗链”的要求。
- **变量**：`<style id="v-SEED">:root{--v-seed;--v-theme}`、`<meta name="x-variant">`、`body data-variant` 三处 SEED 一致；任何 `{{…}}` 残留门禁直接拦。
- **TDK**：title 固定「品牌词 - 描述 - 品牌词官方网站」，description 含品牌词，keywords 为品牌词 + 直播相关词；中文直接输出，不做实体编码。另带 no-transform/no-siteapp、WebSite + FAQPage JSON-LD（与可见 FAQ 一致），给了域名才写 canonical。
- **不造假（提示词里的“评价/统计/更新动态”按下面处理，不要改回去）**：统计区只写产品能力（清晰度档位、倍速、支持端…），不写用户数、下载量、好评率；“评价”位改为 3 张使用场景卡（A/B/C 头像 + 场景名 + 描述，标明“示例”），不编人名、不打五星、不出 Review/AggregateRating 结构化数据；更新动态不带日期，不回填历史日期。功能和 FAQ 文案是通用的直播应用描述，品牌实际不具备的功能（如连麦、付费内容规则）要在 `FEATURES`/`FAQ` 里删掉或改写。
- `landing_gate.py` 逐页检查 11 类问题（开头结尾、占位残留、CDN、SEED/THEME 一致、TDK 格式、placehold/picsum 格式、导航透明与四字词锚点、Hero 底色与 pt-32、版块顺序与 3 场景卡/4 FAQ 与 FAQPage 一致、白字对比度、备案与虚构评分与文案黑名单），并跨页查 SEED、title 重复。

## 12. 内容去重（运营复查要求，2026-12-16 起每次建站必做）
- 背景：句库拼装的简介整篇相似度能过 0.25，但同一句话（只换人名）出现在几十个站上，运营一眼就能看出“就换了个名字”。所以**不再用句库直接出正式简介**，句库只作结构参考。
- 每部作品的 summary / body / 看点 / 观看建议 / 分集梗概逐篇手写（可由多个子任务并行写，每批跑 `synopsis_check.py` 直到 0 问题），`apply_synopsis.py` 合并进内容文件，再构建。
- 构建后必须跑 `dup_check.py --sites <本批 sites> <其他在线站的 build>`：作品页正文与已上线全部站点比对，0 重复片段、0 重复封面才可部署。
- 同站图片不得重复：每部作品独立封面（及视频站独立短片）。`--allow-dup-media` 只给素材未补齐时临时重发旧站用，汇报里必须列出；新批次不得使用。

## 13. 内容型单页落地站（2026-12-11 规则，只用于以后的新批次）
> **新站默认就是单页落地站（负责人 2026-12-19 定）**：用户让“建新站/重新生成一个站”时，默认按本节做单页，不再用 `render_site` 出带频道/作品/分集内页的多页站——即使给的参考站（如 diyizx.cn）本身是多页的，也只参考它的品牌、标题和题材。只有用户明确要内页时才走多页流程。原因：av.host123.me 先按多页做（95 页），被负责人退回「怎么还是做的内页的？」，已改为单页（`onepage_build.py`，配置样例 `建站批量/batch_hg01/onepage_site.json`，复用手写文案和素材池图片，门禁 `onepage.py gate` 0 错误）。单页站同一张图只出现一次；源站没有 robots.txt 时 Cloudflare 的 `cf_robots_variant` 要为 `off`，否则会自动补一份 robots.txt（200），破坏裸站阶段的 404。
一个域名 = 一个单页（30~48 张图卡，榜单/编辑点评/常见问题/更新动态/数据栏），由拼站程序批量生成；本仓库用 `onepage.py` 把规则落成预查和门禁。已上线的 99 个站不回改。

### 13.1 两套引擎（2026-12-20 起）
| 引擎 | 位置 | 什么时候用 |
|---|---|---|
| **V2 拼站程序（Node.js，批量默认）** | `tools/onepage_v2/`（`使用说明.md` 是原包说明） | 宝塔 + nginx 服务器上整批做新站：每个域名 @ 和 www 两个不同的站、自动 https、体检、电脑+手机实测、推 TG，一条 `node gen/ship.js <批次>` 跑完，断了重跑接着来 |
| Python 生成器 | `scripts/onepage_build.py` + `onepage.py gate` | 单个站、改已上线站、131/187 上已有的 53 个单页站换版，或者需要用手写文案/自有素材池的时候 |

V2 用法（在 `tools/onepage_v2/程序/` 下；先照 `config.example.json` 填 `config.json`，它已被 gitignore）：
```powershell
node gen/plan_next.js 名单.txt            # 预览：每行 关键词<Tab>域名<Tab>IP；判类型、拦未成年、标出博主类
node gen/plan_next.js 名单.txt --write    # 写进 batch_plan.tsv，10 个一批
node gen/ship.js 1                        # 预查→建站部署→挂统计→(蜘蛛池免转)→https→体检→视觉自检→推TG
node gen/bcheck.js 1                      # 自己再复查
```
- **本机出样站（不连服务器）**：`node gen/preview_local.js --out <目录> --portrait D:/素材池/shen45/cover,D:/素材池/shen45_extra --land D:/素材池/shen45/poster 域名:关键词:类型 …`，跟正式流程一样编译 Tailwind、用 `build_landing.js` 把图片本地化成 webp，出 `<目录>/<域名>/{www,at}/index.html`，起一个 127.0.0.1 静态服务就能看。**不要直接打开 `gen/build/**/src.html`**：那是没构建的草稿，样式靠 Tailwind CDN 脚本、图片是 picsum 占位，在禁用脚本或断网时整页没样式（2026-12-20 被当成“效果不行”）。漫画/动漫要加 `--covers <漫画封面目录>`，否则用竖图代替只能看版式。
- 服务器先跑一次 `服务器端/install.sh`（要 node16+、ffmpeg、python3、宝塔 nginx、acme.sh）；素材包（约 440MB，`images_wl.tar`、`landing_imgs.tar`）不在仓库里，单独下载后放 `tools/onepage_v2/素材/`（已 gitignore）。
- 程序在 `gen/` 下写账本（`used_combos.json`、`text_ledger.json`、`build/`），用来避开老站的版面和句子，**不要删**；这些也已 gitignore，换机器要连同账本一起拷。
- 两个 `ship.js` 不能同时跑（会抢 nginx 配置）；Let's Encrypt 同域名 1 小时失败 5 次会锁 1 小时，签不下来先查解析。
- `config.json` 里 `spiderPool` 只在服务器装了 spider-monitor 时才设 true：此时新站会写进免转名单和 `cc_never_target.txt`（永不当推送目标）。
- **收进仓库时改过的地方（不要改回原包）**：
  - 去掉编造的评价：评价区改成「编辑点评/看点」，不编用户昵称、不打 ★★★★★、不写「4.8 分 · N 人评价」「N 万人在用」，JSON-LD 不再输出 `AggregateRating`/`Review`；冒充用户口吻的片段（老用户了、用了一阵子、会一直用下去、朋友推荐来的…）会被过滤掉。
  - 每部作品的「★8.x」评分改成编辑标签（新上/推荐/精选/热门/编辑选），榜单的「▲31% 本周」热度涨幅改成题材，卡片上按评分算出来的假时长（如 07:23）改成集数；数据栏只写能力（画质、支持设备、倍速、更新节奏），不写库存量和活跃用户数。
  - 更新动态和点评的日期用真实构建日（北京时间当天），不回填固定的过去日期；版权年份只写当年。
  - **TDK 部分转码（45%~65% 汉字转 `&#N;`）整步删除**：转码对排名没有好处，只会让关键词扫描看不到原文，属于规避检测；`gate.js` 改成反过来拦「TDK 里有实体转码」。
- 原包的「院线新片」等题材词还在句库里，按第 7 节不能写成“院线原片/正版”的宣称；出样站时留意。
```powershell
& $PY $S\onepage.py plan --keys 建站批量\onepage_keys.txt --json 建站批量\onepage_plan.json     # 每行 关键词<Tab>域名
& $PY $S\onepage_build.py --config 建站批量\batch_NN\onepage\*.json --out 建站批量\onepage_out --stage bare   # 每站一个 site.json，格式见脚本开头
& $PY $S\onepage.py gate --pages 建站批量\onepage_out --plan 建站批量\onepage_plan.json --stage bare --online-dir <已上线单页站目录>
```
- **流程**：先出 1 个样站给负责人看，点头再量产；每批 10 个域名：预查（`plan`）→ 生成 → `gate` 0 错误 → 部署 → 加免转名单 → https → 线上体检 → 推 TG。交付两份 txt（`https://www.域名`、`https://域名`）。
- **预查红线**：关键词或域名涉未成年（幼、萝、学生、校园、未成年、童、少女）直接拒建；博主类（人名/博主名，如“某某姐姐/老师/女神”）列出来等负责人确认，确认后也不用其本人照片、不写“官方/本人授权”；品牌必须是真实产品名，不按域名缩写拼造。
- **类型不串词**：视频/短剧/动漫/漫画/vlog/社区/吃瓜/图库/博主。漫画站不出现「直播、追剧」，视频类不出现「章节、条漫」，博主不写韩剧/美剧/综艺/院线。
- **标题（2026-12-20 起按 V2）**：15~20 个汉字，关键词放最前；一半的站用「题材A、题材B + 免费看/合集」写法，一半用题材词句式（`品牌：…A与B…`）；@ 和 www 的句式错开。**描述** 50~70 字。**重复率** 每页跟全部线上页面比、@ 与 www 两页之间也比，目标 < 10%（压不到就用最低的版本上线并标出来）。下面「品牌 长尾词 - 短品牌网 / 60~100 字 / < 20%」是 12-11 旧规则，只在用 Python 生成器改已上线站时沿用。
- **旧标题规则**：`品牌 长尾词 - 短品牌网`，品牌最前；长尾词 = 题材 + 动作词 + 题材 + 收尾（合集/全集/大全，社区可用社区/专区），动作词按类型（视频 免费在线观看/高清在线看，漫画 免费在线阅读/下拉式阅读，短剧 免费在线追/全集在线看，社区 在线交流/免费浏览，吃瓜 实时围观/每日更新，图库 在线浏览/免费欣赏）；不重复用词；短品牌取第一段、截到“网/网站”、已以“网”结尾不再加；不用“官网/官方”、不写“品牌：一句话”；超过 42 字只提醒；H1 与标题逐字相同。
- **描述**：品牌开头，两句（收录与整理 + 态度/承诺，第二句由小短句拼成、不复用第一句的词），60~100 字（建议 62 起），全角标点，不堆“打开就能看、零门槛”。
- **页面**：带图版块 5~6 个、每排铺满，每 3 个版块有 1 个“左大图 + 右 4 条小图列表”；第 1、3 个带图版块和榜单标题带品牌（品牌 >5 字只第 1 个，>6 字不加）；品牌词密度 2%~5.5%；标签/频道用真实维度词（日漫/韩漫/国漫/条漫/全彩/完结/下拉式/连载），不用仙侠玄幻修仙；常见问题 5~6 条；“刚刚上新”4 张一排；期数/集数不写两遍。
- **页尾**：品牌 + 一句介绍 + `hello@域名`、频道导航、热门推荐、帮助中心、热门标签（只 1 个带品牌）、`© 当年 品牌网 版权所有`；三种摆法轮换；不放假微信/微博按钮、不写 All rights reserved、不加免责声明、不放备案号。
- **播放器**：视频类放装饰型播放器（海报 + ▶ + 选集 01~12 + 进度条，点了滚到片库，元素带 `data-player` 或 `class="player"`），绝不嵌真实/盗版视频；短剧竖屏。
- **防站群**：6 种外壳 × 8 种首屏开场轮换（视频类不能全是播放器首屏）；版块按早区/中区/晚区打散；句子和图片记账、优先用得最少的；跨站之间 6 字片段重复率 < 20%（先去品牌词，`gate` 自动比对）。
- **图片**：真人类只用安全白名单图库，首屏和更新区用剧照；不用校园感、学生感的图；漫画/动漫用漫画封面图库。图片 ≥15 张，资源全部可打开。
- **上线（裸站阶段）**：https，http 一跳 301 到同地址 https；不挂统计、不放 robots.txt / sitemap（返回 404）、不推送、不挂手机跳转；引来蜘蛛后按 统计 → 网站地图 → 必应/IndexNow/Yandex 推送 的顺序加，届时用 `gate --stage full`。新站加进免转名单（@ 和 www 都加），**永远不加进蜘蛛池推送名单**（`skill/.../spider_pool_add.py` 是往推送目标清单加站的，单页站不要用）。
- **禁用词/敏感词**（`gate` 拦截，品牌原词除外）：深夜、预警、演绎、摆拍、虚构；仙侠、玄幻、修仙、校园、学生、少女、少年、萝莉、私密、激情、福利、诱惑、情色、大尺度、限制级、擦边、劲爆、裸聊、约炮、偷拍、偷窥、香艳，以及第 7 节的暧昧词。
- **与提示词不同的处理（不要改回去）**：
  - “好评 6~7 条”做成编辑点评/看点（具体、每条不同），不编用户名、不打星、不出 Review/AggregateRating；`gate` 拦星级和评分。
  - “页脚更新时间、版权年份随机化”不做：年份写当年，更新时间写真实发布日期；只随机化与事实无关的版式和措辞。
  - **@ 和 www 是两个不同的站（2026-12-20 起，取代 12-17 的「@ 301 到 www」）**：版面、颜色、标题、文字都不一样，@ 不跳 www，http 各自一跳 301 到同主机 https；V2 的 `https_rollout.sh` 按这个写 vhost（@ 站目录 `/www/wwwroot/<域名>_at`）。已经上线的 53 个单页站（@ 301 到 www）不回改。交付两份 txt 都是真实页面。免转名单 @ 和 www 都加。
