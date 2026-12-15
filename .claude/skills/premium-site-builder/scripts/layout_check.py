# -*- coding: utf-8 -*-
"""无头浏览器版面验收：PC 1440×900 + 手机 390×844，各抽首页/频道/专题/作品/分集/FAQ 页。

用法: python layout_check.py --site <build> [--chrome <chrome.exe>] [--json out.json] [--pages /,/faq/]

断言（任一不过即退出码 1）:
  - 作品/分集页播放器在 <main> 里、16:9；电脑端实际渲染宽度 ≥ 640px，手机端 ≥ 屏宽 85%
  - 播放器底部控制条上没有任何其他元素（elementFromPoint 取样）
  - 文字不压图片/视频，卡片互不重叠，页面无横向溢出
  - 手机端底部没有 fixed/sticky 悬浮元素（悬浮气泡）
  - 零 JS 异常、零 console.error、同源资源零加载错误
只用系统已装的 Chrome/Edge + Node（≥22），不安装任何依赖；本机起一个临时 HTTP 服务读 build 目录。
"""
import argparse
import functools
import http.server
import json
import re
import os
import shutil
import socketserver
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

CANDIDATES = [r'C:\Program Files\Google\Chrome\Application\chrome.exe', r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',
              r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe', '/usr/bin/google-chrome', '/usr/bin/chromium',
              '/usr/bin/chromium-browser', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome']


def find_chrome(opt):
    for c in [opt] + CANDIDATES + [shutil.which('chrome'), shutil.which('google-chrome'), shutil.which('chromium')]:
        if c and Path(c).is_file():
            return c
    raise SystemExit('找不到 Chrome/Edge，用 --chrome 指定')


def pick_pages(site):
    site = Path(site)
    out = [{'url': '/', 'kind': 'home'}, {'url': '/faq/', 'kind': 'faq'}]
    for pat, kind in (('channel/*/index.html', 'channel'), ('tag/*/index.html', 'tag'), ('video/*/index.html', 'detail'),
                      ('drama/*/index.html', 'detail'), ('comic/*/index.html', 'detail'), ('drama/*/episode/*/index.html', 'sub'),
                      ('comic/*/chapter/*/index.html', 'sub')):
        hits = sorted(site.glob(pat))
        if hits:
            rel = hits[0].relative_to(site).as_posix()[:-len('index.html')]
            from urllib.parse import quote
            out.append({'url': '/' + quote(rel), 'kind': kind})
    return out


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class Server(socketserver.ThreadingTCPServer):
    daemon_threads = True

    def handle_error(self, request, client_address):  # browser closing keep-alive sockets is normal
        pass


def run(site, chrome=None, pages=None, base=None):
    site = Path(site).resolve()
    node = shutil.which('node')
    if not node:
        raise SystemExit('需要 Node.js ≥ 22')
    srv = None
    if not base:  # local build served on a loopback port; with --base the live site is checked instead
        srv = Server(('127.0.0.1', 0), functools.partial(Quiet, directory=str(site)))
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        base = 'http://127.0.0.1:%d' % srv.server_address[1]
    prof = tempfile.mkdtemp(prefix='seo_layout_')
    proc = subprocess.Popen([find_chrome(chrome), '--headless=new', '--remote-debugging-port=0', '--user-data-dir=' + prof,
                             '--no-first-run', '--no-default-browser-check', '--disable-gpu', '--mute-audio',
                             '--disable-extensions', 'about:blank'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        port_file = Path(prof) / 'DevToolsActivePort'
        for _ in range(150):
            if port_file.exists() and port_file.read_text().strip():
                break
            time.sleep(0.1)
        port = port_file.read_text().split()[0]
        pg = pages or pick_pages(site)
        r = subprocess.run([node, str(Path(__file__).with_name('layout_check.mjs')), port, base, json.dumps(pg)],
                           capture_output=True, text=True, encoding='utf-8', timeout=600)
        if r.returncode != 0 or not r.stdout.strip():
            raise SystemExit('浏览器检查失败: %s' % (r.stderr or r.stdout).strip()[:900])
        return json.loads(r.stdout.strip().splitlines()[-1])
    finally:
        # stop only the browser this script started (its own process tree)
        if os.name == 'nt':
            subprocess.run(['taskkill', '/PID', str(proc.pid), '/T', '/F'], capture_output=True)
        else:
            proc.terminate()
        try:
            proc.wait(10)
        except subprocess.TimeoutExpired:
            proc.kill()
        if srv:
            srv.shutdown()
        for _ in range(20):  # Chrome releases its profile files a moment after exit
            shutil.rmtree(prof, ignore_errors=True)
            if not os.path.exists(prof):
                break
            time.sleep(0.25)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--site', required=True)
    ap.add_argument('--chrome')
    ap.add_argument('--pages', help='逗号分隔的 URL，默认自动抽样')
    ap.add_argument('--json')
    ap.add_argument('--base', help='线上站点根地址，如 https://www.example.com（页面清单仍取自 --site 的本地 build）')
    a = ap.parse_args()
    if a.base and not re.fullmatch(r'https?://[a-z0-9.-]+(:\d+)?', a.base.rstrip('/')):
        raise SystemExit('--base 只写协议加主机，例如 https://www.example.com')
    pages = [{'url': u, 'kind': 'page'} for u in a.pages.split(',')] if a.pages else None
    if pages and any(not x['url'].startswith('/') for x in pages):
        raise SystemExit('--pages 要写站内路径，例如 /,/faq/（Git Bash 下先设 MSYS_NO_PATHCONV=1）')
    res = run(a.site, a.chrome, pages, a.base.rstrip('/') if a.base else None)
    bad = [x for x in res if x['problems']]
    for x in res:
        pl = (' 播放器 %dx%d' % (x['player']['w'], x['player']['h'])) if x['player'] else ''
        print('%-6s %-8s %-48s %s%s' % (x['viewport'], x['kind'], x['url'][:48], '通过' if not x['problems'] else '✗ %d 项' % len(x['problems']), pl))
        for p in x['problems'][:6]:
            print('        - ' + p)
    print('版面检查 %d 项 | 通过 %d | 不通过 %d' % (len(res), len(res) - len(bad), len(bad)))
    if a.json:
        Path(a.json).write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
