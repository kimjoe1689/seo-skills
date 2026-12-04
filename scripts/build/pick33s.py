# -*- coding: utf-8 -*-
import json, os, sys, random, collections, shutil
import numpy as np
sys.path.insert(0, '{{WORKDIR}}/建站批量/batch_37'); sys.path.insert(0, '{{SKILL_DIR}}/scripts/pipeline')
import imgtools as T
from pick32 import feat, kmeans, save_person
from concurrent.futures import ProcessPoolExecutor
B = '{{WORKDIR}}/建站批量/batch_37/'
def fts(L):
    with ProcessPoolExecutor(6) as ex: return np.array(list(ex.map(feat, L, chunksize=8)))
if __name__ == '__main__':
    keys = sys.argv[1].split(','); seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    plan = {x['key']: x for x in json.load(open(B + 'plan.json', encoding='utf-8'))}
    cand = json.load(open(B + 'cand_all.json', encoding='utf-8'))
    film, anime, pers = cand['film'], cand['anime'], cand['person']
    import re as _re
    anime = [x for x in anime if _re.search(r'comic_|manga_', os.path.basename(x)) or '原创动漫图' in x]  # 只用漫画感强的图(用户反馈:写实CG风不像漫画)
    fr = json.load(open(B + 'fresh_all.json', encoding='utf-8')); FR = set(fr['film']) | set(fr['anime']) | set(fr['person'])
    UF = B + 'batch_used.json'; BU = json.load(open(UF, encoding='utf-8')) if os.path.exists(UF) else {}
    import pool33 as _P
    _dc = {}
    def _h(x):
        if x not in _dc: _dc[x] = _P.dh(x)
        return _dc[x]
    SEL = []
    def pk(idx, n, rs, src):
        L = list(idx); rs.shuffle(L)
        L.sort(key=lambda i: (BU.get(src[i], 0), 0 if src[i] in FR else 1))
        out = []
        for i in L:
            h = _h(src[i])
            if h is not None and any(bin(h ^ u).count('1') <= 14 for u in SEL): continue
            out.append(i)
            if h is not None: SEL.append(h)
            if len(out) == n: break
        return out
    Ff = fts(film); Fa = fts(anime); Fp = fts(pers)
    def clus(F, k, s):
        lab = kmeans(F, k, s); cc = collections.defaultdict(list)
        for i, l in enumerate(lab): cc[int(l)].append(i)
        return cc
    cf = clus(Ff, 60, 1); cf = {l: v for l, v in cf.items() if len(v) >= 6}
    _two = [i for i, x in enumerate(anime) if '原创漫画图' in x or '原创动漫图' in x]  # 封面只用 原创漫画图+原创动漫图 两个库
    ca = clus(Fa[_two], 40, 5); ca = {l: [_two[j] for j in v] for l, v in ca.items() if len(v) >= 4}
    cp = clus(Fp, 50, 7); cp = {l: v for l, v in cp.items() if len(v) >= 4}
    for si, k in enumerate(keys):
        p = plan[k]; rs = random.Random(seed * 1000 + si); d = B + 'sites/%s/' % k; SEL.clear()
        shutil.rmtree(d + 'assets', ignore_errors=True); os.makedirs(d + 'brief', exist_ok=True)
        if p['type'] == 'video':
            os.makedirs(d + 'assets/covers'); os.makedirs(d + 'assets/videos')
            sel = []; used = set()
            nclu = 5 if p.get('kind') == 'ou' else 4
            for l in rs.sample(list(cf), nclu): sel += pk(cf[l], 4, rs, film)
            ps = [] if p.get('kind') == 'ou' else pk(cp[rs.choice(list(cp))], 4, rs, pers)
            ids = ['v%02d' % (i + 1) for i in range(20)]; paths = [film[i] for i in sel] + [pers[i] for i in ps]
            for i, iid in enumerate(ids):
                if i < len(sel): T.save_jpg(paths[i], d + 'assets/covers/%s.jpg' % iid, maxside=900, q=86)
                else: save_person(paths[i], d + 'assets/covers/%s.jpg' % iid)
            T.sheet([(x, d + 'assets/covers/%s.jpg' % x) for x in ids], d + 'brief/covers.png', 4, 300, 400)
        else:
            os.makedirs(d + 'assets/covers'); os.makedirs(d + 'assets/pages')
            covers = []
            for l in rs.sample(list(ca), 5): covers += pk(ca[l], 4, rs, anime)
            rest = [i for i in range(len(anime)) if i not in set(covers)]; pages = pk(rest, 80, rs, anime)
            ids = ['c%02d' % (i + 1) for i in range(20)]; paths = [anime[i] for i in covers + pages]
            for i, iid in enumerate(ids): T.save_jpg(anime[covers[i]], d + 'assets/covers/%s.jpg' % iid, maxside=900, q=86)
            n = 0
            for iid in ids:
                for c in range(4): T.save_jpg(anime[pages[n]], d + 'assets/pages/%s_%d_1.jpg' % (iid, c + 1), maxside=1000, q=80); n += 1
            T.sheet([(x, d + 'assets/covers/%s.jpg' % x) for x in ids], d + 'brief/covers.png', 4, 300, 400)
            for part in range(4):
                rr = []
                for w in range(5):
                    iid = ids[part * 5 + w]; rr.append((iid, d + 'assets/covers/%s.jpg' % iid))
                    for c in range(4): rr.append(('%sc%dp1' % (iid, c + 1), d + 'assets/pages/%s_%d_1.jpg' % (iid, c + 1)))
                T.sheet(rr, d + 'brief/pages_%d.png' % (part + 1), 5, 220, 300)
        for x in paths: BU[x] = BU.get(x, 0) + 1
        json.dump(BU, open(UF, 'w', encoding='utf-8'), ensure_ascii=False)
        json.dump(ids, open(d + 'ids.json', 'w')); json.dump([os.path.basename(x) for x in paths], open(d + 'picks.json', 'w')); json.dump(paths, open(d + 'picks_paths.json', 'w'), ensure_ascii=False)
        print(k, '选图完成', flush=True)
