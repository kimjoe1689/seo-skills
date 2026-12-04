# -*- coding: utf-8 -*-
"""全面扫描: 汇总所有批次(batch_00..NN)的站点, 做 本地构建/内容/线上/服务器/解析/证书/IndexNow/蜘蛛池 检查。
用法: python scan_all.py [--skip-crawl] [--batches 00,01,02,03]
输出: 控制台汇总 + 建站批量\\scan_report_<时间>.json (全部问题明细)"""
import argparse, collections, concurrent.futures as cf, datetime, hashlib, json, os, re, socket, ssl, subprocess, sys, time, urllib.error, urllib.request
from urllib.parse import unquote
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *

ap = argparse.ArgumentParser()
ap.add_argument('--skip-crawl', action='store_true', help='不逐页抓取线上全部页面(只抓首页/sitemap/抽样)')
ap.add_argument('--batches')
ap.add_argument('--sample', type=int, help='随机抽取N个站做扫描')
ap.add_argument('--deep', action='store_true', help='远程扫描时额外检查首页和详情页的全部图片/视频')
ap.add_argument('--remote', action='store_true', help='解析/证书/线上抓取/目录/蜘蛛池/nginx 全部在66服务器上执行(本机只做构建与内容检查)')
ap.add_argument('--skip-checksite', action='store_true')
a = ap.parse_args()
batches = a.batches.split(',') if a.batches else sorted(d[6:] for d in os.listdir(BATCH_ROOT) if d.startswith('batch_') and os.path.exists(os.path.join(BATCH_ROOT, d, 'plan.json')))
sites = []
for b in batches:
    for x in json.load(open(os.path.join(BATCH_ROOT, 'batch_' + b, 'plan.json'), encoding='utf-8')):
        x['batch'] = b; x['sd'] = os.path.join(BATCH_ROOT, 'batch_' + b, 'sites', x['key']); sites.append(x)
