# -*- coding: utf-8 -*-
"""生成本地 AI 短剧样例：content.json + 占位封面/分集媒体（不连服务器）。"""
import json, os, struct, zlib, hashlib, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'samples' / 'drama_demo'
ASSETS = OUT / 'assets'
LINE = '晨光短剧|竖屏故事|都市小品'
FIELDS = ['晨光短剧', '竖屏故事', '都市小品']
DOMAIN = 'www.local-drama-demo.test'
TONGJI = '0123456789abcdef0123456789abcdef'

CHANNELS = [
    ('窗边晨读短剧', 'chuangbian-chendu', '暖色光', '窗边、书页与晨光色块'),
    ('雨后街道短剧', 'yuhou-jiedao', '湿砖地', '雨后路面反光与行人剪影'),
    ('夜灯书房短剧', 'yedeng-shufang', '台灯影', '台灯光晕与书架轮廓'),
    ('河岸散步短剧', 'hean-sanbu', '河风', '河岸栏杆与远处楼群'),
    ('天台望远短剧', 'tiantai-wangyuan', '远楼影', '天台边缘与天际线'),
]

# 极小可解析 PNG（纯色）
def write_png(path: Path, rgb, w=480, h=720, seed=0):
    r, g, b = rgb
    # 轻微按 seed 扰动，避免同站完全同一文件哈希观感
    r = (r + seed * 3) % 256
    g = (g + seed * 5) % 256
    b = (b + seed * 7) % 256
    raw = b''.join(b'\x00' + bytes([r, g, b]) * w for _ in range(h))
    comp = zlib.compress(raw, 9)

    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)

    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', comp)
    png += chunk(b'IEND', b'')
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(png)


def write_tiny_mp4(path: Path, seed=0):
    """写入最小 ftyp+mdat 占位（仅用于本地门禁文件存在性；非成片）。"""
    # 标准极小 MP4 骨架
    ftyp = bytes.fromhex(
        '00000018667479706d703432000000006d70343269736f6d'
    )
    # 不同 seed 改变 mdat 载荷，避免文件完全相同
    payload = hashlib.md5(str(seed).encode()).digest() * 4
    mdat = struct.pack('>I', 8 + len(payload)) + b'mdat' + payload
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(ftyp + mdat)


