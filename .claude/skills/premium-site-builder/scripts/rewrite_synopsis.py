# -*- coding: utf-8 -*-
"""重写已有作品的剧情简介（不增删作品、不改标题/封面/媒体/频道），并做跨站查重门禁。

用法:
  python rewrite_synopsis.py --content A/content.json B/content.json ... [--places places.json] [--threshold 0.25]
                             [--check] [--report out.json]

- 简介 = summary（一句话钩子）+ body（≥400 字的剧情段落）+ 分集/章节的各集梗概；由 sitekit/story.py 按题材、
  站点主题（关键词原行里的 动作/科幻/港片/日韩/欧美/动漫/AI 脑洞/漫画/战争/悬疑 …）、叙事视角和句式组合生成。
- 全批次共享一个 Composer：零件按最少使用优先分配；任意两篇（跨站、同站都算）4 字片段 Jaccard 相似度
  （人名/地点/道具先遮掉）超过阈值的草稿会被重抽，40 次都不行就报错不写入。
- 写回前每个文件留一份 .bak_synopsis；--check 只跑查重和旧梗统计，不改文件。
- places.json（可选）：{"频道名": ["地点", "光线", ["道具1","道具2","道具3"], "时间"]}；没有时从频道 desc
  「故事发生在X，Y。」里取地点和光线。
"""
import argparse
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sitekit import copy as C  # noqa: E402
from sitekit import story as ST  # noqa: E402

TIMES = ['清晨', '午后', '傍晚', '夜里', '雨天', '周末的上午', '入夜后', '凌晨']


def site_type(ct):
    its = [it for ch in ct['channels'] for it in ch['items']]
    if any(it.get('chapters') for it in its):
        return 'comic'
    if any(it.get('episodes') for it in its):
        return 'drama'
    return 'video'


def place_of(ch, places, k):
    if ch['name'] in places:
        pl, light, props, tm = places[ch['name']]
        return pl, light, list(props), tm
    m = re.search(r'故事发生在([^，。]+)，([^。]+)。', ch.get('desc') or '')
    pl, light = (m.group(1), m.group(2)) if m else (ch['name'], '光线安静而柔和')
    return pl, light, ['旧照片', '钥匙', '笔记本'], TIMES[k % len(TIMES)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--content', nargs='+', required=True)
    ap.add_argument('--places')
    ap.add_argument('--threshold', type=float, default=0.25)
    ap.add_argument('--check', action='store_true', help='只查重/统计旧梗，不改写')
    ap.add_argument('--report')
    a = ap.parse_args()
    places = json.loads(Path(a.places).read_text(encoding='utf-8')) if a.places else {}
    files = [Path(x) for x in a.content]
    comp = ST.Composer(threshold=a.threshold)
    docs, stale, bad = [], 0, []
    for f in files:
        ct = json.loads(f.read_text(encoding='utf-8-sig'))
        site = (ct.get('domain') or f.parent.name).replace('www.', '')
        tp = site_type(ct)
        fl = ST.flavors_of(' '.join([ct.get('line', ''), ct.get('name', ''), ct.get('home_title', '')]), tp)
        for k, ch in enumerate(ct['channels']):
            pl, light, props, tm = place_of(ch, places, k)
            for it in ch['items']:
                if not a.check:
                    d = comp.make('%s|%s' % (site, it['id']), (it.get('genres') or ct.get('genres') or ['爱情剧情'])[0],
                                  ct.get('positioning') or 'cinema', fl, pl, tm, light, props, tp, it.get('title', ''))
                    it['summary'], it['body'] = d['summary'], d['body']
                    subs = it.get('episodes') or it.get('chapters') or []
                    for i, e in enumerate(subs):
                        e['text'] = d['beats'][i % 4] if i < 4 else '%s 第%d部分：%s' % (it['title'], i + 1, d['beats'][3])
                    mask = d['mask']
                else:
                    mask = []
                text = it['summary'] + it['body'] + ''.join(e.get('text', '') for e in (it.get('episodes') or it.get('chapters') or []))
                stale += len(C.STALE_RE.findall(text))
                hits = C.scan(text)
                if hits:
                    bad.append('%s %s 命中: %s' % (site, it['id'], hits[0][0]))
                if ST.han(it['body']) < 380:
                    bad.append('%s %s 正文汉字 %d < 380' % (site, it['id'], ST.han(it['body'])))
                docs.append((site, it['id'], it['summary'] + it['body'], mask))
        if not a.check:
            bak = f.with_name(f.name + '.bak_synopsis')
            if not bak.exists():
                shutil.copy2(f, bak)
            f.write_text(json.dumps(ct, ensure_ascii=False, indent=1), encoding='utf-8', newline='\n')
    best, over = ST.similarity_report(docs, threshold=a.threshold)
    cross = [o for o in over if o[1][0] != o[2][0]]
    print('站点 %d | 作品 %d | 旧梗命中 %d | 最高两两相似度 %.3f（%s / %s）| 超过阈值 %.2f 的组合 %d（跨站 %d）'
          % (len(files), len(docs), stale, best[0], best[1], best[2], a.threshold, len(over), len(cross)))
    for e in bad[:20]:
        print(' -', e)
    if a.report:
        Path(a.report).write_text(json.dumps({'sites': len(files), 'items': len(docs), 'stale': stale, 'max': best[0],
                                              'max_pair': [best[1], best[2]], 'over': len(over), 'cross_over': len(cross),
                                              'threshold': a.threshold, 'errors': bad}, ensure_ascii=False, indent=1), encoding='utf-8')
    return 1 if (bad or over or stale) else 0


if __name__ == '__main__':
    sys.exit(main())
