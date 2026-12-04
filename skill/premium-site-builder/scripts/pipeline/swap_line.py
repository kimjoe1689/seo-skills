# -*- coding: utf-8 -*-
"""给已建站点换一行关键词(原行重复使用时): 取该类型词库游标的下一行, 同步改 content.json / plan.json / 台账。
用法: python swap_line.py --batch 01 --key hk_archsor_cn   (之后需 rebuild_batch.py --only + 重新部署)"""
import argparse, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *

ap = argparse.ArgumentParser()
ap.add_argument('--batch', required=True)
ap.add_argument('--key', required=True)
a = ap.parse_args()
bdir = os.path.join(BATCH_ROOT, 'batch_' + a.batch)
pf = os.path.join(bdir, 'plan.json')
plan = json.load(open(pf, encoding='utf-8'))
x = next(p for p in plan if p['key'] == a.key)
tp = x['type']
led = load_ledger()
seq, nbase = line_sequence(tp)
cur_key = {'video': 'video_cursor', 'comic': 'comic_cursor', 'drama': 'drama_cursor'}[tp]
all_lines = {p['line'] for b in os.listdir(BATCH_ROOT) if b.startswith('batch_') and os.path.exists(os.path.join(BATCH_ROOT, b, 'plan.json')) for p in json.load(open(os.path.join(BATCH_ROOT, b, 'plan.json'), encoding='utf-8'))}
new = None
while led[cur_key] < len(seq):
    cand = seq[led[cur_key]]; led[cur_key] += 1
    if cand not in all_lines: new = cand; new_no = led[cur_key]; break
if not new: sys.exit('词库用尽')
old = x['line']
F = lambda s: [f.strip() for f in re.split(r'[|,，]\s*', s) if f.strip()]
fo, fn = F(old), F(new)
cf = os.path.join(bdir, 'sites', a.key, 'content.json')
c = json.load(open(cf, encoding='utf-8'))


def rep(s):
    s = s.replace(old, '、'.join(fn))
    for i, f in enumerate(fo):
        s = s.replace(f, fn[min(i, len(fn) - 1)])
    return s


def walk(o):
    if isinstance(o, str): return rep(o)
    if isinstance(o, list): return [walk(v) for v in o]
    if isinstance(o, dict): return {k: (v if k in ('cover', 'media', 'pages', 'id', 'slug') else walk(v)) for k, v in o.items()}
    return o


c = walk(c)
c['line'] = new; c['name'] = fn[0]
c['desc'] = new + '，' + c['desc'].split('，', 1)[-1].replace(new, '、'.join(fn))
for ch in c['channels']:
    for it in ch['items']:
        tags = [t for t in it['tags'] if t not in fn and t not in fo and '|' not in t]
        it['tags'] = fn + [t for t in tags if t not in fn]
json.dump(c, open(cf, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
x['line'] = new; x['line_no'] = new_no; x['line_is_azu'] = (new_no - 1) >= nbase
json.dump(plan, open(pf, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for al in led['allocated']:
    if al['key'] == a.key and al.get('batch', a.batch) == a.batch: al['line'] = new; al['line_no'] = new_no
led.setdefault('line_swaps', []).append(dict(batch=a.batch, key=a.key, old=old, new=new))
save_ledger(led)
print('%s/%s: %s -> %s' % (a.batch, a.key, old, new))
