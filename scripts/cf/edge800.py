
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')))
from seo_config import WORKDIR, SERVER_IP, SSH_PORT, SSH_KEY, SSH, WEST_USER, WEST_API_KEY

import json,os,subprocess
SSH=['ssh','-i',SSH_KEY,'-p',str(SSH_PORT),'-o','StrictHostKeyChecking=no','root@' + SERVER_IP]
CHK='''
import sys,json,subprocess
UA={"m":"Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) Mobile/15E148","pc":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120 Safari/537.36","bd":"Mozilla/5.0 (compatible; Baiduspider/2.0; +http://www.baidu.com/search/spider.html)","pcbd":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/100 Safari/537.36 Sogou web spider"}
def code(u,ua):
    return subprocess.run(["curl","-s","-o","/dev/null","-m","10","-k","-A",ua,"-w","%{http_code}",u],capture_output=True,text=True).stdout.strip()
from concurrent.futures import ThreadPoolExecutor
def one(d):
    h="https://www.%s/"%d
    return d,[code(h,UA[k]) for k in ("m","bd","pcbd","pc")]
with ThreadPoolExecutor(16) as ex: out=dict(ex.map(one,json.load(sys.stdin)))
print(json.dumps(out))
'''
st=json.load(open('state800.json'))
todo=[d for d,s in st.items() if s.get('active') and 'edge' not in s]
subprocess.run(SSH+['cat > /tmp/e.json'],input=json.dumps(todo).encode(),capture_output=True)
r=subprocess.run(SSH+['cat > /tmp/e.py && python3 /tmp/e.py < /tmp/e.json'],input=CHK.encode(),capture_output=True,timeout=900)
o=json.loads(r.stdout.decode().strip().splitlines()[-1])
bad=[]
for d in todo:
    st[d]['edge']=o[d]; e=o[d]
    if not (e[0][0]=='2' and e[1][0]=='2' and e[2][0]=='2' and e[3]=='403'): bad.append((d,e))
json.dump(st,open('state800.json','w'),indent=1)
print(len(todo),'bad',bad)
