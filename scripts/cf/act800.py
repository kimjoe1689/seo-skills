import json,sys,os,subprocess,time
from cf_lib2 import *
st=json.load(open('state800.json'))
if len(sys.argv)>1 and sys.argv[1]=='mark':
    for d in open('wave_domains.txt').read().split():
        st[d]['switched']=True
    json.dump(st,open('state800.json','w'),indent=1); print('marked'); sys.exit()
pend=[d for d,s in st.items() if s.get('switched') and not s.get('active')]
for d in pend:
    zid=st[d]['zid']
    z=cf('GET','/zones/'+zid)
    if z['result']['status']!='active':
        cf('PUT',f'/zones/{zid}/activation_check'); z=cf('GET','/zones/'+zid)
    if z['result']['status']=='active': st[d]['active']=True
json.dump(st,open('state800.json','w'),indent=1)
print('switched-pending',len(pend),'now active',sum(1 for d in pend if st[d].get('active')))
