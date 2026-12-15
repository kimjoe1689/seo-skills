# -*- coding: utf-8 -*-
"""Shared helpers for the Claude Code skill scripts (stdlib only, Windows-safe).

- Repo root / config.json discovery (SEO_CONFIG env var wins), BOM-tolerant UTF-8.
- Path normalisation for Windows paths such as D:\\Study\\SEO\\..., ~ and %VAR%.
- Text IO that always writes UTF-8 without BOM and LF line endings.
- One-connection SSH runner: the remote script is sent on stdin to `bash -s`
  after CRLF -> LF conversion, so Windows line endings never reach bash.
"""
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

HERE = Path(__file__).resolve().parent


def repo_root():
    env = os.environ.get('SEO_WORKDIR')
    if env:
        return norm_path(env)
    for p in [HERE] + list(HERE.parents):
        if (p / 'config.example.json').exists() or (p / 'START_HERE.md').exists():
            return p
    return Path.cwd()


def norm_path(p, base=None):
    """Accept D:\\a\\b, D:/a/b, ~/x, %USERPROFILE%\\x, $HOME/x; relative -> base (default repo root)."""
    if p is None:
        return None
    s = os.path.expandvars(os.path.expanduser(str(p).strip().strip('"').strip("'")))
    s = s.replace('\\', '/')
    path = Path(s)
    if not path.is_absolute():
        path = Path(base or repo_root()) / path
    return path


def read_text(p):
    """Read UTF-8 (BOM tolerated), normalise CRLF/CR to LF."""
    data = Path(p).read_bytes()
    return data.decode('utf-8-sig').replace('\r\n', '\n').replace('\r', '\n')


def write_text(p, s):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    s = s.replace('\r\n', '\n').replace('\r', '\n')
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        f.write(s)


def load_json(p):
    return json.loads(read_text(p))


def dump_json(p, obj):
    write_text(p, json.dumps(obj, ensure_ascii=False, indent=1) + '\n')


def load_config():
    env = os.environ.get('SEO_CONFIG')
    path = norm_path(env) if env else repo_root() / 'config.json'
    if not path.exists():
        sys.exit('找不到配置文件 %s（复制 config.example.json 为 config.json，或设置 SEO_CONFIG）' % path)
    return load_json(path)


def short_hash(*parts, n=6):
    return hashlib.sha1('|'.join(str(x) for x in parts).encode('utf-8')).hexdigest()[:n]


def file_sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def ssh_cmd(cfg):
    """Build the ssh argv from config.json server.*.

    server.ssh_host (an alias in ~/.ssh/config) wins; otherwise ip/ssh_port/ssh_key.
    The key path goes through norm_path so Windows paths and ~ both work.
    """
    sv = cfg.get('server') or {}
    base = ['ssh', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=20', '-o', 'StrictHostKeyChecking=accept-new',
            '-o', 'ServerAliveInterval=30', '-o', 'ServerAliveCountMax=6']  # a silently dropped link fails in ~3 min instead of hanging
    if sv.get('ssh_host'):
        return base + [sv['ssh_host']]
    ip = sv.get('ip') or ''
    if not ip or ip.startswith('YOUR_'):
        sys.exit('config.json 的 server.ip 未填写，无法 SSH')
    cmd = base + ['-p', str(sv.get('ssh_port') or 22)]
    key = sv.get('ssh_key')
    if key:
        kp = norm_path(key)
        if not kp.exists():
            sys.exit('SSH 密钥不存在: %s（检查 config.json server.ssh_key）' % kp)
        cmd += ['-i', str(kp)]
    return cmd + ['%s@%s' % (sv.get('ssh_user') or 'root', ip)]


def run_remote(cfg, script, timeout=600):
    """Run a bash script on the server over ONE ssh connection (fail2ban-friendly)."""
    script = script.replace('\r\n', '\n').replace('\r', '\n')
    r = subprocess.run(ssh_cmd(cfg) + ['bash -s'], input=script.encode('utf-8'),
                       capture_output=True, timeout=timeout)
    return r.returncode, r.stdout.decode('utf-8', 'replace'), r.stderr.decode('utf-8', 'replace')
