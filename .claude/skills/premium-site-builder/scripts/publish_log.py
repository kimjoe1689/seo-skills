# -*- coding: utf-8 -*-
"""Publish record + 24h / 72h / 7d review sheet for a deployed batch (one row per URL in each site's sitemap).

Columns: 站点, URL, 页面类型, 主词, 首次上线, Google/Bing/Yandex 提交状态, 24h/72h/7d 复盘日期, then empty columns
the operator fills from GSC / Bing Webmaster (收录, 曝光, 点击, CTR, 平均排名, 结论/动作).

Rows are only ever appended: a URL already in the sheet keeps its first-seen time and its filled-in review
columns, so a redeploy never resets the record (no back-dated or refreshed dates).
deploy_atomic.py calls this for the sites that went live; run it by hand for older batches:

  python publish_log.py --batch shen45 [--only a.cn,b.cn] [--when "2026-12-15 23:33"]

Review rules (from the SEO 实战教材, use them when filling the sheet):
  24h  收录？ GSC「网页/编入索引」或 site:完整网址。没收录：查标题/首段/堆词/内链 → 改完重新提交
  72h  曝光/CTR？ GSC「效果」。CTR < 2%：只改标题和描述；查询词跑偏：改首段和 H2
  7d   排名/停留？ 卡第 2 页：补内容、补内链、补长尾 H2；完全没起色：进旧文维护池
  顺序永远是 收录 → 曝光 → CTR → 排名；没有依据不要频繁改 TDK。
"""
import argparse
import csv
import datetime as dt
import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse, unquote

from _common import load_config, load_json, norm_path

COLS = ['站点', 'URL', '页面类型', '主词', '首次上线', 'Google', 'Bing', 'Yandex', '负责人',
        '24h复盘', '72h复盘', '7d复盘', '收录', '曝光', '点击', 'CTR', '平均排名', '结论/动作']


def kind_of(path):
    if path == '/':
        return '首页'
    for pre, k in (('/video/', '作品'), ('/drama/', '作品'), ('/comic/', '作品'), ('/channel/', '频道'), ('/tag/', '专题')):
        if path.startswith(pre):
            return '分集/章节' if path.count('/') > 3 else k
    return '其他'


def main_word(build, path, line):
    f = build / unquote(path).lstrip('/') / 'index.html' if path.endswith('/') else build / unquote(path).lstrip('/')
    if path == '/' or not f.is_file():
        return line
    raw = f.read_text(encoding='utf-8')
    for blob in re.findall(r'<script type="application/ld\+json">(.*?)</script>', raw, re.S):
        if 'BreadcrumbList' in blob:
            try:
                return json.loads(blob)['itemListElement'][-1]['name']
            except (ValueError, KeyError, IndexError):
                break
    m = re.search(r'<h1[^>]*>(.*?)</h1>', raw, re.S)
    return html.unescape(re.sub(r'<[^>]+>', '', m.group(1))).split('｜')[-1].strip() if m else ''


def run(bdir, plan, when):
    out = bdir / 'publish_log.csv'
    rows, seen = [], set()
    if out.exists():
        with open(out, encoding='utf-8-sig', newline='') as f:
            rows = list(csv.DictReader(f))
        seen = {r['URL'] for r in rows}
    t0 = dt.datetime.strptime(when, '%Y-%m-%d %H:%M')
    due = lambda h: (t0 + dt.timedelta(hours=h)).strftime('%Y-%m-%d %H:%M')  # noqa: E731
    added = 0
    for x in plan:
        build = bdir / 'sites' / x['key'] / 'build'
        sm = build / 'sitemap.xml'
        if not sm.is_file():
            print('跳过 %s：没有 build/sitemap.xml' % x['domain'])
            continue
        for loc in re.findall(r'<loc>(.*?)</loc>', sm.read_text(encoding='utf-8')):
            loc = html.unescape(loc.strip())
            if loc in seen:
                continue
            path = urlparse(loc).path or '/'
            rows.append({'站点': x['domain'], 'URL': loc, '页面类型': kind_of(path), '主词': main_word(build, path, x.get('line', '')),
                         '首次上线': when, 'Google': '待提交（sitemap 已写入 robots.txt，GSC 提交站点地图）',
                         'Bing': '待推送（IndexNow）', 'Yandex': '待推送（IndexNow）', '负责人': '',
                         '24h复盘': due(24), '72h复盘': due(72), '7d复盘': due(24 * 7)})
            seen.add(loc)
            added += 1
    with open(out, 'w', encoding='utf-8-sig', newline='') as f:  # BOM so Excel opens the Chinese headers correctly
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, '') for k in COLS})
    print('发布记录：新增 %d 行，共 %d 行 → %s' % (added, len(rows), out))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--batch', required=True)
    ap.add_argument('--only', help='逗号分隔的 key 或域名')
    ap.add_argument('--when', default=dt.datetime.now().strftime('%Y-%m-%d %H:%M'), help='上线时间（默认现在）')
    opt = ap.parse_args()
    cfg = load_config()
    bdir = norm_path((cfg.get('paths') or {}).get('batch_root') or '建站批量') / ('batch_' + opt.batch)
    plan = load_json(bdir / 'plan.json')
    if opt.only:
        want = set(opt.only.split(','))
        plan = [x for x in plan if x['key'] in want or x['domain'] in want]
    if not plan:
        sys.exit('plan.json 里没有匹配的站点')
    run(bdir, plan, opt.when)


if __name__ == '__main__':
    main()
