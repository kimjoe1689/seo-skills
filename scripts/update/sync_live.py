# -*- coding: utf-8 -*-
"""第二轮更新前: 把线上(66 /www/wwwroot/<ld>)文本文件同步进本地 build。
用法: python sync_live.py <JM序号,逗号分隔 或 a-b>"""

import sys as _sys, os as _os
_sys.path.insert(0, _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')))
from seo_config import WORKDIR, SERVER_IP, SSH_PORT, SSH_KEY, SSH, WEST_USER, WEST_API_KEY

import sys,os,json,subprocess,tarfile,io,shutil
W = WORKDIR + os.sep
K=SSH_KEY
SSH=['ssh','-i',K,'-p',str(SSH_PORT),'-o','StrictHostKeyChecking=no','root@' + SERVER_IP]
D=json.load(open(W+'收尾1129/jm_dirs.json',encoding='utf-8'))
JM={x['n']:x for x in json.load(open(W+'收尾1129/jm_all.json',encoding='utf-8'))}
arg=sys.argv[1]; ns=[]
for p in arg.split(','):
    if '-' in p: a,b=p.split('-'); ns+=range(int(a),int(b)+1)
    else: ns.append(int(p))
sites=[(n,)+tuple(D[str(n)][0]) for n in ns]
lds=[JM[n]['domain'] for n in ns]
cmd='cd /www/wwwroot && tar -cf - '+' '.join("--exclude='*.mp4' --exclude='*.jpg' --exclude='*.png' --exclude='*.webp' --exclude='*.jpeg' --exclude='*.gif' --exclude='.user.ini' --exclude='.well-known'" for _ in [0])+' '+' '.join(lds)
r=subprocess.run(SSH+[cmd],capture_output=True)
tf=tarfile.open(fileobj=io.BytesIO(r.stdout))
mem={}
for m in tf.getmembers():
    if m.isfile(): mem.setdefault(m.name.split('/',1)[0],[]).append(m)
for (n,b,k),ld in zip(sites,lds):
    sd=W+f'建站批量/batch_{b}/sites/{k}/'
    if not os.path.exists(sd+'build_pre_1130'): shutil.copytree(sd+'build',sd+'build_pre_1130')
    for x in ('build_patch','new_item.json'):
        if os.path.exists(sd+x) and not os.path.exists(sd+x.replace('.json','')+'_r1'+('.json' if x.endswith('.json') else '')):
            os.rename(sd+x, sd+x.replace('.json','')+'_r1'+('.json' if x.endswith('.json') else ''))
    cnt=0
    for m in mem.get(ld,[]):
        rel=m.name.split('/',1)[1]
        if rel.endswith('.txt') and len(rel)==36: continue   # IndexNow key 保留在线上, 本地不放
        dst=sd+'build/'+rel; os.makedirs(os.path.dirname(dst),exist_ok=True)
        open(dst,'wb').write(tf.extractfile(m).read()); cnt+=1
    print(n,ld,b,k,'synced',cnt)
