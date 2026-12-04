# -*- coding: utf-8 -*-
"""按 plan.json 为每个站从素材池随机抽图(同站内CLIP相似度去重, 优先用得少的图), 生成封面/分集图/章节页jpg和联系表。
视频/分集mp4由 render_media.py 另行生成。
用法: python pick_assets.py --batch 01 [--only key1,key2]"""
import argparse, json, os, sys, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *
import imgtools as T

ap = argparse.ArgumentParser()
ap.add_argument('--batch', required=True)
ap.add_argument('--only')
ap.add_argument('--mix', action='store_true', help='视频站混合抽图(风光/影视夜景人像/写真按站轮换配比)')
a = ap.parse_args()
bdir = os.path.join(BATCH_ROOT, 'batch_' + a.batch)
plan = json.load(open(os.path.join(bdir, 'plan.json'), encoding='utf-8'))
if a.only: plan = [x for x in plan if x['key'] in a.only.split(',')]

SAFE_BEAUTY = [0, 1, 3, 5, 6, 7, 11, 14, 15, 19, 20, 21, 23, 27, 31, 32, 33, 34, 35, 37, 38, 40, 43]
BLOCK = set(json.load(open(os.path.join(POOL, 'block_images.json'), encoding='utf-8')))
USAGE_F = os.path.join(STATE, 'image_usage.json')
usage = json.load(open(USAGE_F, encoding='utf-8')) if os.path.exists(USAGE_F) else {}
batch_use = {}  # 本次运行内各图已用次数: 本批没用过的图优先, 再看历史次数


def load(kind):
    E = np.load(os.path.join(POOL, 'emb_%s.npy' % kind))
    F = json.load(open(os.path.join(POOL, 'emb_%s.json' % kind), encoding='utf-8'))
    ok = [i for i in range(len(F)) if os.path.basename(F[i]) not in BLOCK]
    if kind == 'beauty':
        cl = json.load(open(os.path.join(POOL, 'beauty_clusters.json')))
        ok = [i for i in ok if cl[i] in SAFE_BEAUTY]
    return E, F, ok


POOLS = {k: load(k) for k in ['land', 'cinema', 'beauty', 'manga', 'book', 'cafe']}
rnd = random.SystemRandom()


def combine(kinds):
    E = np.concatenate([POOLS[k][0][POOLS[k][2]] for k in kinds])
    F = [POOLS[k][1][i] for k in kinds for i in POOLS[k][2]]
    return E, F


def select(E, F, n_cover, n_all, tc, to):
    order = list(range(len(F)))
    rnd.shuffle(order)
    order.sort(key=lambda i: (batch_use.get(os.path.basename(F[i]), 0), usage.get(os.path.basename(F[i]), 0)))
    for relax in [0, .02, .04, .06, .08, .10, .12]:
        ch = []; thr = []
        for i in order:
            if len(ch) == n_all: break
            lim = tc + relax if len(ch) < n_cover else to + relax
            if ch:
                s = E[ch] @ E[i]
                tt = np.array(thr)
                # 与封面比较用封面阈值, 其它用普通阈值
                bad = np.where(np.arange(len(ch)) < n_cover, s >= tc + relax, s >= to + relax)
                if bad.any(): continue
            ch.append(i); thr.append(lim)
        if len(ch) == n_all:
            M = E[ch] @ E[ch].T; np.fill_diagonal(M, 0)
            return ch, relax, float(M.max())
    raise SystemExit('素材不足, 无法选出 %d 张' % n_all)


