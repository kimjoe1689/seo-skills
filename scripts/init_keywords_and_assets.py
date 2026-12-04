# -*- coding: utf-8 -*-
"""初始化三类测试词库（各50行）与原创图素材目录占位图。

路径读 config.json → paths.keyword_libs / paths.asset_pool
"""
from __future__ import annotations

import json
import os
import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_cfg():
    cfg = json.load(open(ROOT / 'config.json', encoding='utf-8'))
    paths = cfg.get('paths') or {}

    def R(p, default):
        p = p or default
        return Path(p) if os.path.isabs(p) else ROOT / p

    libs = paths.get('keyword_libs') or {}
    return {
        'drama': R(libs.get('drama'), 'data/keywords/drama.txt'),
        'video': R(libs.get('video'), 'data/keywords/video.txt'),
        'comic': R(libs.get('comic'), 'data/keywords/comic.txt'),
        'pool': R(paths.get('asset_pool'), 'data/asset_pool'),
    }


def write_png(path: Path, rgb, w, h, label: str, seed: int = 0):
    """生成带标注条的测试 PNG（纯标准库）。"""
    r, g, b = rgb
    r = (r + seed * 3) % 220 + 20
    g = (g + seed * 5) % 220 + 20
    b = (b + seed * 7) % 220 + 20
    rows = []
    bar = max(24, h // 12)
    for y in range(h):
        row = bytearray()
        row.append(0)
        for x in range(w):
            if y < bar or y >= h - bar:
                # 顶/底标注带：深色，表示 TEST
                row.extend((30, 30, 36))
            elif (x + y + seed) % 37 == 0:
                row.extend((min(255, r + 40), min(255, g + 40), min(255, b + 40)))
            else:
                row.extend((r, g, b))
        rows.append(bytes(row))
    raw = b''.join(rows)
    comp = zlib.compress(raw, 9)

    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)

    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', comp)
    png += chunk(b'tEXt', b'Title\x00TEST-PLACEHOLDER:' + label.encode('utf-8', 'ignore')[:80])
    png += chunk(b'IDAT', b'') if False else b''  # keep structure simple
    png += chunk(b'IEND', b'')
    # fix: don't double IDAT empty — rebuild cleanly
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', comp)
    png += chunk(b'tEXt', b'Title\x00TEST-PLACEHOLDER:' + label.encode('utf-8', 'ignore')[:80])
    png += chunk(b'IEND', b'')
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(png)


def drama_lines():
    bases = [
        ('晨光短剧', '竖屏故事', '都市小品'), ('窗边短剧', '城市夜色', '轻喜片段'),
        ('雨巷短剧', '巷弄光影', '人物剪影'), ('河岸短剧', '水波反光', '散步瞬间'),
        ('天台短剧', '远楼天际', '晚风片刻'), ('书店短剧', '书架光斑', '翻页停顿'),
        ('地铁短剧', '车厢灯光', '通勤剪影'), ('公园短剧', '树荫长椅', '午后闲谈'),
        ('咖啡馆短剧', '杯沿蒸汽', '对坐静帧'), ('画室短剧', '颜料色块', '画架侧影'),
        ('厨房短剧', '灶台暖光', '备餐瞬间'), ('阳台短剧', '绿植叶片', '晾衣绳影'),
        ('图书馆短剧', '静读角落', '窗格光影'), ('花店短剧', '花束层次', '店门铃声'),
        ('海边短剧', '潮线脚印', '风筝远影'), ('山路短剧', '石阶苔痕', '雾气清晨'),
        ('老街短剧', '砖墙斑驳', '招牌轮廓'), ('校园短剧', '操场跑道', '书包侧影'),
        ('工位短剧', '屏幕微光', '便签纸条'), ('夜市短剧', '灯串暖色', '摊位烟火'),
    ]
    out = []
    i = 0
    while len(out) < 50:
        a, b, c = bases[i % len(bases)]
        n = len(out) + 1
        # 主词|配词|配词 — 合规测试词，无下载/会员/正版等
        if n <= 20:
            out.append('%s|%s|%s' % (a, b, c))
        else:
            out.append('%s%02d|%s|%s' % (a.replace('短剧', '剧场'), n, b, c))
        i += 1
    return out[:50]


def video_lines():
    themes = ['风光视频', '城市纪实', '手作成片', '旅行见闻', '器物特写',
              '建筑速写', '节气短片', '生活切片', '色彩练习', '静物运镜']
    out = []
    for i in range(50):
        t = themes[i % len(themes)]
        out.append('镜语%s%02d|%s|本地精选' % (t[:2], i + 1, t))
    return out


def comic_lines():
    themes = ['校园漫画', '古风绘卷', '奇幻篇章', '日常条漫', '科幻分镜',
              '治愈短篇', '冒险连载', '都市速写', '童话绘本', '机甲草图']
    out = []
    for i in range(50):
        t = themes[i % len(themes)]
        out.append('画册%s%02d|%s|分话阅读' % (t[:2], i + 1, t))
    return out


def main():
    p = load_cfg()
    packs = {
        'drama': (p['drama'], drama_lines()),
        'video': (p['video'], video_lines()),
        'comic': (p['comic'], comic_lines()),
    }
    for tp, (path, lines) in packs.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('\n'.join(lines) + '\n', encoding='utf-8')
        print('keywords', path, 'lines', len(lines))

    pool = p['pool']
    sizes = {
        'drama': (480, 720, (120, 150, 190)),
        'video': (640, 360, (70, 110, 150)),
        'comic': (600, 800, (160, 120, 100)),
    }
    for tp, (w, h, rgb) in sizes.items():
        d = pool / tp / 'covers'
        d.mkdir(parents=True, exist_ok=True)
        # 每类型 8 张测试图，足够样例抽检；文件名标明 TEST
        for i in range(1, 9):
            write_png(d / ('TEST_%s_cover_%02d.png' % (tp, i)), rgb, w, h, '%s-cover-%02d' % (tp, i), seed=i)
        # 漫画额外页图；短剧/视频额外分镜占位
        if tp == 'comic':
            pd = pool / tp / 'pages'
            pd.mkdir(parents=True, exist_ok=True)
            for i in range(1, 9):
                write_png(pd / ('TEST_comic_page_%02d.png' % i), rgb, w, h, 'comic-page-%02d' % i, seed=i + 20)
        else:
            sd = pool / tp / 'stills'
            sd.mkdir(parents=True, exist_ok=True)
            for i in range(1, 5):
                write_png(sd / ('TEST_%s_still_%02d.png' % (tp, i)), rgb, w, h, '%s-still-%02d' % (tp, i), seed=i + 40)
        readme = pool / tp / 'README.txt'
        readme.write_text(
            '本目录为本地测试占位图（文件名含 TEST）。正式上线请用原创图直接覆盖同名或替换引用路径。\n',
            encoding='utf-8')
        print('assets', pool / tp)
    print('done')


if __name__ == '__main__':
    main()
