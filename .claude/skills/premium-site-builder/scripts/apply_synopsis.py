# -*- coding: utf-8 -*-
"""Merge hand-written per-work copy into site content.json files (no works added or removed, titles/media untouched).

Source: <out>/<domain>.json written per work (format and rules: synopsis_check.py, which must pass first).
Writes into each matching content file: summary, body, hl, tip, and episodes[i].text / chapters[i].text from beats.
A content file is matched by its "domain" field (www. stripped). Each file gets one .bak_handwritten backup
(the first time only). Run after `prep45.py content` (which regenerates bank copy) and before `prep45.py build`.

  python apply_synopsis.py --out 建站批量/synopsis/out --content 建站批量/batch_NN/content/*.json [more files] [--check]
--check: report which works would change / are missing, write nothing. Exit 1 when a work has no copy.
"""
import argparse
import glob
import json
import shutil
import sys
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='建站批量/synopsis/out')
    ap.add_argument('--content', nargs='+', required=True)
    ap.add_argument('--check', action='store_true')
    opt = ap.parse_args()
    files = [Path(x) for pat in opt.content for x in (glob.glob(pat) or [pat])]
    missing, done = [], 0
    for f in files:
        ct = json.loads(f.read_text(encoding='utf-8'))
        dom = ct['domain'].replace('www.', '')
        src = Path(opt.out) / (dom + '.json')
        if not src.exists():
            missing.append('%s（没有文案文件）' % dom)
            continue
        cp = json.loads(src.read_text(encoding='utf-8'))
        n = 0
        for ch in ct['channels']:
            for it in ch['items']:
                w = cp.get(it['id'])
                if not w:
                    missing.append('%s/%s' % (dom, it['id']))
                    continue
                it['summary'], it['body'], it['hl'], it['tip'] = w['summary'].strip(), w['body'].strip(), [x.strip() for x in w['hl']], w['tip'].strip()
                subs = it.get('episodes') or it.get('chapters') or []
                beats = w.get('beats') or []
                if subs and len(beats) != len(subs):
                    missing.append('%s/%s（分集/章节条数 %d ≠ %d）' % (dom, it['id'], len(beats), len(subs)))
                for e, b in zip(subs, beats):
                    e['text'] = b.strip()
                n += 1
        if not opt.check:
            bak = f.with_name(f.name + '.bak_handwritten')
            if not bak.exists():
                shutil.copy2(f, bak)
            f.write_text(json.dumps(ct, ensure_ascii=False, indent=1), encoding='utf-8', newline='\n')
        done += n
        print('%s %-18s %d 部' % ('检查' if opt.check else '写入', dom, n))
    for m in missing:
        print('缺少：' + m)
    print('合计 %d 部；缺少 %d' % (done, len(missing)))
    sys.exit(1 if missing else 0)


if __name__ == '__main__':
    main()
