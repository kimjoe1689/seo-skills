---
name: site-push-bing
description: 已部署站点的 IndexNow 推送（必应+Yandex）和必应站长批量加站、验证、提交 sitemap。用户说"推送/IndexNow/提交必应/必应站长验证/提交Sitemap"时使用。必须等操作员明确说推送才执行。
---

# 推送（IndexNow）与必应站长

完整说明：`docs/05_推送与必应.md`。先读 `docs/00_铁律.md`。

## 前提（缺一条就停下来问）
- 操作员**明确说了"推送"/"提交必应"**，并给了范围。部署完成 ≠ 可以推送。
- 站点已部署且验收通过（`verify_batch.py` 或 site-audit）。
- 一般条件：百度蜘蛛已来访、必应站长已绑定；拿不准就问。

## IndexNow
- 每个站一个独立 32 位 hex key，`<key>.txt` 放站根，内容就是 key。**推送前确认 `https://www.<域名>/<key>.txt` 线上可访问**，不可访问记 KEY_NOT_LIVE，不推。重新部署会清掉 key 文件，部署后先核对。
- 新站（按批次）：`skill/premium-site-builder/scripts/pipeline/indexnow.py --batch NN [--only k1,k2]`；先 `--no-submit` 预演。根域 301 到 www 的不重复提交。
- 服务器上按清单推 sitemap 全部网址：`scripts/push/push_idx.py`（不带 `--apply` 只预演）。**注意它写死读 `/root/push_601_800.txt`、写 `/root/push_601_800.log`**，运行前改成本次清单。
- 内容更新后：推新页 + 改动页 + 首页 + 频道页，`scripts/push/push_all_upd.py`（读历史批次的 `upd_results_final.json` 等文件，运行前改输入），每批 25 站。`push_only.py` 已废弃，只会提示改用 `indexnow.py`。

## 必应站长
- `scripts/push/bing_submit.py sites.txt`（**在服务器上跑**；每行一个根域；状态 `bing_state.json`，可断点续跑）。
- 需要 `config.json` 的 `bing.api_keys`（可多账号）；可选 `bing.bind_ips` 让每个账号固定一个出口 IP。
- **限流**：单进程；同一账号两次调用间隔 ≥120 秒；ThrottleUser 停 30 分钟，ThrottleIP 停 5 分钟。不并行、不加速。
- 验证用站根 `BingSiteAuth.xml`；服务器改写 HTML 导致失败时改用 meta 标签验证。

## 汇报（如实）
结果分开记：200 / 202 / 403 / 429 / 失败 / 未尝试 / KEY_NOT_LIVE。必应 403 一般重推即可，429 遵守 Retry-After。
**202 ≠ 已抓取 ≠ 已收录**，"已提交"不能说成"已收录"。
