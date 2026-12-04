
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')))
from seo_config import WORKDIR, SERVER_IP, SSH_PORT, SSH_KEY, SSH, WEST_USER, WEST_API_KEY

import json,sys,os,time,subprocess,hashlib,urllib.request,urllib.parse
from cf_lib import *
SSH=['ssh','-i',SSH_KEY,'-p',str(SSH_PORT),'-o','StrictHostKeyChecking=no','root@' + SERVER_IP]
recs=json.load(open('records.json')); st=json.load(open('state.json'))
WAVE=int(sys.argv[1]) if len(sys.argv)>1 else 10
def save(): json.dump(st,open('state.json','w'),indent=1)
CHK='''
import sys,json,subprocess
MOB="Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) Mobile/15E148"
PC="Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120 Safari/537.36"
def code(url,ua,extra=[]):
    r=subprocess.run(["curl","-s","-o","/dev/null","-m","20","-k","-A",ua,"-w","%{http_code}"]+extra+[url],capture_output=True,text=True); return r.stdout.strip()
out={}
for h,ip,mode in json.load(sys.stdin):
    if mode=="origin": out[h]=code("https://%s/"%h,MOB,["--resolve","%s:443:%s"%(h,ip)])
    else: out[h]=[code("https://%s/"%h,MOB),code("https://%s/"%h,PC)]
print(json.dumps(out))
'''
def ssh_check(items):
    r=subprocess.run(SSH+['cat > /tmp/chk.py && python3 /tmp/chk.py < /tmp/chk.json'],input=CHK.encode(),capture_output=True)  # placeholder
def run_check(items):
    subprocess.run(SSH+['cat > /tmp/chk.json'],input=json.dumps(items).encode(),capture_output=True)
    r=subprocess.run(SSH+['cat > /tmp/chk.py && python3 /tmp/chk.py < /tmp/chk.json'],input=CHK.encode(),capture_output=True,timeout=900)
    return json.loads(r.stdout.decode().strip().splitlines()[-1])
def west_ns(domain,ns):
    t=str(int(time.time()*1000)); u=WEST_USER; tok=hashlib.md5((u+WEST_API_KEY+t).encode()).hexdigest()
    q=urllib.parse.urlencode(dict(username=u,time=t,token=tok,act='moddns',domain=domain,dns1=ns[0],dns2=ns[1]))
    return json.loads(urllib.request.urlopen('https://api.west.cn/API/v2/domain/?'+q,timeout=30).read())
todo=[r for r,s in st.items() if s.get('prepped') and not s.get('switched')][:WAVE]
print('wave',todo,flush=True)
if not todo: sys.exit()
def www_ip(r):
    for x in recs[r]:
        if x['hostname']=='www' and x['record_type']=='A': return x['record_value']
base=run_check([('www.'+r,www_ip(r),'origin') for r in todo])
go=[]
for r in todo:
    b=base['www.'+r]; st[r]['base']=b
    if b[:1] in '23': go.append(r)
    else: st[r]['skip']='origin '+b; print(r,'SKIP origin',b,flush=True)
save()
for r in go:
    d=west_ns(r,st[r]['ns']); st[r]['switched']=d.get('result')==200; print(r,'NS',d,flush=True)
save()
t0=time.time()
pend=[r for r in go if st[r]['switched']]
while pend and time.time()-t0<900:
    for r in list(pend):
        cf('PUT',f"/zones/{st[r]['zid']}/activation_check")
        s=cf('GET',f"/zones/{st[r]['zid']}")['result']['status']
        if s=='active': st[r]['active']=True; pend.remove(r); print(r,'active',flush=True)
    save()
    if pend: time.sleep(60)
print('not active:',pend,flush=True)
act=[r for r in go if st[r].get('active')]
time.sleep(240)
for rnd in range(3):
    res=run_check([('www.'+r,'','edge') for r in act])
    bad=[]
    for r in act:
        m,p=res['www.'+r]; st[r]['edge']=[m,p]
        if not (m[:1] in '23' and p=='403'): bad.append((r,m,p))
    save()
    if not bad: break
    time.sleep(120)
print('edge bad:',bad); print('OK',len(act)-len(bad),'of',len(go),flush=True)
