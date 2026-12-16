# -*- coding: utf-8 -*-
"""百度自然收录巡检（不需要百度推送 token，不登录百度搜索资源平台）。只读，不改线上任何东西。

数据来源（都可缺省，缺什么就保留“待检查”，绝不把查不到/查询失败当成“未收录”）：
  1. 发布记录 publish_log*.csv（premium-site-builder 部署后生成）：域名、品牌词、首次上线时间
  2. 公网技术检查（本机直接访问线上站）：首页状态与最终跳转、robots.txt 对 Baiduspider、sitemap.xml 有效 URL 数、
     首页和抽样详情页 noindex、canonical 是否指向其他域名、首页是否有可直接解析的 HTML 正文
  3. Link113 百度批量收录查询结果（沿用 site-audit 第 4 节的浏览器流程，操作员登录；把「复制已收录/未收录地址」
     的内容各存成一个文本文件传进来；查询失败/验证码的域名存进 --link113-failed）
  4. 人工复核结果（在百度搜 site:域名 后记录）：--manual CSV「域名,类型(首页/内页),确认日期,备注」
  5. 服务器 nginx 日志里的百度蜘蛛（--spider，需要 SSH 权限）：UA 疑似次数 + 反向 DNS 验证（*.baidu.com / *.baidu.jp
     且正向解析回同一 IP）后的次数、最后抓取时间
  6. 百度统计自然搜索 UV（--tongji CSV「域名,百度自然搜索UV,落地页」，从百度统计导出/整理，操作员登录后取）

状态（每站一个，按优先级）：
  网站访问异常 > 存在SEO技术阻塞 > 已确认首页收录 / 已确认内页收录（人工 site: 复核，或百度统计有百度自然搜索访问）
  > 第三方显示已收录，待复核（Link113 显示已收录）> 查询失败（Link113 报错/验证码）
  > 已发现蜘蛛访问，暂未查到收录 > 暂未查到收录（Link113 明确未收录）> 待检查（没有任何收录查询结果）
  蜘蛛来访不等于收录；查询失败、验证码、接口异常不等于未收录。

输出：<out>/baidu_audit_<日期>.html / .csv、history.json（每日快照 + 首次确认收录日期，支持对比）、
link113_input.txt（贴进 Link113 的网址清单）；--update-log 时把状态写进发布记录的「收录」列（只写首页那一行）。

用法：
  python baidu_audit.py                                   # 只做技术检查 + 生成 Link113 清单，收录状态为“待检查”
  python baidu_audit.py --spider --link113-indexed yes.txt --link113-unindexed no.txt --manual manual.csv \\
         --tongji tongji.csv --update-log
"""
import argparse
import concurrent.futures as cf
import csv
import datetime as dt
import html
import json
import re
import socket
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'premium-site-builder' / 'scripts'))
from _common import load_config, norm_path, repo_root, run_remote  # noqa: E402

UA = 'Mozilla/5.0 (compatible; seo-skills-baidu-audit/1.0)'  # own UA: never pollutes the spider counts
S_DOWN, S_BLOCK = '网站访问异常', '存在SEO技术阻塞'
S_HOME, S_INNER = '已确认首页收录', '已确认内页收录'
S_3RD, S_FAIL = '第三方显示已收录，待复核', '查询失败'
S_SPIDER, S_NONE, S_TODO = '已发现蜘蛛访问，暂未查到收录', '暂未查到收录', '待检查'
CONFIRMED = (S_HOME, S_INNER)
ORDER = [S_DOWN, S_BLOCK, S_HOME, S_INNER, S_3RD, S_FAIL, S_SPIDER, S_NONE, S_TODO]
COLS = ['序号', '域名', '品牌词', '上线日期', '上线天数', 'HTTP状态', '最终地址', 'robots状态', 'sitemap数量',
        '百度蜘蛛访问次数', '其中验证为百度', '最后抓取时间', 'Link113', '百度收录状态', '上次状态', '百度自然搜索UV',
        '首次确认收录日期', '异常原因', '优化建议', '百度site查询']


