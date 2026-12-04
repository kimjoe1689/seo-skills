# -*- coding: utf-8 -*-
"""在66服务器上运行(python3): 把新站追加到蜘蛛池目标清单(幂等, 不删旧目标, 不改开关/比例/引擎)。
用法: python3 spider_pool_add.py [--apply] < urls.txt     (urls.txt 每行一个 https://域名/ )
默认只读(dry), 加 --apply 才写入。密码从服务器 auth.json 读取, 不输出。"""
import json, sys, re, urllib.request, urllib.parse, http.cookiejar

APPLY = '--apply' in sys.argv
BASE = 'http://127.0.0.1:8066'
pw = json.load(open('/www/server/spider-monitor/data/auth.json'))['password']
cj = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))


class NoRedir(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k): return None


op_login = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj), NoRedir)
try:
    op_login.open(urllib.request.Request(BASE + '/login', data=urllib.parse.urlencode({'password': pw}).encode(), method='POST'), timeout=20)
except urllib.error.HTTPError as e:
    if e.code != 302: raise
if not any(c.name == 'sm_auth' for c in cj): sys.exit('登录失败')
state = json.load(op.open(BASE + '/api/pool', timeout=30))
cfg = state['config']; csrf = state.get('csrf')
cur = list(cfg['targets'])
want = [l.strip() for l in sys.stdin.read().splitlines() if l.strip()]
norm = lambda u: u.rstrip('/').lower().replace('http://', 'https://')
have = {norm(t) for t in cur}
new = [u for u in want if norm(u) not in have]
print('现有目标 %d | enabled=%s ratio=%s engines=%s revision=%s' % (len(cur), cfg['enabled'], cfg['ratio'], cfg['engines'], cfg['revision']))
print('现有目标样例:', cur[:3], '...', cur[-2:])
print('待追加 %d / 提供 %d (已存在 %d)' % (len(new), len(want), len(want) - len(new)))
if len(cur) + len(new) > 2000: sys.exit('超过 2000 个目标上限')
if not APPLY: sys.exit(0)
if not new: print('无需追加'); sys.exit(0)
payload = dict(enabled=cfg['enabled'], ratio=cfg['ratio'], engines=cfg['engines'], targets=cur + new, revision=cfg['revision'])
req = urllib.request.Request(BASE + '/api/pool', data=json.dumps(payload).encode(), method='POST', headers={'Content-Type': 'application/json', 'X-CSRF-Token': csrf})
try:
    r = json.load(op.open(req, timeout=60))
    print('写入成功: 目标数 %d, revision %s' % (len(r['config']['targets']), r['config']['revision']))
except urllib.error.HTTPError as e:
    print('写入失败', e.code, e.read()[:200].decode('utf-8', 'replace')); sys.exit(1)
