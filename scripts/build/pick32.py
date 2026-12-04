# -*- coding: utf-8 -*-
"""batch_37 选图: 视频站(23) = 16张影视原创图(4个画面簇x4) + 4张真人图(同主题); 漫画站(17) = 20封面(5簇x4) + 80页, 来自漫画图+动漫图。"""
import json, os, random, sys, shutil, collections
import numpy as np
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, '{{SKILL_DIR}}/scripts/pipeline')
import imgtools as T
B = '{{WORKDIR}}/建站批量/batch_37/'
D = '{{DATA_DIR}}/'
plan = json.load(open(B + 'plan.json', encoding='utf-8'))
samp = json.load(open(B + 'cand/ai_samp.json'))
BADA = [35, 38, 63, 65, 67, 85, 112, 119, 126, 148, 154, 167, 182, 186, 197, 201, 219, 227, 228, 229, 237, 250, 257, 258, 263]
bad = set(os.path.basename(samp[i - 1]) for i in BADA)


def feat(p):
    im = Image.open(p).convert('RGB'); im.thumbnail((64, 64)); im = im.resize((32, 32))
    a = np.asarray(im, dtype=np.float32) / 255.
    hsv = np.asarray(im.convert('HSV'), dtype=np.float32) / 255.
    g = a.reshape(4, 8, 4, 8, 3).mean(axis=(1, 3)).reshape(-1)
    h = np.histogram(hsv[..., 0], bins=12, range=(0, 1), weights=hsv[..., 1])[0]; h = h / (h.sum() + 1e-6)
    s = [hsv[..., 1].mean(), hsv[..., 2].mean(), hsv[..., 2].std()]
    return np.concatenate([g, h * 2, s]).astype(np.float32)


def kmeans(X, k, seed=0, it=30):
    rng = np.random.RandomState(seed)
    C = X[rng.choice(len(X), k, replace=False)]
    for _ in range(it):
        d = ((X[:, None, :] - C[None]) ** 2).sum(-1); lab = d.argmin(1)
        for j in range(k):
            m = X[lab == j]
            if len(m): C[j] = m.mean(0)
    return lab


def feats(paths):
    with ProcessPoolExecutor(6) as ex: return np.array(list(ex.map(feat, paths, chunksize=8)))


def save_person(src, dst):
    im = Image.open(src).convert('RGB'); w, h = im.size
    im = im.crop((0, int(h * 0.06), w, h - int(h * 0.09))); im.thumbnail((900, 900))
    os.makedirs(os.path.dirname(dst), exist_ok=True); im.save(dst, 'JPEG', quality=88, optimize=True)


