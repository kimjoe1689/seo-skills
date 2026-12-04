# -*- coding: utf-8 -*-
"""批量: 对 assign 清单里每个站(已有 new_item.json) 执行 patch(dry→apply) + fix_lastmod + verify_patch + 关键词/品牌规则检查。
用法: python run_patch_all.py <assign_files逗号分隔|all> [--workers N]   输出 upd_results.json"""

import sys as _sys, os as _os
_sys.path.insert(0, _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')))
from seo_config import WORKDIR, SERVER_IP, SSH_PORT, SSH_KEY, SSH, WEST_USER, WEST_API_KEY

import sys, os, re, json, subprocess, glob, concurrent.futures as cf
W = WORKDIR + os.sep
HERE = W + '静态站更新/'
DAY = '2026-11-22'
arg = sys.argv[1]; workers = int(sys.argv[sys.argv.index('--workers') + 1]) if '--workers' in sys.argv else 3
NOS = set(int(x) for x in arg[4:].split(',')) if arg.startswith('nos:') else None
files = sorted(glob.glob(HERE + 'upd_assign_[0-9]*.txt')) if (arg == 'all' or NOS) else [HERE + 'upd_assign_%s.txt' % x for x in arg.split(',')]
sites = []
for f in files:
    for l in open(f, encoding='utf-8'):
        p = [x.strip() for x in l.split('|')]
        if len(p) >= 5 and (NOS is None or int(p[0]) in NOS): sites.append(dict(no=int(p[0]), root=p[1], dir=p[2], typ=p[3], line=p[4]))
env = dict(os.environ, PYTHONUTF8='1', PYTHONIOENCODING='utf-8')
def run(*a): return subprocess.run(['python'] + list(a), capture_output=True, text=True, encoding='utf-8', errors='replace', env=env, cwd=HERE)
LEX = ['在线观看', '在线看', '免费观看', '免费在线', '高清', '超清', '蓝光', '不卡顿', '流畅', '影视资源', '影视', '电影', '电视剧', '剧集', '综艺', '动漫', '短剧', '短视频', '视频', '片库', '片单', '每日更新', '持续更新', '更新', '国产电影', '经典影片', '热门剧集', '资源', '播放', '在线阅读', '免费阅读', '漫画', '韩漫', '日漫', '影院', '传媒', '观影', '追剧']
def terms_of(sd, line):
    t = open(sd + '/upd_info.md', encoding='utf-8').read()
    kw = re.search(r'首页keywords: (.*)', t); ds = re.search(r'首页description: (.*)', t); tt = re.search(r'首页title: (.*)', t)
    pool = (kw.group(1) if kw else '') + ' ' + (ds.group(1) if ds else '') + ' ' + (tt.group(1) if tt else '')
    pool = pool.replace(line, '')
    return [w for w in LEX if w in pool], []
def one(s):
    sd = s['dir']; r = dict(no=s['no'], root=s['root'], line=s['line'], status='?', msgs=[])
    ni = sd + '/new_item.json'
    if not os.path.exists(ni): r['status'] = 'MISSING'; return r
    try: spec = json.load(open(ni, encoding='utf-8'))
    except Exception as e: r['status'] = 'BADJSON'; r['msgs'].append(str(e)[:80]); return r
    if spec.get('skip'): r['status'] = 'SKIP'; r['msgs'].append(str(spec['skip'])[:100]); return r
    # 规则检查(主抓关键词/品牌属性)
    line = s['line']; body = spec.get('body', ''); title = spec.get('title', '')
    bc = body.count(line); ks, ph = terms_of(sd, line)
    hit = [k for k in ks + ph if k in (title + spec.get('summary', '') + body)]
    if not title.startswith(line): r['msgs'].append('标题未以品牌词开头')
    if not (2 <= bc <= 4): r['msgs'].append('正文品牌词%d次(要2~4)' % bc)
    need = 2 if len(ks) >= 2 else 1
    if len(set(hit)) < need: r['msgs'].append('站点关键词命中%d个(要>=%d): %s' % (len(set(hit)), need, ks[:8]))
    r['brand_cnt'] = bc; r['kw_hit'] = sorted(set(hit))[:6]
    pv = sd + '/new_item_prev.json'
    if os.path.exists(pv):
        pc = json.load(open(pv, encoding='utf-8')).get('cover', '')
        if pc and pc == spec.get('cover'): r['msgs'].append('封面与此前新增作品相同')
    cf_ = os.path.join(sd, 'assets', '_cand', spec.get('cover', ''))
    if not os.path.exists(cf_): r['msgs'].append('封面文件不存在: ' + str(spec.get('cover'))); r['status'] = 'NOCOVER'; return r
    cjd = json.load(open(sd + '/content.json', encoding='utf-8'))
    ex = [it['id'] for ch in cjd['channels'] for it in ch['items'] if it['title'] == spec['title']]
    if ex:
        r['new'] = ex[0]; r['already'] = True
        v = run('verify_patch.py', sd); vl = (v.stdout or '').strip().split(chr(10))[-1]; r['verify'] = vl
        r['status'] = 'OK' if (' OK ' in vl and not r['msgs']) else ('RULEWARN' if ' OK ' in vl else 'VERIFYFAIL'); return r
    p = run('patch_site.py', sd, ni, DAY)
    r['patch_rc'] = p.returncode; out = (p.stdout or '').strip().split('\n')[-1]
    if p.returncode != 0:
        r['status'] = 'PATCHFAIL'; r['msgs'].append((out + ' ' + (p.stderr or '')[-200:])[:300]); return r
    p = run('patch_site.py', sd, ni, DAY, '--apply')
    if p.returncode != 0: r['status'] = 'APPLYFAIL'; r['msgs'].append(((p.stdout or '')[-150:] + (p.stderr or '')[-150:])[:300]); return r
    try: r['new'] = json.loads(out)['new']
    except Exception: pass
    run('fix_lastmod.py', sd, DAY)
    run('fix_dup_brand.py', sd)
    v = run('verify_patch.py', sd); vl = (v.stdout or '').strip().split('\n')[-1]
    r['verify'] = vl
    r['status'] = 'OK' if (' OK ' in vl and not r['msgs']) else ('RULEWARN' if ' OK ' in vl else 'VERIFYFAIL')
    return r
res = []
with cf.ThreadPoolExecutor(workers) as ex:
    for r in ex.map(one, sites):
        res.append(r); print(r['no'], r['root'], r['status'], '|'.join(r['msgs'])[:120], flush=True)
out = HERE + 'upd_results_%s.json' % ('test' if NOS else (arg.replace(',', '_') if arg != 'all' else 'all'))
json.dump(res, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
import collections
print(collections.Counter(r['status'] for r in res))
