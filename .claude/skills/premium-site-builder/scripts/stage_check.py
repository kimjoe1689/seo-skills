# -*- coding: utf-8 -*-
"""Self-check one built site directory before it goes live (stdlib only, Python 3.6+ so it
also runs on the server against the staged copy).

用法: python stage_check.py <站点目录> [--manifest files.json]
检查:
  - index.html、robots.txt、sitemap.xml 存在；没有 0 字节文件；没有 template.json 等内部文件
  - 每个 HTML: 能解析、<html>/<head>/<body> 成对、只有一个 <title>
  - 所有站内链接（href）指向存在的文件或目录 index.html（死链）
  - 所有 img/src、video/poster、source/src、link/href、script/src 的站内资源存在且 > 0 字节
  - 媒体（图片/视频）不得引用外站 URL（禁止盗链）；统计代码等外部 script 允许
  - <video> 必须带 poster、controls、playsinline、preload="metadata"
  - CSS 花括号配对、引用的 url(...) 资源存在
  - --manifest 给出时，文件清单与大小必须与打包时一致（上传不完整就拦下）
退出码 0 = 可以发布。
"""
import json
import os
import re
import sys
from html.parser import HTMLParser
from urllib.parse import unquote, urlparse

MEDIA = re.compile(r'\.(mp4|webm|m4v|jpe?g|png|webp|gif|svg|avif|ico)$', re.I)
FORBIDDEN = ('template.json', 'site.json', 'DEPLOY.txt', 'upload.sh')


class P(HTMLParser):
    def __init__(self):
        HTMLParser.__init__(self, convert_charrefs=True)
        self.refs = []
        self.videos = []
        self.counts = {}
        self.titles = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.counts[tag] = self.counts.get(tag, 0) + 1
        if tag == 'video':
            self.videos.append(a)
        if tag == 'title':
            self.titles += 1
        for k in ('href', 'src', 'poster'):
            v = a.get(k)
            if v:
                self.refs.append((tag, k, v, a.get('rel') or ''))

    def handle_endtag(self, tag):
        self.counts['/' + tag] = self.counts.get('/' + tag, 0) + 1


def target(site, url):
    path = unquote(url.split('#')[0].split('?')[0])
    if not path.startswith('/'):
        return None
    p = os.path.join(site, path.lstrip('/'))
    if os.path.isdir(p):
        p = os.path.join(p, 'index.html')
    return p


def check(site, manifest=None):
    errs = []
    for need in ('index.html', 'robots.txt', 'sitemap.xml'):
        if not os.path.isfile(os.path.join(site, need)):
            errs.append('缺少 ' + need)
    files = []
    for root, dirs, fs in os.walk(site):
        dirs[:] = [d for d in dirs if d != '.well-known']
        for f in fs:
            full = os.path.join(root, f)
            rel = os.path.relpath(full, site).replace(os.sep, '/')
            files.append(rel)
            if f in FORBIDDEN:
                errs.append('内部文件不得公开: ' + rel)
            if os.path.getsize(full) == 0:
                errs.append('0 字节文件: ' + rel)
    if manifest:
        want = manifest
        have = dict((r, os.path.getsize(os.path.join(site, r))) for r in files)
        miss = [r for r in want if r not in have]
        diff = [r for r in want if r in have and have[r] != want[r]]
        if miss:
            errs.append('上传不完整，缺 %d 个文件，例如 %s' % (len(miss), miss[0]))
        if diff:
            errs.append('%d 个文件大小与打包时不同，例如 %s' % (len(diff), diff[0]))
    seen_missing = set()
    for rel in files:
        if not rel.endswith('.html'):
            continue
        full = os.path.join(site, rel)
        try:
            text = open(full, encoding='utf-8').read()
        except UnicodeDecodeError:
            errs.append('%s 不是 UTF-8' % rel)
            continue
        p = P()
        try:
            p.feed(text)
            p.close()
        except Exception as e:
            errs.append('%s HTML 解析失败: %s' % (rel, e))
            continue
        for t in ('html', 'head', 'body'):
            if p.counts.get(t, 0) != 1 or p.counts.get('/' + t, 0) != 1:
                errs.append('%s <%s> 标签不成对' % (rel, t))
        for v in p.videos:
            miss = [k for k in ('poster', 'controls', 'playsinline') if k not in v]
            if v.get('preload') != 'metadata':
                miss.append('preload="metadata"')
            if miss:
                errs.append('%s <video> 缺少 %s' % (rel, ', '.join(miss)))
        if p.titles != 1:
            errs.append('%s <title> 数量 %d' % (rel, p.titles))
        for tag, attr, url, rel_attr in p.refs:
            if url.startswith(('mailto:', 'javascript:', 'data:', '#', 'tel:')):
                continue
            u = urlparse(url)
            if u.scheme in ('http', 'https') or url.startswith('//'):
                if tag in ('img', 'video', 'source') or (attr in ('src', 'poster') and MEDIA.search(u.path)):
                    errs.append('%s 媒体引用外站(盗链): %s' % (rel, url))
                continue
            if not url.startswith('/'):
                errs.append('%s 使用相对链接: %s' % (rel, url))
                continue
            t = target(site, url)
            key = (url, t)
            if not t or not os.path.isfile(t):
                if key not in seen_missing:
                    seen_missing.add(key)
                    errs.append('%s %s 指向不存在的 %s' % (rel, 'href' if attr == 'href' else attr, url))
            elif MEDIA.search(t) and os.path.getsize(t) == 0:
                errs.append('%s 媒体为 0 字节: %s' % (rel, url))
    for rel in files:
        if rel.endswith('.css'):
            css = open(os.path.join(site, rel), encoding='utf-8', errors='replace').read()
            body = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
            if body.count('{') != body.count('}'):
                errs.append('%s 花括号不配对' % rel)
            for u in re.findall(r'url\(\s*[\'"]?(/[^)\'"]+)', body):
                t = target(site, u)
                if not t or not os.path.isfile(t):
                    errs.append('%s url() 资源不存在: %s' % (rel, u))
    return errs, len(files)


def file_manifest(site):
    out = {}
    for root, dirs, fs in os.walk(site):
        for f in fs:
            full = os.path.join(root, f)
            out[os.path.relpath(full, site).replace(os.sep, '/')] = os.path.getsize(full)
    return out


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    site = sys.argv[1]
    man = None
    if '--manifest' in sys.argv:
        man = json.load(open(sys.argv[sys.argv.index('--manifest') + 1], encoding='utf-8'))
    errs, n = check(site, man)
    print('文件 %d | 问题 %d' % (n, len(errs)))
    for e in errs[:40]:
        print(' - ' + e)
    sys.exit(1 if errs else 0)


if __name__ == '__main__':
    main()
