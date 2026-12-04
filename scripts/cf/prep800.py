import json,sys,os
from cf_lib2 import *
N=int(sys.argv[1]) if len(sys.argv)>1 else 45
v=json.load(open('jm_all.json'))
d=[(r[2],r[6]) for r in v[1:] if r and r[0].isdigit() and int(r[0])<=800]
st=json.load(open('state800.json')) if os.path.exists('state800.json') else {}
def save(): json.dump(st,open('state800.json','w'),indent=1)
n=0
for dom,ip in d:
    s=st.setdefault(dom,{'ip':ip})
    if s.get('prepped'): continue
    if n>=N: break
    z=cf('GET','/zones?name='+dom)
    if z.get('result'): zid=z['result'][0]['id']; ns=z['result'][0]['name_servers']
    else:
        z=cf('POST','/zones',{'account':{'id':ACC},'name':dom,'type':'full','jump_start':False})
        if not z.get('success'): s['err']=z.get('errors'); print(dom,'ZONE FAIL',z.get('errors'),flush=True); save(); 
        if not z.get('success'):
            if any('limit' in str(e).lower() or 'maximum' in str(e).lower() for e in z.get('errors',[])): break
            continue
        zid=z['result']['id']; ns=z['result']['name_servers']
    s.update(zid=zid,ns=ns); n+=1
    have={(x['type'],x['name']) for x in cf('GET',f'/zones/{zid}/dns_records?per_page=100').get('result',[])}
    ok=True
    for name in (dom,'www.'+dom):
        if ('A',name) in have: continue
        dd=cf('POST',f'/zones/{zid}/dns_records',{'type':'A','name':name,'content':ip,'ttl':1,'proxied':True})
        if not dd.get('success'): ok=False; print(dom,name,'REC FAIL',dd.get('errors'))
    d1=cf('PATCH',f'/zones/{zid}/settings/ssl',{'value':'full'}); cf('PATCH',f'/zones/{zid}/settings/browser_check',{'value':'off'}); cf('PATCH',f'/zones/{zid}/settings/security_level',{'value':'essentially_off'})
    d2=cf('PUT',f'/zones/{zid}/rulesets/phases/http_request_firewall_custom/entrypoint',RULE2)
    ok=ok and d1.get('success') and d2.get('success')
    s['prepped']=bool(ok); print(dom,'prep',ok,d2.get('errors') if not d2.get('success') else '',flush=True); save()
print('done wave',n)