# ------------------------------------------------------------------ inputs
def root_of(host):
    h = host.lower().strip()
    for p in ('https://', 'http://'):
        h = h[len(p):] if h.startswith(p) else h
    h = h.split('/')[0].split(':')[0]
    parts = h.split('.')
    return '.'.join(parts[-2:]) if len(parts) >= 2 else h


DOMAIN_RE = re.compile(r'(?:https?://)?((?:[a-z0-9-]+\.)+[a-z]{2,})', re.I)


def read_domains(path):
    """Every domain mentioned in a text/CSV file (Link113 copy-out, one per line or mixed with other text)."""
    if not path:
        return None
    t = Path(path).read_text(encoding='utf-8-sig', errors='replace')
    return {root_of(m) for m in DOMAIN_RE.findall(t)}


def read_csv(path):
    if not path:
        return []
    with open(path, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def load_sites(logs):
    sites = {}
    for lp in logs:
        for r in read_csv(lp):
            root = root_of(r.get('站点') or r.get('URL') or '')
            if not root:
                continue
            s = sites.setdefault(root, {'root': root, 'host': (r.get('站点') or 'www.' + root).lower(), 'brand': '', 'first': '', 'log': str(lp)})
            if r.get('页面类型') == '首页' and r.get('主词'):
                s['brand'] = r['主词'].split(' | ')[0].split('|')[0].strip()
            t = (r.get('首次上线') or '').strip()
            if t and (not s['first'] or t < s['first']):
                s['first'] = t
    return sites


def load_keyword_file(path, sites):
    """Optional source file「品牌词<Tab>域名<Tab>原行」: fills brands and adds sites missing from the logs."""
    for line in Path(path).read_text(encoding='utf-8-sig').splitlines():
        f = line.split('\t')
        if len(f) >= 2 and '.' in f[1]:
            root = root_of(f[1])
            s = sites.setdefault(root, {'root': root, 'host': 'www.' + root, 'brand': '', 'first': '', 'log': ''})
            s['brand'] = f[0].strip()


# ------------------------------------------------------------------ public technical checks
class _Redirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        req.chain.append((code, newurl))
        new = urllib.request.HTTPRedirectHandler.redirect_request(self, req, fp, code, msg, headers, newurl)
        if new is not None:
            new.chain = req.chain
        return new


OPENER = urllib.request.build_opener(_Redirects)


LIMITED = (429, 503)  # rate limit / overload: our own checker hit it, says nothing about the site for Baidu


def fetch(url, limit=3_000_000, tries=4):
    for i in range(tries):
        res = _fetch(url, limit)
        if res[0] not in LIMITED or i == tries - 1:
            return res
        ra = res[2].get('retry-after', '')
        time.sleep(min(int(ra), 60) if ra.isdigit() else 8 * (i + 1))
    return res


def _fetch(url, limit):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'zh-CN,zh;q=0.9'})
    req.chain = []
    try:
        r = OPENER.open(req, timeout=25)
        body = r.read(limit)
        return r.status, r.geturl(), dict((k.lower(), v) for k, v in r.getheaders()), body.decode('utf-8', 'replace'), req.chain, ''
    except urllib.error.HTTPError as e:
        return e.code, url, dict((k.lower(), v) for k, v in (e.headers.items() if e.headers else [])), '', req.chain, ''
    except Exception as e:  # DNS, TLS, timeout: the site could not be reached from here
        return 0, url, {}, '', req.chain, '%s: %s' % (type(e).__name__, str(e)[:120])


