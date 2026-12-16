---
name: site-audit
description: 已上线站点的全量体检与验收（首页/详情/频道/图片、sitemap 逐页、robots、IndexNow key、301 跳转、证书、404、文件权限、版面截图），以及百度自然收录巡检（不需要百度推送 token：技术阻塞检查 + Link113 + 蜘蛛日志 + 百度统计，HTML/CSV 报告、每日对比、回写发布记录）和百度统计搜索词去重。用户说"全面检查/体检/验收/查收录/百度收录巡检/统计搜索词去重"时使用。
---

# 体检、验收与收录/统计查询

完整说明：`docs/07_体检与验收.md`、`docs/08_收录与统计查询.md`、部署后逐站验收见 `docs/03_服务器部署.md`。先读 `docs/00_铁律.md`。本 skill 只读检查，修复前先汇报、等操作员同意。

## 1. 全站体检（在服务器上跑，本机全量扫描会内存不足）
- `scripts/audit/audit900.py` 上传到服务器 `/root/`，输入站点清单 json：`[{"n":1,"domain":"www.xx.cn","brand":"品牌词","type":"video"}, ...]`
  `python3 audit900.py jm_all.json > audit900.log`，结果写 `/root/audit900.json`（fails 必修，warns 看情况）。
- sitemap 逐页：`scripts/audit/smcheck.py`，同目录运行，**写死读 `/root/jm_all.json`**，结果 `/root/smcheck900.json`。
- 文件权限：`find /www/wwwroot -type f ! -perm -o+r`（有输出就会 403）。
- 新批次公网验收也可用 `skill/premium-site-builder/scripts/pipeline/verify_batch.py --batch NN`。
- SSH 多条命令合并成一次连接（fail2ban 限流）。抓源站用蜘蛛 UA 直连 `127.0.0.1` + SNI。

## 2. 版面截图
新站 `skill/premium-site-builder/scripts/pipeline/qa_shots.py --batch NN`；更新后 `scripts/update/layout_r2.py`。桌面 1280 + 手机 390；无头 Chrome 并行 ≤2，各自独立 `--user-data-dir`；只停自己启动的 `--headless` 进程，**不要 `taskkill /IM chrome.exe`**。

## 3. 误报复核
检查器报警先人工复核。典型误报：robots 只屏蔽 AI 爬虫不算禁止全站（按 User-agent 分组判断）。误报要说明原因。

## 4. 百度收录查询（link113.com，在操作员已登录的浏览器里）
- 登录由操作员自己完成，**不替操作员输入密码**；提示"账户已下线"时请操作员重新登录。
- 填 `https://www.<域名>` 每行一个 → 查询 → 等进度完成。结果表是虚拟滚动，直接读会漏：先在页面里拦截剪贴板，再点「复制已收录地址」「复制未收录地址」：
  ```js
  window.__clip=[]; navigator.clipboard.writeText = t => { window.__clip.push(t); return Promise.resolve(); };
  ```
- 输出已收录 / 未收录两个清单（序号、域名、品牌词）和总数。

## 4b. 百度自然收录巡检（`scripts/baidu_audit.py`，只读，可每天跑）
不依赖百度推送 token，不登录百度搜索资源平台。站点和品牌词取自 `建站批量/**/publish_log*.csv`（可加 `--keywords 品牌词<Tab>域名<Tab>原行` 清单补齐）。
```powershell
# 第一步：技术检查 + 蜘蛛日志（SSH 一次连接）+ 生成 Link113 清单；没有收录查询结果的站一律“待检查”
& $PY .claude\skills\site-audit\scripts\baidu_audit.py --spider --update-log
# 第二步：按第 4 节在 Link113 查 建站批量\baidu_audit\link113_input.txt，把“复制已收录/未收录地址”各存成文本；
#         查询失败/出验证码的域名单独存一份（不要绕过验证码，失败就记失败）。人工 site: 复核、百度统计数据有就一起给：
& $PY .claude\skills\site-audit\scripts\baidu_audit.py --spider --update-log --link113-indexed yes.txt --link113-unindexed no.txt `
      --link113-failed fail.txt --manual manual.csv --tongji tongji.csv
```
- **技术检查**（本机公网访问）：首页状态和最终跳转地址；robots.txt 是否允许 Baiduspider（按 User-agent 分组，只屏蔽 AI 爬虫不算）；sitemap 本站有效 URL 数；首页 + 抽 3 个详情页的 noindex（meta robots/baiduspider、X-Robots-Tag）；canonical 是否指向其他域名；首页是否有可直接解析的正文（去掉脚本后 ≥200 汉字且有 H1）。
- **限流不是故障**：服务器对单 IP 限 20 次/秒，检查默认 2 并发、429/503 按 Retry-After 退避重试；仍被限流就记“技术检查未完成”，不判网站异常。
- **蜘蛛**（`--spider`，读 `/www/wwwlogs/<根域>.log`）：UA 含 Baiduspider 的疑似次数（排除本机和自检 UA），再按反向 DNS（`*.baidu.com`/`*.baidu.jp`）+ 正向解析回同一 IP 验证；“有蜘蛛访问”只算验证过的。日志轮转后只统计当前日志。
- **状态**（按优先级）：网站访问异常 > 存在SEO技术阻塞 > 已确认首页收录 / 已确认内页收录（`--manual` 人工 site: 复核，或 `--tongji` 百度自然搜索 UV>0，落地页 `/` 算首页）> 第三方显示已收录，待复核（Link113）> 查询失败 > 已发现蜘蛛访问，暂未查到收录 > 暂未查到收录（Link113 明确未收录）> 待检查。
  **查询失败、验证码、接口异常不判未收录；蜘蛛来访不判已收录；Link113 的“已收录”只算待复核。**
- `--manual` CSV 表头：`域名,类型,确认日期,备注`（类型填 首页/内页）；`--tongji` CSV 表头：`域名,百度自然搜索UV,落地页`（从百度统计“搜索引擎→百度”导出整理，操作员登录取）。
- **输出** `建站批量/baidu_audit/`（gitignore）：`baidu_audit_<日期>.html/.csv`（序号、域名、品牌词、上线日期/天数、HTTP、robots、sitemap 数、蜘蛛次数/验证数/最后抓取、Link113、收录状态、上次状态、百度自然搜索 UV、首次确认收录日期、异常原因、优化建议、百度 site: 链接）、`history.json`（每日快照 + 首次确认日期，同一天重跑覆盖当天）、`link113_input.txt`。汇总：总数、已确认、暂未查到、查询失败、待检查、待复核、异常/阻塞、确认率、有蜘蛛站数、有百度自然流量站数、今日新增确认。
- `--update-log` 只改发布记录首页那一行的「收录」列，其他列和发布流程不动。
- 汇报时如实写依据：没跑 Link113 / 没有统计数据就说“待检查”，不要说“未收录”。

## 5. 百度统计搜索词去重（tongji.baidu.com，操作员已登录）
- 来源分析 → 搜索词；数据接口是页面内 POST `/web5/<账户号>/ajax/post`（siteId、st、et 为北京时间 0 点毫秒时间戳，et 是最后一天 0 点，method=source/searchword/a，offset、pageSize），用页面同一会话调用。
- 列表最多约 6500 行 + 「其他」，超出只能看总数，要说明。
- 去重：转小写、去空格。垃圾广告词按关键字正则排除并说明排除个数。
- 汇报：时间段、原始行数、去重后个数、排除垃圾词后个数。

## 体检汇报
总站数、fail 站数及原因分布、warn 分布、哪些是误报及原因、真问题影响多少站、修了没有。
