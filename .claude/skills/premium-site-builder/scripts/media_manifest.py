# -*- coding: utf-8 -*-
"""首屏视频 / 主推封面的强制校验与跨站不重复分配（只用标准库；装了 Pillow 会多做一项色彩方差检查）。

素材池目录下放 pool.json（人工维护，见 SKILL.md「媒体素材规范」）:
{"assets": [
  {"file": "hero/h001.mp4", "kind": "hero_video", "poster": "hero/h001.jpg",
   "subject": "adult_portrait", "adult_verified": true, "explicit": false,
   "license": "own" 或 "licensed:<授权编号>", "look": "霓虹夜景"},
  {"file": "covers/c001.webp", "kind": "cover", "subject": "adult_portrait",
   "adult_verified": true, "explicit": false, "license": "own", "look": "窗边晨光"}
]}

用法:
  python media_manifest.py validate --pool <素材池目录>
  python media_manifest.py allocate --pool <素材池目录> --manifest 建站批量/media_manifest.json \
         (--plan 建站批量/batch_NN/plan.json | --sites key1,key2) [--covers 4]
  python media_manifest.py check --manifest 建站批量/media_manifest.json

allocate 可重复执行：已分配的站保留原素材；新站只拿从未被任何站用过的文件（按 sha256 判重，
改名复制的同一文件也算重复）。素材不够就报错退出，不复用。
"""
import argparse
import struct
import sys
from pathlib import Path

from _common import dump_json, file_sha256, load_json, norm_path, short_hash

IMG_EXT = {'.jpg', '.jpeg', '.webp'}
ALLOWED_SUBJECT = {'adult_portrait'}
BAD_NAME = ('test', 'placeholder', 'dummy', 'sample', '占位', '测试')


# ---------------------------------------------------------------- MP4 (ISO BMFF)
def _boxes(data, start, end):
    i = start
    while i + 8 <= end:
        size, typ = struct.unpack('>I4s', data[i:i + 8])
        hdr = 8
        if size == 1:
            if i + 16 > end:
                return
            size = struct.unpack('>Q', data[i + 8:i + 16])[0]
            hdr = 16
        elif size == 0:
            size = end - i
        if size < hdr or i + size > end:
            return
        yield typ.decode('latin-1'), i + hdr, i + size
        i += size


def mp4_info(path):
    data = Path(path).read_bytes()
    info = {'codecs': set(), 'faststart': None, 'duration': None, 'width': 0, 'height': 0, 'boxes': []}
    top = list(_boxes(data, 0, len(data)))
    info['boxes'] = [t for t, _, _ in top]
    if 'moov' in info['boxes'] and 'mdat' in info['boxes']:
        info['faststart'] = info['boxes'].index('moov') < info['boxes'].index('mdat')

    def walk(s, e):
        for typ, bs, be in _boxes(data, s, e):
            if typ == 'mvhd':
                ver = data[bs]
                if ver == 1:
                    ts, dur = struct.unpack('>IQ', data[bs + 20:bs + 32])
                else:
                    ts, dur = struct.unpack('>II', data[bs + 12:bs + 20])
                if ts:
                    info['duration'] = dur / ts
            elif typ == 'tkhd':
                w, h = struct.unpack('>II', data[be - 8:be])
                if w >> 16 and h >> 16:
                    info['width'] = max(info['width'], w >> 16)
                    info['height'] = max(info['height'], h >> 16)
            elif typ == 'stsd':
                for t2, _, _ in _boxes(data, bs + 8, be):
                    info['codecs'].add(t2)
            elif typ in ('moov', 'trak', 'mdia', 'minf', 'stbl', 'edts'):
                walk(bs, be)
    for typ, bs, be in top:
        if typ == 'moov':
            walk(bs, be)
    return info