if __name__ == '__main__':
    rs = random.Random(3232)
    def okf(p):
        try:
            if os.path.getsize(p) < 20000: return False
            with Image.open(p) as im: im.verify()
            return True
        except Exception: return False
    film = [D + '影视原创图/' + f for f in sorted(os.listdir(D + '影视原创图')) if f not in bad and okf(D + '影视原创图/' + f)]
    cm = [D + '原创漫画图/' + f for f in sorted(os.listdir(D + '原创漫画图')) if f not in bad and okf(D + '原创漫画图/' + f)]
    an = [D + '原创动漫图/' + f for f in sorted(os.listdir(D + '原创动漫图')) if f not in bad and okf(D + '原创动漫图/' + f)]
    json.dump({'film': film, 'cm': cm, 'an': an}, open(B + 'pool_snapshot.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print('film', len(film), 'comic', len(cm), 'anime', len(an), flush=True)
    comic_pool = cm + an
    cache = B + 'feat_cache.npz'
    if os.path.exists(cache):
        z = np.load(cache, allow_pickle=True); Ff, Fc = z['Ff'], z['Fc']
    else:
        Ff = feats(film); Fc = feats(comic_pool); np.savez(cache, Ff=Ff, Fc=Fc)
    print('features ok', flush=True)
    # ---------- 视频站
    lf = kmeans(Ff, 60, 1)
    clus = collections.defaultdict(list)
    for i, l in enumerate(lf): clus[int(l)].append(i)
    for l in clus: rs.shuffle(clus[l])
    # 真人图主题分组
    P2 = json.load(open(B + 'person_clean2.json', encoding='utf-8'))
    left1 = json.load(open(B + 'person_clean1_left.json'))
    theme_kw = [('hanfu', ['汉服', '和服', '团扇']), ('sakura', ['樱花', '樱桃', '粉']), ('bike', ['单车', '骑行', '牛仔']), ('indoor', ['窗边', '沙发', '咖啡', '办公室', '健身房', '室内', '木廊', '电梯']), ('white', ['白裙', '白纱', '白衣', '白毛衣', '纱裙', '白']), ('knit', ['针织', '开衫', '街头', '背影'])]
    groups = collections.defaultdict(list)
    for k, v in P2.items():
        th = 'other'
        for name, kws in theme_kw:
            if any(w in v['label'] for w in kws): th = name; break
        groups[th].append(v['path'])
    groups['other'] += left1
    for th in groups: rs.shuffle(groups[th])
    pgroups = []
    for th, lst in groups.items():
        for i in range(0, len(lst) - 3, 4): pgroups.append((th, lst[i:i + 4]))
    rest = []
    for th, lst in groups.items(): rest += lst[len(lst) // 4 * 4:]
    for i in range(0, len(rest) - 3, 4): pgroups.append(('mix', rest[i:i + 4]))
    rs.shuffle(pgroups)
    print('person groups', len(pgroups), flush=True)
    vsites = [p for p in plan if p['type'] == 'video']
    clist = [l for l in clus if len(clus[l]) >= 6]
    rs.shuffle(clist)
    usedf = set(); ci = 0; log = {}
    for si, p in enumerate(vsites):
        d = B + 'sites/%s/' % p['key']; shutil.rmtree(d + 'assets', ignore_errors=True); os.makedirs(d + 'brief', exist_ok=True)
        picks = []
        got = 0; tries = 0
        while got < 4 and tries < 200:
            l = clist[ci % len(clist)]; ci += 1; tries += 1
            avail = [i for i in clus[l] if i not in usedf]
            if len(avail) < 4: continue
            sel = avail[:4]; usedf.update(sel); picks += [film[i] for i in sel]; got += 1
        th, pg = pgroups[si % len(pgroups)]
        order = picks + pg
        assert len(order) == 20, (p['key'], len(order))
        ids = ['v%02d' % (i + 1) for i in range(20)]
        for i, iid in enumerate(ids):
            dst = d + 'assets/covers/%s.jpg' % iid
            if i < 16: T.save_jpg(order[i], dst, maxside=900, q=86)
            else: save_person(order[i], dst)
        T.sheet([(x, d + 'assets/covers/%s.jpg' % x) for x in ids], d + 'brief/covers.png', 4, 300, 400)
        json.dump(ids, open(d + 'ids.json', 'w')); json.dump([os.path.basename(x) for x in order], open(d + 'picks.json', 'w'))
        log[p['key']] = th
        print('video', p['key'], 'person theme', th, flush=True)
    # ---------- 漫画站
    lc = kmeans(Fc, 24, 2)
    cc = collections.defaultdict(list)
    for i, l in enumerate(lc): cc[int(l)].append(i)
    uses = collections.Counter()
    csites = [p for p in plan if p['type'] == 'comic']
    cl = [l for l in cc if len(cc[l]) >= 4]
    for si, p in enumerate(csites):
        d = B + 'sites/%s/' % p['key']; shutil.rmtree(d + 'assets', ignore_errors=True); os.makedirs(d + 'brief', exist_ok=True)
        rs2 = random.Random(900 + si)
        ch = rs2.sample(cl, 5)
        covers = []
        for l in ch:
            lst = sorted(cc[l], key=lambda i: (uses[i], rs2.random()))[:4]
            covers += lst
        rest = [i for i in range(len(comic_pool)) if i not in covers]
        rest.sort(key=lambda i: (uses[i], rs2.random()))
        pages = rest[:80]; rs2.shuffle(pages)
        for i in covers + pages: uses[i] += 1
        ids = ['c%02d' % (i + 1) for i in range(20)]
        for i, iid in enumerate(ids): T.save_jpg(comic_pool[covers[i]], d + 'assets/covers/%s.jpg' % iid, maxside=900, q=86)
        pm = {}
        n = 0
        for i, iid in enumerate(ids):
            for c in range(4):
                T.save_jpg(comic_pool[pages[n]], d + 'assets/pages/%s_%d_1.jpg' % (iid, c + 1), maxside=1000, q=80); n += 1
        T.sheet([(x, d + 'assets/covers/%s.jpg' % x) for x in ids], d + 'brief/covers.png', 4, 300, 400)
        for part in range(4):
            rr = []
            for w in range(5):
                iid = ids[part * 5 + w]
                rr.append((iid, d + 'assets/covers/%s.jpg' % iid))
                for c in range(4): rr.append(('%sc%dp1' % (iid, c + 1), d + 'assets/pages/%s_%d_1.jpg' % (iid, c + 1)))
            T.sheet(rr, d + 'brief/pages_%d.png' % (part + 1), 5, 220, 300)
        json.dump(ids, open(d + 'ids.json', 'w'))
        json.dump([os.path.basename(comic_pool[i]) for i in covers + pages], open(d + 'picks.json', 'w'))
        print('comic', p['key'], flush=True)
    print('max comic image reuse', max(uses.values()), 'film used', len(usedf))
