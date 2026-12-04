# -*- coding: utf-8 -*-
"""生成视频站封面短片(1280x720, 10秒)和短剧分集短片(720x960, 10秒)。已存在的跳过。
用法: python render_media.py --batch 01 [--workers 3]"""
import argparse, json, os, sys, random, time
import concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *
import imgtools as T


def job(t):
    src, dst, w, h, seed = t
    if os.path.exists(dst) and os.path.getsize(dst) > 1000: return 0
    T.clip(src, dst, w, h, 10, pan=random.Random(seed).choice([-60, 60, 0]) if w > h else random.Random(seed).choice([-40, 40, 0]))
    return 1


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--batch', required=True)
    ap.add_argument('--workers', type=int, default=3)
    ap.add_argument('--only')
    a = ap.parse_args()
    bdir = os.path.join(BATCH_ROOT, 'batch_' + a.batch)
    plan = json.load(open(os.path.join(bdir, 'plan.json'), encoding='utf-8'))
    if a.only: plan = [x for x in plan if x['key'] in a.only.split(',')]
    tasks = []
    for x in plan:
        A = os.path.join(bdir, 'sites', x['key'], 'assets')
        ids = json.load(open(os.path.join(bdir, 'sites', x['key'], 'ids.json')))
        if x['type'] == 'video':
            for iid in ids: tasks.append((os.path.join(A, 'covers', iid + '.jpg'), os.path.join(A, 'videos', iid + '.mp4'), 1280, 720, x['key'] + iid))
        if x['type'] == 'drama':
            for iid in ids:
                for e in range(1, 5): tasks.append((os.path.join(A, 'eps', '_%s_%d.jpg' % (iid, e)), os.path.join(A, 'eps', '%s_%d.mp4' % (iid, e)), 720, 960, x['key'] + iid + str(e)))
    t0 = time.time(); done = 0
    with cf.ProcessPoolExecutor(a.workers) as ex:
        for r in ex.map(job, tasks, chunksize=4):
            done += 1
            if done % 100 == 0: print('%d/%d  %.0fs' % (done, len(tasks), time.time() - t0), flush=True)
    print('完成', len(tasks), '个 | %.0fs' % (time.time() - t0))
