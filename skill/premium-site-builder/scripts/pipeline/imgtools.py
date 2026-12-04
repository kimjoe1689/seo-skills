# -*- coding: utf-8 -*-
import os, subprocess
from PIL import Image, ImageDraw
import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()


def save_jpg(src, dst, maxside=900, q=84):
    im = Image.open(src).convert('RGB')
    im.thumbnail((maxside, maxside))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im.save(dst, 'JPEG', quality=q, optimize=True)


def clip(src_jpg, dst, w, h, secs=10, pan=0):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    fps = 25; n = secs * fps
    zp = "zoompan=z='min(zoom+0.0008,1.25)':x='iw/2-(iw/zoom/2)+%d*on/%d':y='ih/2-(ih/zoom/2)':d=%d:s=%dx%d:fps=%d" % (pan, n, n, w, h, fps)
    pre = 'scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d' % (w * 2, h * 2, w * 2, h * 2)
    cmd = [FF, '-y', '-loglevel', 'error', '-loop', '1', '-i', src_jpg, '-vf', pre + ',' + zp + ',scale=out_range=tv,format=yuv420p', '-t', str(secs), '-pix_fmt', 'yuv420p', '-color_range', 'tv',
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '30', '-movflags', '+faststart', '-an', dst]
    subprocess.run(cmd, check=True)


def sheet(items, out, cols, w, h):
    rows = (len(items) + cols - 1) // cols
    S = Image.new('RGB', (cols * w, rows * h), '#222')
    for i, (lab, p) in enumerate(items):
        if p is None: continue
        a = Image.open(p).convert('RGB').resize((w, h))
        S.paste(a, ((i % cols) * w, (i // cols) * h))
        ImageDraw.Draw(S).text(((i % cols) * w + 4, (i // cols) * h + 4), lab, fill='yellow')
    S.save(out)
