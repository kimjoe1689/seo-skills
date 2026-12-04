# -*- coding: utf-8 -*-
"""按 content.json 重新渲染并检查批次内所有站(渲染器/统计代码更新后使用)。用法: python rebuild_batch.py --batch 01 [--only k1,k2]"""
import argparse, json, os, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *

ap = argparse.ArgumentParser()
ap.add_argument('--batch', required=True)
ap.add_argument('--only')
a = ap.parse_args()
bdir = os.path.join(BATCH_ROOT, 'batch_' + a.batch)
plan = json.load(open(os.path.join(bdir, 'plan.json'), encoding='utf-8'))
if a.only: plan = [x for x in plan if x['key'] in a.only.split(',')]
bad = 0
for x in plan:
    sd = os.path.join(bdir, 'sites', x['key'])
    shutil.rmtree(os.path.join(sd, 'build'), ignore_errors=True)
    r = subprocess.run([sys.executable, os.path.join(SCRIPTS, 'build_site.py'), '--content', os.path.join(sd, 'content.json'), '--assets', os.path.join(sd, 'assets'), '--type', x['type'], '--template-index', str(x['tpl']), '--out', os.path.join(sd, 'build')], capture_output=True, text=True, encoding='utf-8')
    r2 = subprocess.run([sys.executable, os.path.join(SCRIPTS, 'check_site.py'), '--site', os.path.join(sd, 'build'), '--line', x['line'], '--type', x['type']], capture_output=True, text=True, encoding='utf-8')
    ok = r.returncode == 0 and r2.returncode == 0
    if not ok: bad += 1; print('失败', x['key'], (r.stdout + r2.stdout)[-300:])
print('完成 %d 站, 失败 %d' % (len(plan), bad))