# ---------------------------------------------------------------- images
def image_size(path):
    b = Path(path).read_bytes()
    if b[:3] == b'\xff\xd8\xff':
        i = 2
        while i + 9 < len(b):
            if b[i] != 0xFF:
                i += 1
                continue
            mk = b[i + 1]
            if mk in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                h, w = struct.unpack('>HH', b[i + 5:i + 9])
                return 'jpeg', w, h
            if mk in (0xD8, 0x01) or 0xD0 <= mk <= 0xD7:
                i += 2
                continue
            i += 2 + struct.unpack('>H', b[i + 2:i + 4])[0]
        return 'jpeg', 0, 0
    if b[:4] == b'RIFF' and b[8:12] == b'WEBP':
        ch = b[12:16]
        if ch == b'VP8 ':
            w, h = struct.unpack('<HH', b[26:30])
            return 'webp', w & 0x3FFF, h & 0x3FFF
        if ch == b'VP8L':
            v = int.from_bytes(b[21:25], 'little')
            return 'webp', (v & 0x3FFF) + 1, ((v >> 14) & 0x3FFF) + 1
        if ch == b'VP8X':
            return 'webp', int.from_bytes(b[24:27], 'little') + 1, int.from_bytes(b[27:30], 'little') + 1
        return 'webp', 0, 0
    if b[:8] == b'\x89PNG\r\n\x1a\n':
        w, h = struct.unpack('>II', b[16:24])
        return 'png', w, h
    return 'unknown', 0, 0


def flatness(path, w, h):
    """Flat colour / abstract blocks compress to almost nothing; Pillow (optional) adds a variance check."""
    size = Path(path).stat().st_size
    bpp = size / float(max(1, w * h))
    reasons = []
    if bpp < 0.04:
        reasons.append('压缩后每像素 %.3f 字节，疑似纯色/抽象色块' % bpp)
    try:
        from PIL import Image, ImageStat
        with Image.open(path) as im:
            st = ImageStat.Stat(im.convert('L').resize((64, 64)))
            if st.stddev[0] < 18:
                reasons.append('灰度标准差 %.1f，画面过于单一' % st.stddev[0])
    except ImportError:
        pass
    except Exception as e:  # unreadable image
        reasons.append('图片无法解码: %s' % e)
    return reasons


# ---------------------------------------------------------------- validation
def check_meta(a):
    errs = []
    if a.get('subject') not in ALLOWED_SUBJECT:
        errs.append('subject 必须是 adult_portrait（成年人物人像；风景/静物/色块不收）')
    if a.get('adult_verified') is not True:
        errs.append('adult_verified 必须为 true（出镜者确认已满 18 周岁并有肖像授权）')
    if a.get('explicit') is not False:
        errs.append('explicit 必须为 false（不收裸露/性行为内容）')
    lic = str(a.get('license') or '')
    if not (lic == 'own' or lic.startswith('licensed:')):
        errs.append('license 必须是 own 或 licensed:<授权编号>')
    return errs


