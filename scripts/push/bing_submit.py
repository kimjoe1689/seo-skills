# -*- coding: utf-8 -*-
"""必应站长批量: 加站 -> 写验证文件 BingSiteAuth.xml 到站根 -> 验证 -> 提交 sitemap。在网站服务器上跑。
用法: python3 bing_submit.py sites.txt        (sites.txt 每行一个根域名, 如 example.cn)
配置: 同目录或 SEO_CONFIG 指向的 config.json 里 bing.api_keys(可多个账号), bing.bind_ips(可选, 每账号一个出口IP), site_root(默认 /www/wwwroot/<根域>)
限流规则(实测): 单进程; 同一账号两次调用间隔>=120秒; ThrottleUser(ErrorCode 4) 停30分钟; ThrottleIP(17) 停5分钟。状态写 bing_state.json, 可断点续跑。"""
import json, os, sys, time, http.client
_CFG_PATH = os.environ.get('SEO_CONFIG') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'config.json')
CFG = json.load(open(_CFG_PATH, encoding='utf-8'))
KEYS = (CFG.get('bing') or {}).get('api_keys') or []
IPS = (CFG.get('bing') or {}).get('bind_ips') or []
ROOT = (CFG.get('server') or {}).get('site_root', '/www/wwwroot') + '/{root}'
ST = 'bing_state.json'
st = json.load(open(ST)) if os.path.exists(ST) else {}
def log(*a): print(time.strftime('%H:%M:%S'), *a, flush=True)
def call(m, a, body):
    ip = IPS[a % len(IPS)] if IPS else None
    c = http.client.HTTPSConnection('ssl.bing.com', timeout=60, source_address=((ip, 0) if ip else None))
    c.request('POST', '/webmaster/api.svc/json/%s?apikey=%s' % (m, KEYS[a]), body=json.dumps(body).encode(), headers={'Content-Type': 'application/json; charset=utf-8'})
    r = c.getresponse(); t = r.read().decode()
    try: return r.status, json.loads(t or '{}')
    except Exception: return r.status, {}
def get_code(a, url):
    sc, j = call('GetUserSites', a, {})
    for s in (j.get('d') or []) if isinstance(j, dict) else []:
        if s.get('Url', '').rstrip('/') == url.rstrip('/'): return s.get('AuthenticationCode')
roots = [l.strip() for l in open(sys.argv[1], encoding='utf-8') if l.strip()]
for i, r in enumerate(roots): st.setdefault(r, {'acct': i % len(KEYS)})
nxt = {a: 0 for a in range(len(KEYS))}
while True:
    todo = [r for r in roots if not st[r].get('feed')]
    if not todo: break
    did = False
    for r in todo:
        x = st[r]; a = x['acct']
        if time.time() < nxt[a]: continue
        url = 'https://www.%s/' % r
        step = 'AddSite' if not x.get('add') else 'VerifySite' if not x.get('verify') else 'SubmitFeed'
        if step == 'VerifySite':
            code = get_code(a, url)
            if code:
                p = ROOT.format(root=r) + '/BingSiteAuth.xml'
                open(p, 'w').write('<?xml version="1.0"?>\n<users>\n\t<user>%s</user>\n</users>\n' % code)
                os.system('chown www:www "%s" 2>/dev/null; chmod 644 "%s"' % (p, p))
        body = {'siteUrl': url} if step != 'SubmitFeed' else {'siteUrl': url, 'feedUrl': url + 'sitemap.xml'}
        sc, j = call(step, a, body); code = j.get('ErrorCode') if isinstance(j, dict) else None
        did = True; nxt[a] = time.time() + 120
        if sc == 200 and not (step == 'VerifySite' and j.get('d') is not True):
            x[{'AddSite': 'add', 'VerifySite': 'verify', 'SubmitFeed': 'feed'}[step]] = True; x.pop('err', None)
        elif code == 4: nxt[a] = time.time() + 1800; log('账号', a, 'ThrottleUser 停30分钟')
        elif code == 17: nxt[a] = time.time() + 300; log('账号', a, 'ThrottleIP 停5分钟')
        else:
            x['err'] = '%s %s %s' % (step, sc, str(j)[:80]); x['tries'] = x.get('tries', 0) + 1
            if x['tries'] >= 3: x['feed'] = 'FAILED'
        log(r, step, sc, str(j)[:60])
        json.dump(st, open(ST, 'w'), ensure_ascii=False, indent=0)
    if not did: time.sleep(20)
ok = sum(1 for r in roots if st[r].get('feed') is True)
log('完成', ok, '/', len(roots), '失败:', [r for r in roots if st[r].get('feed') == 'FAILED'])