if a.sample:
    import random; random.seed(); sites = random.sample(sites, min(a.sample, len(sites)))
    json.dump([x['domain'] for x in sites], open(os.path.join(BATCH_ROOT, 'last_sample.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('批次', batches, '站点', len(sites), flush=True)
issues = collections.defaultdict(list)
def bad(cat, key, msg): issues[cat].append('%s: %s' % (key, msg))

# ---------- 1. 本地: 构建/检查/内容 ----------
print('[1/6] 本地构建与内容检查…', flush=True)
BLOCK = set(json.load(open(os.path.join(POOL, 'block_images.json'), encoding='utf-8')))
EXPLICIT = re.compile(r'色情|做爱|性爱|裸体|露点|淫|嫖|约炮|强奸|乱伦|未成年|萝莉|幼女|自慰|AV女优|无码|血腥|砍杀|自杀')
han = lambda s: len(re.findall(r'[一-鿿]', s))
titles = collections.defaultdict(list); lines_seen = collections.defaultdict(list); hosts_seen = collections.defaultdict(list)
for x in sites:
    k = x['batch'] + '/' + x['key']; sd = x['sd']; b = os.path.join(sd, 'build')
    lines_seen[x['line']].append(k); hosts_seen[x['domain']].append(k)
    if not os.path.isdir(b): bad('本地构建', k, '无 build 目录'); continue
    r = None if a.skip_checksite else subprocess.run([sys.executable, os.path.join(SCRIPTS, 'check_site.py'), '--site', b, '--line', x['line'], '--type', x['type']], capture_output=True, text=True, encoding='utf-8')
    if r is not None and r.returncode != 0: bad('本地构建', k, 'check_site 未通过: ' + ' | '.join(r.stdout.strip().splitlines()[-3:]))
    cfp = os.path.join(sd, 'content.json')
    if not os.path.exists(cfp): bad('内容', k, '无 content.json'); continue
    c = json.load(open(cfp, encoding='utf-8'))
    if c.get('line') != x['line'] or c.get('domain') != x['domain']: bad('内容', k, 'content 的 line/domain 与计划不一致')
    chs = c['channels']
    if len(chs) < 4 or any(len(ch['items']) < 4 for ch in chs): bad('内容', k, '频道<4 或 某频道内容<4')
    ends = collections.Counter(); starts = collections.Counter(); bodies = []
    for ch in chs:
        for it in ch['items']:
            titles[it['title']].append(k)
            if han(it['body']) < 300: bad('内容', k, '%s 正文汉字 %d < 300' % (it['id'], han(it['body'])))
            txt_ = it['title'] + it['summary'] + it['body']
            for m in EXPLICIT.finditer(txt_):
                if re.search(r'(不含|不涉及|不含有|无|没有|不出现|不带|避免|杜绝|排除|拒绝|不展示)[^。，；！？]{0,10}$', txt_[max(0, m.start() - 14):m.start()]): continue
                bad('敏感词', k, '%s 含「%s」: …%s…' % (it['id'], m.group(0), txt_[max(0, m.start() - 12):m.end() + 8])); break
            bb = re.sub(r'[“”"《》「」『』]|[A-Za-z0-9]', '', it['body'].strip()); ends[bb[-10:]] += 1; starts[bb[:8]] += 1
            bodies.append(hashlib.md5(it['body'].encode()).hexdigest())
    if len(set(bodies)) != len(bodies): bad('内容', k, '站内有完全相同的正文')
    if ends.most_common(1)[0][1] >= 6: bad('正文结尾雷同', k, '%s x%d' % ends.most_common(1)[0])
    if starts.most_common(1)[0][1] >= 6: bad('正文开头雷同', k, '%s x%d' % starts.most_common(1)[0])
    pk = os.path.join(sd, 'picks.json')
    if os.path.exists(pk):
        used = [f for f in json.load(open(pk, encoding='utf-8'))['files'] if f in BLOCK]
        if used: bad('图片', k, '使用了屏蔽名单图片 %s' % used[:3])
for t, ks in titles.items():
    if len(set(ks)) > 1: bad('标题跨站重复', t, ','.join(sorted(set(ks))[:4]))
for l, ks in lines_seen.items():
    if len(ks) > 1: bad('关键词原行重复使用', l, ','.join(ks))
for h, ks in hosts_seen.items():
    if len(ks) > 1: bad('域名重复建站', h, ','.join(ks))
tpl_use = collections.Counter((x['type'], x['tpl']) for x in sites)

if a.remote:
    print('[2-6/6] 解析/证书/线上逐页/IndexNow/目录/蜘蛛池/nginx: 在66服务器上执行…', flush=True)
    man = []
    for x in sites:
        b = os.path.join(x['sd'], 'build')
        kf = os.path.join(BATCH_ROOT, 'batch_' + x['batch'], 'indexnow_keys.json')
        keys = json.load(open(kf, encoding='utf-8')) if os.path.exists(kf) else {}
        man.append(dict(k=x['batch'] + '/' + x['key'], domain=x['domain'], root=x['root'], prefix=x['prefix'], type=x['type'], line=x['line'],
                        root_dir=x['root'] if x['prefix'] == 'www' else x['domain'],
                        local_files=sum(len(fs) for _, _, fs in os.walk(b)),
                        local_pages=sum(1 for r_, _, fs in os.walk(b) for f in fs if f.endswith('.html')),
                        indexnow_key=keys.get(x['domain'])))
    SSH_OPTS = ['-p', SSH_PORT, '-o', 'StrictHostKeyChecking=no']
    here = os.path.dirname(os.path.abspath(__file__))
    subprocess.run(['scp', '-P', SSH_PORT, '-o', 'StrictHostKeyChecking=no', os.path.join(here, 'scan_remote.py'), os.path.join(here, 'spider_pool_add.py'), 'root@%s:/tmp/' % SERVER_IP], capture_output=True)
    rr = subprocess.run(['ssh'] + SSH_OPTS + ['root@' + SERVER_IP, 'python3 /tmp/scan_remote.py; rm -f /tmp/scan_remote.py /tmp/spider_pool_add.py'],
                        input=json.dumps(dict(ip_prefix=list(IP_PREFIX_66), sites=man, deep=a.deep)).encode(), capture_output=True)
    try:
        R = json.loads(rr.stdout.decode('utf-8', 'replace').strip().splitlines()[-1])
    except Exception:
        print('远程扫描失败:', rr.stdout.decode('utf-8', 'replace')[-300:], rr.stderr.decode('utf-8', 'replace')[-300:]); sys.exit(1)
    for cat, msgs in R['issues'].items(): issues[cat].extend(msgs)
    total_pages = R['pages']; pool_info = R['pool']; nginx_ok = R['nginx_ok']
    stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M')
    rep = os.path.join(BATCH_ROOT, 'scan_report_%s.json' % stamp)
    json.dump(dict(batches=batches, sites=len(sites), pages_crawled=total_pages, pool=pool_info, nginx_ok=nginx_ok,
                   templates_reused={'%s_%03d' % k: v for k, v in tpl_use.items() if v > 1}, issues=issues), open(rep, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('\n===== 扫描汇总(远程) =====')
    print('站点 %d | 抓取线上页面 %d | nginx -t %s | %s' % (len(sites), total_pages, '通过' if nginx_ok else '失败', pool_info))
    if not issues: print('没有发现问题')
    for cat in sorted(issues, key=lambda c: -len(issues[c])):
        print('%-14s %4d 项' % (cat, len(issues[cat])))
        for m_ in issues[cat][:3]: print('     ', m_[:160])
    print('明细: ' + rep)
    sys.exit(0)

# ---------- 2. 解析 + 证书 ----------
print('[2/6] 解析与证书…', flush=True)
def dns_cert(x):
    host = x['domain']; out = []
    try: ips = sorted({i[4][0] for i in socket.getaddrinfo(host, 443, socket.AF_INET)})
    except Exception: return [('解析', '%s 无解析' % host)]
    if not all(i.startswith(IP_PREFIX_66) for i in ips): out.append(('解析', '%s -> %s 不在66段' % (host, ips)))
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((host, 443), timeout=15) as s, ctx.wrap_socket(s, server_hostname=host) as ss:
            exp = datetime.datetime.strptime(ss.getpeercert()['notAfter'], '%b %d %H:%M:%S %Y %Z')
            days = (exp - datetime.datetime.utcnow()).days
            if days < 30: out.append(('证书', '%s 剩余 %d 天' % (host, days)))
    except Exception as e: out.append(('证书', '%s 握手失败: %s' % (host, str(e)[:80])))
    if x['prefix'] == 'www':
        root = x['root']
        try:
            ctx = ssl.create_default_context()
            with socket.create_connection((root, 443), timeout=15) as s, ctx.wrap_socket(s, server_hostname=root): pass
        except Exception as e: out.append(('证书', '根域名 %s 握手失败: %s' % (root, str(e)[:80])))
    return out
with cf.ThreadPoolExecutor(16) as ex:
    for x, res in zip(sites, ex.map(dns_cert, sites)):
        for cat, msg in res: bad(cat, x['batch'] + '/' + x['key'], msg)

# ---------- 3. 线上抓取 ----------
class NoRedir(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kw): return None
def get(url, follow=True, rng=None, n=400000):
    h = {'User-Agent': 'Mozilla/5.0 (scan)'}
    if rng: h['Range'] = rng
    op = urllib.request.build_opener() if follow else urllib.request.build_opener(NoRedir)
    for attempt in range(2):
        try:
            r = op.open(urllib.request.Request(url, headers=h), timeout=30); return r.status, r.read(n), r.headers
        except urllib.error.HTTPError as e: return e.code, b'', e.headers
        except Exception as e:
            if attempt: return 0, str(e).encode()[:100], {}
            time.sleep(1)

TJ = 'hm.baidu.com/hm.js?' + BAIDU_TONGJI_ID
TJRE = r'hm\.baidu\.com/hm\.js\?[0-9a-f]{32}'
def live(x):
    host = x['domain']; base = 'https://' + host; k = x['batch'] + '/' + x['key']; out = []; npages = 0
    c, body, _ = get(base + '/'); t = body.decode('utf-8', 'replace')
    ttl = re.search(r'<title>([^<]*)</title>', t)
    if c != 200: return k, [('线上首页', '%s 状态 %s' % (host, c))], 0
    if not (ttl and ttl.group(1).startswith(x['line'])): out.append(('线上首页', '标题不以原行开头'))
    if not re.search(TJRE, t): out.append(('百度统计', '首页缺统计代码'))
    if re.search(r'lorem|占位|演示', t, re.I): out.append(('线上首页', '含占位文本'))
    sc, sb, _ = get(base + '/sitemap.xml')
    if sc != 200: return k, out + [('sitemap', 'sitemap.xml 状态 %s' % sc)], 0
    locs = re.findall(r'<loc>([^<]+)</loc>', sb.decode('utf-8', 'replace'))
    local_n = sum(1 for r_, _, fs in os.walk(os.path.join(x['sd'], 'build')) for f in fs if f == 'index.html' or (f.endswith('.html') and f != 'index.html'))
    if abs(len(locs) - (local_n - 1)) > 1 and abs(len(locs) - local_n) > 1: out.append(('sitemap', 'sitemap 条数 %d 与本地页面数 %d 不符' % (len(locs), local_n)))
    urls = locs if not a.skip_crawl else locs[:6] + locs[len(locs) // 2:len(locs) // 2 + 4]
    for u in urls:
        uu = u if u.startswith('https://' + host) else 'https://' + host + u[u.find('/', 8):]
        c2, b2, _ = get(uu); npages += 1
        if c2 != 200: out.append(('线上页面', '%s -> %s' % (unquote(uu)[:90], c2))); continue
        tt = b2.decode('utf-8', 'replace')
        if not re.search(TJRE, tt): out.append(('百度统计', '%s 缺统计代码' % unquote(uu)[:80]))
        if '<h1' not in tt: out.append(('线上页面', '%s 缺 H1' % unquote(uu)[:80]))
    # 静态资源/视频抽查
    refs = re.findall(r'(?:src|href)="(/(?:style|app)\.[0-9a-f]+\.(?:css|js))"', t)
    for ref in refs[:2]:
        if get(base + ref, n=2000)[0] != 200: out.append(('线上资源', ref + ' 不可访问'))
    mp4 = []
    if x['type'] == 'video':
        det = next((u for u in locs if re.search(r'/video/[^/]+/$', u)), None)
        if det: mp4 = re.findall(r'(/[^"\'\s]+\.mp4)', get('https://' + host + det[det.find('/', 8):])[1].decode('utf-8', 'replace'))
        if not mp4: out.append(('线上视频', '详情页未发现 mp4'))
    for m in mp4[:1]:
        if get(base + m, rng='bytes=0-99', n=200)[0] not in (200, 206): out.append(('线上视频', m + ' Range 失败'))
    rc, rb, _ = get(base + '/robots.txt')
    if rc != 200 or 'Sitemap:' not in rb.decode('utf-8', 'replace'): out.append(('robots', 'robots.txt 异常 %s' % rc))
    if get(base + '/not-exist-scan-xyz', n=500)[0] != 404: out.append(('线上页面', '随机路径不是404'))
    if x['prefix'] == 'www':
        c3, _, hd = get('https://' + x['root'] + '/', follow=False, n=100)
        if not (c3 == 301 and (hd.get('Location') or '').startswith('https://' + host)): out.append(('根域301', '根域 https 状态 %s -> %s' % (c3, hd.get('Location'))))
        c4, _, hd4 = get('http://' + x['root'] + '/', follow=False, n=100)
        if not (c4 in (301, 302) and 'https://' in (hd4.get('Location') or '')): out.append(('根域301', '根域 http 状态 %s' % c4))
    c5, _, hd5 = get('http://' + host + '/', follow=False, n=100)
    if c5 not in (301, 302, 200): out.append(('http', 'http 访问状态 %s' % c5))
    return k, out, npages

print('[3/6] 线上抓取%s…' % ('(抽样)' if a.skip_crawl else '(逐页)'), flush=True)
total_pages = 0; t0 = time.time(); done = 0
with cf.ThreadPoolExecutor(24) as ex:
    for k, out, n in ex.map(live, sites):
        total_pages += n; done += 1
        for cat, msg in out: bad(cat, k, msg)
        if done % 30 == 0: print('   %d/%d 站, %d 页, %.0fs' % (done, len(sites), total_pages, time.time() - t0), flush=True)

# ---------- 4. IndexNow 密钥文件 ----------
print('[4/6] IndexNow…', flush=True)
for x in sites:
    kf = os.path.join(BATCH_ROOT, 'batch_' + x['batch'], 'indexnow_keys.json')
    k = x['batch'] + '/' + x['key']
    if not os.path.exists(kf): bad('IndexNow', k, '该批次未做 IndexNow'); continue
    keys = json.load(open(kf, encoding='utf-8'))
    if x['domain'] not in keys: bad('IndexNow', k, '无密钥'); continue
    key = keys[x['domain']]; c, b, _ = get('https://%s/%s.txt' % (x['domain'], key), n=200)
    if c != 200 or b.decode('utf-8', 'ignore').strip() != key: bad('IndexNow', k, '密钥文件不可访问(%s)' % c)

# ---------- 5. 服务器: 文件卫生 + 蜘蛛池 ----------
print('[5/6] 服务器目录与蜘蛛池…', flush=True)
lines = ''.join('%s %s\n' % (x['root'] if x['prefix'] == 'www' else x['domain'], x['batch'] + '/' + x['key']) for x in sites)
remote = r'''while read d k; do P=/www/wwwroot/$d; if [ ! -d "$P" ]; then echo "$k MISSING"; continue; fi
n=$(find $P -type f -not -path "$P/.well-known/*" | wc -l); ph=$(find $P -type f \( -name "*.php" -o -name "*.sql" -o -name "*.bak" -o -name "*.zip" \) | wc -l)
idx=$(test -f $P/index.html && echo 1 || echo 0); own=$(stat -c %U $P)
echo "$k $n $ph $idx $own"; done'''
r = subprocess.run(['ssh', '-p', SSH_PORT, '-o', 'StrictHostKeyChecking=no', 'root@' + SERVER_IP, remote], input=lines.encode(), capture_output=True)
srv = {}
for ln in r.stdout.decode().splitlines():
    p = ln.split()
    if len(p) >= 2: srv[p[0]] = p[1:]
for x in sites:
    k = x['batch'] + '/' + x['key']; v = srv.get(k)
    if not v: bad('服务器目录', k, '无返回'); continue
    if v[0] == 'MISSING': bad('服务器目录', k, '目录不存在'); continue
    n, ph, idx, own = int(v[0]), int(v[1]), v[2], v[3]
    b = os.path.join(x['sd'], 'build'); ln_ = sum(len(fs) for _, _, fs in os.walk(b))
    if idx != '1': bad('服务器目录', k, '缺 index.html')
    if ph: bad('服务器目录', k, '残留 %d 个 php/sql/bak/zip 文件' % ph)
    if abs(n - ln_) > 2: bad('服务器目录', k, '服务器文件数 %d 与本地 %d 不一致' % (n, ln_))
# 蜘蛛池: 上传只读脚本检查
SP = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'spider_pool_add.py')
subprocess.run(['scp', '-P', SSH_PORT, '-o', 'StrictHostKeyChecking=no', SP, 'root@%s:/tmp/' % SERVER_IP], capture_output=True)
urls = ''.join('https://%s/\n' % x['domain'] for x in sites)
rp = subprocess.run(['ssh', '-p', SSH_PORT, '-o', 'StrictHostKeyChecking=no', 'root@' + SERVER_IP, 'python3 /tmp/spider_pool_add.py; rm -f /tmp/spider_pool_add.py'], input=urls.encode(), capture_output=True)
txt = rp.stdout.decode('utf-8', 'replace')
m = re.search(r'待追加 (\d+) / 提供 (\d+)', txt)
pool_info = txt.strip().splitlines()[0] if txt.strip() else '无输出'
if not m: bad('蜘蛛池', '全局', '读取失败: ' + txt[:100])
elif int(m.group(1)) > 0: bad('蜘蛛池', '全局', '%s 个站不在蜘蛛池目标清单里' % m.group(1))

# ---------- 6. nginx ----------
print('[6/6] nginx 配置…', flush=True)
rn = subprocess.run(['ssh', '-p', SSH_PORT, '-o', 'StrictHostKeyChecking=no', 'root@' + SERVER_IP, 'nginx -t 2>&1 | tail -2'], capture_output=True)
nginx_ok = b'successful' in rn.stdout
if not nginx_ok: bad('nginx', '全局', rn.stdout.decode()[-200:])

# ---------- 汇总 ----------
stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M')
rep = os.path.join(BATCH_ROOT, 'scan_report_%s.json' % stamp)
json.dump(dict(batches=batches, sites=len(sites), pages_crawled=total_pages, pool=pool_info, nginx_ok=nginx_ok,
               templates_reused={'%s_%03d' % k: v for k, v in tpl_use.items() if v > 1}, issues=issues), open(rep, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\n===== 扫描汇总 =====')
print('站点 %d | 抓取线上页面 %d | nginx -t %s | %s' % (len(sites), total_pages, '通过' if nginx_ok else '失败', pool_info))
if not issues: print('没有发现问题')
for cat in sorted(issues, key=lambda c: -len(issues[c])):
    print('%-14s %4d 项' % (cat, len(issues[cat])))
    for m_ in issues[cat][:3]: print('     ', m_[:160])
print('明细: ' + rep)
