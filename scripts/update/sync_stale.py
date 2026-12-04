# -*- coding: utf-8 -*-
"""把「线上已被之前几轮更新过」的站，本机 build/content.json 同步成线上状态。
用法: python sync_stale.py <sites_json> <live_dir>   (live_dir 里是从线上下载的页面文件, 每个根域一个目录)"""

import sys as _sys, os as _os
_sys.path.insert(0, _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')))
from seo_config import WORKDIR, SERVER_IP, SSH_PORT, SSH_KEY, SSH, WEST_USER, WEST_API_KEY

import sys, os, re, json, shutil, urllib.parse
W = os.path.join(WORKDIR, '建站批量') + os.sep
rows = json.load(open(sys.argv[1], encoding='utf-8')); LIVE = sys.argv[2]
ok = fail = 0
for r in rows:
    sd = W + r['dir']; lv = os.path.join(LIVE, r['root'])
    try:
        if not os.path.isdir(lv): raise Exception('无线上副本')
        pre = sd + '/build_pre_1122'
        if not os.path.exists(pre):
            os.rename(sd + '/build', pre); shutil.copytree(pre, sd + '/build')
            shutil.copytree(lv, sd + '/build', dirs_exist_ok=True)
        oldsm = open(pre + '/sitemap.xml', encoding='utf-8').read(); newsm = open(sd + '/build/sitemap.xml', encoding='utf-8').read()
        o = set(re.findall(r'/(?:video|drama|comic)/([a-z]\d+)/', oldsm)); n = set(re.findall(r'/(?:video|drama|comic)/([a-z]\d+)/', newsm))
        extra = sorted(n - o); assert len(extra) == 1, extra
        nid = extra[0]
        c = json.load(open(sd + '/content.json', encoding='utf-8'))
        if not any(it['id'] == nid for ch in c['channels'] for it in ch['items']):
            ni = sd + '/new_item.json'
            spec = json.load(open(ni if os.path.exists(ni) else sd + '/new_item_prev.json', encoding='utf-8'))
            m = re.search(r'<loc>[^<]*/(?:video|drama|comic)/%s/</loc><lastmod>([^<]+)</lastmod>' % nid, newsm)
            day = m.group(1) if m else '2026-11-19'
            ch = [x for x in c['channels'] if x['slug'] == spec['channel']][0]
            rec = {'id': nid, 'title': spec['title'], 'cover': 'covers/%s.jpg' % nid, 'summary': spec['summary'], 'body': spec['body'], 'tags': spec['tags'], 'date': day}
            if nid[0] == 'v': rec['media'] = 'videos/%s.mp4' % nid
            if nid[0] == 'd' and 'episodes' in spec: rec['episodes'] = spec['episodes']
            if nid[0] == 'c' and 'chapters' in spec: rec['chapters'] = spec['chapters']
            shutil.copy(sd + '/content.json', sd + '/content.json.bak_pre1122')
            ch['items'].append(rec)
            json.dump(c, open(sd + '/content.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        if os.path.exists(sd + '/new_item.json'): os.replace(sd + '/new_item.json', sd + '/new_item_prev.json')
        if os.path.isdir(sd + '/build_patch'): shutil.rmtree(sd + '/build_patch')
        ok += 1
    except Exception as e:
        fail += 1; print('FAIL', r['no'], r['root'], repr(e)[:120])
print('同步完成 ok', ok, 'fail', fail)
