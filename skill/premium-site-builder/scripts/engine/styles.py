# -*- coding: utf-8 -*-
F_SANS1 = '"HarmonyOS Sans SC","MiSans","PingFang SC","Microsoft YaHei UI",sans-serif'
F_SANS2 = '"Source Han Sans SC","Noto Sans CJK SC","Microsoft YaHei",sans-serif'
F_SANS3 = '"Alibaba PuHuiTi 3.0","Alibaba PuHuiTi","Hiragino Sans GB","Microsoft YaHei UI",sans-serif'
F_SERIF = '"Source Han Serif SC","Noto Serif CJK SC","Songti SC","STSong","SimSun",serif'
F_DISP1 = '"Bahnschrift","DIN Alternate","DIN Condensed","Microsoft YaHei UI",sans-serif'
F_DISP2 = '"Impact","Haettenschweiler","Oswald","Microsoft YaHei",sans-serif'
F_ROUND = '"Hiragino Maru Gothic ProN","Yuanti SC","Varela Round","Microsoft YaHei UI",sans-serif'
F_TECH = '"Orbitron","Rajdhani","Bahnschrift","Consolas","Microsoft YaHei UI",sans-serif'
F_KAI = '"STKaiti","KaiTi","Kaiti SC","Source Han Serif SC",serif'
F_MONO = '"JetBrains Mono","Cascadia Code","Consolas","Microsoft YaHei UI",monospace'

