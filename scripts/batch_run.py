# -*- coding: utf-8 -*-
"""批量建站调度入口（构建与部署分离）。

用法:
  python scripts/batch_run.py --batch demo3 --dry-run
  python scripts/batch_run.py --batch demo3 --local-only
  python scripts/batch_run.py --batch demo3 --domains data/domains.txt --dry-run

安全节奏:
  - --dry-run: 只写 plan.json，不渲染、不连服务器
  - --local-only: 本地生成 content + build + check，不部署、不推送
  - 部署需另下指令后走 pipeline/deploy_batch_par.py（本入口默认不触发）
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from seo_config import (
    WORKDIR, BATCH_ROOT, DOMAIN_FILE, LIBS, TEMPLATE_MAX,
    BAIDU_TONGJI_ID, PYTHON, parse_domain_row, load_ledger, save_ledger,
    line_sequence,
)

ROOT = Path(WORKDIR)
BUILD_PY = ROOT / 'skill' / 'premium-site-builder' / 'scripts' / 'build_site.py'
CHECK_PY = ROOT / 'skill' / 'premium-site-builder' / 'scripts' / 'check_site.py'
MAKE_SAMPLE = ROOT / 'scripts' / 'make_type_sample.py'
PY = PYTHON or sys.executable


def read_domain_rows(path: str):
    rows = []
    for i, line in enumerate(open(path, encoding='utf-8-sig'), 1):
        if not line.strip() or line.strip().startswith('#'):
            continue
        try:
            row = parse_domain_row(line)
        except ValueError as e:
            raise SystemExit('域名表 L%d: %s' % (i, e))
        if row:
            rows.append(row)
    return rows


def next_keyword(tp: str, used_lines: set, cursors: dict):
    seq, _ = line_sequence(tp)
    if not seq:
        raise SystemExit('词库为空: %s -> %s' % (tp, LIBS[tp]))
    # 从游标起找未用行
    start = int(cursors.get(tp) or 0)
    for offset in range(len(seq)):
        i = (start + offset) % len(seq)
        line = seq[i]
        if line not in used_lines:
            cursors[tp] = i + 1
            used_lines.add(line)
            return line
    raise SystemExit('类型 %s 词库已用尽' % tp)


def next_template(tp: str, used: dict):
    mx = TEMPLATE_MAX.get(tp) or 50
    taken = set(used.get(tp) or [])
    # 少用优先：从 1..mx 找未用；若全用过则轮转仍允许但警告
    for i in range(1, mx + 1):
        if i not in taken:
            used.setdefault(tp, []).append(i)
            return i
    # 全部用过：选出现次数最少的编号
    from collections import Counter
    c = Counter(used.get(tp) or [])
    pick = min(range(1, mx + 1), key=lambda x: c[x])
    used.setdefault(tp, []).append(pick)
    return pick


def site_key(row):
    host = row['host'].replace('.', '_')
    return '%s_%s' % (row['prefix'], host)


def build_plan(rows, ledger, advance_ledger=False):
    used_lines = {a.get('line') for a in ledger.get('allocated') or [] if a.get('line')}
    used_tpl = {tp: list(v) for tp, v in (ledger.get('templates_used') or {}).items()}
    for tp in ('drama', 'video', 'comic'):
        used_tpl.setdefault(tp, [])
    cursors = dict(ledger.get('cursors') or {})
    plan = []
    for row in rows:
        tp = row['type']
        line = row.get('line') or next_keyword(tp, used_lines, cursors)
        if row.get('line'):
            used_lines.add(line)
        tpl = next_template(tp, used_tpl)
        # canonical content domain: www.root
        root = row['root']
        domain = root if root.startswith('www.') else 'www.' + root
        item = {
            'key': site_key({**row, 'host': domain}),
            'prefix': row['prefix'],
            'root': root,
            'domain': domain,
            'host': domain,
            'type': tp,
            'line': line,
            'tpl': tpl,
            'raw': row.get('raw'),
        }
        plan.append(item)
    if advance_ledger:
        ledger['cursors'] = cursors
        ledger['templates_used'] = used_tpl
        # dry-run 不写入 allocated；local-only 成功后再写
    return plan


def write_plan(batch: str, plan: list, mode: str):
    bdir = Path(BATCH_ROOT) / ('batch_' + batch)
    bdir.mkdir(parents=True, exist_ok=True)
    path = bdir / 'plan.json'
    meta = {
        'batch': batch,
        'mode': mode,
        'created_at': datetime.now().isoformat(timespec='seconds'),
        'count': len(plan),
        'plan': plan,
    }
    path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding='utf-8')
    return path, bdir


def print_plan(plan):
    print('\n分配预览:')
    print('%-6s %-8s %-28s %-8s %-6s %s' % ('#', 'type', 'domain', 'prefix', 'tpl', 'line'))
    for i, x in enumerate(plan, 1):
        print('%-6d %-8s %-28s %-8s %-6s %s' % (i, x['type'], x['domain'], x['prefix'], x['tpl'], x['line']))


def run_local_site(item, bdir: Path):
    """生成占位 content → build → check。单站失败返回错误信息。"""
    sdir = bdir / 'sites' / item['key']
    sdir.mkdir(parents=True, exist_ok=True)
    # 复用 make_type_sample 逻辑：先生成到 samples，再拷到批次目录
    tmp_domain = item['domain']
    cmd = [PY, str(MAKE_SAMPLE), '--type', item['type'], '--template-index', str(item['tpl']),
           '--domain', tmp_domain, '--line', item['line']]
    r = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode != 0:
        return False, 'make_sample失败: %s' % ((r.stderr or r.stdout or '')[-400:])
    spot = ROOT / 'samples' / ('%s_spot' % item['type'])
    src_content = spot / 'content.json'
    src_assets = spot / 'assets'
    if not src_content.is_file():
        return False, '未生成 content.json'
    ct = json.loads(src_content.read_text(encoding='utf-8'))
    ct['domain'] = item['domain']
    if BAIDU_TONGJI_ID:
        ct['hm_extra'] = BAIDU_TONGJI_ID
        ct['hm_only'] = True
    dst_assets = sdir / 'assets'
    if dst_assets.exists():
        shutil.rmtree(dst_assets, ignore_errors=True)
    shutil.copytree(src_assets, dst_assets)
    (sdir / 'content.json').write_text(json.dumps(ct, ensure_ascii=False, indent=2), encoding='utf-8')
    out = sdir / 'build'
    if out.exists():
        shutil.rmtree(out, ignore_errors=True)
    r1 = subprocess.run(
        [PY, str(BUILD_PY), '--content', str(sdir / 'content.json'), '--assets', str(dst_assets),
         '--type', item['type'], '--template-index', str(item['tpl']), '--out', str(out)],
        cwd=str(ROOT), capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r1.returncode != 0:
        return False, 'build失败: %s' % ((r1.stderr or r1.stdout or '')[-500:])
    r2 = subprocess.run(
        [PY, str(CHECK_PY), '--site', str(out), '--line', item['line'], '--type', item['type']],
        cwd=str(ROOT), capture_output=True, text=True, encoding='utf-8', errors='replace')
    out_txt = (r2.stdout or '') + (r2.stderr or '')
    if r2.returncode != 0 or '错误数: 0' not in out_txt:
        # 抽取错误摘要
        lines = [ln for ln in out_txt.splitlines() if ln.strip()]
        return False, 'check失败: %s' % (' | '.join(lines[-8:]))
    return True, '错误数: 0'


def main():
    ap = argparse.ArgumentParser(description='批量建站调度（dry-run / local-only）')
    ap.add_argument('--batch', required=True, help='批次名，如 demo3')
    ap.add_argument('--domains', default='', help='域名表路径，默认 config paths.domain_list')
    ap.add_argument('--dry-run', action='store_true', help='只生成 plan.json，不写站点、不连服务器')
    ap.add_argument('--local-only', action='store_true', help='本地渲染+门禁，不部署')
    ap.add_argument('--limit', type=int, default=0, help='只处理前 N 条')
    a = ap.parse_args()
    if not a.dry_run and not a.local_only:
        raise SystemExit('请指定 --dry-run 或 --local-only（本入口不自动部署/推送）')
    if a.dry_run and a.local_only:
        raise SystemExit('--dry-run 与 --local-only 互斥')

    dpath = a.domains or DOMAIN_FILE
    rows = read_domain_rows(dpath)
    if a.limit:
        rows = rows[:a.limit]
    if not rows:
        raise SystemExit('域名表无有效行: %s' % dpath)

    ledger = load_ledger()
    mode = 'dry-run' if a.dry_run else 'local-only'
    # dry-run 不推进台账游标到磁盘（仍在内存算分配预览）；为可复现预览，dry-run 也不改 ledger 文件
    plan = build_plan(rows, ledger, advance_ledger=False)
    path, bdir = write_plan(a.batch, plan, mode)
    print('批次目录:', bdir)
    print('计划文件:', path)
    print_plan(plan)

    if a.dry_run:
        print('\n[dry-run] 仅预览分配，未渲染、未部署、未改台账。')
        print('下一步: 人工确认后执行')
        print('  python scripts/batch_run.py --batch %s --local-only' % a.batch)
        return

    # local-only
    print('\n[local-only] 开始本地渲染与门禁（不部署）...')
    ok, fail = [], []
    for i, item in enumerate(plan, 1):
        print('[%d/%d] %s (%s tpl=%s) ...' % (i, len(plan), item['domain'], item['type'], item['tpl']), flush=True)
        try:
            good, msg = run_local_site(item, bdir)
        except Exception as e:
            good, msg = False, str(e)
        if good:
            print('  OK', msg)
            ok.append(item)
            ledger.setdefault('allocated', []).append({
                'key': item['key'], 'domain': item['domain'], 'type': item['type'],
                'line': item['line'], 'tpl': item['tpl'], 'batch': a.batch,
                'at': datetime.now().isoformat(timespec='seconds'),
            })
            ledger.setdefault('done_hosts', [])
            if item['domain'] not in ledger['done_hosts']:
                ledger['done_hosts'].append(item['domain'])
            ledger.setdefault('templates_used', {}).setdefault(item['type'], []).append(item['tpl'])
        else:
            print('  FAIL', msg)
            fail.append({'item': item, 'error': msg})

    # 推进词库游标（按本批实际使用的 line）
    used = {x['line'] for x in ok}
    for tp in ('drama', 'video', 'comic'):
        seq, _ = line_sequence(tp)
        for i, line in enumerate(seq):
            if line in used:
                ledger.setdefault('cursors', {})[tp] = max(int(ledger.get('cursors', {}).get(tp) or 0), i + 1)
    save_ledger(ledger)

    report = {
        'batch': a.batch,
        'mode': mode,
        'ok': [x['domain'] for x in ok],
        'fail': [{'domain': f['item']['domain'], 'error': f['error']} for f in fail],
        'at': datetime.now().isoformat(timespec='seconds'),
    }
    rep_path = bdir / 'local_report.json'
    rep_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print('\n== 汇总 ==')
    print('成功 %d / 失败 %d / 合计 %d' % (len(ok), len(fail), len(plan)))
    if fail:
        print('失败清单:')
        for f in fail:
            print(' -', f['item']['domain'], ':', f['error'][:200])
    print('报告:', rep_path)
    print('未部署。部署需另行授权后执行 pipeline/deploy_batch_par.py')
    sys.exit(1 if fail else 0)


if __name__ == '__main__':
    main()
