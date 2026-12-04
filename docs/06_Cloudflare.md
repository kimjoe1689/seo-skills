# 批量接 Cloudflare

脚本：`scripts/cf/`。令牌只放环境变量：
```
export CF_API_TOKEN=...   # 权限: Zone 编辑、DNS 编辑、Zone WAF 编辑
export CF_ACCOUNT_ID=...
```

## 规则（WAF 自定义规则，见 `cf_lib.py` / `cf_lib2.py` 的 EXPR）
**非大陆 IP 的 PC 端做验证（managed_challenge）；大陆 IP、手机/平板、所有真实蜘蛛、robots/sitemap 一律放行。**
蜘蛛判断 = `cf.client.bot` 或 UA 含 bot/spider/baidu/sogou/360/yisou/shenma/bing/google/yandex 等。**一定不能拦搜索引擎蜘蛛。**

## 步骤
1. `prep800.py N`：建 zone、导入 DNS 记录（A 记录指向源站）、写规则；状态 `state800.json`。
2. 到域名注册商批量改 NS。**CF 给每个 zone 分配的 NS 不一定相同**（例如一级 .cn 和 .net.cn/.com.cn 分到的不一样），必须按每个 zone 返回的 `name_servers` 分组提交，否则会解析失败。
3. `act800.py`：轮询激活状态（状态另存 `status800.json`，不要和 prep 同时写一个文件）。
4. `edge800.py`：边缘验证——手机 UA 200、百度/搜狗蜘蛛 UA 200、非大陆 PC 返回验证页。
5. `check800.py`：从源站核对回源正常。
6. 西部数码的域名可用 `switch.py` 通过 API 改 NS（需 config 里的西部数码账号）；`driver.sh` 是循环跑 prep+switch 的驱动样例。

## 坑
- 令牌连续认证失败会被锁（Too many authentication failures），先用一个请求确认令牌可用再批量。
- 大陆 IP 直连效果服务器上测不了（服务器在境外），需要操作员用大陆网络打开确认。
