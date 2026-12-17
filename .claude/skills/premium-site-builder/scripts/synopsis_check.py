# -*- coding: utf-8 -*-
"""Check hand-written per-work copy (建站批量/synopsis/out/<domain>.json) before it is merged into a build.

File format: {"<work id>": {"summary": "...", "body": "...", "hl": ["...", "..."], "tip": "...", "beats": ["..."]}}
(beats only for works that have episodes/chapters; the brief says how many).

Checks per work: summary 20–60 Chinese chars and contains 《title》; body >= 380 Chinese chars in 3–7 paragraphs;
hl = 2 sentences, 30–110 chars together; tip 15–60 chars; beats count matches; no banned wording (leaks, false
claims, stale tropes, clickbait, comic sites using film words).
Duplication: no run of --run (10) identical Chinese characters shared by two different works, across every file in
the out directory (so same-site and cross-site), after removing all work titles, site names and channel names.

  python synopsis_check.py --briefs 建站批量/synopsis/briefs --out 建站批量/synopsis/out [--only a.cn,b.cn] [--list 40]
Exit 1 on any problem.
"""
import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sitekit import copy as C  # noqa: E402

HAN = re.compile(r'[一-鿿]')
CLICKBAIT = re.compile(r'震惊|疯传|太绝了|炸裂|塌房|惊呆|速看|必看|不看后悔|高清无删减|无删减')
PLACEHOLDER = re.compile(r'lorem|演示|占位|测试数据', re.I)  # check_site.py rejects these words anywhere on a page
FILM_WORDS = re.compile(r'镜头|配乐|演员|观众|播放|片中|片尾|全片|剪辑|拍摄|拍得|机位|影片|短片')
VAGUE_TIME = re.compile(r'\d+\s*分钟|十分钟|半小时|一小时|两小时|九十分钟')


def han(s):
    return len(HAN.findall(s or ''))


def load_briefs(d):
    out = {}
    for f in sorted(Path(d).glob('batch*.json')):
        for s in json.loads(f.read_text(encoding='utf-8')):
            out[s['domain']] = s
    return out


def norm(t, words):
    for w in words:
        t = t.replace(w, '#')
    return ''.join(HAN.findall(t.replace('#', '〇'))).replace('〇', '#')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--briefs', default='建站批量/synopsis/briefs')
    ap.add_argument('--out', default='建站批量/synopsis/out')
    ap.add_argument('--only', help='report problems only for these domains (duplication is still checked against all files)')
    ap.add_argument('--run', type=int, default=10)
    ap.add_argument('--list', type=int, default=60)
    opt = ap.parse_args()
    briefs = load_briefs(opt.briefs)
    only = set(opt.only.split(',')) if opt.only else None
    probs, texts = [], {}
    words = set()
    for s in briefs.values():
        words.add(s['name'])
        for w in s['works']:
            words.add(w['title'])
            words.add(w['channel'])
    words = sorted((w for w in words if len(w) >= 2), key=len, reverse=True)
    for f in sorted(Path(opt.out).glob('*.json')):
        dom = f.stem
        s = briefs.get(dom)
        if not s:
            probs.append((dom, '-', '没有对应的 brief'))
            continue
        try:
            data = json.loads(f.read_text(encoding='utf-8'))
        except Exception as e:
            probs.append((dom, '-', 'JSON 解析失败: %s' % e))
            continue
        for w in s['works']:
            it = data.get(w['id'])
            P = lambda m: probs.append((dom, w['id'], m))
            if not it:
                P('缺少这部作品')
                continue
            sm, body, hl, tip = it.get('summary', ''), it.get('body', ''), it.get('hl') or [], it.get('tip', '')
            if not 20 <= han(sm) <= 60:
                P('summary 汉字数 %d（要 20–60）' % han(sm))
            if '《%s》' % w['title'] not in sm:
                P('summary 里没有《%s》' % w['title'])
            if han(body) < 380:
                P('body 汉字数 %d（要 ≥380）' % han(body))
            n = len([p for p in body.split('\n\n') if p.strip()])
            if not 3 <= n <= 7:
                P('body 段落数 %d（要 3–7，用空行分段）' % n)
            if len(hl) != 2 or not 30 <= han(''.join(hl)) <= 110:
                P('hl 要 2 句、合计 30–110 汉字（现在 %d 句 %d 字）' % (len(hl), han(''.join(hl))))
            if not 15 <= han(tip) <= 60:
                P('tip 汉字数 %d（要 15–60）' % han(tip))
            need = w.get('episodes') or w.get('chapters') or 0
            beats = it.get('beats') or []
            if len(beats) != need:
                P('beats 要 %d 条，现在 %d 条' % (need, len(beats)))
            for b in beats:
                if not 12 <= han(b) <= 50:
                    P('beats 每条 12–50 汉字：%s' % b[:20])
            alltext = '\n'.join([sm, body, tip] + list(hl) + list(beats))
            for rx, why in ((C.LEAK_RE, '穿帮/助手口吻'), (C.FALSE_CLAIMS_RE, '不实宣称'), (C.STALE_RE, '旧梗'), (CLICKBAIT, '标题党/违规词'), (PLACEHOLDER, 'check_site 会当成占位文本'), (C.SUGGESTIVE_RE, '深夜/私密类暧昧词'),
                            (VAGUE_TIME, '不要写时长')):
                m = rx.search(alltext)
                if m:
                    P('%s：「%s」' % (why, m.group(0)))
            if s['type'] == 'comic':
                m = FILM_WORDS.search(alltext)
                if m:
                    P('漫画站不能用影视词：「%s」' % m.group(0))
            for part, t in [('summary', sm), ('body', body), ('tip', tip)] + [('hl', x) for x in hl] + [('beats', x) for x in beats]:
                for sent in re.split(r'(?<=[。！？；])', t):
                    texts.setdefault((dom, w['id']), []).append((part, sent.strip()))
    # duplication across all works in all files
    k = opt.run
    grams = defaultdict(set)
    normed = {}
    for key, sents in texts.items():
        for part, sent in sents:
            n = norm(sent, words)
            normed[(key, sent)] = n
            for i in range(len(n) - k + 1):
                g = n[i:i + k]
                if g.count('#') <= 1:
                    grams[g].add(key)
    dups = 0
    for key, sents in texts.items():
        for part, sent in sents:
            n = normed[(key, sent)]
            other = set()
            for i in range(len(n) - k + 1):
                g = n[i:i + k]
                if g.count('#') <= 1:
                    other |= grams[g] - {key}
            if other:
                dups += 1
                o = sorted(other)[:3]
                probs.append((key[0], key[1], '重复片段（与 %s 共用连续 %d 字以上）：%s' % ('、'.join('%s/%s' % x for x in o), k, sent[:40])))
    shown = [p for p in probs if not only or p[0] in only]
    for p in shown[:opt.list]:
        print('%s %s  %s' % p)
    files = len(list(Path(opt.out).glob('*.json')))
    print('文件 %d / %d 站；问题 %d（其中重复句 %d）%s' % (files, len(briefs), len(shown), dups, '' if len(shown) <= opt.list else '，只列前 %d 条' % opt.list))
    sys.exit(1 if shown else 0)


if __name__ == '__main__':
    main()
