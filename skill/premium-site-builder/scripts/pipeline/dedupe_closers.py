# -*- coding: utf-8 -*-
"""去掉同一站内重复使用的"固定收尾句"(每篇正文最后一句相同/雷同, 违反"不套固定句式")。
规则: 同站内 ≥5 篇的结尾10字(去掉引号/字母数字后)相同 -> 删除这些篇的最后一句; 删后汉字数需 ≥ 305, 否则保留。
用法: python dedupe_closers.py --batch 02 [--apply]   (不加 --apply 只统计; 改完需 rebuild_batch.py 重建)"""
import argparse, collections, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *

ap = argparse.ArgumentParser()
ap.add_argument('--batch', required=True)
ap.add_argument('--apply', action='store_true')
a = ap.parse_args()
bdir = os.path.join(BATCH_ROOT, 'batch_' + a.batch)
plan = json.load(open(os.path.join(bdir, 'plan.json'), encoding='utf-8'))
MASK = re.compile(r'[“”"《》「」『』]|[A-Za-z0-9]')
han = lambda s: len(re.findall(r'[一-鿿]', s))
END = '。！？!?'
touched = 0; sites = 0
for x in plan:
    cf = os.path.join(bdir, 'sites', x['key'], 'content.json')
    if not os.path.exists(cf): continue
    c = json.load(open(cf, encoding='utf-8'))
    items = [it for ch in c['channels'] for it in ch['items']]
    key = lambda it: MASK.sub('', it['body'].strip())[-10:]
    cnt = collections.Counter(key(it) for it in items)
    bad = {k for k, n in cnt.items() if n >= 5}
    if not bad: continue
    changed = 0
    for it in items:
        if key(it) not in bad: continue
        body = it['body'].rstrip()
        pos = max(body.rfind(ch, 0, len(body) - 1) for ch in END)
        if pos < 0: continue
        new = body[:pos + 1].rstrip()
        if han(new) < 305: continue
        it['body'] = new; changed += 1
    if changed:
        sites += 1; touched += changed
        if a.apply: json.dump(c, open(cf, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('%s: %d 站 / %d 篇%s' % ('已修改' if a.apply else '待修改', sites, touched, '' if a.apply else ' (加 --apply 写入)'))
