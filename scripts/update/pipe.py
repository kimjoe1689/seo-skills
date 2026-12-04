# 用法: python pipe.py NN [NN...]  对每份: 补丁 -> 部署(OK站) -> 线上结果 -> build_patch替换build

import sys as _sys, os as _os
_sys.path.insert(0, _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')))
from seo_config import WORKDIR, SERVER_IP, SSH_PORT, SSH_KEY, SSH, WEST_USER, WEST_API_KEY

import sys,json,subprocess,os,re,shutil
HERE=os.path.join(WORKDIR, '静态站更新') + os.sep
env=dict(os.environ,PYTHONUTF8='1',PYTHONIOENCODING='utf-8')
def run(*a): return subprocess.run(['python']+list(a),capture_output=True,text=True,encoding='utf-8',errors='replace',env=env,cwd=HERE)
NOPATCH='--nopatch' in sys.argv
for nn in [a for a in sys.argv[1:] if not a.startswith('--')]:
    if not NOPATCH:
        p=run('run_patch_r2.py',nn,'--workers','2'); print(nn,'patch',p.stdout.strip().split('\n')[-1],flush=True)
    res=json.load(open(HERE+'r1130/results_%s.json'%nn,encoding='utf-8'))
    ok=[r for r in res if r['status'] in ('OK','RULEWARN') and (NOPATCH or not r.get('already'))]
    bad=[(r['no'],r['status'],r['msgs'][:1]) for r in res if r['status'] not in ('OK','RULEWARN')]
    if bad: print(nn,'NOTOK',bad,flush=True)
    dirs={}
    for l in open(HERE+'r1130/assign_%s.txt'%nn,encoding='utf-8'):
        q=[x.strip() for x in l.split('|')]; dirs[int(q[0])]=q[2]
    ok=[r for r in ok if os.path.isdir(dirs[r['no']]+'/build_patch')]
    lst=HERE+'r1130/deploy_%s.txt'%nn
    with open(lst,'w',encoding='utf-8') as f:
        for r in ok:
            m=re.search(r'batch_(\w+)/sites/([^/]+)$',dirs[r['no']]); f.write('%s %s\n'%(m.group(1),m.group(2)))
    if not ok: continue
    d=run('deploy_r2.py',lst); out=d.stdout
    open(HERE+'r1130/deploy_%s.log'%nn,'w',encoding='utf-8').write(out+d.stderr)
    good=0
    for r in ok:
        ln=[x for x in out.split('\n') if x.startswith(r['root']+' |')]
        live=bool(ln) and 'detail=200' in ln[0] and '含新卡=True' in ln[0] and '含新=True' in ln[0]
        r['deployed']=live
        if live:
            sd=dirs[r['no']]
            good+=1
            try:
                os.rename(sd+'/build',sd+'/build_old_r2'); os.rename(sd+'/build_patch',sd+'/build')
                shutil.rmtree(sd+'/build_old_r2',ignore_errors=True)
            except Exception as e:
                print('SWAPFAIL',r['no'],str(e)[:80],flush=True)
    json.dump(res,open(HERE+'r1130/results_%s.json'%nn,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    print(nn,'deploy rc',d.returncode,'live',good,'/',len(ok),flush=True)
