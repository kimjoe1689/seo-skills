# 用法: python state.py NN  检查每站: 本地content含新标题? build_patch存在? build已含新id? 线上已含新id?
import sys,json,re,urllib.request,os
for nn in sys.argv[1:]:
  c={'notpatched':0,'patch_pending':0,'swapped_live':0,'swapped_notlive':0}; bad=[]
  for l in open('assign_%s.txt'%nn,encoding='utf-8'):
    q=[x.strip() for x in l.split('|')]; no,root,d=int(q[0]),q[1],q[2]
    s=json.load(open(d+'/new_item.json',encoding='utf-8')); cj=json.load(open(d+'/content.json',encoding='utf-8'))
    ids=[it['id'] for ch in cj['channels'] for it in ch['items'] if it['title']==s['title']]
    if not ids: c['notpatched']+=1; continue
    nid=ids[0]
    if os.path.isdir(d+'/build_patch'): c['patch_pending']+=1; continue
    try:
      h=urllib.request.urlopen(urllib.request.Request('https://www.%s/sitemap.xml'%root,headers={'User-Agent':'Googlebot/2.1'}),timeout=20).read().decode('utf-8','ignore')
      live='/%s/'%nid in h
    except Exception as e: live=False
    if live: c['swapped_live']+=1
    else: c['swapped_notlive']+=1; bad.append(no)
  print(nn,c,bad,flush=True)
