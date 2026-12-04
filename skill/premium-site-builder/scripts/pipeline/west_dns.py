# -*- coding: utf-8 -*-
"""西部数码 DNS 接口封装。凭据从包根目录 config.json 的 west_dns 读取(不输出、不写入其它文件)。
用法: python west_dns.py list <域名>
      python west_dns.py set <域名> <主机记录 @/www/hk/mh/ai> <IP> [--apply]"""
import hashlib, os, re, sys, urllib.parse, urllib.request

CFG = os.environ.get('SEO_CONFIG', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', 'config.json'))
URL = 'https://api.west.cn/API/v2/domain/dns/'


def creds():
    import json
    c = json.load(open(CFG, encoding='utf-8'))['west_dns']
    user = c.get('user') or c.get('username') or ''
    raw = c.get('api_password') or c.get('api_key') or ''
    return user, hashlib.md5(raw.encode()).hexdigest()


def call(**kw):
    user, key = creds()
    kw.update(username=user, apikey=key)
    data = urllib.parse.urlencode(kw).encode()
    r = urllib.request.urlopen(urllib.request.Request(URL, data=data), timeout=30)
    raw = r.read()
    for enc in ('utf-8', 'gbk'):
        try: return raw.decode(enc)
        except UnicodeDecodeError: pass
    return raw.decode('utf-8', 'replace')


if __name__ == '__main__':
    if sys.argv[1] == 'list':
        print(call(act='dnsrec.list', domain=sys.argv[2], limit=100)[:3000])
    elif sys.argv[1] == 'set':
        dom, host, ip = sys.argv[2:5]
        print('将设置 %s.%s -> %s' % (host, dom, ip))
        if '--apply' in sys.argv:
            print(call(act='dnsrec.update', domain=dom, hostname=host, record_type='A', record_value=ip, record_line='')[:600])
