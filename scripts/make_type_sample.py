# -*- coding: utf-8 -*-
"""按类型生成抽检用 content.json + 占位媒体，并可选执行 build/check。

用法:
  python scripts/make_type_sample.py --type drama --template-index 1 --build-check
  python scripts/make_type_sample.py --type video --template-index 1 --build-check
  python scripts/make_type_sample.py --type comic --template-index 1 --build-check
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import struct
import subprocess
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = json.load(open(ROOT / 'config.json', encoding='utf-8')).get('local', {}).get('python') or sys.executable
BUILD = ROOT / 'skill' / 'premium-site-builder' / 'scripts' / 'build_site.py'
CHECK = ROOT / 'skill' / 'premium-site-builder' / 'scripts' / 'check_site.py'

CHANNELS = {
    'drama': [
        ('窗边晨读短剧', 'chuangbian-chendu', '暖色光', '窗边书页与晨光'),
        ('雨后街道短剧', 'yuhou-jiedao', '湿砖地', '雨后路面反光'),
        ('夜灯书房短剧', 'yedeng-shufang', '台灯影', '台灯光晕书架'),
        ('河岸散步短剧', 'hean-sanbu', '河风', '河岸栏杆远楼'),
        ('天台望远短剧', 'tiantai-wangyuan', '远楼影', '天台天际线'),
    ],
    'video': [
        ('晨雾山峦视频', 'chenwu-shanluan', '远山雾', '山脊与薄雾'),
        ('街巷行人视频', 'jiexiang-xingren', '砖墙影', '街巷与行人轮廓'),
        ('湖面倒影视频', 'humian-daoying', '水色光', '湖面倒影波纹'),
        ('工坊手作视频', 'gongfang-shouzuo', '木纹光', '工台与手作成品'),
        ('夜城灯火视频', 'yecheng-denghuo', '霓虹边', '夜城灯火远景'),
    ],
    'comic': [
        ('校园速写漫画', 'xiaoyuan-suxie', '操场线', '操场与书包轮廓'),
        ('古风庭院漫画', 'gufeng-tingyuan', '飞檐角', '庭院飞檐与石阶'),
        ('奇幻林地漫画', 'qihuan-lindi', '萤火点', '林地与光点'),
        ('都市阳台漫画', 'dushi-yangtai', '绿植叶', '阳台绿植与栏杆'),
        ('机甲草图漫画', 'jijia-caotu', '金属边', '机甲线稿结构'),
    ],
}

RGB = {
    'drama': [(210, 160, 110), (120, 140, 160), (80, 70, 50), (90, 130, 140), (70, 90, 120)],
    'video': [(70, 110, 150), (90, 120, 100), (60, 90, 130), (140, 110, 80), (50, 60, 90)],
    'comic': [(160, 120, 100), (120, 140, 110), (100, 110, 150), (150, 130, 90), (90, 100, 120)],
}


def write_png(path: Path, rgb, w, h, seed=0):
    r, g, b = [(c + seed * (3 + i) * 5) % 200 + 30 for i, c in enumerate(rgb)]
    raw = b''.join(b'\x00' + bytes([r, g, b]) * w for _ in range(h))
    comp = zlib.compress(raw, 9)

    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)

    png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', comp) + chunk(b'IEND', b'')
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(png)


def write_mp4(path: Path, seed=0):
    ftyp = bytes.fromhex('00000018667479706d703432000000006d70343269736f6d')
    payload = hashlib.md5(str(seed).encode()).digest() * 4
    mdat = struct.pack('>I', 8 + len(payload)) + b'mdat' + payload
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(ftyp + mdat)


def first_keyword(tp: str) -> str:
    cfg = json.load(open(ROOT / 'config.json', encoding='utf-8'))
    rel = (cfg.get('paths') or {}).get('keyword_libs', {}).get(tp)
    path = ROOT / (rel or ('data/keywords/%s.txt' % tp))
    for line in path.read_text(encoding='utf-8').splitlines():
        if line.strip():
            return line.strip()
    raise SystemExit('词库为空: ' + str(path))


def normalize_line(line: str) -> str:
    return line.strip()


def han_pad(text: str, need=400):
    pad = '画面中的色块、边缘、留白与物件关系需要写清楚，避免空泛口号。'
    while sum(1 for ch in text if '\u4e00' <= ch <= '\u9fff') < need:
        text += '\n\n' + pad
    return text


def body_of(tp, title, channel, topic, scene, n, line_fields):
    f0, f1, f2 = line_fields[0], line_fields[1], line_fields[2] if len(line_fields) > 2 else line_fields[1]
    kind = {'drama': '短剧', 'video': '视频', 'comic': '漫画'}[tp]
    endings = [
        '收尾保留一点停顿，让画面自己说话。',
        '最后一帧留白，不把情绪写满。',
        '合上本篇，光还停在物件边缘。',
        '远景压低后，近处细节更清楚。',
        '这一段只谈构图与色温。',
        '把说明写短，把画面留给读者。',
        '同频道作品应彼此可区分。',
        '重看封面应立刻想起本篇物件。',
        '光从侧面进来时细节更重要。',
        '按频道浏览，而不是按口号查找。',
        '色温变化处作为本篇句号。',
        '人物或物件离开画框后故事先停。',
        '不写虚假数据，只写看得见的东西。',
        '标签服务检索，不服务夸张宣传。',
        '样例文案到此收束，等待正式素材。',
        '下一篇将换一组物件与光线。',
        '构图分成安静的格子后更易阅读。',
        '雨痕或尘迹只作环境提示。',
        '本篇结尾句与其它篇故意不同。',
        '站内导览到此，继续看分集或分话。',
    ]
    p1 = (
        f'「{title}」把镜头停在{scene}。本篇隶属频道「{channel}」，话题「{topic}」。'
        f'打开「{f0}」相关条目时，先看清前景与背景谁占主面积。'
    )
    p2 = (
        f'这是{kind}样例写法：先交代环境，再进入主体，最后用停顿收住。'
        f'「{f1}」与「{f2}」只作关键词字段出现，不解释品牌字面，不声称官方关系，不写下载或会员。'
    )
    p3 = (
        f'正文围绕看得见的光影与物件展开，编号备忘 {n:02d}。'
        f'标签带上原行字段、频道名与话题词，方便相关搜索聚合。'
    )
    return han_pad('\n\n'.join([p1, p2, p3, endings[(n - 1) % len(endings)]]))


def intro_of(line, channels, tp):
    names = '、'.join(c[0] for c in channels)
    kind = {'drama': 'AI短剧', 'video': '视频', 'comic': '漫画'}[tp]
    text = (
        f'{line} 本地抽检样例站用于验证 {kind} 模板与门禁。站点设有五个频道：{names}。'
        f'内容为测试导览，不提供下载、安装包或账号服务，与任何同名应用无关。'
        f'可从频道进入详情，再按分集或分话浏览。关键词字段会进入标签页。'
    )
    return han_pad(text, 160)


def build_content(tp: str, domain: str, line: str | None = None):
    line = normalize_line(line) if line else first_keyword(tp)
    fields = [f.strip() for f in line.replace('，', '|').replace(',', '|').split('|') if f.strip()]
    while len(fields) < 3:
        fields.append(fields[-1] + '精选')
    channels_spec = CHANNELS[tp]
    tongji = json.load(open(ROOT / 'config.json', encoding='utf-8')).get('baidu_tongji_id')
    size = {'drama': (480, 720), 'video': (640, 360), 'comic': (600, 800)}[tp]
    out = ROOT / 'samples' / ('%s_spot' % tp)
    assets = out / 'assets'
    if out.exists():
        # 尽量清理；失败则覆盖写入
        for p in list(assets.rglob('*'))[::-1]:
            try:
                if p.is_file():
                    p.unlink()
            except Exception:
                pass
    (assets / 'covers').mkdir(parents=True, exist_ok=True)
    if tp == 'drama':
        (assets / 'eps').mkdir(parents=True, exist_ok=True)
    elif tp == 'video':
        (assets / 'videos').mkdir(parents=True, exist_ok=True)
    else:
        (assets / 'pages').mkdir(parents=True, exist_ok=True)

    channels = []
    n = 0
    for ci, (cname, slug, topic, scene) in enumerate(channels_spec):
        items = []
        for j in range(4):
            n += 1
            prefix = {'drama': 'd', 'video': 'v', 'comic': 'c'}[tp]
            iid = '%s%02d' % (prefix, n)
            title = '%s条目%02d·%s' % (cname.replace('短剧', '').replace('视频', '').replace('漫画', ''), j + 1, topic)
            cover = 'covers/%s.png' % iid
            write_png(assets / cover, RGB[tp][ci], size[0], size[1], seed=n)
            item = {
                'id': iid,
                'title': title,
                'cover': cover,
                'summary': '%s下的%s样例，话题%s。' % (scene, {'drama': '短剧', 'video': '视频', 'comic': '漫画'}[tp], topic),
                'body': body_of(tp, title, cname, topic, scene, n, fields),
                'tags': fields[:3] + [cname, topic] + (['站内精选'] if j == 0 else []),
                'date': '2026-12-03',
            }
            if tp == 'drama':
                eps = []
                for e in range(1, 5):
                    rel = 'eps/%s_%d.mp4' % (iid, e)
                    write_mp4(assets / rel, seed=n * 10 + e)
                    eps.append({'label': '第%d集' % e, 'media': rel, 'text': '第%d集：围绕%s，强调%s。' % (e, scene, topic)})
                item['episodes'] = eps
            elif tp == 'video':
                rel = 'videos/%s.mp4' % iid
                write_mp4(assets / rel, seed=n)
                item['media'] = rel
            else:
                chs = []
                for e in range(1, 5):
                    pages = []
                    for pg in range(1, 2):
                        rel = 'pages/%s_%d_%d.png' % (iid, e, pg)
                        write_png(assets / rel, RGB[tp][ci], 600, 800, seed=n * 10 + e)
                        pages.append(rel)
                    chs.append({'label': '第%d话' % e, 'pages': pages, 'text': '第%d话：%s，话题%s。' % (e, scene, topic)})
                item['chapters'] = chs
            items.append(item)
        channels.append({'name': cname, 'slug': slug, 'desc': '本频道收录四部与%s相关的测试作品，话题「%s」。' % (scene, topic), 'items': items})

    content = {
        'line': line,
        'name': fields[0],
        'domain': domain,
        'theme': {'drama': '竖屏都市小品合集', 'video': '本地精选影像合集', 'comic': '分话阅读绘本合集'}[tp],
        'desc': '%s，按频道整理的本地%s抽检样例站。' % (line, {'drama': '短剧', 'video': '视频', 'comic': '漫画'}[tp]),
        'intro': intro_of(line, channels_spec, tp),
        'year': '2026',
        'kicker': '本地抽检 · %s' % tp,
        'hm_extra': tongji,
        'hm_only': True,
        'channels': channels,
    }
    out.mkdir(parents=True, exist_ok=True)
    (out / 'content.json').write_text(json.dumps(content, ensure_ascii=False, indent=2), encoding='utf-8')
    return out, line


def run_build_check(tp: str, out: Path, line: str, idx: int):
    build = out / 'build'
    if build.exists():
        shutil.rmtree(build, ignore_errors=True)
        if build.exists():
            for p in sorted(build.rglob('*'), reverse=True):
                try:
                    p.unlink() if p.is_file() else p.rmdir()
                except Exception:
                    pass
            try:
                build.rmdir()
            except Exception:
                pass
    r1 = subprocess.run([PY, str(BUILD), '--content', str(out / 'content.json'), '--assets', str(out / 'assets'),
                         '--type', tp, '--template-index', str(idx), '--out', str(build)], cwd=str(ROOT))
    if r1.returncode != 0:
        raise SystemExit('build failed %s' % tp)
    r2 = subprocess.run([PY, str(CHECK), '--site', str(build), '--line', line, '--type', tp], cwd=str(ROOT))
    if r2.returncode != 0:
        raise SystemExit('check failed %s' % tp)
    print('OK', tp, 'template', idx, '->', build)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--type', required=True, choices=['drama', 'video', 'comic'])
    ap.add_argument('--template-index', type=int, default=1)
    ap.add_argument('--domain', default='')
    ap.add_argument('--line', default='', help='完整关键词原行；默认取词库首行')
    ap.add_argument('--build-check', action='store_true')
    a = ap.parse_args()
    domain = a.domain or {'drama': 'www.local-drama-spot.test', 'video': 'www.local-video-spot.test', 'comic': 'www.local-comic-spot.test'}[a.type]
    out, line = build_content(a.type, domain, a.line or None)
    print('wrote', out / 'content.json', 'line=', line)
    if a.build_check:
        run_build_check(a.type, out, line, a.template_index)


if __name__ == '__main__':
    main()
