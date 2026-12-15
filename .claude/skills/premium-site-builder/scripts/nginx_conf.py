# -*- coding: utf-8 -*-
"""Tuned nginx vhost templates for static SEO sites + an offline structural linter.

用法:
  python nginx_conf.py render --host www.xx.cn --root xx.cn --prefix www [--out xx.cn.conf]
  python nginx_conf.py limits [--out 0.seo_limits.conf]
  python nginx_conf.py lint <conf文件> [...]

模板里带标记的行由服务器端 atomic_deploy.sh 按探测结果启用或删除（fail-closed）：
  #BR#   Brotli（nginx 编译了 brotli 模块才启用）
  #LIM#  limit_req / limit_conn（http 级 0.seo_limits.conf 能被 include 才启用）
  #NOAD# 关闭全局 sub_filter 注入（域名在 /root/no_ad_1000.txt 才启用，与 deploy_remote.sh 一致）
http2 写法按 nginx 版本调整（< 1.25.1 改成 `listen 443 ssl http2;`）。

本地没有 nginx 时，lint 做结构检查：括号/引号配对、语句以分号结束、指令名与所在上下文合法、
每个 server 有 listen/server_name；真正的 `nginx -t` 在服务器上执行，失败自动回滚。
"""
import argparse
import re
import sys

from _common import norm_path, write_text, read_text

CERT_DIR = '/www/server/panel/vhost/cert'
WWW = '/www/wwwroot'
LOGS = '/www/wwwlogs'

# Cloudflare published IPv4 ranges (https://www.cloudflare.com/ips-v4). Only requests that really come
# from these ranges are keyed by CF-Connecting-IP; anyone else is keyed by their own address.
CF_V4 = ['173.245.48.0/20', '103.21.244.0/22', '103.22.200.0/22', '103.31.4.0/22', '141.101.64.0/18',
         '108.162.192.0/18', '190.93.240.0/20', '188.114.96.0/20', '197.234.240.0/22', '198.41.128.0/17',
         '162.158.0.0/15', '104.16.0.0/13', '104.24.0.0/14', '172.64.0.0/13', '131.0.72.0/22']

LIMITS = '''# managed by seo skill: per-client gentle rate limits (http context, included by the panel)
geo $seo_from_cf {
    default 0;
%(cf)s
}
map $seo_from_cf $seo_client {
    0 $binary_remote_addr;
    1 $http_cf_connecting_ip;
}
geo $seo_exempt {
    default 0;
    127.0.0.1 1;
    ::1 1;
}
map $seo_exempt $seo_limit_key {
    1 "";
    default $seo_client;
}
limit_req_zone $seo_limit_key zone=seo_req:20m rate=20r/s;
limit_conn_zone $seo_limit_key zone=seo_conn:20m;
'''

TUNING = '''    server_tokens off;
    sendfile on;
    tcp_nopush on;
    tcp_nodelay on;
    keepalive_timeout 65;
    open_file_cache max=10000 inactive=60s;
    open_file_cache_valid 120s;
    open_file_cache_min_uses 2;
    open_file_cache_errors on;
    gzip on;
    gzip_comp_level 5;
    gzip_min_length 1024;
    gzip_vary on;
    gzip_proxied any;
    gzip_types text/plain text/css text/xml application/xml application/javascript text/javascript application/json image/svg+xml;
    #BR# brotli on;
    #BR# brotli_comp_level 5;
    #BR# brotli_types text/plain text/css text/xml application/xml application/javascript text/javascript application/json image/svg+xml;
    #LIM# limit_req zone=seo_req burst=60 nodelay;
    #LIM# limit_conn seo_conn 40;
    #LIM# limit_req_status 429;
    #LIM# limit_conn_status 429;
'''

