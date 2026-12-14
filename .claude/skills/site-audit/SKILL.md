---
name: site-audit
description: 已上线站点的全量体检与验收（首页/详情/频道/图片、sitemap 逐页、robots、IndexNow key、301 跳转、证书、404、文件权限、版面截图），以及百度收录批量查询（link113）和百度统计搜索词去重。用户说"全面检查/体检/验收/查收录/统计搜索词去重"时使用。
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

## 5. 百度统计搜索词去重（tongji.baidu.com，操作员已登录）
- 来源分析 → 搜索词；数据接口是页面内 POST `/web5/<账户号>/ajax/post`（siteId、st、et 为北京时间 0 点毫秒时间戳，et 是最后一天 0 点，method=source/searchword/a，offset、pageSize），用页面同一会话调用。
- 列表最多约 6500 行 + 「其他」，超出只能看总数，要说明。
- 去重：转小写、去空格。垃圾广告词按关键字正则排除并说明排除个数。
- 汇报：时间段、原始行数、去重后个数、排除垃圾词后个数。

## 体检汇报
总站数、fail 站数及原因分布、warn 分布、哪些是误报及原因、真问题影响多少站、修了没有。