STYLES = [
 dict(id='glass', name='Glassmorphism 玻璃拟态', dark=True, hue=True,
  pal=dict(bg='#0c0f2e', sf='rgba(255,255,255,.08)', sf2='rgba(255,255,255,.14)', tx='#f2f4ff', mu='#a9b0d8', ac='#7c8cff', ac2='#ff7ad9', act='#0b0d26', ln='rgba(255,255,255,.16)'),
  rd=[14, 18, 22], fonts=[(F_SANS1, F_SANS3), (F_SANS2, F_DISP1), (F_SANS1, F_ROUND)], sh='0 18px 50px rgba(0,0,0,.28)',
  css="""
~root~{background:radial-gradient(900px 520px at 8% -8%,$ac$40,transparent),radial-gradient(800px 480px at 100% 6%,$ac2$36,transparent),radial-gradient(700px 500px at 50% 110%,$ac$2e,transparent),$bg$;background-attachment:fixed}
~hdr~{backdrop-filter:blur(18px);-webkit-backdrop-filter:blur(18px)}
~fig~{border:1px solid rgba(255,255,255,.18);box-shadow:inset 0 0 0 1px rgba(255,255,255,.05)}
~chip~{backdrop-filter:blur(10px);border-color:rgba(255,255,255,.2)}
~rankrow~ a,~portal~ article,~topic~ article{backdrop-filter:blur(12px)}
~sech~::before{width:26px;height:6px;border-radius:99px}
"""),
 dict(id='cinema', name='深色影院流媒体', dark=True, hue=False,
  pal=dict(bg='#0b0b10', sf='#15151d', sf2='#1e1e29', tx='#f1f1f4', mu='#9a9aa8', ac='#e50914', ac2='#ff6a3d', act='#ffffff', ln='#2a2a36'),
  rd=[4, 6, 8], fonts=[(F_SANS2, F_DISP1), (F_SANS1, F_DISP2), (F_SANS3, F_SANS2)], sh='0 20px 40px rgba(0,0,0,.6)',
  css="""
~hdr~{background:linear-gradient(180deg,#000d,$bg$ 90%);border-bottom:0}
~fig~{box-shadow:0 8px 24px rgba(0,0,0,.55)}
~card~:hover ~fig~{box-shadow:0 0 0 2px $ac$,0 14px 34px rgba(229,9,20,.28)}
~sech~{text-transform:uppercase;letter-spacing:.08em;font-size:17px}
~sech~::before{width:3px;height:1em;border-radius:0}
~btn~{border-radius:4px}
~btn2~{border-radius:4px;background:rgba(255,255,255,.12);border:0}
~hero~{box-shadow:inset 0 -80px 80px -40px $bg$}
"""),
 dict(id='sakura', name='樱花柔色动漫社区', dark=False, hue=True,
  pal=dict(bg='#fff5f8', sf='#ffffff', sf2='#ffe3ec', tx='#4a2c3a', mu='#9c7385', ac='#ff7aa5', ac2='#ffb36b', act='#ffffff', ln='#ffd3e1'),
  rd=[18, 22, 26], fonts=[(F_ROUND, F_ROUND), (F_SANS1, F_ROUND), (F_ROUND, F_KAI)], sh='0 10px 30px rgba(255,122,165,.2)',
  css="""
~root~{background-image:radial-gradient($ac$40 1.4px,transparent 1.6px),radial-gradient($ac2$33 1.2px,transparent 1.4px);background-size:26px 26px,38px 38px;background-position:0 0,13px 19px}
~fig~{border:4px solid #fff;box-shadow:0 6px 18px rgba(255,122,165,.28)}
~chip~{border-style:dashed;border-width:1.5px}
~sech~::before{content:"✿";width:auto;height:auto;background:none;color:$ac$;font-size:.9em}
~hdr~{border-bottom:2px dashed $ln$}
~tag~{background:linear-gradient(90deg,$ac$,$ac2$)}
~btn~{box-shadow:0 6px 16px color-mix(in srgb,$ac$ 40%,transparent)}
"""),
 dict(id='cyber', name='赛博霓虹视频平台', dark=True, hue=False,
  pal=dict(bg='#07061a', sf='#100c2c', sf2='#1a1442', tx='#e8f6ff', mu='#8aa0c8', ac='#00f0ff', ac2='#ff2bd6', act='#04041a', ln='#2b2468'),
  rd=[0, 2, 4], fonts=[(F_SANS2, F_TECH), (F_SANS1, F_DISP1), (F_MONO, F_TECH)], sh='0 0 28px rgba(0,240,255,.25)',
  css="""
~root~{background-image:repeating-linear-gradient(0deg,rgba(255,255,255,.025) 0 1px,transparent 1px 3px),linear-gradient(180deg,$bg$,#0a0630)}
~fig~{border:1px solid $ac$;box-shadow:0 0 14px color-mix(in srgb,$ac$ 45%,transparent);clip-path:polygon(0 0,calc(100% - 14px) 0,100% 14px,100% 100%,14px 100%,0 calc(100% - 14px))}
~sech~{text-transform:uppercase;letter-spacing:.14em;text-shadow:0 0 12px $ac$;font-size:17px}
~sech~::before{width:14px;height:14px;border-radius:0;transform:rotate(45deg);box-shadow:0 0 12px $ac2$}
~hdr~{border-bottom:1px solid $ac$;box-shadow:0 2px 20px color-mix(in srgb,$ac$ 30%,transparent)}
~chip~{border-color:$ac$;border-radius:0;color:$ac$;background:transparent}
~btn~{border-radius:0;box-shadow:0 0 18px $ac$;text-transform:uppercase;letter-spacing:.1em}
~cap~{text-shadow:0 0 8px color-mix(in srgb,$ac$ 55%,transparent)}
"""),
 dict(id='mono', name='极简白底杂志流', dark=False, hue=False,
  pal=dict(bg='#fbfaf7', sf='#ffffff', sf2='#f0eee8', tx='#1a1a1a', mu='#777770', ac='#1a1a1a', ac2='#c8553d', act='#ffffff', ln='#e4e1d8'),
  rd=[0, 0, 2], fonts=[(F_SERIF, F_SERIF), (F_SANS2, F_SERIF), (F_SERIF, F_KAI)], sh='0 1px 0 rgba(0,0,0,.06)',
  css="""
~sech~{font-weight:700;letter-spacing:.04em;border-bottom:1px solid $tx$;padding-bottom:8px}
~sech~::before{display:none}
~fig~{filter:grayscale(.55);transition:filter .4s}
~card~:hover ~fig~{filter:none}
~hdr~{border-bottom:1px solid $tx$}
~chip~{border-radius:0;background:none;border-color:$tx$}
~btn~{border-radius:0;border:1px solid $tx$}
~tag~{border-radius:0;background:$bg$;color:$tx$;border:1px solid $tx$}
~meta~{text-transform:uppercase;letter-spacing:.06em;font-size:11px}
"""),
 dict(id='bky', name='黑黄撞色榜单风', dark=True, hue=False,
  pal=dict(bg='#111111', sf='#1b1b1b', sf2='#262626', tx='#f5f5f5', mu='#a0a0a0', ac='#ffd400', ac2='#ff8a00', act='#111111', ln='#3a3a3a'),
  rd=[0, 2, 0], fonts=[(F_SANS2, F_DISP2), (F_SANS1, F_DISP2), (F_SANS3, F_DISP1)], sh='6px 6px 0 #ffd400',
  css="""
~sech~{text-transform:uppercase;font-size:22px;letter-spacing:.02em}
~sech~::before{width:auto;height:auto;background:$ac$;color:$act$;content:"▶";padding:2px 7px;border-radius:0;font-size:.7em}
~fig~{border:3px solid $tx$}
~tag~{border-radius:0;transform:skewX(-12deg);font-weight:800}
~hdr~{border-bottom:4px solid $ac$}
~chip~{border-radius:0;border:2px solid $tx$;font-weight:700}
~btn~{border-radius:0;box-shadow:4px 4px 0 $tx$}
~btn2~{border-radius:0;border:2px solid $tx$}
~num~{font-size:28px;text-shadow:3px 3px 0 #000}
"""),
 dict(id='bpu', name='蓝紫科技媒体风', dark=False, hue=True,
  pal=dict(bg='#f3f4ff', sf='#ffffff', sf2='#e6e8ff', tx='#1b1f4b', mu='#6b6f9c', ac='#5b4bff', ac2='#00b8ff', act='#ffffff', ln='#dcdfff'),
  rd=[14, 16, 20], fonts=[(F_SANS1, F_SANS3), (F_SANS2, F_DISP1), (F_SANS3, F_SANS1)], sh='0 14px 36px rgba(91,75,255,.18)',
  css="""
~hdr~{border-image:linear-gradient(90deg,$ac$,$ac2$) 1;border-bottom-width:2px}
~sech~{background:linear-gradient(90deg,$ac$,$ac2$);-webkit-background-clip:text;background-clip:text;color:transparent;font-weight:800}
~sech~ a{-webkit-text-fill-color:$mu$}
~fig~{box-shadow:$sh$}
~card~:hover ~fig~{transform:translateY(-3px);box-shadow:0 18px 40px rgba(91,75,255,.3)}
~fig~{transition:transform .3s,box-shadow .3s}
~btn~{background:linear-gradient(90deg,$ac$,$ac2$);box-shadow:0 8px 20px rgba(91,75,255,.35)}
"""),
 dict(id='warm', name='暖色生活短视频社区', dark=False, hue=True,
  pal=dict(bg='#fff8f0', sf='#ffffff', sf2='#ffecd6', tx='#3b2a1e', mu='#9b7b63', ac='#ff7a2f', ac2='#ffbf3c', act='#ffffff', ln='#ffe0c2'),
  rd=[16, 20, 24], fonts=[(F_ROUND, F_SANS1), (F_SANS1, F_ROUND), (F_SANS3, F_ROUND)], sh='0 12px 28px rgba(255,122,47,.18)',
  css="""
~hdr~{border-radius:0 0 26px 26px;border:0;box-shadow:$sh$}
~fig~{box-shadow:0 8px 0 -2px $sf2$,0 10px 22px rgba(255,122,47,.18)}
~sech~::before{width:12px;height:12px;border-radius:50%;background:$ac$;box-shadow:16px 0 0 $ac2$;margin-right:16px}
~chip~{background:$sf2$;border:0;color:$tx$}
~chip~.~on~,~chip~:hover{background:$ac$}
~tag~{background:$ac2$;color:$tx$;font-weight:700}
~btn~{box-shadow:0 8px 0 color-mix(in srgb,$ac$ 60%,#000)}
"""),
 dict(id='slv', name='银灰科技视频平台', dark=False, hue=False,
  pal=dict(bg='#e9ecf0', sf='#f6f7f9', sf2='#dde1e7', tx='#1f2630', mu='#66707e', ac='#2f6df6', ac2='#00c2a8', act='#ffffff', ln='#cfd5de'),
  rd=[6, 8, 10], fonts=[(F_SANS2, F_MONO), (F_SANS1, F_DISP1), (F_SANS3, F_TECH)], sh='0 8px 24px rgba(31,38,48,.14)',
  css="""
~root~{background-image:linear-gradient(rgba(255,255,255,.55) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.55) 1px,transparent 1px);background-size:32px 32px}
~hdr~{background:linear-gradient(180deg,#fff,$sf2$)}
~fig~{border:1px solid $ln$;box-shadow:inset 0 1px 0 #fff,$sh$}
~sech~{font-family:$fd$;text-transform:uppercase;letter-spacing:.1em;font-size:16px}
~sech~::before{width:18px;height:3px;border-radius:0;background:$ac$}
~meta~{font-family:$fd$;letter-spacing:.04em}
~chip~{border-radius:$rd$;background:linear-gradient(#fff,$sf2$)}
"""),
 dict(id='gld', name='高级黑金影视门户', dark=True, hue=False,
  pal=dict(bg='#0a0907', sf='#15130e', sf2='#201c13', tx='#f4ead2', mu='#a99e83', ac='#d4af37', ac2='#f2d98a', act='#1a1405', ln='#3a3220'),
  rd=[0, 2, 4], fonts=[(F_SERIF, F_SERIF), (F_SANS2, F_SERIF), (F_SERIF, F_KAI)], sh='0 18px 40px rgba(0,0,0,.6)',
  css="""
~sech~{justify-content:center;font-weight:600;letter-spacing:.2em}
~sech~::before,~sech~::after{content:"";flex:1;height:1px;width:auto;border-radius:0;background:linear-gradient(90deg,transparent,$ac$)}
~sech~::after{background:linear-gradient(270deg,transparent,$ac$)}
~sech~ a{position:absolute}
~fig~{outline:1px solid $ac$;outline-offset:3px}
~hdr~{border-bottom:1px solid $ac$;box-shadow:0 1px 0 $bg$,0 3px 0 color-mix(in srgb,$ac$ 40%,transparent)}
~btn~{border-radius:0;background:linear-gradient(135deg,$ac2$,$ac$)}
~chip~{border-radius:0;border-color:$ac$;background:none;color:$ac$}
~chip~.~on~,~chip~:hover{color:$act$}
"""),
 dict(id='cbw', name='清爽蓝白知识视频站', dark=False, hue=True,
  pal=dict(bg='#f6fbff', sf='#ffffff', sf2='#e3f1fc', tx='#12324a', mu='#5f7f96', ac='#0a8cf0', ac2='#19c3a6', act='#ffffff', ln='#d4e8f6'),
  rd=[8, 10, 12], fonts=[(F_SANS1, F_SANS1), (F_SANS3, F_SANS2), (F_SANS2, F_ROUND)], sh='0 6px 22px rgba(10,140,240,.12)',
  css="""
~root~{background-image:radial-gradient($ln$ 1px,transparent 1.2px);background-size:20px 20px}
~sech~::before{width:4px;height:1em;border-radius:0}
~card~ a{transition:.2s}
~fig~{box-shadow:$sh$;border-left:4px solid $ac$}
~chip~{background:#fff;border-color:$ac$;color:$ac$}
~chip~.~on~,~chip~:hover{background:$ac$;color:#fff}
~hdr~{box-shadow:0 2px 14px rgba(10,140,240,.1);border:0}
~tag~{border-radius:4px}
"""),
 dict(id='gnc', name='渐变霓虹卡片社区', dark=True, hue=True,
  pal=dict(bg='#14081f', sf='#1f1030', sf2='#2c1745', tx='#fbf0ff', mu='#b79ccc', ac='#ff4ecd', ac2='#7a5cff', act='#ffffff', ln='#43245f'),
  rd=[16, 20, 24], fonts=[(F_SANS1, F_DISP1), (F_SANS3, F_ROUND), (F_SANS2, F_SANS3)], sh='0 14px 40px rgba(255,78,205,.22)',
  css="""
~root~{background:radial-gradient(700px 420px at 100% 0,$ac2$55,transparent),radial-gradient(700px 420px at 0 40%,$ac$33,transparent),$bg$}
~fig~{border:2px solid transparent;background:linear-gradient($sf2$,$sf2$) padding-box,linear-gradient(135deg,$ac$,$ac2$) border-box}
~card~:hover ~fig~{box-shadow:0 0 26px color-mix(in srgb,$ac$ 55%,transparent)}
~btn~{background:linear-gradient(90deg,$ac$,$ac2$);box-shadow:0 8px 26px color-mix(in srgb,$ac$ 50%,transparent)}
~sech~::before{width:10px;height:10px;border-radius:50%;box-shadow:0 0 14px $ac$}
~chip~{background:linear-gradient($sf$,$sf$) padding-box,linear-gradient(90deg,$ac$,$ac2$) border-box;border:1px solid transparent}
"""),
]