def noindex_of(headers, body):
    xr = headers.get('x-robots-tag', '')
    meta = ' '.join(m for n, m in re.findall(r'<meta[^>]+name=["\'](robots|baiduspider)["\'][^>]*content=["\']([^"\']*)', body, re.I))
    meta += ' '.join(m for m, n in re.findall(r'<meta[^>]+content=["\']([^"\']*)["\'][^>]*name=["\'](robots|baiduspider)["\']', body, re.I))
    return 'noindex' in (xr + ' ' + meta).lower()


def canonical_of(body):
    m = re.search(r'<link[^>]+rel=["\']canonical["\'][^>]*href=["\']([^"\']+)', body, re.I) or \
        re.search(r'<link[^>]+href=["\']([^"\']+)["\'][^>]*rel=["\']canonical["\']', body, re.I)
    return m.group(1) if m else ''


def visible_han(body):
    b = re.sub(r'<(script|style|noscript|template)\b.*?</\1>', ' ', body, flags=re.S | re.I)
    m = re.search(r'<body\b.*?</body>', b, re.S | re.I)
    text = html.unescape(re.sub(r'<[^>]+>', ' ', m.group(0) if m else b))
    return len(re.findall(r'[一-鿿]', text))


def tech_check(site, samples=3):
    root, out = site['root'], {'reasons': [], 'warn': []}
    st, final, hd, body, chain, err = fetch('http://%s/' % root)
    out['http'] = st
    out['final'] = final
    out['chain'] = ' → '.join('%s %s' % c for c in chain)
    if st in LIMITED:
        out['limited'] = True
        out['warn'].append('首页检查被限流（HTTP %s），技术检查未完成，下次重查' % st)
        return out
    if st != 200:
        out['down'] = '首页 %s' % (err or 'HTTP %s' % st)
        return out
    fh = urllib.parse.urlsplit(final).hostname or ''
    site['host'] = fh or site['host']
    if root_of(fh) != root:
        out['down'] = '首页跳转到其他域名 %s' % final
        return out
    if not final.startswith('https://'):
        out['warn'].append('最终地址不是 HTTPS')
    # robots
    rs, _, _, rb, _, rerr = fetch('https://%s/robots.txt' % fh, 300_000)
    if rs == 200:
        rp = urllib.robotparser.RobotFileParser()
        rp.parse(rb.splitlines())
        ok = rp.can_fetch('Baiduspider', 'https://%s/' % fh)
        out['robots'] = '允许' if ok else '禁止百度'
        if not ok:
            out['reasons'].append('robots.txt 禁止 Baiduspider 抓取首页')
        maps = [ln.split(':', 1)[1].strip() for ln in rb.splitlines() if ln.lower().startswith('sitemap:')]
    elif rs in (404, 410):
        out['robots'] = '缺失（默认允许）'
        maps = []
    elif rs in LIMITED:
        out['robots'] = '被限流未查'
        out['warn'].append('robots.txt 检查被限流（%s）' % rs)
        maps = []
    else:
        out['robots'] = '异常 %s' % (rerr or rs)
        out['warn'].append('robots.txt 返回 %s' % (rerr or rs))
        maps = []
    # sitemap
    sm_url = next((m for m in maps if m), 'https://%s/sitemap.xml' % fh)
    ss, _, _, sb, _, serr = fetch(sm_url)
    locs = re.findall(r'<loc>\s*(.*?)\s*</loc>', sb) if ss == 200 else []
    valid = [html.unescape(u) for u in locs if urllib.parse.urlsplit(html.unescape(u)).hostname == fh]
    out['sitemap'] = len(valid)
    if ss in LIMITED:
        out['sitemap'] = '被限流未查'
        out['warn'].append('sitemap.xml 检查被限流（%s）' % ss)
    elif ss != 200:
        out['reasons'].append('sitemap.xml 不可访问（%s）' % (serr or ss))
    elif not valid:
        out['reasons'].append('sitemap.xml 没有本站有效 URL')
    # noindex / canonical / readable body
    if noindex_of(hd, body):
        out['reasons'].append('首页 noindex')
    can = canonical_of(body)
    if can:
        ch = urllib.parse.urlsplit(urllib.parse.urljoin(final, can)).hostname or ''
        if root_of(ch) != root:
            out['reasons'].append('首页 canonical 指向其他域名 %s' % ch)
        elif ch != fh:
            out['warn'].append('首页 canonical 主机 %s 与最终地址 %s 不同' % (ch, fh))
    han = visible_han(body)
    out['han'] = han
    if han < 200 or not re.search(r'<h1\b', body, re.I):
        out['reasons'].append('首页 HTML 正文过少（%d 个汉字%s），蜘蛛可能读不到内容' % (han, '，无 H1' if not re.search(r'<h1\b', body, re.I) else ''))
    det = [u for u in valid if re.search(r'/(video|drama|comic)/[^/]+/$', u)] or [u for u in valid if urllib.parse.urlsplit(u).path not in ('', '/')]
    for u in det[:samples]:
        s2, f2, h2, b2, _, e2 = fetch(u)
        if s2 in LIMITED:
            out['warn'].append('抽样页检查被限流，未完成')
            break
        if s2 != 200:
            out['warn'].append('抽样页 %s 返回 %s' % (urllib.parse.urlsplit(u).path, e2 or s2))
            continue
        if noindex_of(h2, b2):
            out['reasons'].append('详情页 noindex：%s' % urllib.parse.urlsplit(u).path)
        c2 = canonical_of(b2)
        if c2 and root_of(urllib.parse.urlsplit(urllib.parse.urljoin(f2, c2)).hostname or '') != root:
            out['reasons'].append('详情页 canonical 指向其他域名：%s' % urllib.parse.urlsplit(u).path)
    return out


