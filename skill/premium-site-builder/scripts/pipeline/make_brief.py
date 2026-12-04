# -*- coding: utf-8 -*-
"""为批次内每个站生成 BRIEF.md (写内容子代理用)。用法: python make_brief.py --batch 01"""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *

ap = argparse.ArgumentParser()
ap.add_argument('--batch', required=True)
a = ap.parse_args()
bdir = os.path.join(BATCH_ROOT, 'batch_' + a.batch)
plan = json.load(open(os.path.join(bdir, 'plan.json'), encoding='utf-8'))
TN = {'video': '视频站', 'comic': '漫画站', 'drama': 'AI短剧站'}
SHEETS = {'video': ['covers.png'], 'drama': ['covers.png', 'episodes_1.png', 'episodes_2.png'], 'comic': ['covers.png', 'pages_1.png', 'pages_2.png', 'pages_3.png', 'pages_4.png']}
for x in plan:
    sd = os.path.join(bdir, 'sites', x['key'])
    ids = json.load(open(os.path.join(sd, 'ids.json')))
    fields = [f.strip() for f in x['line'].replace('，', '|').replace(',', '|').split('|') if f.strip()]
    tp = x['type']
    sheets = '\n'.join('- `%s`' % os.path.join(sd, 'brief', s) for s in SHEETS[tp])
    sheet_note = {'video': '`covers.png`：20张封面(5列，左上到右下依次 %s)' % ' '.join(ids[:3]) + '…',
                  'drama': '`covers.png` 封面；`episodes_1.png`=前10部(每部先封面再4集)，`episodes_2.png`=后10部',
                  'comic': '`covers.png` 封面；`pages_1..4.png`=每张5部作品(每部先封面再4话×3页，标签形如 c01 c2p3 = 第01部第2话第3页)'}[tp]
    ch_ids = '\n'.join('  - 频道%d：%s' % (i + 1, ', '.join(ids[i * 4:(i + 1) * 4])) for i in range(5))
    main = fields[0]
    cmd_b = 'python "%s" --content "%s" --assets "%s" --type %s --template-index %d --out "%s"' % (os.path.join(SCRIPTS, 'build_site.py'), os.path.join(sd, 'content.json'), os.path.join(sd, 'assets'), tp, x['tpl'], os.path.join(sd, 'build'))
    cmd_c = 'python "%s" --site "%s" --line "%s" --type %s' % (os.path.join(SCRIPTS, 'check_site.py'), os.path.join(sd, 'build'), x['line'], tp)
    t = f"""# 本站任务书：{x['key']}

先读通用规则：`{os.path.join(SKILL, 'references', 'writer-brief.md')}`，再按本站数值写 content.json。

## 本站数值

- 类型：{TN[tp]}（type = `{tp}`）
- 域名（content.json 的 domain）：`{x['domain']}`
- **完整原行（line，原样写入，含竖线）**：`{x['line']}`
- 原行字段（每个都必须作为标签出现在 ≥4 条内容里；建议每条内容都带）：{' ｜ '.join('`%s`' % f for f in fields)}
- name（站名）：`{main}`
- 模板：{tp}_{x['tpl']:03d}（仅用于 build 命令，不影响你写内容）

## 路径

- 站点目录：`{sd}`
- 写入：`{os.path.join(sd, 'content.json')}`（UTF-8，ensure_ascii=False；封面等路径写相对路径，如 `covers/{ids[0]}.jpg`，素材根目录是 `assets/`）
- 联系表（用 Read 工具逐张看）：
{sheets}
- 联系表说明：{sheet_note}

## id 分配（共20条，5频道×4条）

{ch_ids}

## 命令（content.json 写好后依次运行，build 前先 `rm -rf "{os.path.join(sd, 'build')}"`）

```
{cmd_b}
{cmd_c}
```
"""
    open(os.path.join(sd, 'BRIEF.md'), 'w', encoding='utf-8').write(t)
print('写入', len(plan), '份 BRIEF.md')