SITE = '''    root %(root)s;
    index index.html;
    charset utf-8;
    #NOAD# sub_filter '</body>' '</body>';
%(tuning)s
    location ~* ^/(site\\.json|template\\.json|DEPLOY\\.txt|nginx\\.conf|upload\\.sh)$ { deny all; }
    location ^~ /.well-known/ { allow all; try_files $uri =404; }
    location ~ /\\. { deny all; }
    location ~* \\.(?:mp4|webm|m4v)$ {
        expires 30d;
        add_header Cache-Control "public, immutable, no-transform";
        add_header Accept-Ranges bytes;
        access_log off;
        try_files $uri =404;
    }
    location ~* \\.(?:webp|avif|png|jpe?g|gif|svg|ico)$ {
        expires 30d;
        add_header Cache-Control "public, immutable, no-transform";
        access_log off;
        try_files $uri =404;
    }
    location ~* "^/(?:style|app)\\.[0-9a-f]{8}\\.(?:css|js)$" {
        expires 365d;
        add_header Cache-Control "public, immutable, no-transform";
        access_log off;
        try_files $uri =404;
    }
    location ~* \\.(?:css|js)$ {
        expires 7d;
        add_header Cache-Control "public, no-transform";
        access_log off;
        try_files $uri =404;
    }
    location = /robots.txt { expires 1h; access_log off; try_files $uri =404; }
    location = /sitemap.xml { expires 1h; try_files $uri =404; }
    location = /search { add_header Cache-Control "no-cache, no-transform"; try_files /search/index.html =404; }
    location / {
        add_header Cache-Control "no-cache, no-transform";
        try_files $uri $uri/ =404;
    }
    access_log %(logs)s/%(dir)s.log combined buffer=32k flush=10s;
    error_log %(logs)s/%(dir)s.error.log;
'''

SSL = '''    ssl_certificate %(cert)s/%(dir)s/fullchain.pem;
    ssl_certificate_key %(cert)s/%(dir)s/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384;
    ssl_prefer_server_ciphers off;
    ssl_session_cache shared:SSL:10m;
    ssl_session_timeout 1d;
'''


def render(host, root_domain, prefix):
    """www group: site www.<root> in /www/wwwroot/<root>, bare root 301 -> www.
    other prefixes (ai/mh/hk...): site <host> in /www/wwwroot/<host>."""
    www = prefix in ('www', '@')
    d = root_domain if www else host
    v = dict(root='%s/%s' % (WWW, d), dir=d, cert=CERT_DIR, logs=LOGS, tuning=TUNING)
    ssl = SSL % v
    names80 = '%s %s' % (root_domain, host) if www else host
    out = ['# managed by seo skill (atomic_deploy) for %s' % host,
           'server {', '    listen 80;', '    server_name %s;' % names80,
           '    location ^~ /.well-known/acme-challenge/ { root %s/%s; allow all; }' % (WWW, d),
           '    location / { return 301 https://%s$request_uri; }' % host, '}']
    if www:
        out += ['server {', '    listen 443 ssl;', '    http2 on;', '    server_name %s;' % root_domain,
                ssl.rstrip('\n'), '    return 301 https://%s$request_uri;' % host, '}']
    out += ['server {', '    listen 443 ssl;', '    http2 on;', '    server_name %s;' % host,
            ssl.rstrip('\n'), (SITE % v).rstrip('\n'), '}']
    return '\n'.join(out) + '\n', d


def limits():
    return LIMITS % {'cf': '\n'.join('    %s 1;' % c for c in CF_V4)}


# ------------------------------------------------------------------ offline lint
CTX = {
    'main': {'geo', 'map', 'limit_req_zone', 'limit_conn_zone', 'server'},
    'server': {'listen', 'server_name', 'http2', 'root', 'index', 'charset', 'sub_filter', 'server_tokens', 'sendfile',
               'tcp_nopush', 'tcp_nodelay', 'keepalive_timeout', 'open_file_cache', 'open_file_cache_valid',
               'open_file_cache_min_uses', 'open_file_cache_errors', 'gzip', 'gzip_comp_level', 'gzip_min_length',
               'gzip_vary', 'gzip_proxied', 'gzip_types', 'brotli', 'brotli_comp_level', 'brotli_types', 'limit_req',
               'limit_conn', 'limit_req_status', 'limit_conn_status', 'location', 'access_log', 'error_log',
               'ssl_certificate', 'ssl_certificate_key', 'ssl_protocols', 'ssl_ciphers', 'ssl_prefer_server_ciphers',
               'ssl_session_cache', 'ssl_session_timeout', 'return', 'add_header', 'expires', 'error_page'},
    'location': {'root', 'allow', 'deny', 'return', 'expires', 'add_header', 'access_log', 'try_files', 'index'},
    'geo': None, 'map': None,  # free-form key/value blocks
}
ARGS = {'sendfile': ('on', 'off'), 'tcp_nopush': ('on', 'off'), 'tcp_nodelay': ('on', 'off'), 'gzip': ('on', 'off'),
        'gzip_vary': ('on', 'off'), 'server_tokens': ('on', 'off'), 'open_file_cache_errors': ('on', 'off'),
        'http2': ('on', 'off'), 'brotli': ('on', 'off'), 'ssl_prefer_server_ciphers': ('on', 'off')}


