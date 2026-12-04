# -*- coding: utf-8 -*-
"""仓库内路径与服务器配置。一律从仓库根目录 config.json 读取（可用 SEO_CONFIG 覆盖）。"""
import os, json

_PIPELINE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.abspath(os.path.join(_PIPELINE, '..'))
SKILL = os.path.abspath(os.path.join(SCRIPTS, '..'))
# skill/premium-site-builder -> 上两级 = 仓库根
WORKDIR = os.path.abspath(os.path.join(SKILL, '..', '..'))

CFG_PATH = os.environ.get('SEO_CONFIG') or os.path.join(WORKDIR, 'config.json')
if not os.path.isfile(CFG_PATH):
    example = os.path.join(WORKDIR, 'config.example.json')
    raise SystemExit('缺少配置文件: %s\n请复制 %s 为 config.json 后填写。' % (CFG_PATH, example))

with open(CFG_PATH, encoding='utf-8') as _f:
    CFG = json.load(_f)


def _p(*parts):
    return os.path.normpath(os.path.join(*parts))


def resolve(path):
    """相对路径相对 WORKDIR；绝对路径原样返回。"""
    if not path:
        return path
    return path if os.path.isabs(path) else _p(WORKDIR, path)


_paths = CFG.get('paths') or {}
_server = CFG.get('server') or {}
_libs = _paths.get('keyword_libs') or {}
_bing = CFG.get('bing') or {}
_cf = CFG.get('cloudflare') or {}
_west = CFG.get('west_dns') or {}
_local = CFG.get('local') or {}

HOME = WORKDIR
WORK = WORKDIR
BATCH_ROOT = resolve(_paths.get('batch_root') or '建站批量')
STATE = resolve(_paths.get('state_dir') or 'build-site-state')
LEDGER = os.path.join(STATE, 'allocation.json')
POOL = resolve(_paths.get('asset_pool') or 'data/asset_pool')
TPL_ROOT = resolve(_paths.get('templates') or 'templates/独立模板_300')
TPL_CSV = resolve(_paths.get('template_csv') or os.path.join(_paths.get('templates') or 'templates/独立模板_300', '模板清单.csv'))
DOMAIN_FILE = resolve(_paths.get('domain_list') or 'data/domains.txt')
LIBS = {
    'video': resolve(_libs.get('video') or 'data/keywords/video.txt'),
    'comic': resolve(_libs.get('comic') or 'data/keywords/comic.txt'),
    'drama': resolve(_libs.get('drama') or 'data/keywords/drama.txt'),
}
AZU = resolve(_paths.get('azu_keywords') or 'data/keywords/azu.txt')

TYPE_OF = {'@': 'video', 'www': 'video', 'hk': 'video', 'mh': 'comic', 'ai': 'drama'}
PREFIX_OF_TYPE = {'video': 'www', 'comic': 'mh', 'drama': 'ai'}

SERVER_IP = str(_server.get('ip') or '127.0.0.1')
SSH_PORT = str(_server.get('ssh_port') or 22)
SSH_KEY = str(_server.get('ssh_key') or '')
SITE_ROOT = str(_server.get('site_root') or '/www/wwwroot')
IP_PREFIX_66 = tuple(_server.get('ip_prefixes') or [])

BAIDU_TONGJI_ID = str(CFG.get('baidu_tongji_id') or '')

BING_API_KEYS = list(_bing.get('api_keys') or [])
BING_BIND_IPS = list(_bing.get('bind_ips') or [])

CF_API_TOKEN = str(_cf.get('api_token') or os.environ.get('CF_API_TOKEN') or '')
CF_ACCOUNT_ID = str(_cf.get('account_id') or '')

WEST_DNS = _west
WEST_USER = str(_west.get('username') or '')
WEST_API_KEY = str(_west.get('api_key') or _west.get('api_password') or '')
WEST_ENABLED = bool(_west.get('enabled'))

LOCAL = _local
ENABLED_TYPES = list(_local.get('enabled_types') or ['drama', 'video', 'comic'])
TEMPLATE_MAX = {
    'drama': int(_local.get('drama_template_max') or 50),
    'video': int(_local.get('video_template_max') or 50),
    'comic': int(_local.get('comic_template_max') or 50),
}
DRAMA_TEMPLATE_MAX = TEMPLATE_MAX['drama']
PYTHON = str(_local.get('python') or '') or None

_ssh = ['ssh']
if SSH_KEY:
    _ssh += ['-i', SSH_KEY]
_ssh += ['-p', SSH_PORT, '-o', 'StrictHostKeyChecking=no', '-o', 'ConnectTimeout=30', 'root@' + SERVER_IP]
SSH = _ssh


