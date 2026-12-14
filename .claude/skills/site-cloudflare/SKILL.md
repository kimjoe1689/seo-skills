---
name: site-cloudflare
description: 批量把站点域名接入 Cloudflare：建 zone、导入 DNS、写 WAF 规则（非大陆 PC 验证，大陆 IP/手机/真实蜘蛛放行）、改 NS、激活、边缘和回源核对。用户说"接CF/接入Cloudflare/改NS/CF验证规则"时使用。
---

# 批量接 Cloudflare

完整说明：`docs/06_Cloudflare.md`。先读 `docs/00_铁律.md`。

## 凭据
- 令牌只放环境变量 `CF_API_TOKEN`、`CF_ACCOUNT_ID`（权限：Zone 编辑、DNS 编辑、Zone WAF 编辑），不写文件、不打印。
- **批量前先发 1 个请求确认令牌可用**；连续认证失败会被锁（Too many authentication failures），失败就停下来问，不重试。
- 西部数码账号从 `config.json` 的 `west_dns` 读。

## 规则（铁律：一定不能拦搜索引擎蜘蛛）
非大陆 IP 的 PC 端 managed_challenge；大陆 IP、手机/平板、所有真实蜘蛛（`cf.client.bot` 或 UA 含 bot/spider/baidu/sogou/360/yisou/shenma/bing/google/yandex）、robots.txt、sitemap 一律放行。表达式在 `scripts/cf/cf_lib.py` / `cf_lib2.py` 的 EXPR，改规则先给操作员看。

## 流程（脚本在 `scripts/cf/`，按当前目录读写状态文件）
1. `prep800.py N`：建 zone、导入 A 记录、写规则，状态 `state800.json`。**它读 `jm_all.json` 并只取序号 ≤800 的行**，运行前确认输入和范围。
2. 改 NS：**每个 zone 分到的 NS 不一定相同**（.cn 与 .net.cn/.com.cn 常不同），必须按各 zone 返回的 `name_servers` 分组提交。西部数码域名可用 `switch.py`（读 `records.json`/`state.json`），`driver.sh` 是循环驱动样例。改 NS 影响线上解析，**先给操作员看分组清单再执行**。
3. `act800.py`：轮询激活（`act800.py mark` 按 `wave_domains.txt` 标记已切换）。不要和 prep 同时写同一个状态文件。
4. `edge800.py`：边缘验证——手机 UA 200、百度/搜狗蜘蛛 200、非大陆 PC 返回验证页。
5. `check800.py`：经服务器 `--resolve` 直连源站核对回源正常。

SSH 合并成一次连接执行（服务器有 fail2ban）。

## 汇报
已建 zone / 已改 NS / 已激活 / 边缘验证通过 / 回源正常 各多少，失败的列域名和原因。
大陆 IP 直连效果服务器上测不了（服务器在境外），要请操作员用大陆网络打开确认，不要声称已验证。
