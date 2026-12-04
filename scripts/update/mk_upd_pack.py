# -*- coding: utf-8 -*-
"""为「更新前500条」每个站生成: upd_info.md(站点信息卡) + assets/_cand/ 候选图(视频站: film_pool 10张+sheet.png; 漫画/短剧用 pick_set.py 另跑)
用法: python mk_upd_pack.py <sites_json> [start end]   sites_json: list of {no,root,dir,pf,line,...}"""

import sys as _sys, os as _os
_sys.path.insert(0, _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')))
from seo_config import WORKDIR, SERVER_IP, SSH_PORT, SSH_KEY, SSH, WEST_USER, WEST_API_KEY

import sys, os, re, json, random, glob, shutil
import numpy as np
from PIL import Image, ImageDraw
W = WORKDIR + os.sep
POOL = W + '建站素材池/'
rows = json.load(open(sys.argv[1], encoding='utf-8'))
a, b = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, len(rows))
BLOCK = set(json.load(open(POOL + 'block_images.json', encoding='utf-8')))
eb = W + '静态站更新/extra_block.txt'
if os.path.exists(eb): BLOCK |= set(x.strip() for x in open(eb, encoding='utf-8') if x.strip())

def dh(p):
    try:
        im = Image.open(p).convert('L').resize((9, 8)); x = np.asarray(im, dtype=np.int16)
        return int(''.join('1' if v else '0' for v in (x[:, 1:] > x[:, :-1]).flatten()), 2)
    except Exception: return None
FILM = [f for f in glob.glob(POOL + 'film_pool/*') if f.lower().endswith(('.png', '.jpg', '.jpeg')) and os.path.basename(f) not in BLOCK]
FH = {f: dh(f) for f in FILM}

def meta(html, name):
    m = re.search(r'<meta name="%s" content="(.*?)"' % name, html); return m.group(1) if m else ''

for r in rows[a:b]:
    sd = W + '建站批量/' + r['dir']; pf = r['pf']
    c = json.load(open(sd + '/content.json', encoding='utf-8'))
    html = open(sd + '/build/index.html', encoding='utf-8').read()
    title = re.search(r'<title>(.*?)</title>', html).group(1)
    L = ['# 站点信息卡: %s (%s)\n' % (r['root'], c['line']),
         '- 品牌词(line): **%s**' % c['line'], '- 域名: www.%s' % r['root'], '- 首页title: %s' % title,
         '- 首页description: %s' % meta(html, 'description'), '- 首页keywords: %s' % meta(html, 'keywords'),
         '- 站点类型: %s' % {'v': '视频站(封面+10秒短片)', 'd': '短剧站(封面+4集)', 'c': '漫画站(封面+4话各3页)'}[pf],
         '- 站内现有作品: %d 条\n' % sum(len(ch['items']) for ch in c['channels']), '## 频道(slug | 名称 | 简介)']
    tags = set()
    for ch in c['channels']:
        L.append('- %s | %s | %s' % (ch['slug'], ch['name'], ch['desc']))
        for it in ch['items']: tags.update(it['tags'])
    L.append('\n## 站内已有标签(tags 只能从这里选)\n' + ' / '.join(sorted(tags)))
    L.append('\n## 各频道最后一条(文风与结构样板; 新内容放进哪个频道就照那个频道样板写)')
    for ch in c['channels']:
        it = ch['items'][-1]
        L.append('\n### 频道 %s (%s) 样板 %s\n- title: %s\n- summary: %s\n- tags: %s\n- 正文段落数: %d\n- body:\n%s' % (
            ch['slug'], ch['name'], it['id'], it['title'], it['summary'], it['tags'], len([p for p in it['body'].split('\n\n') if p.strip()]), it['body']))
        for k in ('episodes', 'chapters'):
            if k in it:
                L.append('- %s(样板结构): %s' % (k, json.dumps(it[k], ensure_ascii=False)[:700]))
    open(sd + '/upd_info.md', 'w', encoding='utf-8').write('\n'.join(L))
    cd = sd + '/assets/_cand'
    if pf == 'v':
        shutil.rmtree(cd, ignore_errors=True); os.makedirs(cd)
        used = [dh(f) for f in glob.glob(sd + '/assets/covers/*.jpg')]; used = [u for u in used if u is not None]
        rs = random.Random(r['no'] * 7919); cands = FILM[:]; rs.shuffle(cands); pick = []
        for f in cands:
            h = FH[f]
            if h is None or any(bin(h ^ u).count('1') <= 5 for u in used): continue
            if any(bin(h ^ FH[p]).count('1') <= 5 for p in pick): continue
            pick.append(f)
            if len(pick) == 10: break
        sh = Image.new('RGB', (5 * 360, 2 * 300), 'white'); dr = ImageDraw.Draw(sh); mp = {}
        for i, f in enumerate(pick):
            nm = 'cand_%02d%s' % (i + 1, os.path.splitext(f)[1].lower()); shutil.copy(f, cd + '/' + nm); mp[nm] = os.path.basename(f)
            im = Image.open(f).convert('RGB'); im.thumbnail((350, 290)); sh.paste(im, ((i % 5) * 360, (i // 5) * 300))
            dr.rectangle([(i % 5) * 360, (i // 5) * 300, (i % 5) * 360 + 34, (i // 5) * 300 + 26], fill='red'); dr.text(((i % 5) * 360 + 6, (i // 5) * 300 + 6), str(i + 1), fill='white')
        sh.save(cd + '/sheet.png'); json.dump(mp, open(cd + '/cands.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(r['no'], r['root'], 'ok', flush=True)
