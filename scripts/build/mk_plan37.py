import json,re,random,collections,glob
HAN=re.compile(r'[一-鿿]')
rows=[]
for l in open('domains100.txt',encoding='utf-8').read().splitlines():
    p=[x.strip() for x in l.split('\t')]
    if len(p)>=2 and p[0]: rows.append((p[0],p[1]))
assert len(rows)==100
LTV=['在线观看','免费观看','高清在线','免费在线看','免费畅看','在线看']
LTV_T=['在线观看','免费观看','免费在线看','高清在线','在线看']
LTC=['在线阅读','免费阅读','免费畅读','免费在线阅读','在线看']
SUF=['热门合集','精选片单','片单合集','精选合集','高清片单','热门片单']
SUF_D=['热门合集','精选合集','高清合集','精选片单']
GEN_V=['日韩电影','欧美电影','日韩大片','欧美大片','国产大片','国产电影','日韩剧','国产剧','欧美剧']
GEN_VID=['日韩视频','欧美视频','国产视频']
GEN_D=['国产剧','日韩剧','欧美剧']
CAT_C=['日韩漫画','日韩动漫','国产原创漫画','国产漫画','国产动漫']
THEME=['热血冒险','治愈日常','校园恋爱','奇幻冒险']
EXTRA=['高清','热门','精选','最新']
def han(t): return len(HAN.findall(t))
def pos(t):
    for w in ['在线观看','在线阅读','免费观看','免费阅读','在线看','免费在线看','免费追更','高清在线','在线追更','免费畅读','全集免费','免费在线阅读','免费在线观看','免费畅看']:
        i=t.rfind(w)
        if i<0: continue
        return 'mid' if han(t[i+len(w):])>=2 else 'tail'
    return 'none'
def kind_of(b):
    if '漫剧' in b: return 'manju'
    if '漫' in b: return 'comic'
    if b=='韩剧TV': return 'hanju'
    if '短剧' in b or b in('剧多多',) : return 'drama'
    if b.endswith('视频'): return 'vid'
    return 'video'
rs=random.Random(37)
kinds=[kind_of(b) for d,b in rows]
tail_idx=set(rs.sample([i for i,k in enumerate(kinds) if k!='x'],30))
plan=[];seen=set()
for i,(dom,brand) in enumerate(rows):
    no=801+i; k=kinds[i]; want='tail' if i in tail_idx else 'mid'
    for _ in range(600):
        if k in('video','vid','drama','hanju'):
            if k=='video': g=[rs.choice([x for x in GEN_V if x.startswith(c)]) for c in ('日韩','欧美','国产')]
            elif k=='vid': g=list(GEN_VID)
            elif k=='drama': g=rs.sample(GEN_D,rs.choice([2,3]))
            else: g=['日韩剧']
            rs.shuffle(g); suf=rs.choice(SUF_D if k in('drama','hanju') else SUF)
            ex=''
            if k=='drama': ex=rs.choice(['热门短剧','精选短剧','高清短剧'])
            if k=='hanju': ex=rs.choice(['都市恋爱','浪漫爱情','校园青春'])+rs.choice(['热门片单','精选片单','高清片单'])
            lt=rs.choice(LTV if want=='mid' else LTV_T)
            if want=='mid': body=lt+ex+''.join(g)+suf
            else: body=ex+''.join(g)+suf+lt
        else:
            g=rs.sample(CAT_C,rs.choice([2,3])); th=''.join(rs.sample(THEME,2)); suf=rs.choice(['合集','热门合集','精选合集']); lt=rs.choice(LTC)
            if want=='mid': body=g[0]+lt+''.join(g[1:])+th+suf
            else: body=''.join(g)+th+suf+lt
        t=brand+'_'+body; n=han(t); guard=0
        while n<22 and guard<20:
            e=rs.choice(EXTRA); guard+=1
            if e in t: continue
            t=t.replace('_','_'+e,1); n=han(t)
        if 22<=n<=48 and t not in seen and pos(t)==want: break
    else: print('FAIL',no,brand)
    if k=='hanju': t='韩剧TV_日韩剧免费观看浪漫爱情都市恋爱高清热门片单'; want='mid'
    seen.add(t)
    plan.append(dict(no=no,root=dom,domain='www.'+dom,key='www_'+dom.replace('.','_'),prefix='www',line=brand,type='comic' if k in('comic','manju') else 'video',kind=k,ips=['待分配'],live='',want=want,home_title=t,angle='按图片与品牌词对应选片'))
# templates: least used
use=collections.Counter(); comic_ok=set()
for f in glob.glob('../batch_*/plan.json'):
    if 'batch_37' in f: continue
    try:
        for x in json.load(open(f,encoding='utf-8')):
            if 'tpl' in x:
                use[(x['type'],x['tpl'])]+=1
                if x['type']=='comic': comic_ok.add(x['tpl'])
    except Exception as e: pass
vt=list(range(1,101))+list(range(1001,1021)); ct=sorted(comic_ok)
rs2=random.Random(37)
for x in plan:
    pool=vt if x['type']=='video' else ct
    m=min(use[(x['type'],t)] for t in pool); c=[t for t in pool if use[(x['type'],t)]==m]
    x['tpl']=rs2.choice(c); use[(x['type'],x['tpl'])]+=1
print(collections.Counter(x['want'] for x in plan),collections.Counter(x['kind'] for x in plan),len(plan),len(ct))
json.dump(plan,open('plan.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
open('titles_draft.txt','w',encoding='utf-8').write('序号|域名|品牌词|长尾位置|首页标题\n'+'\n'.join('%d|%s|%s|%s|%s'%(x['no'],x['root'],x['line'],'中' if x['want']=='mid' else '尾',x['home_title']) for x in plan))