# ------------------------------------------------------------------ spider logs on the server
REMOTE = r'''
import json, re, os, socket, sys
roots = %s
LOGDIR = %r
ua_re = re.compile(r'Baiduspider', re.I)
line_re = re.compile(r'^(\S+) \S+ \S+ \[([^\]]+)\] "[^"]*" \d+ \S+ "[^"]*" "([^"]*)"')
cache = {}
def verified(ip):
    if ip in cache: return cache[ip]
    ok = False
    try:
        h = socket.gethostbyaddr(ip)[0].lower()
        if h.endswith('.baidu.com') or h.endswith('.baidu.jp'):
            ok = ip in socket.gethostbyname_ex(h)[2]
    except Exception:
        ok = False
    cache[ip] = ok
    return ok
out = {}
for r in roots:
    f = os.path.join(LOGDIR, r + '.log')
    res = {'log': os.path.exists(f), 'suspect': 0, 'verified': 0, 'last': '', 'last_verified': '', 'ips': 0}
    if res['log']:
        ips = {}
        with open(f, errors='replace') as fh:
            for ln in fh:
                m = line_re.match(ln)
                if not m or not ua_re.search(m.group(3)) or m.group(1) in ('127.0.0.1', '::1'):
                    continue
                if 'spider.htm' not in m.group(3):   # own checks use "Baiduspider-check" etc.
                    continue
                res['suspect'] += 1
                res['last'] = m.group(2)
                ips.setdefault(m.group(1), []).append(m.group(2))
        res['ips'] = len(ips)
        for ip in sorted(ips, key=lambda i: -len(ips[i]))[:40]:
            if verified(ip):
                res['verified'] += len(ips[ip])
                res['last_verified'] = max(res['last_verified'], ips[ip][-1]) if res['last_verified'] else ips[ip][-1]
    out[r] = res
print('##JSON ' + json.dumps(out))
'''


def spider_stats(roots, logdir):
    script = "python3 - <<'PYEOF'\n%s\nPYEOF\n" % (REMOTE % (json.dumps(sorted(roots)), logdir))
    rc, out, err = run_remote(load_config(), script, timeout=900)
    for ln in out.splitlines():
        if ln.startswith('##JSON '):
            return json.loads(ln[7:]), ''
    return None, (err or out)[-300:]


