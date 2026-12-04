# -*- coding: utf-8 -*-
"""500站更新后的 IndexNow 推送(必应+Yandex): 分批调用 push_only.py。用法: python push_all_upd.py [起 止]"""

import sys as _sys, os as _os
_sys.path.insert(0, _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')))
from seo_config import WORKDIR, SERVER_IP, SSH_PORT, SSH_KEY, SSH, WEST_USER, WEST_API_KEY

import json, os, sys, subprocess, re
W = WORKDIR + os.sep
HERE = W + '静态站更新/'
res = {r['no']: r for r in json.load(open(HERE + 'upd_results_final.json', encoding='utf-8'))}
a = {r['no']: r for r in json.load(open(W + '建站批量/upd_sites_436.json', encoding='utf-8')) + json.load(open(W + '建站批量/upd_sites_64_stale.json', encoding='utf-8'))}
items = []
for no in sorted(res):
    r = res[no]; sd = W + '建站批量/' + a[no]['dir']
    sp = json.load(open(sd + '/new_item.json', encoding='utf-8')); nid = r['new']
    urlp = {'v': 'video', 'd': 'drama', 'c': 'comic'}[nid[0]]
    items.append('%s|https://www.%s|%s|%s|%s' % (r['root'], r['root'], urlp, nid, sp['channel']))
lo, hi = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, len(items))
env = dict(os.environ, PYTHONUTF8='1', PYTHONIOENCODING='utf-8'); out = open(HERE + 'push_all_upd.log', 'a', encoding='utf-8')
for i in range(lo, hi, 25):
    chunk = items[i:min(i + 25, hi)]
    p = subprocess.run(['python', HERE + 'push_only.py'] + chunk, capture_output=True, text=True, encoding='utf-8', errors='replace', env=env, timeout=600)
    out.write(p.stdout); out.flush(); print(i, '批完成', flush=True)
out.close()
