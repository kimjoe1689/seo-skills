# -*- coding: utf-8 -*-
"""IndexNow: 每个canonical主机独立随机key -> 密钥文件放站点根目录(UTF-8) -> 校验可访问 -> 提交sitemap里的全部URL。
根域名301到www的不重复提交。结果分开记录: 200 / 202 / 429 / 其它 / 未尝试。
用法: python indexnow.py --batch 01 [--only k1,k2] [--no-submit]"""
import argparse, json, os, re, secrets, subprocess, sys, time, urllib.request, urllib.error
from urllib.parse import unquote
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *

ap = argparse.ArgumentParser()
ap.add_argument('--batch', required=True)
ap.add_argument('--only')
ap.add_argument('--no-submit', action='store_true')
ap.add_argument('--skip-keycheck', action='store_true', help='本机DNS缓存未更新时跳过本机密钥文件校验(索引服务器自行校验)')
a = ap.parse_args()
bdir = os.path.join(BATCH_ROOT, 'batch_' + a.batch)
plan = json.load(open(os.path.join(bdir, 'plan.json'), encoding='utf-8'))
if a.only: plan = [x for x in plan if x['key'] in a.only.split(',')]
kf = os.path.join(bdir, 'indexnow_keys.json')
keys = json.load(open(kf, encoding='utf-8')) if os.path.exists(kf) else {}
for x in plan: keys.setdefault(x['domain'], secrets.token_hex(16))
json.dump(keys, open(kf, 'w', encoding='utf-8'), indent=1)

lines = ''.join('%s %s\n' % (x['root'] if x['prefix'] == 'www' else x['domain'], keys[x['domain']]) for x in plan)
cmd = ('while read d k; do P=/www/wwwroot/$d; [ -d "$P" ] || { echo "无目录 $d"; continue; }; '
       'printf "%s" "$k" > $P/$k.txt; chmod 644 $P/$k.txt; chown $(stat -c %U:%G $P) $P/$k.txt; done; echo keyfiles-ok')
r = subprocess.run(list(SSH) + [cmd], input=lines.encode(), capture_output=True)
print(r.stdout.decode().strip().splitlines()[-1] if r.stdout else r.stderr.decode()[-200:])


def get(url, data=None, headers=None):
    req = urllib.request.Request(url, data=data, headers=headers or {'User-Agent': 'Mozilla/5.0'}, method='POST' if data else 'GET')
    try:
        with urllib.request.urlopen(req, timeout=30) as r: return r.status, r.read(2000)
    except urllib.error.HTTPError as e: return e.code, e.read(300)
    except Exception as e: return 0, str(e).encode()[:200]


time.sleep(3)
res = {}
for x in plan:
    host = x['domain']; key = keys[host]
    c, body = (200, key.encode()) if a.skip_keycheck else get('https://%s/%s.txt' % (host, key))
    ok = c == 200 and body.decode('utf-8', 'ignore').strip() == key
    entry = dict(keyfile=ok)
    if not ok: entry['status'] = 'key文件不可访问(%s)' % c
    elif a.no_submit: entry['status'] = '未提交'
    else:
        sm = open(os.path.join(bdir, 'sites', x['key'], 'build', 'sitemap.xml'), encoding='utf-8').read()
        urls = [unquote(u) if False else u for u in re.findall(r'<loc>([^<]+)</loc>', sm)]
        payload = json.dumps(dict(host=host, key=key, keyLocation='https://%s/%s.txt' % (host, key), urlList=urls)).encode('utf-8')
        sc, rb = get('https://api.indexnow.org/indexnow', payload, {'Content-Type': 'application/json; charset=utf-8'})
        entry.update(urls=len(urls), http=sc, status={200: '200已接受', 202: '202已接收待验证'}.get(sc, '失败/限流 %s' % sc), body=rb.decode('utf-8', 'ignore')[:120])
        time.sleep(1.5)
    res[host] = entry
    print(host, entry.get('status'), flush=True)
if not a.no_submit: json.dump(res, open(os.path.join(bdir, 'indexnow_result.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
import collections
print(collections.Counter(v.get('status') for v in res.values()))
