# -*- coding: utf-8 -*-
"""批内审计: content.json 与 plan 是否一致、标题/正文是否跨站重复、build 是否与 content 同步。用法: python audit_batch.py --batch 01"""
import argparse, json, os, sys, collections, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *

ap = argparse.ArgumentParser()
ap.add_argument('--batch', required=True)
a = ap.parse_args()
bdir = os.path.join(BATCH_ROOT, 'batch_' + a.batch)
plan = json.load(open(os.path.join(bdir, 'plan.json'), encoding='utf-8'))
titles = collections.defaultdict(list); bodies = collections.defaultdict(list); chans = collections.defaultdict(list)
bad = []; ready = []
for x in plan:
    sd = os.path.join(bdir, 'sites', x['key']); cf = os.path.join(sd, 'content.json')
    if not os.path.exists(cf): continue
    c = json.load(open(cf, encoding='utf-8'))
    if c.get('line') != x['line'] or c.get('domain') != x['domain']:
        bad.append((x['key'], 'line/domain 与 plan 不一致: %s / %s' % (c.get('line'), c.get('domain')))); continue
    ids = json.load(open(os.path.join(sd, 'ids.json')))
    got = [it['id'] for ch in c['channels'] for it in ch['items']]
    if sorted(got) != sorted(ids): bad.append((x['key'], 'id 集合与素材不一致'))
    import re as _re
    ends = collections.Counter(); starts = collections.Counter()
    for ch in c['channels']:
        for it in ch['items']:
            b = _re.sub(r'[“”"《》「」『』]|[A-Za-z0-9]', '', it['body'].strip()); ends[b[-10:]] += 1; starts[b[:8]] += 1
    if ends.most_common(1)[0][1] >= 6: bad.append((x['key'], '结尾句式雷同: %s x%d' % ends.most_common(1)[0]))
    if starts.most_common(1)[0][1] >= 6: bad.append((x['key'], '开头句式雷同: %s x%d' % starts.most_common(1)[0]))
    for ch in c['channels']:
        chans[ch['name']].append(x['key'])
        for it in ch['items']:
            titles[it['title']].append(x['key']); bodies[hashlib.md5(it['body'][:60].encode()).hexdigest()].append(x['key'])
    bp = os.path.join(sd, 'build', 'index.html')
    if os.path.exists(bp) and os.path.getmtime(bp) < os.path.getmtime(cf): bad.append((x['key'], 'build 比 content.json 旧, 需重建'))
    ready.append(x['key'])
for t, ks in titles.items():
    if len(set(ks)) > 1: bad.append(('标题跨站重复', t + ' ' + ','.join(sorted(set(ks)))))
for h, ks in bodies.items():
    if len(set(ks)) > 1: bad.append(('正文开头跨站重复', ','.join(sorted(set(ks)))))
print('已有 content 的站 %d 个' % len(ready))
for b in bad: print(' !', b)
print('频道名重复(跨站)前10:', [(n, len(set(k))) for n, k in sorted(chans.items(), key=lambda z: -len(set(z[1])))[:10] if len(set(k)) > 1])