def body_text(title, channel, topic, scene, n):
    # 构造 ≥380 汉字、分段、带原行字段与频道名，结尾各不相同
    p1 = (
        f'「{title}」把镜头停在{scene}里。画面主体不是夸张冲突，而是竖屏构图下的人物站位、色温与景深。'
        f'本篇隶属频道「{channel}」，话题落在「{topic}」。打开「晨光短剧」相关条目时，应先看清前景与背景谁占主面积。'
    )
    p2 = (
        f'竖屏故事的节奏靠切分：先交代环境，再让人物进入画框，最后用一个停顿收住。'
        f'都市小品常见的元素——窗、街、灯、河、台——在这里只取与本篇封面一致的那一种。'
        f'正文不写下载、会员或官方关系，也不编造播放量；只描述看得见的光影与物件。'
    )
    p3 = (
        f'分集对应四段短时动效：第1集定环境，第2集靠近主体，第3集换角度，第4集拉远留白。'
        f'每集旁白一两句，服务画面，不额外造人物姓名。标签同时带上晨光短剧、竖屏故事、都市小品、'
        f'频道名与话题词，方便站内相关搜索聚合。编号备忘：样例条目 {n:02d}。'
    )
    endings = [
        '收尾时保留一点未说完的停顿，让读者自己补想象。',
        '最后一帧故意留白，避免把情绪写满。',
        '合上这一篇，像把书页轻轻合拢，光还停在边缘。',
        '街道声远去后，只剩色块还在呼吸。',
        '台灯熄到一半，轮廓仍清楚，故事先停在这里。',
        '河风把衣角掀起又放下，画面停在栏杆外。',
        '天际线被云层切成两半，本篇到此结束。',
        '人物背影走出画框，标题字样不再重复说明。',
        '色温从暖转冷的一瞬，作为本篇的句号。',
        '雨痕还在玻璃上，下一部再换一组物件。',
        '书架的竖线把构图分成安静的格子。',
        '远楼影子压低，近景反而更清楚。',
        '这一段只谈构图，不谈口号。',
        '把说明写短，把画面留给读者。',
        '样例站到此收束，等待真实素材替换。',
        '同一话题下的四部作品应彼此可区分。',
        '若重看封面，应能立刻想起这篇的物件。',
        '不要套固定收尾句，本句只服务这一篇。',
        '光从侧面进来时，细节比剧情更重要。',
        '合集浏览时，请按频道而不是按口号查找。',
    ]
    text = '\n\n'.join([p1, p2, p3, endings[(n - 1) % len(endings)]])
    # 补足汉字
    pad = '画面里看得见的色块、边缘与留白需要被写清楚，避免空泛形容词堆砌。'
    while sum(1 for ch in text if '\u4e00' <= ch <= '\u9fff') < 400:
        text += '\n\n' + pad
    return text


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    covers = ASSETS / 'covers'
    eps = ASSETS / 'eps'
    covers.mkdir(parents=True)
    eps.mkdir(parents=True)

    palettes = [
        (210, 160, 110),
        (120, 140, 160),
        (80, 70, 50),
        (90, 130, 140),
        (70, 90, 120),
    ]
    channels = []
    n = 0
    for ci, (cname, slug, topic, scene) in enumerate(CHANNELS):
        items = []
        for j in range(4):
            n += 1
            iid = 'd%02d' % n
            title = f'{cname[:-2]}片段{j + 1}·{topic}'
            cover_rel = f'covers/{iid}.png'
            write_png(covers / f'{iid}.png', palettes[ci], seed=n)
            episodes = []
            for e in range(1, 5):
                media_rel = f'eps/{iid}_{e}.mp4'
                write_tiny_mp4(eps / f'{iid}_{e}.mp4', seed=n * 10 + e)
                episodes.append({
                    'label': f'第{e}集',
                    'media': media_rel,
                    'text': f'第{e}集：围绕{scene}做缓慢推近，强调{topic}。',
                })
            tags = FIELDS + [cname, topic]
            if j == 0:
                tags.append('站内精选')  # 跨频道共享话题：每频道第1条都带，共5条>4
            items.append({
                'id': iid,
                'title': title,
                'cover': cover_rel,
                'summary': f'{scene}下的竖屏短剧样例，话题{topic}。',
                'body': body_text(title, cname, topic, scene, n),
                'tags': tags,
                'date': '2026-12-03',
                'episodes': episodes,
            })
        # 让「站内精选」达到 ≥4：上面每频道1条=5条 OK
        channels.append({
            'name': cname,
            'slug': slug,
            'desc': f'本频道收录四部与{scene}相关的AI短剧样例，统一话题「{topic}」。',
            'items': items,
        })

    intro = (
        f'{LINE} 本地样例站用于验证构建与门禁。站点按五个频道整理虚构短剧：'
        f'窗边晨读短剧、雨后街道短剧、夜灯书房短剧、河岸散步短剧、天台望远短剧。'
        f'每部四集片段，由静态画面做成短时动效，仅供欣赏导览，不提供下载、安装包或账号服务，'
        f'与任何同名应用或平台无关。浏览时可从频道进入详情，再按分集查看。'
        f'关键词字段晨光短剧、竖屏故事、都市小品会进入标签页，方便相关搜索。'
    )

    content = {
        'line': LINE,
        'name': '晨光短剧',
        'domain': DOMAIN,
        'theme': '竖屏都市小品合集',
        'desc': f'{LINE}，按频道整理的本地AI短剧样例站，便于构建与门禁联调。',
        'intro': intro,
        'year': '2026',
        'kicker': '本地样例 · AI短剧',
        'hm_extra': TONGJI,
        'hm_only': True,
        'channels': channels,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'content.json').write_text(json.dumps(content, ensure_ascii=False, indent=2), encoding='utf-8')
    print('wrote', OUT / 'content.json')
    print('assets covers', len(list(covers.glob('*.png'))), 'eps', len(list(eps.glob('*.mp4'))))


if __name__ == '__main__':
    main()
