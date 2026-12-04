# -*- coding: utf-8 -*-
import json, os, re, sys, glob, subprocess, collections
B = '{{WORKDIR}}/建站批量/batch_37/'
HM = '{{BAIDU_TONGJI_ID}}'
plan = json.load(open(B + 'plan.json', encoding='utf-8'))
only = set(sys.argv[1].split(',')) if len(sys.argv) > 1 else None
env = dict(os.environ, PYTHONUTF8='1')
FB = {'ou': r'日韩|国产|古装|日剧|韩剧', 'comic_jk': r'国产|欧美|电影|大片|影院|短片|放映', 'comic': r'电影|大片|影院|短片|放映', 'manju': r'电影|大片|影院|短片|放映', 'vid': r'电影|大片|影院|放映|日剧|韩剧|美剧', 'drama': r'电影|大片|影院|放映', 'hanju': r'国产|欧美|古装|电影|大片|影院|放映|日剧|美剧'}
report = {}
for p in plan:
    k = p['key']
    if only and k not in only: continue
    d = B + 'sites/' + k + '/'; e = []
    f = d + 'content.json'
    if not os.path.exists(f): report[k] = ['未写完(无content.json)']; continue
    c = json.load(open(f, encoding='utf-8'))
    s = 'validate_comic32.py' if p['type'] == 'comic' else 'validate_video32.py'
    r = subprocess.run([sys.executable, B + s, k], capture_output=True, text=True, encoding='utf-8', errors='replace', env=env)
    if r.stdout.strip().split('\n')[0].endswith('FAIL') or 'FAIL' in r.stdout.split('\n')[0]: e.append('校验未过: ' + ' | '.join(r.stdout.strip().split('\n')[1:3]))
    if c.get('home_title') != p['home_title']: e.append('首页标题与确认版不一致')
    if c.get('hm_extra') != HM: e.append('百度统计ID不对')
    if not os.path.isdir(d + 'build'): e.append('未构建')
    else:
        idx = d + 'build/index.html'
        if os.path.exists(idx):
            h = open(idx, encoding='utf-8', errors='ignore').read()
            t = re.search(r'<title>(.*?)</title>', h, re.S)
            if not t or t.group(1).strip() != p['home_title']: e.append('页面<title>与标题不一致')
            if HM not in h: e.append('页面无百度统计ID')
            if 'beb3fa87' in h or '42553e42' in h: e.append('页面含旧统计ID')
    blob = json.dumps(c, ensure_ascii=False); fb = FB.get(p['kind'])
    if fb:
        m = re.search(fb, blob)
        if m: e.append('含品牌限定禁词: ' + m.group())
    if p['type'] == 'video':
        vs = glob.glob(d + 'assets/videos/*.mp4')
        if len(vs) != 20: e.append('短片数量%d≠20' % len(vs))
    # 同站图不重复
    sys.path.insert(0, B); import pool33 as P
    hs = [P.dh(x) for x in glob.glob(d + 'assets/covers/*.jpg') + glob.glob(d + 'assets/pages/*.jpg')]
    dup = sum(1 for i, a in enumerate(hs) for b in hs[:i] if a is not None and b is not None and bin(a ^ b).count('1') <= 3)
    if dup: e.append('站内疑似重复图%d' % dup)
    report[k] = e
bad = {k: v for k, v in report.items() if v}
print('检查%d个站, 有问题%d个' % (len(report), len(bad)))
for k, v in bad.items(): print(' ', k, v)
json.dump(report, open(B + 'selfcheck_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
