
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')))
from seo_config import WORKDIR, SERVER_IP, SSH_PORT, SSH_KEY, SSH, WEST_USER, WEST_API_KEY

import json,sys,os,subprocess
SSH=['ssh','-i',SSH_KEY,'-p',str(SSH_PORT),'-o','StrictHostKeyChecking=no','root@' + SERVER_IP]
CHK='''
import sys,json,subprocess
MOB="Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) Mobile/15E148"
def code(url,ua,extra):
    r=subprocess.run(["curl","-s","-o","/dev/null","-m","10","-k","-A",ua,"-w","%{http_code}"]+extra+[url],capture_output=True,text=True); return r.stdout.strip()
from concurrent.futures import ThreadPoolExecutor
def one(x):
    h,ip=x; return h,code("https://%s/"%h,MOB,["--resolve","%s:443:%s"%(h,ip)])
with ThreadPoolExecutor(16) as ex: out=dict(ex.map(one,json.load(sys.stdin)))
print(json.dumps(out))
'''
st=json.load(open('state800.json'))
todo=[d for d,s in st.items() if s.get('prepped') and 'base' not in s]
items=[('www.'+d,st[d]['ip']) for d in todo]
subprocess.run(SSH+['cat > /tmp/chk.json'],input=json.dumps(items).encode(),capture_output=True)
r=subprocess.run(SSH+['cat > /tmp/chk.py && python3 /tmp/chk.py < /tmp/chk.json'],input=CHK.encode(),capture_output=True,timeout=900)
o=json.loads(r.stdout.decode().strip().splitlines()[-1])
bad=[]
for d in todo:
    b=o['www.'+d]; st[d]['base']=b
    if b[:1] not in '23': bad.append((d,b))
json.dump(st,open('state800.json','w'),indent=1)
print(len(todo),'checked; bad',bad)
