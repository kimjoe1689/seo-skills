# -*- coding: utf-8 -*-
"""线上版面自检(无头Chrome): 新详情页/首页 在桌面1280和手机390下: 无横向溢出、图片能加载、无控制台严重错误; 截图留档做人工抽看。
用法: python layout_upd.py <results_json> [workers]   输出 upd_layout.json + shots/"""
import sys, os, re, json, time, threading, queue, glob
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
res = json.load(open(sys.argv[1], encoding='utf-8')); workers = int(sys.argv[2]) if len(sys.argv) > 2 else 3
res = [r for r in res if r.get('status') in ('OK', 'RULEWARN') and r.get('new')]
HERE = os.path.dirname(os.path.abspath(__file__)); SH = HERE + '/shots'; os.makedirs(SH, exist_ok=True)
UA = 'Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)'
def mk(w, h, mobile=False):
    import tempfile; o = Options(); o.add_argument('--headless=new'); o.add_argument('--user-data-dir='+tempfile.mkdtemp(prefix='lay_')); o.add_argument('--disable-gpu'); o.add_argument('--disable-dev-shm-usage'); o.add_argument('--no-first-run'); o.add_argument('--no-sandbox'); o.add_argument('--window-size=%d,%d' % (w, h)); o.add_argument('--user-agent=' + UA)
    o.set_capability('goog:loggingPrefs', {'browser': 'SEVERE'})
    if mobile: o.add_experimental_option('mobileEmulation', {'deviceMetrics': {'width': w, 'height': h, 'pixelRatio': 2}, 'userAgent': UA})
    d = webdriver.Chrome(options=o); d.set_page_load_timeout(45); d.set_script_timeout(45); return d
JS = '''
var out={sw:document.documentElement.scrollWidth,iw:window.innerWidth,bad:[]};
window.scrollTo(0,document.body.scrollHeight);
var imgs=[...document.images];
out.nimg=imgs.length;
imgs.forEach(function(i){ if(i.complete && i.naturalWidth===0) out.bad.push((i.currentSrc||i.src).split('/').slice(-2).join('/')); });
var wide=[];[...document.querySelectorAll('body *')].forEach(function(e){var r=e.getBoundingClientRect(); if(r.right>window.innerWidth+2 && r.width>0 && getComputedStyle(e).position!=='fixed') wide.push(e.tagName+'.'+(e.className||'').toString().slice(0,20));});
out.wide=wide.slice(0,3);
return out;'''
def page(d, url, tag, shot=None):
    try: d.get(url)
    except Exception: time.sleep(2); d.get(url)
    time.sleep(1.2); r = d.execute_script(JS); time.sleep(0.8)
    r2 = d.execute_script("return [...document.images].filter(i=>i.complete&&i.naturalWidth===0).map(i=>(i.currentSrc||i.src).split('/').slice(-2).join('/'))")
    r['bad'] = sorted(set(r['bad'] + r2))
    try: logs = [l['message'][:120] for l in d.get_log('browser') if 'favicon' not in l['message']]
    except Exception: logs = []
    r['logs'] = logs[:3]
    if shot:
        d.execute_script('window.scrollTo(0,0)'); time.sleep(0.3); d.save_screenshot(shot)
    ok = r['sw'] <= r['iw'] + 1 and not r['bad']
    return ok, r
Q = queue.Queue(); [Q.put(r) for r in res]; OUT = []; LOCK = threading.Lock()
def worker():
    dd = mk(1280, 900); dm = mk(390, 800, True)
    while True:
        try: r = Q.get_nowait()
        except queue.Empty: break
        root, nid = r['root'], r['new']; urlp = {'v': 'video', 'd': 'drama', 'c': 'comic'}[nid[0]]; base = 'https://www.%s' % root
        o = dict(no=r['no'], root=root, new=nid, fails=[])
        try:
            for nm, d, mob in (('桌面', dd, False), ('手机', dm, True)):
                ok, x = page(d, '%s/%s/%s/' % (base, urlp, nid), nm, SH + '/%d_%s_detail_%s.png' % (r['no'], root, 'm' if mob else 'd'))
                if not ok: o['fails'].append('%s详情页: 溢出%s/%s 坏图%s 宽元素%s' % (nm, x['sw'], x['iw'], x['bad'][:2], x['wide'][:2]))
                if x['logs']: o.setdefault('notes', []).append(nm + '详情页控制台: ' + x['logs'][0])
                ok, x = page(d, base + '/', nm)
                if not ok: o['fails'].append('%s首页: 溢出%s/%s 坏图%s 宽元素%s' % (nm, x['sw'], x['iw'], x['bad'][:2], x['wide'][:2]))
        except Exception as e: o['fails'].append('浏览器异常 ' + repr(e)[:80])
        with LOCK: OUT.append(o); print(o['no'], root, o['fails'][:2] or 'OK', flush=True)
    dd.quit(); dm.quit()
ts = [threading.Thread(target=worker) for _ in range(workers)]; [t.start() for t in ts]; [t.join() for t in ts]
json.dump(OUT, open(HERE + '/upd_layout.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
bad = [o for o in OUT if o['fails']]; print('版面检查', len(OUT), '有问题', len(bad))