# ------------------------------------------------------------------ classification
ADVICE = {
    S_DOWN: '先修访问：检查解析、证书、nginx vhost，首页必须一跳 301 到 https://www.<域名>/ 并返回 200',
    S_BLOCK: '先去掉阻塞项（见异常原因），修完重新部署并推送，再等下一轮巡检',
    S_HOME: '已收录：按 7 天节奏看曝光和点击，补内链和长尾内容',
    S_INNER: '已有页面收录：继续观察首页，检查首页标题和首段是否点题',
    S_3RD: '在百度搜 site:域名 人工复核；确认后写进 --manual 清单',
    S_FAIL: '查询失败不代表未收录：换时段重查 Link113，或人工 site: 复核',
    S_SPIDER: '蜘蛛已来：保持更新，检查首页标题/首段/H2 是否点题，等 1–2 周再查',
    S_NONE: '确认 robots/sitemap 正常后保持更新；新站有观察期，上线不满 14 天先别改 TDK',
    S_TODO: '还没有收录查询结果：跑 Link113 批量查询或人工 site: 复核',
}


def days_since(first, today):
    try:
        return (dt.date.fromisoformat(today) - dt.date.fromisoformat(first[:10])).days
    except ValueError:
        return ''


def classify(row, tech, spider, link_yes, link_no, link_fail, manual, tongji):
    root = row['root']
    reasons = []
    if tech is not None:
        if tech.get('down'):
            reasons.append(tech['down'])
            return S_DOWN, reasons
        reasons += tech['reasons']
        if tech['reasons']:
            return S_BLOCK, reasons
    m = manual.get(root)
    t = tongji.get(root)
    if m:
        reasons.append('人工复核 %s（%s）' % (m['类型'], m.get('确认日期', '')))
        return (S_HOME if m['类型'].startswith('首页') else S_INNER), reasons
    if t and t['uv'] > 0:
        land = t.get('land') or ''
        reasons.append('百度统计：百度自然搜索 UV %d%s' % (t['uv'], '，落地页 ' + land if land else '（未提供落地页）'))
        return (S_HOME if land in ('/', 'https://%s/' % row['host']) else S_INNER), reasons
    if link_yes is not None and root in link_yes:
        return S_3RD, reasons
    if link_fail is not None and root in link_fail:
        reasons.append('Link113 查询失败/验证码，不能当作未收录')
        return S_FAIL, reasons
    if link_no is not None and root in link_no:
        if spider and spider.get('verified'):
            return S_SPIDER, reasons
        return S_NONE, reasons
    if spider and spider.get('verified'):
        reasons.append('还没有收录查询结果')
        return S_SPIDER, reasons
    return S_TODO, reasons


# ------------------------------------------------------------------ reports
def write_csv(path, rows):
    with open(path, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, '') for k in COLS})


COLOR = {S_DOWN: '#b42318', S_BLOCK: '#c4320a', S_HOME: '#067647', S_INNER: '#079455', S_3RD: '#175cd3',
         S_FAIL: '#6941c6', S_SPIDER: '#b54708', S_NONE: '#475467', S_TODO: '#667085'}


