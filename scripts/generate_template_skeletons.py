# -*- coding: utf-8 -*-
"""批量生成独立模板骨架（可复用）。

用法:
  python scripts/generate_template_skeletons.py
  python scripts/generate_template_skeletons.py --types video,comic --count 50
  python scripts/generate_template_skeletons.py --types drama --count 50 --verify-only

说明:
  - 读取 engine/specs_{type}.json 的前 N 套规格，调用 core.make_site + write_site
  - 默认不覆盖已完整的 drama_001~050
  - 占位符使用引擎规范 {{SITE_NAME}} 等（不是 [[...]]）
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENGINE = ROOT / 'skill' / 'premium-site-builder' / 'scripts'
sys.path.insert(0, str(ENGINE))

from engine import core  # noqa: E402

TYPES_DIR = core.TYPES_DIR  # video/comic/drama -> 中文目录名
NEED_FILES = ('index.html', 'list.html', 'detail.html', 'style.css', 'app.js', 'template.json')
PLACEHOLDERS = ('{{SITE_NAME}}', '{{SITE_DESC}}', '{{SITE_KEYWORDS}}', '{{DOMAIN}}', '{{YEAR}}')
BANNED = ('正版', '授权', '官方', '独家', '下载', '会员', '追更', '全集', '全网热播', '高清正片', '演示简介', '演示/', '占位文本')


def tpl_root() -> Path:
    cfg = ROOT / 'config.json'
    if cfg.is_file():
        paths = json.load(open(cfg, encoding='utf-8')).get('paths') or {}
        rel = paths.get('templates') or 'templates/独立模板_300'
        return (ROOT / rel).resolve() if not os.path.isabs(rel) else Path(rel)
    return (ROOT / 'templates' / '独立模板_300').resolve()


def site_dir(root: Path, tp: str, idx: int) -> Path:
    return root / TYPES_DIR[tp] / ('%s_%03d' % (tp, idx))


def is_complete(d: Path) -> bool:
    if not d.is_dir():
        return False
    return all((d / f).is_file() for f in NEED_FILES)


def verify_one(d: Path, check_banned: bool = True) -> list[str]:
    errs = []
    if not is_complete(d):
        missing = [f for f in NEED_FILES if not (d / f).is_file()]
        return ['缺文件: ' + ','.join(missing)]
    meta = json.load(open(d / 'template.json', encoding='utf-8'))
    ph = meta.get('placeholders') or []
    for p in PLACEHOLDERS:
        if p not in ph:
            errs.append('template.json 缺占位符 ' + p)
    html = ''.join(open(d / f, encoding='utf-8', errors='replace').read() for f in ('index.html', 'list.html', 'detail.html'))
    for p in ('{{SITE_NAME}}', '{{SITE_DESC}}', '{{DOMAIN}}', '{{YEAR}}', '{{SITE_KEYWORDS}}'):
        if p not in html:
            errs.append('HTML 未见 ' + p)
    if check_banned:
        for w in BANNED:
            if w in html:
                errs.append('含红线词: ' + w)
                break
    return errs


def generate_one(root: Path, tp: str, idx: int, spec: dict, force: bool = False) -> str:
    d = site_dir(root, tp, idx)
    if d.exists() and is_complete(d) and not force:
        return 'skip'
    S = core.make_site(tp, idx, spec, spec['seed'], build=True)
    core.write_site(S, str(root))
    errs = verify_one(d)
    if errs:
        raise SystemExit('%s 生成后校验失败: %s' % (d, errs[:5]))
    return 'wrote'


def diversity_report(root: Path, tp: str, count: int) -> dict:
    layouts, styles, heroes, cards = [], [], [], []
    for i in range(1, count + 1):
        meta = json.load(open(site_dir(root, tp, i) / 'template.json', encoding='utf-8'))
        layouts.append(meta.get('layout'))
        styles.append(meta.get('style'))
        heroes.append(meta.get('hero'))
        cards.append(meta.get('card'))
    return {
        'layouts': dict(Counter(layouts)),
        'styles_unique': len(set(styles)),
        'heroes_unique': len(set(heroes)),
        'cards_unique': len(set(cards)),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--types', default='drama,video,comic')
    ap.add_argument('--count', type=int, default=50)
    ap.add_argument('--force', action='store_true', help='强制覆盖已存在模板')
    ap.add_argument('--verify-only', action='store_true')
    ap.add_argument('--skip-drama-write', action='store_true', default=True,
                    help='默认不重写已有完整 drama（可用 --force 覆盖）')
    a = ap.parse_args()
    types = [t.strip() for t in a.types.split(',') if t.strip()]
    root = tpl_root()
    root.mkdir(parents=True, exist_ok=True)
    print('TPL_ROOT', root)

    for tp in types:
        specs = core.get_specs(tp)
        if len(specs) < a.count:
            raise SystemExit('%s specs 仅 %d 套 < %d' % (tp, len(specs), a.count))
        wrote = skipped = 0
        for i in range(1, a.count + 1):
            d = site_dir(root, tp, i)
            if a.verify_only:
                errs = verify_one(d)
                if errs:
                    print('FAIL', d.name, errs[:3])
                continue
            # drama: 默认保留已有完整套
            force = a.force
            if tp == 'drama' and is_complete(d) and not force:
                skipped += 1
                continue
            sp = dict(specs[i - 1])
            if isinstance(sp.get('inter'), list):
                sp['inter'] = set(sp['inter'])
            if isinstance(sp.get('cols'), list):
                sp['cols'] = tuple(sp['cols'])
            st = generate_one(root, tp, i, sp, force=force)
            if st == 'skip':
                skipped += 1
            else:
                wrote += 1
                if wrote % 10 == 0:
                    print('  %s wrote %d/%d' % (tp, wrote, a.count), flush=True)
        if a.verify_only:
            ok = sum(1 for i in range(1, a.count + 1) if not verify_one(site_dir(root, tp, i)))
            print('%s verify ok=%d/%d' % (tp, ok, a.count))
            continue
        # 终检：保留的旧 drama 只验结构；新写模板验红线词
        bad = []
        for i in range(1, a.count + 1):
            check_ban = not (tp == 'drama' and not a.force)
            e = verify_one(site_dir(root, tp, i), check_banned=check_ban)
            if e:
                bad.append((i, e[:2]))
        div = diversity_report(root, tp, a.count)
        print('%s done wrote=%d skipped=%d bad=%d diversity=%s' % (tp, wrote, skipped, len(bad), div))
        if bad:
            print('  first bad:', bad[0])
            raise SystemExit(1)


if __name__ == '__main__':
    main()
