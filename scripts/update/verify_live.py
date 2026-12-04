import json,re,os,hashlib,glob
m=json.load(open('/tmp/manifest.json',encoding='utf-8'))
def root_of(host):
    for f in glob.glob('/www/server/panel/vhost/nginx/*.conf'):
        t=open(f,encoding='utf-8',errors='ignore').read()
        for blk in re.finditer(r'server\s*\{(.*?)\n\}',t,re.S):
            b=blk.group(1)
            sn=re.search(r'server_name\s+([^;]+);',b)
            if sn and host in sn.group(1).split() and 'return 301' not in b.split('root')[0][-0:] and re.search(r'\broot\s+(/www/wwwroot/[^;\s]+)',b):
                if 'listen 443' in b or 'ssl' in b: return re.search(r'\broot\s+(/www/wwwroot/[^;\s]+)',b).group(1)
    return None
for h,v in m.items():
    r=root_of(v['live_host']) or root_of(h)
    res=[]
    for c in v['cands']:
        ok=bad=miss=0;badl=[]
        for p,md in c['files'].items():
            fp=os.path.join(r,p) if r else None
            if not fp or not os.path.exists(fp): miss+=1;continue
            if hashlib.md5(open(fp,'rb').read()).hexdigest()==md: ok+=1
            else: bad+=1;badl.append(p)
        res.append('%s/%s %s ok=%d bad=%d miss=%d %s'%(c['batch'],c['key'],c['type'],ok,bad,miss,badl[:2]))
    print(h,'root=',r,'|',' || '.join(res))
