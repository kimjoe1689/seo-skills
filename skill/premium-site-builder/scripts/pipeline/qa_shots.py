# -*- coding: utf-8 -*-
"""本地起临时服务器给每个站的 build 截图(手机390 + 桌面1280), 并拼成联系表。用法: python qa_shots.py --batch 01 [--only k1,k2]
输出: batch_NN/qa/<key>_m.png, <key>_d.png, qa_sheet_m_*.png"""
import argparse, http.server, json, os, socketserver, subprocess, sys, threading, urllib.parse
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *

CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
ap = argparse.ArgumentParser()
ap.add_argument('--batch', required=True)
ap.add_argument('--only')
a = ap.parse_args()
bdir = os.path.join(BATCH_ROOT, 'batch_' + a.batch)
plan = json.load(open(os.path.join(bdir, 'plan.json'), encoding='utf-8'))
if a.only: plan = [x for x in plan if x['key'] in a.only.split(',')]
plan = [x for x in plan if os.path.isdir(os.path.join(bdir, 'sites', x['key'], 'build'))]
qa = os.path.join(bdir, 'qa'); os.makedirs(qa, exist_ok=True)
INJ = '<style>[class*="_"]{opacity:1!important;transform:none!important}</style></head>'.encode('utf-8')


def serve(root, port):
    class H(http.server.SimpleHTTPRequestHandler):
        def __init__(s, *x, **k): super().__init__(*x, directory=root, **k)
        def log_message(s, *x): pass
        def do_GET(s):
            p = urllib.parse.unquote(s.path.split('?')[0]); fp = os.path.join(root, p.lstrip('/'))
            if os.path.isdir(fp): fp = os.path.join(fp, 'index.html')
            if fp.endswith('.html') and os.path.isfile(fp):
                b = open(fp, 'rb').read().replace(b'</head>', INJ)
                s.send_response(200); s.send_header('Content-Type', 'text/html; charset=utf-8'); s.send_header('Content-Length', str(len(b))); s.end_headers(); s.wfile.write(b); return
            return super().do_GET()
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', port), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def shot(url, w, h, out):
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--virtual-time-budget=6000', '--window-size=%d,%d' % (w, h), '--screenshot=' + out, url],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)


for i, x in enumerate(plan):
    port = 9100 + i
    serve(os.path.join(bdir, 'sites', x['key'], 'build'), port)
    for tag, w, h in (('m', 390, 1700), ('d', 1280, 1500)):
        out = os.path.join(qa, '%s_%s.png' % (x['key'], tag))
        if not os.path.exists(out):
            try: shot('http://127.0.0.1:%d/' % port, w, h, out)
            except Exception as e: print('截图失败', x['key'], tag, e)
    print(x['key'], 'ok', flush=True)

for tag, cols, tw in (('m', 6, 260), ('d', 4, 420)):
    ims = []
    for x in plan:
        p = os.path.join(qa, '%s_%s.png' % (x['key'], tag))
        if os.path.exists(p):
            im = Image.open(p).convert('RGB'); im.thumbnail((tw, 900)); ImageDraw.Draw(im).text((4, 4), x['key'], fill='red'); ims.append(im)
    for part in range(0, len(ims), cols * 2):
        grp = ims[part:part + cols * 2]
        if not grp: continue
        H = max(i.height for i in grp); rows = (len(grp) + cols - 1) // cols
        S = Image.new('RGB', (cols * tw, rows * H), '#333')
        for j, im in enumerate(grp): S.paste(im, ((j % cols) * tw, (j // cols) * H))
        S.save(os.path.join(qa, 'qa_sheet_%s_%d.png' % (tag, part // (cols * 2) + 1)))
print('完成')