def write_html(path, rows, summary, today, notes):
    e = html.escape
    cards = ''.join('<div class="c"><b>%s</b><span>%s</span></div>' % (e(str(v)), e(k)) for k, v in summary.items())
    head = ''.join('<th>%s</th>' % e(c) for c in COLS)
    body = []
    for r in rows:
        tds = []
        for c in COLS:
            v = str(r.get(c, ''))
            if c == '百度site查询':
                tds.append('<td><a href="%s" target="_blank" rel="noopener">site:%s</a></td>' % (e(v), e(r['域名'])))
            elif c == '百度收录状态':
                tds.append('<td><span class="s" style="background:%s">%s</span></td>' % (COLOR.get(v, '#667085'), e(v)))
            else:
                tds.append('<td>%s</td>' % e(v))
        body.append('<tr>%s</tr>' % ''.join(tds))
    page = '''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>百度收录巡检 %s</title><style>
body{font:14px/1.5 -apple-system,"Microsoft YaHei",sans-serif;margin:24px;color:#101828;background:#f9fafb}
h1{font-size:22px;margin:0 0 4px}.n{color:#475467;margin:0 0 16px}
.cs{display:flex;flex-wrap:wrap;gap:10px;margin:16px 0}.c{background:#fff;border:1px solid #eaecf0;border-radius:10px;padding:10px 14px;min-width:120px}
.c b{display:block;font-size:22px}.c span{color:#475467;font-size:12px}
.w{overflow:auto;background:#fff;border:1px solid #eaecf0;border-radius:10px}table{border-collapse:collapse;width:100%%;min-width:2200px}
th,td{border-bottom:1px solid #eaecf0;padding:6px 8px;text-align:left;vertical-align:top}th{background:#f2f4f7;position:sticky;top:0;font-weight:600}
.s{color:#fff;border-radius:999px;padding:2px 8px;white-space:nowrap;font-size:12px}a{color:#175cd3}
ul{color:#475467}</style></head><body>
<h1>百度自然收录巡检</h1><p class="n">巡检日期 %s · 只读检查 · 查询失败、验证码、接口异常不判为未收录；蜘蛛来访不等于收录</p>
<div class="cs">%s</div><ul>%s</ul><div class="w"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div></body></html>
''' % (e(today), e(today), cards, ''.join('<li>%s</li>' % e(n) for n in notes), head, ''.join(body))
    Path(path).write_text(page, encoding='utf-8', newline='\n')


