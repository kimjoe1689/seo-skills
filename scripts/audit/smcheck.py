import json,re,sys
exec(open('/root/audit900.py').read().split('def cert_days')[0].split("J = json")[0]+"\n"+open('/root/audit900.py').read().split("CTX = ssl")[1].join(["CTX = ssl",""]) if False else open('/root/audit900.py').read().split('def cert_days')[0].replace("J = json.load(open(sys.argv[1], encoding='utf-8'))",""))
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse
J=json.load(open('/root/jm_all.json'))
def site(x):
    dom=x['domain'].replace('www.',''); www='www.'+dom
    s,_,sm=req(www,'/sitemap.xml'); locs=re.findall(r'<loc>([^<]+)</loc>',sm)
    bad=[]
    for u in locs:
        p=urlparse(u); path=p.path or '/'
        st,h,b=req(p.netloc or www,path)
        if st!=200: bad.append((path,st))
        elif path.endswith('/') and '<title>' not in b: bad.append((path,'notitle'))
    return dom,len(locs),bad
with ThreadPoolExecutor(24) as ex: R=list(ex.map(site,J))
json.dump(R,open('/root/smcheck900.json','w'),ensure_ascii=False)
print('sites',len(R),'urls',sum(r[1] for r in R),'bad',sum(len(r[2]) for r in R))
for r in R:
    if r[2]: print(r[0],r[2][:5])
