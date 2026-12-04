import json,re,os,glob,sys,ssl,time,secrets,urllib.request,urllib.error,subprocess
APPLY='--apply' in sys.argv
ctx=ssl.create_default_context();ctx.check_hostname=False;ctx.verify_mode=ssl.CERT_NONE
def post(ep,body):
    for t in range(3):
        try:
            r=urllib.request.urlopen(urllib.request.Request(ep,data=body,method='POST',headers={'User-Agent':'Mozilla/5.0','Content-Type':'application/json; charset=utf-8'}),timeout=40,context=ctx);return r.getcode()
        except urllib.error.HTTPError as e:
            if e.code in(429,403) and t<2: time.sleep(20);continue
            return e.code
        except Exception: time.sleep(5)
    return 0
def live(host,key):
    c=subprocess.run(['curl','-sk','-m','15','--resolve',host+':443:127.0.0.1','-A','Mozilla/5.0 (compatible; bingbot/2.0)','https://%s/%s.txt'%(host,key)],capture_output=True,text=True).stdout.strip()
    return c==key
log=open('/root/push_601_800.log','a')
for ld in [x.strip() for x in open('/root/push_601_800.txt') if x.strip()]:
    root='/www/wwwroot/'+ld; host='www.'+ld
    if not os.path.isdir(root): print(ld,'NO_ROOT',flush=True);continue
    key=None
    for f in glob.glob(root+'/*.txt'):
        n=os.path.basename(f)[:-4]
        if re.fullmatch(r'[0-9a-f]{32}',n) and open(f).read().strip()==n: key=n;break
    made=False
    if not key:
        if not APPLY: print(ld,'NEED_KEY',flush=True);continue
        key=secrets.token_hex(16); open('%s/%s.txt'%(root,key),'w').write(key); made=True
    try: urls=re.findall(r'<loc>\s*(.*?)\s*</loc>',open(root+'/sitemap.xml',encoding='utf-8').read())
    except Exception: urls=[]
    urls=[u for u in dict.fromkeys(urls) if u.startswith('https://'+host+'/')][:10000]
    if 'https://%s/'%host not in urls: urls.insert(0,'https://%s/'%host)
    ok=live(host,key)
    if not APPLY: print(ld,'key_ok' if ok else 'KEY_NOT_LIVE',len(urls),flush=True);continue
    if not ok: print(ld,'KEY_NOT_LIVE made=%s'%made,flush=True);log.write(ld+' KEY_NOT_LIVE\n');continue
    body=json.dumps({'host':host,'key':key,'keyLocation':'https://%s/%s.txt'%(host,key),'urlList':urls}).encode()
    res=[ld,'urls=%d'%len(urls),'newkey' if made else 'key']
    for nm,ep in(('Bing','https://www.bing.com/indexnow'),('Yandex','https://yandex.com/indexnow')):
        res.append('%s=%s'%(nm,post(ep,body)))
    s=' '.join(res);print(s,flush=True);log.write(s+'\n');log.flush();time.sleep(1)
