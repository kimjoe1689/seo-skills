
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')))
from seo_config import WORKDIR, SERVER_IP, SSH_PORT, SSH_KEY, SSH, WEST_USER, WEST_API_KEY

import json,os,glob,re,collections
W = WORKDIR + os.sep
BLK=set(x.strip() for x in open('block_upd_1122.txt',encoding='utf-8')) if os.path.exists('block_upd_1122.txt') else set()
a=json.load(open(W+'建站批量/upd_sites_436.json',encoding='utf-8'))+json.load(open(W+'建站批量/upd_sites_64_stale.json',encoding='utf-8'))
st=collections.Counter(); skip=[]; miss=[]; viol=[]
for r in a:
    sd=W+'建站批量/'+r['dir']; ni=sd+'/new_item.json'
    if not os.path.exists(ni): miss.append(r['no']); st['missing']+=1; continue
    try: sp=json.load(open(ni,encoding='utf-8'))
    except Exception as e: st['badjson']+=1; miss.append(r['no']); continue
    if sp.get('skip'): skip.append((r['no'],r['root'],str(sp['skip'])[:60])); st['skip']+=1; continue
    st['ok']+=1
    imgs=[]
    if r['pf']=='v':
        mp=json.load(open(sd+'/assets/_cand/cands.json',encoding='utf-8')) if os.path.exists(sd+'/assets/_cand/cands.json') else {}
        imgs=[mp.get(sp['cover'],sp['cover'])]
    else:
        imgs=[sp.get('cover','')]
        for e in sp.get('episodes',[]): imgs.append(e.get('image',''))
        for c in sp.get('chapters',[]): imgs+=c.get('images',[])
    base=[re.sub(r'^\d+_','',os.path.basename(i)) for i in imgs if i]
    bad=[b for b in base if b in BLK]
    if bad: viol.append((r['no'],r['root'],bad))
print(st); print('缺失',miss[:20]); print('skip',len(skip)); 
for s in skip: print(' ',s)
print('使用了已拉黑图的站',len(viol)); 
for v in viol: print(' ',v)