def update_publish_logs(sites, results, today):
    by_log = {}
    for root, s in sites.items():
        if s.get('log') and root in results:
            by_log.setdefault(s['log'], {})[root] = results[root]
    for lp, res in by_log.items():
        with open(lp, encoding='utf-8-sig', newline='') as f:
            rd = csv.DictReader(f)
            fields, rows = rd.fieldnames, list(rd)
        if '收录' not in fields:
            continue
        n = 0
        for r in rows:
            root = root_of(r.get('站点') or '')
            if r.get('页面类型') == '首页' and root in res:
                st, first = res[root]
                r['收录'] = '百度：%s（%s 巡检%s）' % (st, today, '，首次确认 ' + first if first else '')
                n += 1
        with open(lp, 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            w.writerows(rows)
        print('发布记录已更新「收录」列：%s（%d 站）' % (lp, n))


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--logs', nargs='*', help='发布记录 CSV（默认 建站批量 下所有 publish_log*.csv）')
    ap.add_argument('--keywords', help='可选：品牌词<Tab>域名<Tab>原行 清单（补品牌词、补发布记录里没有的站）')
    ap.add_argument('--link113-indexed', help='Link113「复制已收录地址」存成的文本')
    ap.add_argument('--link113-unindexed', help='Link113「复制未收录地址」存成的文本')
    ap.add_argument('--link113-failed', help='Link113 查询失败/验证码的域名清单')
    ap.add_argument('--manual', help='人工 site: 复核 CSV：域名,类型(首页/内页),确认日期,备注')
    ap.add_argument('--tongji', help='百度统计 CSV：域名,百度自然搜索UV,落地页')
    ap.add_argument('--spider', action='store_true', help='SSH 到服务器统计 nginx 日志里的百度蜘蛛（需要 config.json 的 server.*）')
    ap.add_argument('--logdir', default='/www/wwwlogs', help='服务器 nginx 日志目录（文件名 <根域>.log）')
    ap.add_argument('--no-http', action='store_true', help='跳过公网技术检查')
    ap.add_argument('--samples', type=int, default=3, help='每站抽查几个详情页的 noindex/canonical')
    ap.add_argument('--workers', type=int, default=2, help='公网检查并发（服务器对单 IP 限流 20 次/秒，别调大）')
    ap.add_argument('--out', help='输出目录（默认 建站批量/baidu_audit）')
    ap.add_argument('--today', default=dt.date.today().isoformat())
    ap.add_argument('--update-log', action='store_true', help='把收录状态写进发布记录的「收录」列')
    opt = ap.parse_args()

    base = repo_root()
    logs = [norm_path(p) for p in opt.logs] if opt.logs else sorted((base / '建站批量').rglob('publish_log*.csv'))
    sites = load_sites(logs)
    if opt.keywords:
        load_keyword_file(norm_path(opt.keywords), sites)
    if not sites:
        sys.exit('没有站点：发布记录为空，也没有 --keywords')
    out = norm_path(opt.out) if opt.out else base / '建站批量' / 'baidu_audit'
    out.mkdir(parents=True, exist_ok=True)
    today = opt.today
    roots = sorted(sites)
    (out / 'link113_input.txt').write_text(''.join('https://www.%s\n' % r for r in roots), encoding='utf-8')
    print('站点 %d 个；Link113 输入清单 → %s' % (len(roots), out / 'link113_input.txt'))

    tech = {}
    if not opt.no_http:
        with cf.ThreadPoolExecutor(max(1, opt.workers)) as ex:
            for r, res in zip(roots, ex.map(lambda r: tech_check(sites[r], opt.samples), roots)):
                tech[r] = res
        print('公网技术检查完成：异常 %d，阻塞 %d，被限流未完成 %d' % (sum(1 for t in tech.values() if t.get('down')),
              sum(1 for t in tech.values() if not t.get('down') and t['reasons']), sum(1 for t in tech.values() if t.get('limited') or any('限流' in w for w in t['warn']))))
    spider, sp_err = ({}, '')
    if opt.spider:
        spider, sp_err = spider_stats(roots, opt.logdir)
        spider = spider or {}
        print('蜘蛛日志：%s' % ('读取 %d 站' % len(spider) if spider else '失败 ' + sp_err))

    link_yes, link_no, link_fail = read_domains(opt.link113_indexed), read_domains(opt.link113_unindexed), read_domains(opt.link113_failed)
    manual = {}
    for r in read_csv(opt.manual):
        d = root_of(r.get('域名', ''))
        if d and (r.get('类型') or '').strip():
            manual[d] = {'类型': r['类型'].strip(), '确认日期': (r.get('确认日期') or today).strip()}
    tongji = {}
    for r in read_csv(opt.tongji):
        d = root_of(r.get('域名', ''))
        try:
            uv = int(float(r.get('百度自然搜索UV') or 0))
        except ValueError:
            uv = 0
        if d:
            tongji[d] = {'uv': uv, 'land': (r.get('落地页') or '').strip()}

    hist_p = out / 'history.json'
    hist = json.loads(hist_p.read_text(encoding='utf-8')) if hist_p.exists() else {'runs': {}, 'first_confirmed': {}}
    prev_day = max((d for d in hist['runs'] if d < today), default=None)
    prev = hist['runs'].get(prev_day, {}) if prev_day else {}

    rows, results, snap = [], {}, {}
    for i, r in enumerate(roots, 1):
        s, t, sp = sites[r], tech.get(r), spider.get(r) if spider else None
        status, reasons = classify(s, t, sp, link_yes, link_no, link_fail, manual, tongji)
        fc = hist['first_confirmed'].get(r)
        if status in CONFIRMED and not fc:
            fc = manual.get(r, {}).get('确认日期') or today
            hist['first_confirmed'][r] = fc
        if t:
            reasons += ['提示：' + w for w in t.get('warn', [])]
        lk = '已收录' if link_yes is not None and r in link_yes else '查询失败' if link_fail is not None and r in link_fail else \
            '未收录' if link_no is not None and r in link_no else '未查询'
        sp_txt = '' if sp is None else ('无日志' if not sp.get('log') else sp['suspect'])
        rows.append({'序号': i, '域名': r, '品牌词': s['brand'], '上线日期': s['first'][:10], '上线天数': days_since(s['first'], today),
                     'HTTP状态': '' if t is None else (t.get('http') or '请求失败'), '最终地址': '' if t is None else t.get('final', ''),
                     'robots状态': '' if t is None else t.get('robots', '—'), 'sitemap数量': '' if t is None else t.get('sitemap', '—'),
                     '百度蜘蛛访问次数': sp_txt, '其中验证为百度': '' if not sp else sp.get('verified', 0),
                     '最后抓取时间': '' if not sp else (sp.get('last_verified') or sp.get('last') or ''),
                     'Link113': lk, '百度收录状态': status, '上次状态': prev.get(r, {}).get('status', ''),
                     '百度自然搜索UV': tongji[r]['uv'] if r in tongji else '',
                     '首次确认收录日期': fc or '', '异常原因': '；'.join(reasons), '优化建议': ADVICE[status],
                     '百度site查询': 'https://www.baidu.com/s?wd=' + urllib.parse.quote('site:' + s['host'])})
        results[r] = (status, fc or '')
        snap[r] = {'status': status, 'link113': lk, 'spider': sp_txt, 'uv': tongji.get(r, {}).get('uv')}
    hist['runs'][today] = snap
    hist_p.write_text(json.dumps(hist, ensure_ascii=False, indent=1), encoding='utf-8')

    n = len(rows)
    conf = sum(1 for r in rows if r['百度收录状态'] in CONFIRMED)
    summary = {
        '网站总数': n,
        '已确认收录': conf,
        '暂未查到收录': sum(1 for r in rows if r['百度收录状态'] in (S_NONE, S_SPIDER)),
        '查询失败': sum(1 for r in rows if r['百度收录状态'] == S_FAIL),
        '待检查': sum(1 for r in rows if r['百度收录状态'] == S_TODO),
        '第三方显示已收录待复核': sum(1 for r in rows if r['百度收录状态'] == S_3RD),
        '访问异常/技术阻塞': sum(1 for r in rows if r['百度收录状态'] in (S_DOWN, S_BLOCK)),
        '收录确认率': '%.1f%%' % (100.0 * conf / n if n else 0),
        '有百度蜘蛛访问的网站': sum(1 for r in rows if isinstance(r['其中验证为百度'], int) and r['其中验证为百度'] > 0) if opt.spider else '未统计',
        '有百度自然搜索流量的网站': sum(1 for r in rows if isinstance(r['百度自然搜索UV'], int) and r['百度自然搜索UV'] > 0) if opt.tongji else '未统计',
        '今日新增确认收录': sum(1 for r in roots if hist['first_confirmed'].get(r) == today),
    }
    notes = ['收录状态的依据：人工 site: 复核 > 百度统计百度自然搜索访问 > Link113（第三方，需复核）；没有查询结果的站保持“待检查”。',
             '“百度蜘蛛访问次数”是 UA 含 Baiduspider 的疑似次数（排除本机检查）；“其中验证为百度”经反向 DNS（*.baidu.com/*.baidu.jp）且正向解析回同一 IP。',
             '对比基准：%s' % (prev_day or '无（首次巡检）')]
    if opt.spider and not spider:
        notes.append('蜘蛛日志读取失败：%s' % sp_err)
    stem = out / ('baidu_audit_%s' % today)
    write_csv(str(stem) + '.csv', rows)
    write_html(str(stem) + '.html', rows, summary, today, notes)
    if opt.update_log:
        update_publish_logs(sites, results, today)
    for k, v in summary.items():
        print('%-14s %s' % (k, v))
    print('报告 → %s.html / .csv' % stem)


if __name__ == '__main__':
    main()
