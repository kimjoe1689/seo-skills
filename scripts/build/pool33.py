# -*- coding: utf-8 -*-
"""全局去重图池: used_hashes.json 记录所有已用图的dhash(汉明<=6视为同图)。pick 时用 fresh() 过滤并 mark() 登记。"""
import json, glob, os, numpy as np
from PIL import Image
R = '{{WORKDIR}}/'
UF = R + '建站批量/used_hashes.json'
def dh(p):
    try:
        im = Image.open(p).convert('L').resize((9, 8)); a = np.asarray(im, dtype=np.int16)
        return int(''.join('1' if x else '0' for x in (a[:, 1:] > a[:, :-1]).flatten()), 2)
    except Exception: return None
def load():
    return [int(x) for x in json.load(open(UF))] if os.path.exists(UF) else []
def save(h): json.dump([str(x) for x in h], open(UF, 'w'))
def near(h, H): return any(bin(h ^ u).count('1') <= 6 for u in H)
def mark(paths):
    H = load(); n = 0
    for p in paths:
        h = dh(p)
        if h is not None and not near(h, H): H.append(h); n += 1
    save(H); return n
