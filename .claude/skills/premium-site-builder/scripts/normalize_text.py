# -*- coding: utf-8 -*-
"""把要上传/执行的文本文件统一成 UTF-8（无 BOM）+ LF 换行。

用法:
  python normalize_text.py <目录或文件> [...] [--check]
默认处理 .html .css .js .xml .txt .json .sh .conf .md .py；--check 只报告不改。
不是合法 UTF-8 的文件只报告、不动（避免把 GBK 文件改坏）。
"""
import argparse
import sys
from pathlib import Path

from _common import norm_path

EXT = {'.html', '.htm', '.css', '.js', '.xml', '.txt', '.json', '.sh', '.conf', '.md', '.py'}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('paths', nargs='+')
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args()
    files = []
    for p in a.paths:
        p = norm_path(p)
        files += [f for f in p.rglob('*') if f.is_file() and f.suffix.lower() in EXT] if p.is_dir() else [p]
    fixed, bad, need = 0, [], 0
    for f in files:
        b = f.read_bytes()
        try:
            s = b.decode('utf-8-sig')
        except UnicodeDecodeError:
            bad.append(f)
            continue
        n = s.replace('\r\n', '\n').replace('\r', '\n').encode('utf-8')
        if n != b:
            need += 1
            if not a.check:
                f.write_bytes(n)
                fixed += 1
    print('文件 %d | %s %d | 非 UTF-8 %d' % (len(files), '需修正' if a.check else '已修正', need if a.check else fixed, len(bad)))
    for f in bad[:20]:
        print(' 非 UTF-8:', f)
    sys.exit(1 if bad or (a.check and need) else 0)


if __name__ == '__main__':
    main()