def load_ledger():
    if not os.path.isfile(LEDGER):
        return {
            'version': 3,
            'allocated': [],
            'done_hosts': [],
            'skipped_hosts': {},
            'templates_used': {'drama': [], 'video': [], 'comic': []},
            'cursors': {'drama': 0, 'video': 0, 'comic': 0},
        }
    d = json.load(open(LEDGER, encoding='utf-8'))
    d.setdefault('templates_used', {})
    for tp in ('drama', 'video', 'comic'):
        d['templates_used'].setdefault(tp, [])
    d.setdefault('cursors', {'drama': 0, 'video': 0, 'comic': 0})
    d.setdefault('done_hosts', [])
    d.setdefault('skipped_hosts', {})
    d.setdefault('allocated', [])
    return d


def save_ledger(d):
    os.makedirs(STATE, exist_ok=True)
    tmp = LEDGER + '.tmp'
    json.dump(d, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    os.replace(tmp, LEDGER)


def read_lines(path):
    if not os.path.isfile(path):
        return []
    txt = open(path, 'rb').read().decode('utf-8-sig')
    return [l.rstrip('\r') for l in txt.split('\n') if l.strip()]


def azu_groups():
    out = {'video': [], 'comic': [], 'drama': []}
    if not os.path.isfile(AZU):
        return out
    sec = None
    for l in read_lines(AZU):
        s = l.strip()
        if s.startswith('【'):
            sec = 'video' if '视频' in s else 'comic' if '漫画' in s else 'drama' if '短剧' in s else None
            continue
        if sec:
            out[sec].append(s)
    return out


def line_sequence(tp):
    base = [l.strip() for l in read_lines(LIBS[tp])]
    seq = list(base)
    if tp in ('video', 'drama'):
        az = azu_groups()[tp]
        seen = set(base)
        for w in az:
            if tp == 'video' and '剧' in w:
                continue
            if w in seen:
                continue
            seen.add(w)
            seq.append(w)
    return seq, len(base)


def host_of(prefix, domain):
    if prefix == '@':
        return 'www.' + domain
    if prefix in ('www', 'hk', 'mh', 'ai', 'zh', 'wap'):
        if domain.startswith(prefix + '.'):
            return domain
        # ai|example.test -> ai.example.test OR for www use www.example.test
        if prefix == 'www':
            return 'www.' + domain
        return '%s.%s' % (prefix, domain)
    return domain


def root_of(domain_or_host):
    """从主机名取根域（最后两段，粗略）。"""
    parts = domain_or_host.split('.')
    if len(parts) <= 2:
        return domain_or_host
    # www.example.com -> example.com; ai.example.test -> example.test
    return '.'.join(parts[-2:])


def scp_base():
    base = ['-P', SSH_PORT, '-o', 'StrictHostKeyChecking=no', '-o', 'ServerAliveInterval=15', '-o', 'ConnectTimeout=30']
    if SSH_KEY:
        base = ['-i', SSH_KEY] + base
    return base


def parse_domain_row(line):
    """解析域名表一行。

    支持:
      prefix|root.domain
      prefix|root.domain|关键词|配词...
      prefix<TAB>root.domain[<TAB>关键词整行]
    返回 dict: prefix, root, host, type, line(可选关键词整行)
    """
    raw = line.strip()
    if not raw or raw.startswith('#'):
        return None
    if '\t' in raw:
        parts = [p.strip() for p in raw.split('\t') if p.strip()]
        prefix = parts[0]
        root = parts[1]
        kw = parts[2] if len(parts) > 2 else None
    else:
        parts = [p.strip() for p in raw.split('|') if p.strip()]
        if len(parts) < 2:
            raise ValueError('域名行格式错误（需要 prefix|domain）: ' + raw)
        prefix, root = parts[0], parts[1]
        kw = '|'.join(parts[2:]) if len(parts) > 2 else None
    prefix = prefix.lower()
    if prefix not in TYPE_OF and prefix not in ('zh', 'wap', 'm'):
        raise ValueError('未知前缀 %s（期望 @/www/hk/mh/ai）: %s' % (prefix, raw))
    # zh/wap/m 归入 video
    tp = TYPE_OF.get(prefix) or 'video'
    host = host_of(prefix if prefix != '@' else '@', root)
    if prefix == '@':
        host = 'www.' + root
    return {
        'prefix': 'www' if prefix == '@' else prefix,
        'root': root,
        'host': host,
        'type': tp,
        'line': kw,
        'raw': raw,
    }
