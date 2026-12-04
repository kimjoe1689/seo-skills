# -*- coding: utf-8 -*-
import sys,os,json,time,tempfile
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
B='{{WORKDIR}}/建站批量/batch_37/'
plan=json.load(open(B+'plan.json',encoding='utf-8'))
JS='''var iw=window.innerWidth;var imgs=[].slice.call(document.images);var bad=imgs.filter(function(i){return i.complete&&i.naturalWidth==0}).length;
var h1=document.querySelector('h1');var hb=h1?h1.getBoundingClientRect():null;
return {sw:document.documentElement.scrollWidth,iw:iw,imgs:imgs.length,bad:bad,h1h:hb?Math.round(hb.height):-1,h1fs:h1?getComputedStyle(h1).fontSize:'',h:document.documentElement.scrollHeight,t:document.title}'''
def mk(mobile):
    o=Options();o.add_argument('--headless=new');o.add_argument('--no-sandbox');o.add_argument('--disable-gpu');o.add_argument('--user-data-dir='+tempfile.mkdtemp());o.add_argument('--allow-file-access-from-files')
    if mobile: o.add_experimental_option('mobileEmulation',{'deviceMetrics':{'width':390,'height':844,'pixelRatio':2}})
    else: o.add_argument('--window-size=1280,900')
    d=webdriver.Chrome(options=o);d.set_page_load_timeout(60);return d
part=int(sys.argv[1]);parts=int(sys.argv[2]);res={}
drs={'d':mk(False),'m':mk(True)}
for idx,p in list(enumerate(plan,1))[part::parts]:
    url='http://127.0.0.1:%d/'%(9800+idx); r={}
    for k,d in drs.items():
        try:
            d.get(url);time.sleep(1.2)
            for _ in range(8): d.execute_script('window.scrollBy(0,document.documentElement.scrollHeight/6)');time.sleep(0.4)
            time.sleep(1.5);r[k]=d.execute_script(JS)
        except Exception as e: r[k]={'err':repr(e)[:80]}
    res[p['key']]=r
    flag=[]
    for k in 'dm':
        x=r[k]
        if 'err' in x: flag.append(k+':err')
        else:
            if x['sw']>x['iw']+1: flag.append(k+':overflow%d>%d'%(x['sw'],x['iw']))
            if x['bad']: flag.append(k+':badimg%d'%x['bad'])
            if x['h1h']>260: flag.append(k+':h1high%d'%x['h1h'])
    print(p['key'],'FLAG' if flag else 'ok',flag,flush=True)
json.dump(res,open(B+'qa37_%d.json'%part,'w',encoding='utf-8'),ensure_ascii=False)
for d in drs.values(): d.quit()