def run(x):
    tp = x['type']; key = x['key']
    out = os.path.join(bdir, 'sites', key)
    if os.path.exists(os.path.join(out, 'ids.json')):
        print(key, '已存在, 跳过'); return
    if tp == 'video' and a.mix:
        # (风光, 影视夜景人像, 写真, 书店, 咖啡馆) 各站轮换配比, 合计20
        MIXES = [(10, 3, 2, 3, 2), (8, 4, 2, 3, 3), (9, 3, 3, 2, 3), (6, 2, 2, 5, 5), (12, 2, 1, 3, 2), (7, 3, 2, 4, 4),
                 (8, 2, 2, 4, 4), (5, 2, 1, 6, 6), (10, 2, 2, 3, 3), (4, 3, 1, 6, 6), (9, 4, 2, 3, 2), (6, 4, 3, 4, 3),
                 (11, 2, 1, 3, 3), (7, 2, 3, 4, 4), (3, 2, 1, 7, 7), (8, 5, 2, 3, 2)]
        mix = MIXES[(abs(hash(key)) + rnd.randrange(len(MIXES))) % len(MIXES)]
        files = []
        for kd, nk in zip(['land', 'cinema', 'beauty', 'book', 'cafe'], mix):
            if nk <= 0: continue
            E1, F1 = combine([kd]); c1, _, _ = select(E1, F1, 0, nk, .78, .78); files += [F1[i] for i in c1]
        rnd.shuffle(files)
        kinds = ['mix%s' % '-'.join(map(str, mix))]; relax = 0; mx = 0.0
        E = None
    elif tp == 'comic' and a.mix:
        # 漫画站混合: 封面+约75%页为漫画图, 其余约25%为风光/影视/书店/咖啡馆图(用户允许), 其它图只放在页里, 封面全部漫画
        Em, Fm = combine(['manga']); cm, _, _ = select(Em, Fm, 20, 20 + 195, .80, .84)
        covers_f = [Fm[i] for i in cm[:20]]; pages_m = [Fm[i] for i in cm[20:]]
        others = []
        for kd, nk in zip(['land', 'cinema', 'book', 'cafe'], [17, 16, 16, 16]):
            E1, F1 = combine([kd]); c1, _, _ = select(E1, F1, 0, nk, .78, .78); others += [F1[i] for i in c1]
        pg = pages_m + others; rnd.shuffle(pg)
        files = covers_f + pg
        kinds = ['manga+land/cinema/book/cafe']; relax = 0; mx = 0.0; E = None
    elif tp == 'video':
        kinds = [rnd.choices(['land', 'cinema'], [.75, .25])[0]]; n_all = 20; tc = to = .78
    elif tp == 'drama':
        kinds = ['cinema', 'beauty']; n_all = 100; tc, to = .76, .80
    else:
        kinds = ['manga']; n_all = 260; tc, to = .80, .84
    if not (a.mix and tp in ('video', 'comic')):
        E, F = combine(kinds)
        ch, relax, mx = select(E, F, 20, n_all, tc, to)
        files = [F[i] for i in ch]
    for f in files:
        usage[os.path.basename(f)] = usage.get(os.path.basename(f), 0) + 1; batch_use[os.path.basename(f)] = batch_use.get(os.path.basename(f), 0) + 1
    ids = ['%s%02d' % (tp[0], i + 1) for i in range(20)]
    A = os.path.join(out, 'assets'); os.makedirs(A, exist_ok=True)
    for i, iid in enumerate(ids): T.save_jpg(files[i], os.path.join(A, 'covers', iid + '.jpg'))
    rest = files[20:]
    if tp == 'drama':
        for i, iid in enumerate(ids):
            for e in range(4): T.save_jpg(rest[i * 4 + e], os.path.join(A, 'eps', '_%s_%d.jpg' % (iid, e + 1)))
    if tp == 'comic':
        for i, iid in enumerate(ids):
            for c in range(4):
                for p in range(3): T.save_jpg(rest[i * 12 + c * 3 + p], os.path.join(A, 'pages', '%s_%d_%d.jpg' % (iid, c + 1, p + 1)), maxside=1000, q=82)
    B = os.path.join(out, 'brief'); os.makedirs(B, exist_ok=True)
    T.sheet([(iid, os.path.join(A, 'covers', iid + '.jpg')) for iid in ids], os.path.join(B, 'covers.png'), 5, 240, 180 if tp == 'video' else 320)
    if tp == 'drama':
        for part in range(2):
            rows = []
            for iid in ids[part * 10:(part + 1) * 10]:
                rows.append((iid + ' cover', os.path.join(A, 'covers', iid + '.jpg')))
                for e in range(4): rows.append(('%s ep%d' % (iid, e + 1), os.path.join(A, 'eps', '_%s_%d.jpg' % (iid, e + 1))))
            T.sheet(rows, os.path.join(B, 'episodes_%d.png' % (part + 1)), 5, 200, 267)
    if tp == 'comic':
        for part in range(4):
            rows = []
            for iid in ids[part * 5:(part + 1) * 5]:
                rows.append((iid + ' cover', os.path.join(A, 'covers', iid + '.jpg')))
                for c in range(4):
                    for p in range(3): rows.append(('%s c%dp%d' % (iid, c + 1, p + 1), os.path.join(A, 'pages', '%s_%d_%d.jpg' % (iid, c + 1, p + 1))))
            T.sheet(rows, os.path.join(B, 'pages_%d.png' % (part + 1)), 13, 110, 147)
    json.dump(dict(kinds=kinds, relax=relax, max_sim=round(mx, 3), files=[os.path.basename(f) for f in files]), open(os.path.join(out, 'picks.json'), 'w'), ensure_ascii=False)
    json.dump(ids, open(os.path.join(out, 'ids.json'), 'w'))
    print(key, tp, kinds, '放宽+%.2f' % relax, '站内最大相似 %.3f' % mx, flush=True)


for x in plan: run(x)
os.makedirs(STATE, exist_ok=True)
json.dump(usage, open(USAGE_F, 'w', encoding='utf-8'), ensure_ascii=False)
