# -*- coding: utf-8 -*-
"""跨站重复标题处理。
  python retitle.py --batch 01 dump   -> 写 retitle_in.json (需要改名的条目; 每组重复保留第一个站的标题)
  python retitle.py --batch 01 apply  -> 读 retitle_out.json ({"站key/id": "新标题"}) 写回 content.json, 并重建+检查对应站"""
import argparse, collections, json, os, subprocess, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *

ap = argparse.ArgumentParser()
ap.add_argument('--batch', required=True)
ap.add_argument('mode', choices=['dump', 'apply'])
a = ap.parse_args()
bdir = os.path.join(BATCH_ROOT, 'batch_' + a.batch)
plan = json.load(open(os.path.join(bdir, 'plan.json'), encoding='utf-8'))
P = {x['key']: x for x in plan}


def load(k): return json.load(open(os.path.join(bdir, 'sites', k, 'content.json'), encoding='utf-8'))


if a.mode == 'dump':
    seen = collections.defaultdict(list)
    for x in plan:
        c = load(x['key'])
        for ch in c['channels']:
            for it in ch['items']: seen[it['title']].append((x['key'], ch['name'], it))
    prior = set()
    for d in os.listdir(BATCH_ROOT):
        if not d.startswith('batch_') or d == 'batch_' + a.batch: continue
        pp = os.path.join(BATCH_ROOT, d, 'sites')
        if not os.path.isdir(pp): continue
        for s in os.listdir(pp):
            cf = os.path.join(pp, s, 'content.json')
            if os.path.exists(cf):
                for ch in json.load(open(cf, encoding='utf-8'))['channels']:
                    for it in ch['items']: prior.add(it['title'])
    out = []
    for t, lst in seen.items():
        if t not in prior and len({k for k, _, _ in lst}) < 2: continue
        first = None if t in prior else lst[0][0]
        for k, chn, it in lst:
            if k == first: continue
            out.append(dict(key='%s/%s' % (k, it['id']), site=k, id=it['id'], old=t, channel=chn, summary=it['summary'], tags=it['tags']))
    taken = sorted({it['title'] for x in plan for ch in load(x['key'])['channels'] for it in ch['items']} | prior)
    json.dump(out, open(os.path.join(bdir, 'retitle_in.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(taken, open(os.path.join(bdir, 'titles_taken.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print('需要改名', len(out), '条')
else:
    new = json.load(open(os.path.join(bdir, 'retitle_out.json'), encoding='utf-8'))
    taken = set(json.load(open(os.path.join(bdir, 'titles_taken.json'), encoding='utf-8')))
    dup = [v for v in new.values() if v in taken]
    if dup: print('新标题与现有标题冲突:', dup); sys.exit(1)
    if len(set(new.values())) != len(new): print('新标题之间重复'); sys.exit(1)
    by = collections.defaultdict(dict)
    for k, v in new.items():
        s, i = k.split('/'); by[s][i] = v
    for s, m in by.items():
        cf = os.path.join(bdir, 'sites', s, 'content.json'); c = load(s)
        names = [it['title'] for ch in c['channels'] for it in ch['items'] if it['id'] not in m]
        for ch in c['channels']:
            for it in ch['items']:
                if it['id'] in m:
                    if m[it['id']] in names: print('站内重名', s, m[it['id']]); sys.exit(1)
                    it['title'] = m[it['id']]
        json.dump(c, open(cf, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        x = P[s]; sd = os.path.join(bdir, 'sites', s)
        shutil.rmtree(os.path.join(sd, 'build'), ignore_errors=True)
        r = subprocess.run([sys.executable, os.path.join(SCRIPTS, 'build_site.py'), '--content', cf, '--assets', os.path.join(sd, 'assets'), '--type', x['type'], '--template-index', str(x['tpl']), '--out', os.path.join(sd, 'build')], capture_output=True, text=True, encoding='utf-8')
        r2 = subprocess.run([sys.executable, os.path.join(SCRIPTS, 'check_site.py'), '--site', os.path.join(sd, 'build'), '--line', x['line'], '--type', x['type']], capture_output=True, text=True, encoding='utf-8')
        print(s, '重建', r.returncode, '| check', r2.stdout.strip().splitlines()[-1] if r2.stdout.strip() else r2.stderr[-100:])
