import json,re,glob,os,sys,collections
plan={x['key']:x for x in json.load(open('plan.json',encoding='utf-8'))}
def fix(s,comic):
    v='阅读' if comic else '观看'
    s=s.replace('免费追更','免费'+v).replace('在线追更','在线'+v).replace('追更','持续'+v) if False else s
    s=s.replace('免费追更','免费'+v).replace('在线追更','在线'+v).replace('每日追更','每日'+v).replace('追更',v)
    s=s.replace('完整版','高清版').replace('全片','整段' if not comic else '整页').replace('全篇','整篇').replace('全集','合集')
    return s
def walk(o,comic):
    if isinstance(o,dict): return {a:walk(b,comic) for a,b in o.items()}
    if isinstance(o,list): return [walk(x,comic) for x in o]
    if isinstance(o,str): return fix(o,comic)
    return o
n=0
for f in glob.glob('sites/*/content.json'):
    k=os.path.basename(os.path.dirname(f))
    if k not in plan: continue
    c=json.load(open(f,encoding='utf-8')); comic=plan[k]['type']=='comic'
    ht=c.get('home_title'); c2=walk(c,comic); c2['home_title']=ht  # 首页标题不动
    if c2!=c: json.dump(c2,open(f,'w',encoding='utf-8'),ensure_ascii=False,indent=1); n+=1
print('已修改',n,'个站')
