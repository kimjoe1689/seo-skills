# -*- coding: utf-8 -*-
"""规划一批站点: 取域名 -> 取词(台账游标) -> 随机抽模板 -> 写 plan.json 并更新台账
用法: python plan_batch.py --batch 01 --counts @=4,www=4,hk=14,mh=15,ai=13"""
import subprocess, re, argparse, csv, json, os, random, socket, sys, collections
import concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *

ap = argparse.ArgumentParser()
ap.add_argument('--batch', required=True)
ap.add_argument('--counts', required=True, help='前缀=数量,逗号分隔, 例 @=4,www=4,hk=14,mh=15,ai=13')
a = ap.parse_args()
counts = {k: int(v) for k, v in (x.split('=') for x in a.counts.split(','))}
bdir = os.path.join(BATCH_ROOT, 'batch_' + a.batch)
if os.path.exists(os.path.join(bdir, 'plan.json')):
    print('该批次 plan.json 已存在, 重试请直接使用, 不重新抽取'); sys.exit(1)
os.makedirs(bdir, exist_ok=True)

led = load_ledger()
led.setdefault('done_hosts', [h['domain'] for h in led['allocated']])
led.setdefault('skipped_hosts', {})
led.setdefault('templates_used', {})
if not led['templates_used']:
    for h in led['allocated']: led['templates_used'].setdefault(h['type'], []).append(h['tpl'])
led['version'] = 3

L = [l.strip().split('|') for l in open(DOMAIN_FILE, encoding='utf-8-sig') if l.strip()]
rows = []; seen_h = set()
for p, d in L:
    h = host_of(p, d)
    if h in seen_h: continue
    seen_h.add(h); rows.append(('www' if p == '@' else p, d, h))
done = set(led['done_hosts'])
todo = [r for r in rows if r[2] not in done and r[2] not in led['skipped_hosts']]


def res(h):
    try: ips = sorted(set(x[4][0] for x in socket.getaddrinfo(h, 443, socket.AF_INET)))
    except Exception: ips = []
    if ips and all(i.startswith(IP_PREFIX_66) for i in ips): return ips
    try:
        out = subprocess.run(['nslookup', h, '8.8.8.8'], capture_output=True, text=True, encoding='gbk', errors='replace', timeout=20).stdout
        pub = sorted(set(re.findall(r'(\d+\.\d+\.\d+\.\d+)', out.split(h, 1)[-1])) - {'8.8.8.8'})
        if pub: return pub
    except Exception: pass
    return ips


picked = []
need = dict(counts)
for p in counts:
    cand = [r for r in todo if r[0] == p]
    with cf.ThreadPoolExecutor(20) as ex: ips = list(ex.map(lambda r: res(r[2]), cand))
    for r, ip in zip(cand, ips):
        if need[p] == 0: break
        if not ip or not all(i.startswith(IP_PREFIX_66) for i in ip):
            led['skipped_hosts'][r[2]] = '解析:' + (','.join(ip) if ip else '无解析')
            continue
        picked.append((r, ip)); need[p] -= 1
if any(need.values()): print('警告: 域名不足', need)

rows_t = list(csv.reader(open(TPL_CSV, encoding='utf-8-sig')))[1:]
TPL = {}
for r in rows_t:
    tp = r[1].split('_')[0]
    TPL.setdefault(tp, []).append(dict(idx=int(r[1].split('_')[1]), layout=r[2].split()[0], style=r[3], ratio=r[8], nav=r[5]))

rnd = random.SystemRandom()
seq = {}; cur = {'video': led['video_cursor'], 'comic': led['comic_cursor'], 'drama': led['drama_cursor']}
for tp in cur: seq[tp] = line_sequence(tp)
used_t = {tp: collections.Counter(led['templates_used'].get(tp, [])) for tp in TPL}
lay_cnt = {tp: collections.Counter() for tp in TPL}; sty_cnt = {tp: collections.Counter() for tp in TPL}
plan = []
for (p, d, host), ips in picked:
    tp = TYPE_OF[p]
    s, nbase = seq[tp]
    if cur[tp] >= len(s): print('词库用尽', tp); sys.exit(1)
    line = s[cur[tp]]; cur[tp] += 1
    allowed = [t for t in TPL[tp] if not (tp != 'video' and t['ratio'] == '16/9')]
    lo = min(used_t[tp][t['idx']] for t in allowed)
    cands = [t for t in allowed if used_t[tp][t['idx']] == lo]
    best = min((lay_cnt[tp][t['layout']], sty_cnt[tp][t['style']]) for t in cands)
    pool = [t for t in cands if (lay_cnt[tp][t['layout']], sty_cnt[tp][t['style']]) == best]
    t = rnd.choice(pool)
    used_t[tp][t['idx']] += 1; lay_cnt[tp][t['layout']] += 1; sty_cnt[tp][t['style']] += 1
    key = host.replace('.', '_')
    plan.append(dict(key=key, prefix=p, type=tp, root=host[4:] if host.startswith('www.') else host, domain=host,
                     line=line, line_no=cur[tp], line_is_azu=(cur[tp] - 1) >= nbase, tpl=t['idx'], layout=t['layout'], style=t['style'], ratio=t['ratio'], ips=ips))
json.dump(plan, open(os.path.join(bdir, 'plan.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

led['video_cursor'], led['comic_cursor'], led['drama_cursor'] = cur['video'], cur['comic'], cur['drama']
for tp in used_t: led['templates_used'][tp] = sorted(used_t[tp].elements())
for x in plan:
    led['allocated'].append(dict(key=x['key'], prefix=x['prefix'], domain=x['domain'], type=x['type'], tpl=x['tpl'], line=x['line'], line_no=x['line_no'], batch=a.batch))
    led['done_hosts'].append(x['domain'])
led.setdefault('batches', {})[a.batch] = dict(count=len(plan), status='planned')
save_ledger(led)
print('批次 %s: %d 站' % (a.batch, len(plan)))
for x in plan: print(x['key'], x['type'], 'video_%03d' % x['tpl'] if x['type'] == 'video' else '%s_%03d' % (x['type'], x['tpl']), x['layout'], x['style'], '|', x['line'])
print('跳过的域名(解析不在66):', {k: v for k, v in led['skipped_hosts'].items()})
