import json,re,urllib.request,urllib.error,concurrent.futures as cf
B='{{WORKDIR}}/建站批量/'
P=json.load(open(B+'batch_37/plan.json',encoding='utf-8'))
HM='{{BAIDU_TONGJI_ID}}'
class NoRedir(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a,**k): return None
op=urllib.request.build_opener(NoRedir)
def g(u,ua='Mozilla/5.0',noredir=False):
    rq=urllib.request.Request(u,headers={'User-Agent':ua})
    try:
        r=op.open(rq,timeout=25) if noredir else urllib.request.urlopen(rq,timeout=25)
        return r.status,r.read().decode('utf8','ignore'),r.headers
    except urllib.error.HTTPError as e: return e.code,'',e.headers
    except Exception as e: return 0,str(e),{}
MOB='Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148'
def chk(p):
    c=json.load(open(B+'batch_37/sites/%s/content.json'%p['key'],encoding='utf-8'))
    h=p['domain']; root=h[4:]; e=[]
    s,b,_=g('https://%s/'%h)
    if s!=200: e.append('home%s'%s)
    t=re.search(r'<title>(.*?)</title>',b,re.S)
    if not t or t.group(1).strip()!=c['home_title']: e.append('title不符')
    if HM not in b: e.append('无百度ID')
    s2,b2,_=g('https://%s/'%h,MOB)
    if re.search(r'adsbygoogle|googlesyndication',b2): e.append('疑有广告')
    s3,_,_=g('https://%s/sitemap.xml'%h)
    if s3!=200: e.append('sitemap%s'%s3)
    s4,_,hd=g('https://%s/'%root,noredir=True)
    loc=hd.get('Location','') if hd else ''
    if s4 not in (301,302) or h not in loc: e.append('根域%s %s'%(s4,loc[:40]))
    return p['key'],e
with cf.ThreadPoolExecutor(8) as ex: out=list(ex.map(chk,P))
bad=[(k,e) for k,e in out if e]
print('通过',len(out)-len(bad),'异常',len(bad))
for k,e in bad: print(k,e)
