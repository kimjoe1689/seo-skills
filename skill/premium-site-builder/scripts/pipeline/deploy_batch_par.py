# -*- coding: utf-8 -*-
"""打包通过验收的站点 -> 上传66 -> 远程部署。用法: python deploy_batch.py --batch 01 [--only key1,key2] [--dry]
只部署 build/ 存在且 check_site 0 错误的站; 凭据不写入任何文件。"""
import argparse, json, os, subprocess, sys, tarfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *

ap = argparse.ArgumentParser()
ap.add_argument('--batch', required=True)
ap.add_argument('--only')
ap.add_argument('--dry', action='store_true')
a = ap.parse_args()
bdir = os.path.join(BATCH_ROOT, 'batch_' + a.batch)
plan = json.load(open(os.path.join(bdir, 'plan.json'), encoding='utf-8'))
if a.only: plan = [x for x in plan if x['key'] in a.only.split(',')]
ok = []
for x in plan:
    b = os.path.join(bdir, 'sites', x['key'], 'build')
    if not os.path.isdir(b): print('跳过(无build)', x['key']); continue
    r = subprocess.run([sys.executable, os.path.join(SCRIPTS, 'check_site.py'), '--site', b, '--line', x['line'], '--type', x['type']], capture_output=True, text=True, encoding='utf-8')
    if r.returncode != 0: print('跳过(check未过)', x['key']); continue
    ok.append(x)
print('可部署', len(ok), '/', len(plan))
if a.dry or not ok: sys.exit(0)
groups = []; cur = []; cur_sz = 0
for x in ok:
    b = os.path.join(bdir, 'sites', x['key'], 'build')
    sz = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(b) for f in fs)
    if cur and cur_sz + sz > 120e6: groups.append(cur); cur = []; cur_sz = 0
    cur.append(x); cur_sz += sz
if cur: groups.append(cur)
hosts = os.path.join(bdir, 'batch_hosts.txt')
with open(hosts, 'w', encoding='utf-8', newline=chr(10)) as f:
    for x in ok: f.write('%s %s %s %s' % (x['prefix'], x['domain'], x['root'], x['ips'][0]) + chr(10))
base = scp_base()
SSH_BASE = list(SSH)
subprocess.run(SSH_BASE + ['rm -f /tmp/batch_sites*.tar'])
import concurrent.futures
tars = []
for gi, g in enumerate(groups):
    tar = os.path.join(bdir, 'batch_sites_%02d.tar' % gi)
    with tarfile.open(tar, 'w') as t:
        for x in g: t.add(os.path.join(bdir, 'sites', x['key'], 'build'), arcname=x['domain'])
    tars.append((gi, tar, len(g)))
def up(item):
    gi, tar, n = item
    for attempt in range(6):
        print('上传 %d/%d (%d 站, %.0f MB) 第%d次' % (gi + 1, len(groups), n, os.path.getsize(tar) / 1e6, attempt + 1), flush=True)
        r = subprocess.run(['scp'] + base + [tar, 'root@%s:/tmp/' % SERVER_IP])
        if r.returncode == 0:
            print('完成 %d/%d' % (gi + 1, len(groups)), flush=True); return True
        time.sleep(15)
    return False
with concurrent.futures.ThreadPoolExecutor(max_workers=int(os.environ.get('UPW', '8'))) as ex:
    res = list(ex.map(up, tars))
if not all(res):
    print('上传失败, 中止(服务器未改动)'); sys.exit(1)
for _, tar, _ in tars: os.remove(tar)
subprocess.run(['scp'] + base + [hosts, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'deploy_remote.sh'), 'root@%s:/tmp/' % SERVER_IP], check=True)
subprocess.run(SSH_BASE + ['sed -i "s/\r$//" /tmp/deploy_remote.sh /tmp/batch_hosts.txt; bash /tmp/deploy_remote.sh; rm -f /tmp/deploy_remote.sh /tmp/batch_hosts.txt'], check=False)