def check_image(p, min_short, label):
    errs = []
    if p.suffix.lower() not in IMG_EXT:
        errs.append('%s 必须是 WebP 或 JPG（实际 %s）' % (label, p.suffix))
    fmt, w, h = image_size(p)
    if not w or not h:
        errs.append('%s 读不出尺寸（格式 %s）' % (label, fmt))
        return errs, w, h
    if min(w, h) < min_short:
        errs.append('%s 分辨率 %dx%d 太低（短边 < %d）' % (label, w, h, min_short))
    errs += ['%s %s' % (label, r) for r in flatness(p, w, h)]
    if p.stat().st_size > 900 * 1024:
        errs.append('%s 体积 %dKB，未压缩（建议 ≤ 600KB）' % (label, p.stat().st_size // 1024))
    return errs, w, h


def validate_asset(pool, a, opt):
    p = pool / a['file']
    errs = []
    if any(x in p.name.lower() for x in BAD_NAME):
        errs.append('文件名像测试/占位素材')
    if not p.exists() or p.stat().st_size == 0:
        return ['文件不存在或为空'], {}
    errs += check_meta(a)
    meta = {'src': str(p), 'sha256': file_sha256(p), 'size': p.stat().st_size}
    if a['kind'] == 'hero_video':
        if p.suffix.lower() != '.mp4':
            errs.append('首屏视频必须是 .mp4')
        try:
            mi = mp4_info(p)
        except Exception as e:
            mi = None
            errs.append('MP4 解析失败: %s' % e)
        if mi:
            if 'moov' not in mi['boxes']:
                errs.append('不是有效 MP4（没有 moov）')
            if not mi['codecs'] & {'avc1', 'avc3'}:
                errs.append('视频编码不是 H.264（stsd: %s）' % (','.join(sorted(mi['codecs'])) or '无'))
            d = mi['duration']
            if d is None or not (opt.min_sec <= d <= opt.max_sec):
                errs.append('时长 %s 秒，要求 %g~%g 秒' % ('?' if d is None else '%.1f' % d, opt.min_sec, opt.max_sec))
            if min(mi['width'], mi['height']) < opt.min_video_short:
                errs.append('视频分辨率 %dx%d 太低（短边 < %d）' % (mi['width'], mi['height'], opt.min_video_short))
            if mi['faststart'] is False:
                errs.append('moov 在 mdat 之后（用 ffmpeg -movflags +faststart 重新封装，否则 preload=metadata 要下载整片）')
            meta.update(width=mi['width'], height=mi['height'], duration=round(d or 0, 2))
        if not a.get('poster'):
            errs.append('缺少 poster 首帧封面')
        else:
            pp = pool / a['poster']
            if not pp.exists():
                errs.append('poster 不存在: %s' % a['poster'])
            else:
                e2, w, h = check_image(pp, opt.min_poster_short, 'poster')
                errs += e2
                meta['poster'] = {'src': str(pp), 'sha256': file_sha256(pp), 'width': w, 'height': h}
    elif a['kind'] == 'cover':
        e2, w, h = check_image(p, opt.min_cover_short, '封面')
        errs += e2
        meta.update(width=w, height=h)
    else:
        errs.append('kind 只能是 hero_video 或 cover')
    return errs, meta


def load_pool(pool_dir, opt):
    pool = norm_path(pool_dir)
    pj = pool / 'pool.json'
    if not pj.exists():
        sys.exit('素材池缺少 pool.json: %s' % pj)
    good, bad, seen = [], [], {}
    for a in load_json(pj).get('assets', []):
        errs, meta = validate_asset(pool, a, opt)
        for h in [meta.get('sha256'), (meta.get('poster') or {}).get('sha256')]:
            if h and h in seen:
                errs.append('与 %s 是同一个文件（内容重复）' % seen[h])
            elif h:
                seen[h] = a['file']
        (bad if errs else good).append((a, meta, errs))
    return pool, good, bad


def site_keys(opt):
    if opt.sites:
        return [k.strip() for k in opt.sites.split(',') if k.strip()]
    return [x['key'] for x in load_json(norm_path(opt.plan))]


def cmd_validate(opt):
    pool, good, bad = load_pool(opt.pool, opt)
    nv = sum(1 for a, _, _ in good if a['kind'] == 'hero_video')
    nc = sum(1 for a, _, _ in good if a['kind'] == 'cover')
    print('素材池 %s | 合格: 首屏视频 %d、封面 %d | 不合格 %d' % (pool, nv, nc, len(bad)))
    for a, _, errs in bad:
        print(' ✗ %s' % a.get('file'))
        for e in errs:
            print('    - %s' % e)
    return 1 if bad else 0


def cmd_allocate(opt):
    pool, good, bad = load_pool(opt.pool, opt)
    mpath = norm_path(opt.manifest)
    man = load_json(mpath) if mpath.exists() else {'version': 1, 'used': {}, 'sites': {}}
    used = man['used']
    for k, s in man['sites'].items():  # rebuild 'used' from recorded sites so it can't drift
        for e in [s['hero_video'], s['poster']] + s['covers']:
            used[e['sha256']] = k
    vids = [(a, m) for a, m, _ in good if a['kind'] == 'hero_video'
            and m['sha256'] not in used and m['poster']['sha256'] not in used]
    covs = [(a, m) for a, m, _ in good if a['kind'] == 'cover' and m['sha256'] not in used]
    keys = site_keys(opt)
    new = [k for k in keys if k not in man['sites']]
    need_v, need_c = len(new), len(new) * opt.covers
    if len(vids) < need_v or len(covs) < need_c:
        sys.exit('素材不够：%d 个新站需要首屏视频 %d / 封面 %d，未用过的合格素材只有 %d / %d（不合格 %d 个，先跑 validate）'
                 % (len(new), need_v, need_c, len(vids), len(covs), len(bad)))
    for k in new:
        a, m = vids.pop(0)
        tag = short_hash(k, m['sha256'], n=8)
        ent = {'hero_video': {'src': m['src'], 'sha256': m['sha256'], 'file': 'assets/media/hero-%s.mp4' % tag,
                              'width': m['width'], 'height': m['height'], 'duration': m['duration'], 'look': a.get('look')},
               'poster': {'src': m['poster']['src'], 'sha256': m['poster']['sha256'],
                          'file': 'assets/media/hero-%s%s' % (tag, Path(m['poster']['src']).suffix.lower()),
                          'width': m['poster']['width'], 'height': m['poster']['height']},
               'covers': []}
        for i in range(opt.covers):
            ca, cm = covs.pop(0)
            ent['covers'].append({'src': cm['src'], 'sha256': cm['sha256'], 'width': cm['width'], 'height': cm['height'],
                                  'file': 'assets/media/feat-%s-%d%s' % (tag, i + 1, Path(cm['src']).suffix.lower()),
                                  'look': ca.get('look')})
        man['sites'][k] = ent
        for e in [ent['hero_video'], ent['poster']] + ent['covers']:
            used[e['sha256']] = k
    dump_json(mpath, man)
    print('已分配 %d 个新站（保留已有 %d 个）| 剩余未用：首屏视频 %d、封面 %d | 记录 %s'
          % (len(new), len(keys) - len(new), len(vids), len(covs), mpath))
    return 0


def cmd_check(opt):
    man = load_json(norm_path(opt.manifest))
    seen, errs = {}, []
    for k, s in man['sites'].items():
        for e in [s['hero_video'], s['poster']] + s['covers']:
            if e['sha256'] in seen and seen[e['sha256']] != k:
                errs.append('%s 与 %s 共用素材 %s' % (k, seen[e['sha256']], Path(e['src']).name))
            seen[e['sha256']] = k
            p = Path(e['src'])
            if not p.exists() or p.stat().st_size == 0:
                errs.append('%s 素材缺失 %s' % (k, p))
    print('站点 %d | 素材 %d | 问题 %d' % (len(man['sites']), len(seen), len(errs)))
    for e in errs:
        print(' -', e)
    return 1 if errs else 0


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    for name in ('validate', 'allocate', 'check'):
        p = sub.add_parser(name)
        if name != 'check':
            p.add_argument('--pool', required=True)
            p.add_argument('--min-sec', type=float, default=8.0)
            p.add_argument('--max-sec', type=float, default=12.0)
            p.add_argument('--min-video-short', type=int, default=720)
            p.add_argument('--min-poster-short', type=int, default=720)
            p.add_argument('--min-cover-short', type=int, default=600)
        if name != 'validate':
            p.add_argument('--manifest', required=True)
        if name == 'allocate':
            g = p.add_mutually_exclusive_group(required=True)
            g.add_argument('--plan')
            g.add_argument('--sites')
            p.add_argument('--covers', type=int, default=4)
    opt = ap.parse_args()
    sys.exit({'validate': cmd_validate, 'allocate': cmd_allocate, 'check': cmd_check}[opt.cmd](opt))


if __name__ == '__main__':
    main()