def tokenize(text):
    toks, i, n, line = [], 0, len(text), 1
    while i < n:
        ch = text[i]
        if ch == '\n':
            line += 1; i += 1; continue
        if ch.isspace():
            i += 1; continue
        if ch == '#':
            while i < n and text[i] != '\n':
                i += 1
            continue
        if ch in '{};':
            toks.append((ch, line)); i += 1; continue
        if ch in '"\'':
            j = i + 1
            while j < n and text[j] != ch:
                if text[j] == '\\':
                    j += 1
                if text[j] == '\n':
                    raise ValueError('第 %d 行引号没有闭合' % line)
                j += 1
            if j >= n:
                raise ValueError('第 %d 行引号没有闭合' % line)
            toks.append((text[i:j + 1], line)); i = j + 1; continue
        j = i
        while j < n and not text[j].isspace() and text[j] not in ';{}':
            j += 1
        toks.append((text[i:j], line)); i = j
    return toks


def lint(text):
    """Return list of problems (empty = structurally valid)."""
    errs = []
    try:
        toks = tokenize(text)
    except ValueError as e:
        return [str(e)]
    stack, stmt, servers = ['main'], [], []
    for tok, line in toks:
        if tok == ';':
            if not stmt:
                errs.append('第 %d 行多余的分号' % line); continue
            name, args = stmt[0], stmt[1:]
            ctx = stack[-1]
            allowed = CTX.get(ctx)
            if allowed is not None and name not in allowed:
                errs.append('第 %d 行指令 %s 不能出现在 %s 中' % (line, name, ctx))
            if name in ARGS and (len(args) != 1 or args[0] not in ARGS[name]):
                errs.append('第 %d 行 %s 参数应为 %s' % (line, name, '/'.join(ARGS[name])))
            if servers and ctx == 'server':
                servers[-1].add(name)
            stmt = []
        elif tok == '{':
            if not stmt:
                errs.append('第 %d 行 { 前没有指令' % line); continue
            name = stmt[0]
            ctx = stack[-1]
            allowed = CTX.get(ctx)
            if allowed is not None and name not in allowed:
                errs.append('第 %d 行块 %s 不能出现在 %s 中' % (line, name, ctx))
            if name == 'location' and len(stmt) < 2:
                errs.append('第 %d 行 location 缺少匹配规则' % line)
            if name == 'server':
                servers.append(set())
            stack.append(name if name in CTX else 'location')
            stmt = []
        elif tok == '}':
            if stmt:
                errs.append('第 %d 行语句 %s 缺少分号' % (line, stmt[0])); stmt = []
            if len(stack) == 1:
                errs.append('第 %d 行多余的 }' % line)
            else:
                stack.pop()
        else:
            stmt.append(tok)
    if stmt:
        errs.append('文件末尾语句 %s 缺少分号' % stmt[0])
    if len(stack) != 1:
        errs.append('括号没有闭合（还剩 %d 层）' % (len(stack) - 1))
    for i, s in enumerate(servers):
        for need in ('listen', 'server_name'):
            if need not in s:
                errs.append('第 %d 个 server 缺少 %s' % (i + 1, need))
    return errs


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('render')
    p.add_argument('--host', required=True)
    p.add_argument('--root', required=True)
    p.add_argument('--prefix', required=True)
    p.add_argument('--out')
    p = sub.add_parser('limits')
    p.add_argument('--out')
    p = sub.add_parser('lint')
    p.add_argument('files', nargs='+')
    a = ap.parse_args()
    if a.cmd in ('render', 'limits'):
        text = render(a.host, a.root, a.prefix)[0] if a.cmd == 'render' else limits()
        errs = lint(text)
        if errs:
            sys.exit('模板自检失败: %s' % errs)
        if a.out:
            write_text(norm_path(a.out), text)
        else:
            print(text)
        return
    bad = 0
    for f in a.files:
        errs = lint(read_text(norm_path(f)))
        print('%s: %s' % (f, '结构正常' if not errs else '; '.join(errs)))
        bad += bool(errs)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
