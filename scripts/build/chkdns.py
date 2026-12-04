import socket,concurrent.futures as cf
d=open('dns_domains.txt').read().split(); i=open('dns_ips.txt').read().split()
exp=dict(zip(d,i))
import subprocess
def q(dom):
    out=[]
    for h in ('www.'+dom,dom):
        try:
            r=subprocess.run(['nslookup',h,'8.8.8.8'],capture_output=True,text=True,timeout=15).stdout
            ips=[l.split()[-1] for l in r.splitlines() if l.strip().startswith('Address') and '#' not in l]
            out.append(exp[dom] in ips)
        except Exception: out.append(False)
    return dom,all(out)
with cf.ThreadPoolExecutor(12) as ex: res=list(ex.map(q,d))
ok=[x for x,v in res if v]; print(len(ok),'/',len(d)); print([x for x,v in res if not v][:10])
