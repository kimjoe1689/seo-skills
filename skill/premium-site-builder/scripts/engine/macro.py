# -*- coding: utf-8 -*-
"""首页大版式生成器(macro): 用一组可组合的"页框/首屏/板块/卡片/板块标题/容器/背景/页脚/密度"参数,
组装出视觉上完全不同的首页。只作用于首页; 其他页面沿用原版式。
CSS 令牌同 css_parts: ~role~ => .class   $var$ => var(--x)   @NAME@ 为本模块的数值占位。"""
import html as _html


def E(s):
    return _html.escape(str(s), quote=True)


def u_ch(slug):
    return '/channel/%s/' % slug


# ====================================================================== 参数轴
AX = {
    'frame': ['bar', 'sidel', 'sider', 'rail', 'stack', 'float', 'overlay', 'split', 'band', 'ghost', 'dock', 'tab'],
    'hero': ['cinema', 'splitl', 'splitr', 'center', 'trio', 'cover', 'ticker', 'framed', 'bento', 'type',
             'diag', 'stage', 'wall', 'column', 'search', 'ribbon', 'arch', 'stack',
             'poster', 'outline', 'quilt', 'vertical', 'corner', 'split3', 'curtain', 'numbers', 'filmstrip', 'sticker', 'compact', 'duo'],
    'blocks': ['grid2', 'grid3', 'grid4', 'grid5', 'grid6', 'lead', 'mosaic', 'strip', 'rows', 'numlist', 'two', 'tiles',
               'masonry', 'stagger', 'polar', 'text', 'bars', 'peek', 'featlist', 'quad', 'ladder', 'duo3'],
    'cnav': ['chips', 'tiles', 'bar', 'row', 'pills', 'cards'],
    'sech': ['bar', 'center', 'box', 'num', 'under', 'ribbon', 'vert', 'caps', 'dots', 'double', 'chip', 'big'],
    'cont': ['plain', 'panel', 'band', 'border', 'shadow', 'inset', 'rule', 'ribbon', 'dotted', 'grad'],
    'bg': ['none', 'dots', 'grid', 'diag', 'glow', 'aurora', 'noise', 'paper', 'vignette', 'stripe'],
    'foot': ['plain', 'band', 'dark', 'center', 'big', 'box', 'cols', 'accent'],
    'asp': ['16/9', '4/3', '1/1', '3/4', '2/3', '3/2', '5/4', '21/9'],
    'rad': [0, 3, 8, 14, 22, 34],
    'gap': [8, 12, 16, 20, 26, 32],
    'maxw': [1000, 1120, 1240, 1360, 1480, 0],
    'pad': [20, 32, 44, 60, 80, 104],
    'fs': [14, 15, 16, 17],
    'hal': ['l', 'c', 'r'],
    'hh': ['s', 'm', 't'],
    'xmod': ['none', 'rank', 'feed', 'topics', 'timeline'],
}
# 首屏需要全幅铺满页面顶部(frame=overlay 时才可用)
FULLBLEED = {'cinema', 'wall', 'diag', 'stage', 'corner', 'curtain'}

# ====================================================================== 页框 CSS
FRAME = {}
FRAME['bar'] = """
~hdr~{position:sticky;top:0;z-index:50;background:$sf$;border-bottom:1px solid $ln$}
~hdrin~{display:flex;align-items:center;gap:14px;height:$hh$}
~nav~ a{border-radius:99px}
"""
FRAME['sidel'] = """
@media(min-width:1000px){~root~{padding-left:248px}
~hdr~{position:fixed;left:0;top:0;bottom:0;width:248px;background:$sf$;border-right:1px solid $ln$;border-bottom:0;z-index:50}
~hdrin~{flex-direction:column;align-items:stretch;height:100%;padding:34px 20px;gap:30px}
~brand~{font-size:22px}
~nav~{margin:0;overflow:visible}~nav~ ul{flex-direction:column;gap:4px}
~nav~ a{padding:12px 14px;border-radius:$rd$;font-size:15px}
~nav~ a:hover,~nav~ a.~on~{background:$sf2$;color:$ac$}}
@media(max-width:999px){~hdr~{position:sticky;top:0;z-index:50;background:$sf$;border-bottom:1px solid $ln$}}
"""
FRAME['sider'] = """
@media(min-width:1000px){~root~{padding-right:248px}
~hdr~{position:fixed;right:0;top:0;bottom:0;width:248px;background:$sf$;border-left:1px solid $ln$;border-bottom:0;z-index:50}
~hdrin~{flex-direction:column;align-items:stretch;height:100%;padding:34px 20px;gap:30px}
~brand~{font-size:22px}
~nav~{margin:0;overflow:visible}~nav~ ul{flex-direction:column;gap:4px}
~nav~ a{padding:12px 14px;border-radius:$rd$;font-size:15px;text-align:right}
~nav~ a:hover,~nav~ a.~on~{background:$sf2$;color:$ac$}}
@media(max-width:999px){~hdr~{position:sticky;top:0;z-index:50;background:$sf$;border-bottom:1px solid $ln$}}
"""
FRAME['rail'] = """
@media(min-width:1000px){~root~{padding-left:88px}
~hdr~{position:fixed;left:0;top:0;bottom:0;width:88px;background:$sf2$;border-right:1px solid $ln$;border-bottom:0;z-index:50}
~hdrin~{flex-direction:column;align-items:center;height:100%;padding:22px 0;gap:22px}
~brand~ span,~brand~ b,~brand~ i{display:none}~brand~ img{width:44px;height:44px}
~nav~{margin:0;overflow:visible;flex:1;display:flex;align-items:center}
~nav~ ul{flex-direction:column;gap:18px}
~nav~ a{padding:8px 4px;writing-mode:vertical-rl;letter-spacing:.2em;font-size:14px;border-radius:0;border-right:2px solid transparent}
~nav~ a:hover,~nav~ a.~on~{background:none;color:$ac$;border-color:$ac$}}
@media(max-width:999px){~hdr~{position:sticky;top:0;z-index:50;background:$sf$;border-bottom:1px solid $ln$}}
"""
FRAME['stack'] = """
~hdr~{position:relative;z-index:50;background:$bg$;border-bottom:1px solid $ln$}
~hdrin~{flex-direction:column;justify-content:center;height:auto;padding:20px 0 6px;gap:8px}
~brand~{font-size:30px;letter-spacing:.12em;text-transform:uppercase}~brand~ img{width:40px;height:40px}
~nav~{margin:0;border-top:1px solid $ln$;width:100%}
~nav~ ul{justify-content:center;gap:26px}
~nav~ a{padding:10px 2px;border-radius:0;border-bottom:2px solid transparent}
~nav~ a:hover,~nav~ a.~on~{background:none;border-color:$ac$;color:$tx$}
"""
FRAME['float'] = """
~hdr~{position:fixed;top:12px;left:50%;transform:translateX(-50%);width:min(100% - 20px,940px);z-index:50;background:$sf$;border:1px solid $ln$;border-radius:99px;box-shadow:$sh$;backdrop-filter:blur(14px)}
~hdrin~{height:54px;padding:0 10px 0 18px}
~root~{padding-top:80px}
~nav~ a{padding:7px 14px;border-radius:99px;font-size:13px}
~nav~ a.~on~{background:$ac$;color:$act$}
"""
FRAME['overlay'] = """
~hdr~{position:absolute;left:0;right:0;top:0;z-index:50;background:linear-gradient(180deg,rgba(0,0,0,.55),transparent);border:0;color:#fff}
~hdrin~{height:72px}
~brand~{color:#fff}~nav~ a{color:rgba(255,255,255,.82);border-radius:0;border-bottom:2px solid transparent}
~nav~ a:hover,~nav~ a.~on~{color:#fff;background:none;border-color:#fff}
"""
FRAME['split'] = """
~hdr~{position:sticky;top:0;z-index:50;background:$bg$;border-bottom:3px solid $ac$}
~hdrin~{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;height:$hh$}
~nav~{margin:0;grid-column:2;justify-self:center}
~nav~ ul{gap:6px}
~nav~ a{padding:8px 16px;border-radius:0;font-weight:600;text-transform:uppercase;letter-spacing:.06em;font-size:13px}
~nav~ a:hover,~nav~ a.~on~{background:$ac$;color:$act$}
@media(max-width:700px){~hdrin~{display:flex}~nav~{margin-left:auto}}
"""
FRAME['band'] = """
~hdr~{position:sticky;top:0;z-index:50;background:$ac$;color:$act$;border:0}
~hdrin~{height:66px}
~brand~{color:$act$;font-size:20px}
~nav~ a{color:$act$;opacity:.78;border-radius:0}
~nav~ a:hover,~nav~ a.~on~{opacity:1;background:rgba(0,0,0,.18);color:$act$}
"""
FRAME['ghost'] = """
~hdr~{position:relative;z-index:50;background:transparent;border-bottom:1px dashed $ln$}
~hdrin~{height:auto;padding:30px 0 14px}
~brand~{font-size:15px;font-weight:600;letter-spacing:.22em;text-transform:uppercase}~brand~ img{width:22px;height:22px}
~nav~ a{padding:4px 10px;border-radius:0;font-size:12px;letter-spacing:.2em;text-transform:uppercase;color:$mu$}
~nav~ a:hover,~nav~ a.~on~{color:$tx$;background:none;text-decoration:underline;text-underline-offset:6px;text-decoration-color:$ac$}
"""


FRAME['dock'] = """
~hdr~{position:relative;z-index:50;background:transparent;border-bottom:1px solid $ln$}
~hdrin~{height:64px;justify-content:space-between}
~nav~{position:fixed;left:50%;bottom:16px;transform:translateX(-50%);z-index:60;background:$sf$;border:1px solid $ln$;border-radius:99px;padding:5px;box-shadow:$sh$;margin:0;overflow:visible;max-width:calc(100vw - 20px)}
~nav~ ul{gap:2px}~nav~ a{padding:9px 16px;border-radius:99px;font-size:13px;color:$mu$}
~nav~ a:hover,~nav~ a.~on~{background:$ac$;color:$act$}
~root~{padding-bottom:86px}
"""
FRAME['tab'] = """
~hdr~{position:sticky;top:0;z-index:50;background:$bg$;border-bottom:4px solid $tx$}
~hdrin~{height:auto;align-items:flex-end;padding-top:14px;gap:22px}
~brand~{font-size:26px;padding-bottom:12px}
~nav~{margin-left:auto}~nav~ ul{gap:4px;align-items:flex-end}
~nav~ a{padding:12px 20px;border:2px solid $tx$;border-bottom:0;border-radius:@RAD@px @RAD@px 0 0;background:$sf2$;color:$tx$;margin-bottom:-4px;font-weight:700}
~nav~ a:hover{background:$sf$}~nav~ a.~on~{background:$ac$;color:$act$}
@media(max-width:700px){~hdrin~{flex-wrap:wrap;gap:8px}~nav~{margin-left:0;width:100%}~nav~ a{padding:8px 12px;font-size:13px}}
"""

# ====================================================================== 卡片造型 CSS
CARDBASE = """
~mc~{position:relative;min-width:0}
~mc~ a{display:block;color:inherit}
~mcf~{position:relative;overflow:hidden;aspect-ratio:@ASP@;background:$sf2$;border-radius:@RAD@px;display:block}
~mcf~ img{width:100%;height:100%;object-fit:cover;transition:transform .5s ease}
~mc~:hover ~mcf~ img{transform:scale(1.05)}
~mtag~,~mdur~{font-style:normal;font-weight:600;text-decoration:none;font-size:11px;line-height:1.7;margin:0;background:none;color:inherit}
~mtag~{position:absolute;left:8px;top:8px;padding:1px 9px;background:$ac$;color:$act$;border-radius:99px;z-index:2}
~mdur~{position:absolute;right:8px;bottom:8px;padding:0 7px;background:rgba(0,0,0,.62);color:#fff;border-radius:4px;z-index:2}
~mcap~{font-family:$fd$;font-weight:600;font-size:14px;line-height:1.4;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;margin:0;font-style:normal}
~mmeta~{font-size:12px;color:$mu$;line-height:1.5;margin:0;font-style:normal}
~mmeta~ em,~mmeta~ span{font-style:normal}
~mctx~{display:block;min-width:0}
picture{display:contents}
"""
CARD = {}
CARD['poster'] = """
~mc_poster~ ~mctx~{padding:9px 2px 0}
"""
CARD['over'] = """
~mc_over~ ~mctx~{position:absolute;left:0;right:0;bottom:0;padding:38px 12px 11px;background:linear-gradient(0deg,rgba(0,0,0,.82),transparent);color:#fff;z-index:1}
~mc_over~ ~mmeta~{color:rgba(255,255,255,.78)}
~mc_over~ ~mcap~{font-size:15px}
"""
CARD['row'] = """
~mc_row~ a{display:grid;grid-template-columns:@RW@px minmax(0,1fr);gap:12px;align-items:center}
~mc_row~ ~mcf~{aspect-ratio:@ASP@}
~mc_row~ ~mctx~{padding:2px 0}
"""
CARD['tile'] = """
~mc_tile~ ~mcf~{aspect-ratio:1/1}
~mc_tile~ ~mctx~{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:12px;background:rgba(0,0,0,.44);color:#fff;opacity:.92;transition:.3s;z-index:1}
~mc_tile~:hover ~mctx~{background:color-mix(in srgb,$ac$ 55%,transparent);opacity:1}
~mc_tile~ ~mmeta~{color:rgba(255,255,255,.8)}
"""
CARD['plain'] = """
~mc_plain~ a{padding:16px 16px 14px;border:1px solid $ln$;border-radius:@RAD@px;background:$sf$;transition:.25s;height:100%}
~mc_plain~ a:hover{border-color:$ac$;transform:translateY(-2px)}
~mc_plain~ ~mcf~{display:none}
~mc_plain~ ~mcap~{font-size:16px;-webkit-line-clamp:3;margin-bottom:8px}
~mc_plain~ ~mtag~{position:static;display:inline-block;margin-bottom:8px}
~mc_plain~ ~mdur~{display:none}
"""
CARD['tall'] = """
~mc_tall~ ~mcf~{aspect-ratio:2/3}
~mc_tall~ ~mctx~{padding:9px 2px 0}
"""
CARD['wide'] = """
~mc_wide~ ~mcf~{aspect-ratio:16/9}
~mc_wide~ ~mctx~{position:absolute;left:0;bottom:0;padding:34px 16px 12px;width:100%;background:linear-gradient(0deg,rgba(0,0,0,.78),transparent);color:#fff;z-index:1}
~mc_wide~ ~mmeta~{color:rgba(255,255,255,.75)}
"""
CARD['num'] = """
~mc_num~ a{display:grid;grid-template-columns:46px minmax(0,1fr);gap:10px;align-items:center;padding:10px 4px;border-bottom:1px dashed $ln$}
~mc_num~ ~mcf~{display:none}
~mc_num~ ~mnum~{font-family:$fd$;font-weight:800;font-size:30px;line-height:1;color:$ac$;text-align:center}
~mc_num~ ~mtag~,~mc_num~ ~mdur~{display:none}
"""
CARD['polar'] = """
~mc_polar~ a{background:#fff;color:#222;padding:8px 8px 12px;box-shadow:$sh$;transform:rotate(-1.6deg);transition:.3s}
~mc_polar~:nth-child(even) a{transform:rotate(1.4deg)}
~mc_polar~ a:hover{transform:rotate(0) scale(1.03)}
~mc_polar~ ~mcf~{border-radius:0}
~mc_polar~ ~mctx~{padding:9px 2px 0}
~mc_polar~ ~mmeta~{color:#777}
"""
CARD['bar'] = """
~mc_bar~ a{display:flex;align-items:center;gap:12px;padding:11px 6px;border-bottom:1px solid $ln$}
~mc_bar~ ~mcf~{display:none}
~mc_bar~ ~mtag~{position:static;flex:none}
~mc_bar~ ~mdur~{display:none}
~mc_bar~ ~mctx~{display:flex;flex:1;min-width:0;justify-content:space-between;gap:12px;align-items:baseline}
~mc_bar~ ~mcap~{-webkit-line-clamp:1}
~mc_bar~ ~mmeta~{flex:none}
"""
CARD['feat'] = """
~mc_feat~ a{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:26px;align-items:center}
~mc_feat~ ~mcf~{aspect-ratio:16/10}
~mc_feat~ ~mcap~{font-size:22px;-webkit-line-clamp:3;margin-bottom:8px}
~mc_feat~ ~mmeta~{font-size:13px}
~mc_feat~ ~mctx~{padding:4px 0}
@media(max-width:720px){~mc_feat~ a{grid-template-columns:1fr;gap:10px}}
"""

# ====================================================================== 板块形态 CSS
# (卡片造型, 首张造型, 容器标签类型 'g'=网格/'f'=flex/'c'=columns, CSS)
BLOCK = {}
BLOCK['grid2'] = ('poster', None, """
~g_grid2~{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:@GAP@px}
@media(min-width:900px){~g_grid2~{gap:calc(@GAP@px * 1.4)}}
""")
BLOCK['grid3'] = ('poster', None, """
~g_grid3~{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:@GAP@px}
@media(min-width:720px){~g_grid3~{grid-template-columns:repeat(3,minmax(0,1fr))}}
""")
BLOCK['grid4'] = ('poster', None, """
~g_grid4~{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:@GAP@px}
@media(min-width:900px){~g_grid4~{grid-template-columns:repeat(4,minmax(0,1fr))}}
""")
BLOCK['grid5'] = ('tall', None, """
~g_grid5~{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:@GAP@px}
@media(min-width:720px){~g_grid5~{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(min-width:1080px){~g_grid5~{grid-template-columns:repeat(5,minmax(0,1fr))}}
""")
BLOCK['grid6'] = ('over', None, """
~g_grid6~{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:@GAP@px}
@media(min-width:720px){~g_grid6~{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(min-width:1080px){~g_grid6~{grid-template-columns:repeat(6,minmax(0,1fr))}}
~g_grid6~ ~mcap~{font-size:13px}
""")
BLOCK['lead'] = ('poster', 'over', """
~g_lead~{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:@GAP@px}
~g_lead~ ~mc~:first-child{grid-column:span 2}
~g_lead~ ~mc~:first-child ~mcf~{aspect-ratio:16/9}
@media(min-width:900px){~g_lead~{grid-template-columns:repeat(4,minmax(0,1fr))}~g_lead~ ~mc~:first-child{grid-row:span 2}
~g_lead~ ~mc~:first-child ~mcf~{aspect-ratio:auto;height:100%;min-height:100%}~g_lead~ ~mc~:first-child a{height:100%}}
""")
BLOCK['mosaic'] = ('over', None, """
~g_mosaic~{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));grid-auto-flow:dense;gap:@GAP@px}
~g_mosaic~ ~mcf~{aspect-ratio:1/1}
~g_mosaic~ ~mc~:nth-child(4n+1){grid-column:span 2}
~g_mosaic~ ~mc~:nth-child(4n+1) ~mcf~{aspect-ratio:2/1}
@media(min-width:900px){~g_mosaic~{grid-template-columns:repeat(6,minmax(0,1fr))}
~g_mosaic~ ~mc~{grid-column:span 2}~g_mosaic~ ~mc~:nth-child(5n+1){grid-column:span 3}~g_mosaic~ ~mc~:nth-child(5n+1) ~mcf~{aspect-ratio:3/2}
~g_mosaic~ ~mc~:nth-child(5n+2){grid-column:span 3}~g_mosaic~ ~mc~:nth-child(5n+2) ~mcf~{aspect-ratio:3/2}}
""")
BLOCK['strip'] = ('poster', None, """
~g_strip~{display:flex;gap:@GAP@px;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:thin;padding-bottom:10px}
~g_strip~ ~mc~{flex:none;width:62%;max-width:290px;scroll-snap-align:start}
@media(min-width:900px){~g_strip~ ~mc~{width:23%}}
""")
BLOCK['rows'] = ('row', None, """
~g_rows~{display:grid;gap:@GAP@px;grid-template-columns:minmax(0,1fr)}
@media(min-width:900px){~g_rows~{grid-template-columns:repeat(2,minmax(0,1fr));column-gap:34px}}
""")
BLOCK['numlist'] = ('num', None, """
~g_numlist~{display:grid;grid-template-columns:minmax(0,1fr);counter-reset:nl}
@media(min-width:900px){~g_numlist~{grid-template-columns:repeat(2,minmax(0,1fr));column-gap:44px}}
""")
BLOCK['two'] = ('wide', 'wide', """
~g_two~{display:grid;grid-template-columns:minmax(0,1fr);gap:@GAP@px}
@media(min-width:720px){~g_two~{grid-template-columns:repeat(2,minmax(0,1fr))}}
~g_two~ ~mc~:nth-child(n+3){grid-column:1/-1}
~g_two~ ~mc~:nth-child(n+3) a{display:flex;gap:12px;align-items:center;border-bottom:1px solid $ln$;padding-bottom:10px}
~g_two~ ~mc~:nth-child(n+3) ~mcf~{width:120px;flex:none;aspect-ratio:16/10}
~g_two~ ~mc~:nth-child(n+3) ~mctx~{position:static;background:none;padding:0;color:$tx$}
~g_two~ ~mc~:nth-child(n+3) ~mmeta~{color:$mu$}
""")
BLOCK['tiles'] = ('tile', None, """
~g_tiles~{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:@GAP@px}
@media(min-width:720px){~g_tiles~{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(min-width:1080px){~g_tiles~{grid-template-columns:repeat(4,minmax(0,1fr))}}
""")
BLOCK['masonry'] = ('poster', None, """
~g_masonry~{column-count:2;column-gap:@GAP@px}
@media(min-width:720px){~g_masonry~{column-count:3}}
@media(min-width:1080px){~g_masonry~{column-count:4}}
~g_masonry~ ~mc~{break-inside:avoid;margin-bottom:@GAP@px}
~g_masonry~ ~mc~:nth-child(3n+1) ~mcf~{aspect-ratio:3/4}
~g_masonry~ ~mc~:nth-child(3n+2) ~mcf~{aspect-ratio:1/1}
~g_masonry~ ~mc~:nth-child(3n) ~mcf~{aspect-ratio:4/5}
""")
BLOCK['stagger'] = ('feat', None, """
~g_stagger~{display:grid;gap:calc(@GAP@px * 1.6)}
~g_stagger~ ~mc~:nth-child(even) a{direction:rtl}
~g_stagger~ ~mc~:nth-child(even) ~mctx~{direction:ltr}
""")
BLOCK['polar'] = ('polar', None, """
~g_polar~{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(@GAP@px * 1.3);padding:10px 6px}
@media(min-width:720px){~g_polar~{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(min-width:1080px){~g_polar~{grid-template-columns:repeat(4,minmax(0,1fr))}}
""")
BLOCK['text'] = ('plain', None, """
~g_text~{display:grid;grid-template-columns:minmax(0,1fr);gap:@GAP@px}
@media(min-width:600px){~g_text~{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(min-width:1000px){~g_text~{grid-template-columns:repeat(4,minmax(0,1fr))}}
""")
BLOCK['bars'] = ('bar', None, """
~g_bars~{display:grid;grid-template-columns:minmax(0,1fr);border-top:1px solid $ln$}
""")
BLOCK['peek'] = ('wide', None, """
~g_peek~{display:flex;gap:@GAP@px;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;padding-right:18%}
~g_peek~ ~mc~{flex:none;width:80%;scroll-snap-align:start}
@media(min-width:900px){~g_peek~ ~mc~{width:44%}}
""")
BLOCK['featlist'] = ('row', 'over', """
~g_featlist~{display:grid;gap:@GAP@px;grid-template-columns:minmax(0,1fr)}
~g_featlist~ ~mc~:first-child ~mcf~{aspect-ratio:16/9}
@media(min-width:900px){~g_featlist~{grid-template-columns:1.5fr 1fr;grid-auto-flow:column;grid-template-rows:repeat(4,auto)}
~g_featlist~ ~mc~:first-child{grid-row:1/5}~g_featlist~ ~mc~:first-child ~mcf~{height:100%;aspect-ratio:auto;min-height:340px}}
""")
BLOCK['quad'] = ('over', None, """
~g_quad~{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:@GAP@px}
~g_quad~ ~mcf~{aspect-ratio:4/3}
@media(min-width:900px){~g_quad~ ~mcf~{aspect-ratio:16/10}}
~g_quad~ ~mcap~{font-size:18px}
""")
BLOCK['ladder'] = ('poster', None, """
~g_ladder~{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:@GAP@px}
@media(min-width:720px){~g_ladder~{grid-template-columns:repeat(3,minmax(0,1fr))}~g_ladder~ ~mc~:nth-child(3n+2){margin-top:34px}~g_ladder~ ~mc~:nth-child(3n){margin-top:68px}}
""")
BLOCK['duo3'] = ('tall', 'wide', """
~g_duo3~{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:@GAP@px}
~g_duo3~ ~mc~:first-child{grid-column:span 3}
~g_duo3~ ~mc~:first-child ~mcf~{aspect-ratio:21/9}
@media(max-width:560px){~g_duo3~{grid-template-columns:repeat(2,minmax(0,1fr))}~g_duo3~ ~mc~:first-child{grid-column:span 2}}
""")

# ====================================================================== 频道导航形态 CSS
CNAV = {}
CNAV['chips'] = """
~mcn~ ul{display:flex;flex-wrap:wrap;gap:10px}
~mcn~ a{display:block;padding:8px 18px;border-radius:99px;border:1px solid $ln$;background:$sf$;font-weight:600}
~mcn~ a:hover{background:$ac$;color:$act$;border-color:$ac$}
~mcn~ small{display:none}
"""
CNAV['tiles'] = """
~mcn~ ul{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
@media(min-width:720px){~mcn~ ul{grid-template-columns:repeat(5,minmax(0,1fr))}}
~mcn~ a{display:block;padding:22px 14px;text-align:center;border-radius:@RAD@px;background:linear-gradient(135deg,$sf$,$sf2$);border:1px solid $ln$;font-family:$fd$;font-size:17px;font-weight:700;transition:.25s}
~mcn~ a:hover{transform:translateY(-3px);border-color:$ac$}
~mcn~ small{display:block;font-size:12px;font-weight:400;color:$mu$;margin-top:4px}
"""
CNAV['bar'] = """
~mcn~ ul{display:flex;border:1px solid $ln$;border-radius:@RAD@px;overflow:hidden;background:$sf$}
~mcn~ li{flex:1;min-width:0}
~mcn~ a{display:block;padding:14px 8px;text-align:center;border-right:1px solid $ln$;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
~mcn~ li:last-child a{border-right:0}
~mcn~ a:hover{background:$ac$;color:$act$}
~mcn~ small{display:none}
@media(max-width:640px){~mcn~ ul{overflow-x:auto}~mcn~ li{flex:none;min-width:96px}}
"""
CNAV['row'] = """
~mcn~ ul{display:flex;gap:28px;overflow-x:auto;scrollbar-width:none;border-bottom:1px solid $ln$}
~mcn~ a{display:block;padding:10px 0;white-space:nowrap;border-bottom:3px solid transparent;margin-bottom:-1px;font-size:16px}
~mcn~ a:hover{border-color:$ac$}
~mcn~ small{display:inline;margin-left:6px;color:$mu$;font-size:12px}
"""
CNAV['pills'] = """
~mcn~ ul{display:flex;flex-wrap:wrap;gap:8px}
~mcn~ a{display:flex;gap:8px;align-items:center;padding:6px 16px 6px 8px;border-radius:99px;background:$sf2$}
~mcn~ a::before{content:"";width:22px;height:22px;border-radius:50%;background:linear-gradient(135deg,$ac$,$ac2$)}
~mcn~ small{color:$mu$;font-size:11px}
~mcn~ a:hover{background:$ac$;color:$act$}
"""
CNAV['cards'] = """
~mcn~ ul{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px}
~mcn~ a{display:block;padding:18px 18px 16px;border-left:5px solid $ac$;background:$sf$;border-radius:0 @RAD@px @RAD@px 0;box-shadow:$sh$;font-family:$fd$;font-size:18px}
~mcn~ small{display:block;color:$mu$;font-size:12px;margin-top:2px;font-family:$fb$}
"""

# ====================================================================== 板块标题 CSS (作用于 ~msh~)
SECH = {}
SECH['bar'] = """
~msh~{display:flex;align-items:center;gap:10px}
~msh~::before{content:"";flex:none;width:6px;height:1.1em;border-radius:3px;background:linear-gradient($ac$,$ac2$)}
"""
SECH['center'] = """
~msh~{display:flex;align-items:center;gap:18px;justify-content:center;text-align:center}
~msh~::before,~msh~::after{content:"";height:1px;background:$ln$;flex:1;max-width:160px}
~msh~ a{position:absolute;right:0}
"""
SECH['box'] = """
~msh~{display:flex;align-items:center;background:$ac$;color:$act$;padding:8px 18px;border-radius:@RAD@px 0 0 @RAD@px}
~msh~ a{color:$act$;opacity:.8}
"""
SECH['num'] = """
~mm~{counter-reset:msn}
~msh~{display:flex;align-items:baseline;gap:14px;counter-increment:msn}
~msh~::before{content:counter(msn,decimal-leading-zero);font-family:$fd$;font-size:1.9em;font-weight:800;color:$ac$;line-height:1;opacity:.9}
"""
SECH['under'] = """
~msh~{display:flex;align-items:center;border-bottom:1px solid $ln$;padding-bottom:10px;position:relative}
~msh~::after{content:"";position:absolute;left:0;bottom:-1px;width:64px;height:3px;background:$ac$}
"""
SECH['ribbon'] = """
~msh~{display:flex;align-items:center;gap:10px}
~msh~::before{content:"";width:34px;height:12px;background:$ac$;clip-path:polygon(0 0,100% 0,82% 50%,100% 100%,0 100%)}
"""
SECH['vert'] = """
~msh~{display:flex;align-items:center;gap:12px;letter-spacing:.12em}
~msh~::before{content:"";width:3px;height:34px;background:$ac$;box-shadow:8px 0 0 $ac2$}
"""
SECH['caps'] = """
~msh~{text-transform:uppercase;letter-spacing:.2em;font-size:13px!important;color:$mu$;display:flex;align-items:center;gap:14px}
~msh~::after{content:"";flex:1;border-top:1px dotted $mu$}
~msh~ a{order:3}
"""
SECH['dots'] = """
~msh~{display:flex;align-items:center;gap:12px}
~msh~::after{content:"";flex:1;height:8px;background:radial-gradient(circle,$ac$ 1.6px,transparent 2px) 0 50%/12px 8px repeat-x}
~msh~ a{order:3}
"""
SECH['double'] = """
~msh~{display:flex;align-items:center;justify-content:space-between;border-top:3px double $tx$;border-bottom:3px double $tx$;padding:10px 0;text-transform:uppercase;letter-spacing:.05em}
"""
SECH['chip'] = """
~msh~{display:flex;align-items:center;gap:10px}
~msh~::before{content:"";width:12px;height:12px;border-radius:50%;background:$ac$;box-shadow:0 0 0 4px color-mix(in srgb,$ac$ 25%,transparent)}
"""
SECH['big'] = """
~msh~{display:flex;align-items:flex-end;gap:14px;font-size:clamp(26px,5vw,46px)!important;line-height:1.05;letter-spacing:-.02em;font-weight:800}
~msh~::after{content:"";flex:1;height:.28em;background:linear-gradient(90deg,$ac$,transparent);opacity:.6;margin-bottom:.15em}
~msh~ a{order:3;font-size:13px!important;letter-spacing:0;font-weight:400}
"""

# ====================================================================== 容器 CSS (作用于 ~ms~ 与内层 ~mw~)
CONT = {}
CONT['plain'] = ""
CONT['panel'] = "~mw~{background:$sf$;border:1px solid $ln$;border-radius:@RAD2@px;padding:clamp(16px,3vw,32px)}"
CONT['band'] = "~ms~:nth-of-type(even){background:$sf$;border-block:1px solid $ln$}"
CONT['border'] = "~mw~{border-top:2px solid $tx$;border-bottom:1px solid $ln$;padding-block:26px}"
CONT['shadow'] = "~mw~{background:$sf$;box-shadow:$sh$;border-radius:@RAD2@px;padding:clamp(16px,3vw,30px)}"
CONT['inset'] = "~ms~{margin:14px clamp(0px,2.2vw,32px);background:$sf2$;border-radius:@RAD2@px}"
CONT['rule'] = "~ms~{border-top:3px double $ln$}"
CONT['ribbon'] = "~mw~{border-left:6px solid $ac$;padding-left:clamp(14px,2.4vw,26px)}"
CONT['dotted'] = "~mw~{border:2px dashed $ln$;border-radius:@RAD2@px;padding:clamp(16px,3vw,30px)}"
CONT['grad'] = "~ms~{background:linear-gradient(180deg,transparent,color-mix(in srgb,$ac$ 9%,transparent))}"

# ====================================================================== 背景 CSS (作用于 ~root~)
BG = {}
BG['none'] = ""
BG['dots'] = "~root~{background-image:radial-gradient(color-mix(in srgb,$tx$ 14%,transparent) 1.2px,transparent 1.6px);background-size:22px 22px}"
BG['grid'] = "~root~{background-image:linear-gradient(color-mix(in srgb,$tx$ 7%,transparent) 1px,transparent 1px),linear-gradient(90deg,color-mix(in srgb,$tx$ 7%,transparent) 1px,transparent 1px);background-size:36px 36px}"
BG['diag'] = "~root~{background-image:repeating-linear-gradient(45deg,color-mix(in srgb,$tx$ 5%,transparent) 0 2px,transparent 2px 14px)}"
BG['glow'] = "~root~{background-image:radial-gradient(900px 520px at 88% -6%,color-mix(in srgb,$ac$ 30%,transparent),transparent)}"
BG['aurora'] = "~root~{background-image:radial-gradient(800px 500px at 0% 0%,color-mix(in srgb,$ac$ 26%,transparent),transparent),radial-gradient(700px 520px at 100% 40%,color-mix(in srgb,$ac2$ 24%,transparent),transparent),radial-gradient(900px 500px at 30% 100%,color-mix(in srgb,$ac$ 16%,transparent),transparent)}"
BG['noise'] = "~root~{background-image:url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='140' height='140'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.8' numOctaves='2'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='.07'/%3E%3C/svg%3E\")}"
BG['paper'] = "~root~{background-image:linear-gradient(180deg,color-mix(in srgb,$ac$ 7%,transparent),transparent 360px),repeating-linear-gradient(0deg,transparent 0 31px,color-mix(in srgb,$tx$ 5%,transparent) 31px 32px)}"
BG['vignette'] = "~root~{background-image:radial-gradient(ellipse at 50% 30%,transparent 40%,color-mix(in srgb,#000 22%,transparent) 100%);background-attachment:fixed}"
BG['stripe'] = "~root~{background-image:repeating-linear-gradient(90deg,color-mix(in srgb,$ac$ 6%,transparent) 0 40px,transparent 40px 80px)}"

# ====================================================================== 页脚 CSS (覆盖旧页脚)
FOOTM = {}
FOOTM['plain'] = "~foot~{margin-top:40px}"
FOOTM['band'] = "~foot~{margin-top:48px;background:$sf2$;border-top:4px solid $ac$;padding-top:18px}"
FOOTM['dark'] = "~foot~{margin-top:48px;background:color-mix(in srgb,$bg$ 55%,#000);color:#e8e8ee;border:0;padding-top:24px}~foot~ a,~foot~ small,~foot~ p{color:#c9c9d4}~foot~ h2,~foot~ h3,~foot~ h4,~foot~ strong{color:#fff}"
FOOTM['center'] = "~foot~{margin-top:44px;text-align:center;padding-top:26px}~foot~ ul{justify-content:center}~foot~ ul{display:flex;flex-wrap:wrap;gap:6px 18px}~foot~ ~wrap~{text-align:center}"
FOOTM['big'] = "~foot~{margin-top:60px;padding-block:44px 24px;border-top:1px solid $ln$;font-size:1.05em}~foot~ ul{display:flex;flex-wrap:wrap;gap:8px 22px}"
FOOTM['box'] = "~foot~{margin:48px auto 24px;width:min(100% - 28px,@MAXWC@);background:$sf$;border:1px solid $ln$;border-radius:@RAD2@px;padding:22px 0 8px;box-shadow:$sh$}"
FOOTM['cols'] = "~foot~{margin-top:44px;border-top:2px solid $tx$;padding-top:20px}~foot~ ul{columns:2;column-gap:28px}@media(min-width:800px){~foot~ ul{columns:4}}"
FOOTM['accent'] = "~foot~{margin-top:48px;background:$ac$;color:$act$;border:0;padding-top:22px}~foot~ a,~foot~ small,~foot~ p,~foot~ h2,~foot~ h3,~foot~ h4,~foot~ strong{color:$act$}~foot~ ~tags~ a{background:rgba(0,0,0,.18);color:$act$}"

# ====================================================================== 首屏 CSS
HEROF = {}
HEROF['cinema'] = """
~mh~{position:relative;min-height:@HH@vh;display:flex;align-items:flex-end;overflow:hidden;background:$sf2$}
~mhm~{position:absolute;inset:0}~mhm~ ~fig~{position:absolute;inset:0;aspect-ratio:auto;border-radius:0}
~mh~::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.25),color-mix(in srgb,$bg$ 82%,transparent) 78%,$bg$);pointer-events:none}
~mhx~{position:relative;z-index:2;padding:80px 0 38px;pointer-events:none}~mhx~ a,~mhx~ form,~mhx~ input,~mhx~ button{pointer-events:auto}
~mhx~ h1{font-family:$fd$;font-size:clamp(28px,5.2vw,64px);line-height:1.1;max-width:900px;margin-bottom:12px}
~mhx~ p{max-width:640px;color:$tx$;opacity:.82;margin-bottom:16px}
"""
HEROF['splitl'] = """
~mh~{padding:clamp(24px,5vw,64px) 0}
~mhg~{display:grid;gap:26px;align-items:center}
@media(min-width:900px){~mhg~{grid-template-columns:1fr 1.2fr;gap:54px}}
~mhm~ ~fig~{aspect-ratio:16/10;box-shadow:$sh$;border-radius:@RAD2@px}
~mhx~ h1{font-family:$fd$;font-size:clamp(28px,4.2vw,52px);line-height:1.15;margin-bottom:14px}
~mhx~ p{color:$mu$;margin-bottom:20px}
"""
HEROF['splitr'] = """
~mh~{padding:clamp(24px,5vw,64px) 0}
~mhg~{display:grid;gap:26px;align-items:center}
@media(min-width:900px){~mhg~{grid-template-columns:1.2fr 1fr;gap:54px}~mhx~{order:2}}
~mhm~ ~fig~{aspect-ratio:4/3;box-shadow:@SHX@;border-radius:@RAD2@px}
~mhx~ h1{font-family:$fd$;font-size:clamp(28px,4.2vw,52px);line-height:1.15;margin-bottom:14px}
~mhx~ p{color:$mu$;margin-bottom:20px}
"""
HEROF['center'] = """
~mh~{padding:clamp(30px,6vw,80px) 0 20px;text-align:center}
~mhx~ h1{font-family:$fd$;font-size:clamp(28px,4.6vw,58px);line-height:1.12;max-width:980px;margin:0 auto 14px}
~mhx~ p{color:$mu$;max-width:640px;margin:0 auto 22px}
~mhm~{margin-top:30px}~mhm~ ~fig~{aspect-ratio:21/9;border-radius:@RAD2@px;box-shadow:$sh$}
"""
HEROF['trio'] = """
~mh~{padding:clamp(22px,4vw,54px) 0 10px}
~mhx~{text-align:center;margin-bottom:26px}~mhx~ h1{font-family:$fd$;font-size:clamp(26px,4vw,48px);line-height:1.15;max-width:900px;margin:0 auto 10px}~mhx~ p{color:$mu$}
~mht~{display:grid;grid-template-columns:1fr;gap:14px;align-items:center}
@media(min-width:800px){~mht~{grid-template-columns:1fr 1.5fr 1fr}~mht~ > :nth-child(odd) ~mcf~{aspect-ratio:3/4}}
~mht~ ~fig~,~mht~ ~mcf~{aspect-ratio:16/10;border-radius:@RAD2@px}
"""
HEROF['cover'] = """
~mh~{padding:clamp(20px,4vw,50px) 0;overflow:hidden}
~mhg~{position:relative}
~mhm~ ~fig~{aspect-ratio:16/8;border-radius:@RAD@px;width:58%;margin-left:auto}
~mhx~{position:absolute;left:0;top:50%;transform:translateY(-50%);width:39%;z-index:2;pointer-events:none}~mhx~ a,~mhx~ form,~mhx~ input,~mhx~ button{pointer-events:auto}
~mhx~ h1{font-family:$fd$;font-size:clamp(22px,2.9vw,40px);line-height:1.3;letter-spacing:-.01em;margin-bottom:14px}
~mhx~ h1 span,~mhx~ h1{background:color-mix(in srgb,$bg$ 84%,transparent);-webkit-box-decoration-break:clone;box-decoration-break:clone;padding:2px 14px;border-radius:6px}
~mhx~ p{max-width:420px;color:$tx$;opacity:.8;background:color-mix(in srgb,$bg$ 78%,transparent);padding:8px 12px;border-radius:8px}
@media(max-width:700px){~mhx~{position:static;transform:none;width:100%;margin-bottom:14px}~mhm~ ~fig~{width:100%}}
"""
HEROF['ticker'] = """
~mh~{padding:0}
~mhs~{overflow:hidden;white-space:nowrap;background:$ac$;color:$act$;font-weight:700;font-size:13px;letter-spacing:.2em}~mhs~ span{display:inline-block;padding:6px 0;animation:~mtk~ 36s linear infinite}
@keyframes ~mtk~{from{transform:translateX(0)}to{transform:translateX(-50%)}}
~mhg~{display:grid;gap:22px;align-items:center;padding:clamp(24px,4vw,56px) 0}
@media(min-width:900px){~mhg~{grid-template-columns:1.4fr 1fr}}
~mhx~ h1{font-family:$fd$;font-size:clamp(28px,5vw,60px);line-height:1.08;margin-bottom:12px}~mhx~ p{color:$mu$;margin-bottom:18px}
~mhm~ ~fig~{aspect-ratio:1/1;max-width:420px;margin-left:auto;border-radius:50%;box-shadow:0 0 0 8px $bg$,0 0 0 11px $ac$}
@media(max-width:899px){~mhm~ ~fig~{margin:0 auto;max-width:260px}}
"""
HEROF['framed'] = """
~mh~{padding:clamp(22px,4vw,56px) 0}
~mhf~{border:12px solid $sf$;outline:1px solid $ln$;box-shadow:$sh$;padding:clamp(10px,2vw,26px);background:$sf2$;max-width:1040px;margin:0 auto}
~mhm~ ~fig~{aspect-ratio:16/9;border-radius:0}
~mhx~{text-align:center;padding:22px 10px 6px}~mhx~ h1{font-family:$fd$;font-size:clamp(24px,3.6vw,44px);line-height:1.2;margin-bottom:8px}~mhx~ p{color:$mu$;margin-bottom:14px}
"""
HEROF['bento'] = """
~mh~{padding:clamp(18px,3vw,40px) 0}
~mhb~{display:grid;gap:12px;grid-template-columns:repeat(2,minmax(0,1fr))}
@media(min-width:900px){~mhb~{grid-template-columns:2fr 1fr 1fr;grid-template-rows:200px 200px}~mhm~{grid-row:span 2}~mhm~ ~fig~{height:100%;aspect-ratio:auto}~mhx~{grid-column:2/4}}
~mhx~{background:$sf$;border:1px solid $ln$;border-radius:@RAD2@px;padding:22px;display:flex;flex-direction:column;justify-content:center}
~mhx~ h1{font-family:$fd$;font-size:clamp(22px,2.6vw,34px);line-height:1.2;margin-bottom:8px}~mhx~ p{color:$mu$;font-size:14px;margin-bottom:12px}
~mhm~ ~fig~{border-radius:@RAD2@px;aspect-ratio:4/3}
~mhb~ ~mcf~{aspect-ratio:auto;height:100%;min-height:120px;border-radius:@RAD2@px}
"""
HEROF['type'] = """
~mh~{padding:clamp(36px,8vw,110px) 0 30px}
~mhx~ h1{font-family:$fd$;font-size:clamp(30px,5.6vw,78px);line-height:1.02;letter-spacing:-.04em;font-weight:900;max-width:1100px;margin-bottom:22px}
~mhx~ p{max-width:560px;color:$mu$;margin-bottom:22px;font-size:1.08em}
~mhm~{width:min(100%,360px);margin-top:10px}~mhm~ ~fig~{aspect-ratio:16/10;border-radius:@RAD@px}
@media(min-width:900px){~mhg~{display:grid;grid-template-columns:1fr 360px;gap:50px;align-items:end}}
"""
HEROF['diag'] = """
~mh~{position:relative;min-height:@HH@vh;display:flex;align-items:center;overflow:hidden;background:$sf2$}
~mhm~{position:absolute;inset:0}~mhm~ ~fig~{position:absolute;inset:0;aspect-ratio:auto;border-radius:0;clip-path:polygon(34% 0,100% 0,100% 100%,0 100%)}
~mh~::before{content:"";position:absolute;inset:0;background:linear-gradient(105deg,$bg$ 38%,transparent 38.2%);z-index:1;pointer-events:none}
~mhx~{position:relative;z-index:2;max-width:560px;padding:50px 0}
~mhx~ h1{font-family:$fd$;font-size:clamp(26px,4vw,52px);line-height:1.12;margin-bottom:12px}~mhx~ p{color:$mu$;margin-bottom:18px}
@media(max-width:800px){~mh~::before{background:linear-gradient(180deg,$bg$ 30%,transparent 80%)}~mhm~ ~fig~{clip-path:none}}
"""
HEROF['stage'] = """
~mh~{position:relative;padding:clamp(28px,5vw,64px) 0;text-align:center;background:radial-gradient(900px 420px at 50% 0,color-mix(in srgb,$ac$ 34%,transparent),transparent 70%),$sf2$;overflow:hidden}
~mhx~ h1{font-family:$fd$;font-size:clamp(26px,4.6vw,56px);line-height:1.1;max-width:960px;margin:0 auto 12px}~mhx~ p{color:$mu$;max-width:620px;margin:0 auto 20px}
~mhm~{width:min(100%,760px);margin:20px auto 0}~mhm~ ~fig~{aspect-ratio:16/9;border-radius:@RAD2@px;box-shadow:0 30px 80px -20px rgba(0,0,0,.6),0 0 0 1px $ln$}
"""
HEROF['wall'] = """
~mh~{position:relative;overflow:hidden;min-height:@HH@vh;display:flex;align-items:center}
~mwl~{position:absolute;inset:0;display:grid;grid-template-columns:repeat(4,1fr);gap:3px;opacity:.55}
@media(min-width:900px){~mwl~{grid-template-columns:repeat(6,1fr)}}
~mwl~ ~mcf~{aspect-ratio:auto;height:100%;border-radius:0}
~mh~::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,$bg$,color-mix(in srgb,$bg$ 60%,transparent));pointer-events:none}
~mhx~{position:relative;z-index:2;padding:70px 0;max-width:640px}
~mhx~ h1{font-family:$fd$;font-size:clamp(28px,4.6vw,58px);line-height:1.1;margin-bottom:12px}~mhx~ p{color:$tx$;opacity:.8;margin-bottom:18px}
~mhm~{position:relative;z-index:2;width:min(100%,420px);margin-top:12px}~mhm~ ~fig~{aspect-ratio:16/9;border-radius:@RAD@px}
"""
HEROF['column'] = """
~mh~{padding:clamp(20px,4vw,54px) 0}
~mhg~{display:grid;gap:30px}
@media(min-width:900px){~mhg~{grid-template-columns:300px 1fr;gap:50px;align-items:start}~mhx~{position:sticky;top:90px;border-top:4px solid $ac$;padding-top:18px}}
~mhx~ h1{font-family:$fd$;font-size:clamp(24px,2.8vw,36px);line-height:1.2;margin-bottom:10px}~mhx~ p{color:$mu$;margin-bottom:16px;font-size:14px}
~mhm~ ~fig~{aspect-ratio:16/9;border-radius:@RAD@px}
~mhm~ ~mcf~{aspect-ratio:16/9}
"""
HEROF['search'] = """
~mh~{padding:clamp(34px,7vw,96px) 0 28px;text-align:center}
~mhx~ h1{font-family:$fd$;font-size:clamp(26px,4.4vw,54px);line-height:1.12;max-width:940px;margin:0 auto 12px}~mhx~ p{color:$mu$;margin:0 auto 22px;max-width:620px}
~msr~{display:flex;max-width:680px;margin:0 auto 18px;background:$sf$;border:2px solid $ac$;border-radius:99px;padding:5px;box-shadow:$sh$}
~msr~ input{flex:1;min-width:0;padding:0 18px;font-size:16px}~msr~ button{padding:10px 28px;border-radius:99px;background:$ac$;color:$act$;font-weight:700}
~mhm~{width:min(100%,520px);margin:26px auto 0}~mhm~ ~fig~{aspect-ratio:16/9;border-radius:@RAD@px}
"""
HEROF['ribbon'] = """
~mh~{padding:clamp(18px,3vw,40px) 0}
~mhm~{position:relative;border-radius:@RAD2@px;overflow:hidden;max-width:1100px;margin:0 auto}~mhm~ ~fig~{aspect-ratio:16/9;border-radius:0}
~mhx~{position:relative;margin:-48px auto 0;max-width:760px;background:$ac$;color:$act$;padding:20px 26px;z-index:2;clip-path:polygon(0 0,100% 0,97% 100%,3% 100%);text-align:center}
~mhx~ h1{font-family:$fd$;font-size:clamp(20px,2.8vw,34px);line-height:1.2;margin-bottom:6px}~mhx~ p{opacity:.88;font-size:14px;margin-bottom:10px}
~mhx~ ~mbtn~{background:$act$;color:$ac$}
"""
HEROF['arch'] = """
~mh~{padding:clamp(22px,4vw,56px) 0;overflow:hidden}
~mhg~{display:grid;gap:26px;align-items:center;justify-items:center;text-align:center}
@media(min-width:900px){~mhg~{grid-template-columns:1fr 360px 1fr}~mhx~{grid-column:1;text-align:right}~mhg~ > ~mhs2~{grid-column:3;text-align:left}}
~mhm~ ~fig~{width:min(100%,340px);aspect-ratio:3/4;border-radius:999px 999px @RAD@px @RAD@px;box-shadow:0 0 0 10px $sf2$,$sh$}
~mhx~ h1{font-family:$fd$;font-size:clamp(26px,3.8vw,48px);line-height:1.12;margin-bottom:10px}~mhx~ p{color:$mu$;margin-bottom:16px}
~mhs2~{color:$mu$;font-size:13px}
@media(min-width:900px){~mhm~{grid-column:2;grid-row:1}}
"""
HEROF['stack'] = """
~mh~{padding:clamp(24px,5vw,70px) 0}
~mhg~{display:grid;gap:34px;align-items:center}
@media(min-width:900px){~mhg~{grid-template-columns:1fr 1fr}}
~mhm~{position:relative;padding:0 0 22px 22px}
~mhm~::before,~mhm~::after{content:"";position:absolute;border-radius:@RAD2@px;border:1px solid $ln$;background:$sf$;z-index:0}
~mhm~::before{inset:22px 22px 0 0}~mhm~::after{inset:12px 12px 10px 10px;background:$sf2$}
~mhm~ ~fig~{position:relative;z-index:1;aspect-ratio:16/10;border-radius:@RAD2@px;box-shadow:$sh$}
~mhx~ h1{font-family:$fd$;font-size:clamp(26px,3.8vw,48px);line-height:1.14;margin-bottom:12px}~mhx~ p{color:$mu$;margin-bottom:18px}
"""


HEROF['poster'] = """
~mh~{padding:clamp(22px,4vw,60px) 0}
~mhg~{display:grid;gap:30px;align-items:center}
@media(min-width:900px){~mhg~{grid-template-columns:minmax(0,400px) 1fr;gap:64px}}
~mhm~ ~fig~{aspect-ratio:3/4;border-radius:@RAD2@px;box-shadow:@SHX@}
~mhx~ h1{font-family:$fd$;font-size:clamp(28px,4.2vw,56px);line-height:1.12;margin-bottom:14px}~mhx~ p{color:$mu$;margin-bottom:20px;max-width:560px}
"""
HEROF['outline'] = """
~mh~{padding:clamp(24px,5vw,70px) 0 0;overflow:hidden}
~mhx~ h1{font-family:$fd$;font-size:clamp(30px,6.4vw,92px);line-height:.98;letter-spacing:-.03em;font-weight:900;color:transparent;-webkit-text-stroke:2px $tx$;margin-bottom:16px;position:relative;z-index:2}
~mhx~ p{color:$mu$;max-width:560px;margin-bottom:18px;position:relative;z-index:2}
~mhm~{margin-top:-30px}~mhm~ ~fig~{aspect-ratio:21/8;border-radius:@RAD@px @RAD@px 0 0}
"""
HEROF['quilt'] = """
~mh~{padding:clamp(18px,3vw,40px) 0}
~mhb~{display:grid;gap:10px;grid-template-columns:repeat(2,minmax(0,1fr))}
@media(min-width:900px){~mhb~{grid-template-columns:repeat(6,minmax(0,1fr));grid-template-rows:repeat(3,150px)}
~mhm~{grid-column:1/5;grid-row:1/4}~mhm~ ~fig~{height:100%;aspect-ratio:auto}
~mhb~ > ~mcf~{grid-column:5/7;aspect-ratio:auto;height:100%}}
~mhm~ ~fig~{border-radius:@RAD@px}~mhb~ > ~mcf~{border-radius:@RAD@px;aspect-ratio:16/10}
~mhx~{position:relative;padding:20px 0 0}
~mhx~ h1{font-family:$fd$;font-size:clamp(24px,3.4vw,44px);line-height:1.15;margin-bottom:8px}~mhx~ p{color:$mu$;margin-bottom:14px}
"""
HEROF['vertical'] = """
~mh~{padding:clamp(24px,5vw,64px) 0}
~mhg~{display:grid;gap:26px;align-items:start}
@media(min-width:900px){~mhg~{grid-template-columns:minmax(220px,300px) 1fr;gap:46px}}
~mhx~ h1{font-family:$fd$;font-weight:800;line-height:1.5;letter-spacing:.08em;font-size:clamp(22px,2.4vw,32px);margin-bottom:12px}
@media(min-width:900px){~mhx~ h1{writing-mode:vertical-rl;height:min(70vh,520px);margin:0;border-right:3px solid $ac$;padding-right:14px}~mhx~{display:flex;flex-direction:row-reverse;gap:26px;align-items:flex-start}~mhy~{flex:1;min-width:0;padding-top:6px}}
~mhx~ p{color:$mu$;margin-bottom:16px}
~mhm~ ~fig~{aspect-ratio:16/10;border-radius:@RAD@px;box-shadow:$sh$}
"""
HEROF['corner'] = """
~mh~{position:relative}
~mhm~ ~fig~{aspect-ratio:16/9;max-height:76vh;width:100%;border-radius:0}
~mhx~{position:relative;margin:-60px 14px 0;background:color-mix(in srgb,$bg$ 90%,transparent);backdrop-filter:blur(10px);border:1px solid $ln$;padding:22px;border-radius:@RAD2@px;z-index:2}
@media(min-width:900px){~mhx~{position:absolute;left:5%;top:14%;margin:0;max-width:min(44%,520px)}}
~mhx~ h1{font-family:$fd$;font-size:clamp(22px,3vw,40px);line-height:1.18;margin-bottom:8px}~mhx~ p{color:$mu$;margin-bottom:14px}
"""
HEROF['split3'] = """
~mh~{padding:clamp(20px,4vw,52px) 0}
~mhg~{display:grid;gap:24px;align-items:center}
@media(min-width:1000px){~mhg~{grid-template-columns:1fr 1.5fr 200px;gap:34px}}
~mhx~ h1{font-family:$fd$;font-size:clamp(24px,2.8vw,38px);line-height:1.18;margin-bottom:10px}~mhx~ p{color:$mu$;margin-bottom:16px;font-size:14px}
~mhm~ ~fig~{aspect-ratio:16/10;border-radius:@RAD@px;box-shadow:$sh$}
~mhl~{border-left:3px solid $ac$;padding-left:16px}~mhl~ li a{display:flex;justify-content:space-between;gap:10px;padding:10px 0;border-bottom:1px solid $ln$;font-weight:600}~mhl~ small{color:$mu$;font-weight:400}
~mhl~ li a:hover{color:$ac$}
"""
HEROF['curtain'] = """
~mh~{display:grid;grid-template-columns:minmax(0,1fr)}
@media(min-width:900px){~mh~{grid-template-columns:5fr 7fr;min-height:@HH@vh}}
~mhx~{background:$ac$;color:$act$;padding:clamp(30px,5vw,70px) clamp(20px,4vw,56px);display:flex;flex-direction:column;justify-content:center}
~mhx~ h1{font-family:$fd$;font-size:clamp(24px,3.4vw,46px);line-height:1.12;margin-bottom:12px}~mhx~ p{opacity:.88;margin-bottom:18px}
~mhx~ ~mbtn~{background:$act$;color:$ac$}~mhx~ ~mbtn2~{border-color:rgba(255,255,255,.5);color:$act$}
~mhm~ ~fig~{height:100%;min-height:260px;aspect-ratio:auto;border-radius:0}
"""
HEROF['numbers'] = """
~mh~{padding:clamp(24px,5vw,68px) 0}
~mhg~{display:grid;gap:30px;align-items:center}
@media(min-width:900px){~mhg~{grid-template-columns:1fr 340px;gap:56px}}
~mhx~ h1{font-family:$fd$;font-size:clamp(24px,3.4vw,46px);line-height:1.14;margin-bottom:18px}~mhx~ p{color:$mu$;margin-bottom:18px}
~mhn~{display:flex;gap:clamp(18px,4vw,50px);margin-bottom:22px;flex-wrap:wrap}~mhn~ div{border-top:4px solid $ac$;padding-top:8px}
~mhn~ b{display:block;font-family:$fd$;font-size:clamp(40px,6vw,84px);line-height:1;color:$ac$}~mhn~ span{color:$mu$;font-size:13px;letter-spacing:.14em}
~mhm~ ~fig~{aspect-ratio:4/5;border-radius:@RAD@px;box-shadow:$sh$}
"""
HEROF['filmstrip'] = """
~mh~{padding:clamp(22px,4vw,56px) 0 12px}
~mhx~{text-align:center;margin-bottom:22px}~mhx~ h1{font-family:$fd$;font-size:clamp(24px,3.8vw,48px);line-height:1.14;max-width:900px;margin:0 auto 10px}~mhx~ p{color:$mu$}
~mhs3~{display:flex;gap:10px;overflow-x:auto;scrollbar-width:none;padding:0 2px 8px}
~mhs3~ > ~mhm~{flex:0 0 min(78%,520px)}~mhs3~ ~mhm~ ~fig~{aspect-ratio:16/10;border-radius:@RAD@px}
~mhs3~ > ~mcf~{flex:0 0 min(38%,220px);aspect-ratio:3/4;border-radius:@RAD@px;align-self:flex-end}
"""
HEROF['sticker'] = """
~mh~{padding:clamp(18px,3vw,40px) 0 8px}
~mhm~ ~fig~{aspect-ratio:16/8;max-height:60vh;border-radius:@RAD@px;width:100%}
~mhx~{position:relative;margin:-54px auto 0;max-width:760px;background:$ac2$;color:$act$;padding:20px 28px;transform:rotate(-1.4deg);box-shadow:8px 8px 0 $tx$;border:3px solid $tx$;z-index:2}
~mhx~ h1{font-family:$fd$;font-size:clamp(20px,2.8vw,34px);line-height:1.18;margin-bottom:6px}~mhx~ p{opacity:.9;margin-bottom:12px;font-size:14px}
~mhx~ ~mbtn~{background:$tx$;color:$bg$}~mhx~ ~mbtn2~{border-color:$act$;color:$act$}
"""
HEROF['compact'] = """
~mh~{padding:clamp(14px,2.4vw,30px) 0;border-bottom:1px solid $ln$}
~mhg~{display:flex;gap:24px;align-items:center;flex-wrap:wrap}
~mhm~{flex:0 0 min(100%,260px)}~mhm~ ~fig~{aspect-ratio:16/9;border-radius:@RAD@px}
~mhx~{flex:1 1 320px}~mhx~ h1{font-family:$fd$;font-size:clamp(20px,2.4vw,30px);line-height:1.2;margin-bottom:6px}~mhx~ p{color:$mu$;font-size:14px;margin-bottom:10px}
~msr~{display:flex;max-width:520px;background:$sf$;border:1px solid $ln$;border-radius:99px;padding:4px}
~msr~ input{flex:1;min-width:0;padding:0 14px}~msr~ button{padding:8px 20px;border-radius:99px;background:$ac$;color:$act$;font-weight:700}
"""
HEROF['duo'] = """
~mh~{padding:clamp(20px,4vw,56px) 0}
~mhx~{text-align:center;margin-bottom:24px}~mhx~ h1{font-family:$fd$;font-size:clamp(24px,3.8vw,48px);line-height:1.14;max-width:920px;margin:0 auto 10px}~mhx~ p{color:$mu$;max-width:600px;margin:0 auto 16px}
~mhd~{display:grid;gap:14px;grid-template-columns:minmax(0,1fr)}
@media(min-width:720px){~mhd~{grid-template-columns:1.4fr 1fr}}
~mhd~ ~fig~,~mhd~ ~mcf~{aspect-ratio:16/10;border-radius:@RAD2@px}~mhd~ > ~mcf~{aspect-ratio:auto;min-height:200px;height:100%}
"""

# 首屏通用: 按钮 / 对齐 / 高度
HEROCOMMON = """
~mbtn~{display:inline-block;padding:10px 24px;border-radius:@BR@px;background:$ac$;color:$act$;font-weight:700;transition:.2s}
~mbtn~:hover{filter:brightness(1.1)}
~mbtn2~{display:inline-block;padding:9px 22px;border-radius:@BR@px;border:1px solid $ln$;margin-left:10px;color:inherit}
~mh~ ~mtags~{margin-top:14px}
~mtags~ ul{display:flex;flex-wrap:wrap;gap:8px}~mtags~ a{display:block;padding:3px 12px;border-radius:99px;background:$sf2$;color:$mu$;font-size:12px}
~mhx~ ~mtags~ ul{@JUST@}
"""

# 通用区块 / 页面基础
MBASE = """
~mm~{display:block}
~ms~{padding:@PAD@px 0}
~mw~{width:min(100% - 2 * @PX@px,@MAXW@);margin-inline:auto}
~msh~{font-family:$fd$;font-size:clamp(18px,2.2vw,24px);line-height:1.3;margin:0 0 @HG@px;position:relative}
~msh~ a{margin-left:auto;font-size:12px;font-weight:400;color:$mu$;font-family:$fb$;letter-spacing:0;text-transform:none}
~mmore~{margin-top:18px;font-size:13px}~mmore~ a{color:$ac$}
~mm~ ul,~mm~ ol{list-style:none}
"""


# ====================================================================== HTML 组装
CARDV = ['poster', 'over', 'row', 'tile', 'plain', 'tall', 'wide', 'num', 'polar', 'bar', 'feat']
NEED = {'grid5': 5, 'grid6': 6, 'mosaic': 6, 'ladder': 6, 'masonry': 6, 'polar': 4, 'tiles': 4, 'quad': 4}


def _badge(it):
    return it.get('badge') or (('%d集' % len(it['episodes'])) if it.get('episodes') else (('%d章' % len(it['chapters'])) if it.get('chapters') else ''))


def mcard(b, it, v, ctx='list', num=None):
    c = b.c; D = b.D; t = it['title']
    b.mused.add(v)
    im = '<img src="%s" alt="%s" width="%d" height="%d" loading="lazy">' % (b.img(it), E(t), b.S.W, b.S.H)
    if D['pi']:
        im = '<picture>%s</picture>' % im
    tagh = '<%s class="%s">%s</%s>' % (D['b1'], c('mtag'), E(it['channel']), D['b1'])
    badge = _badge(it)
    durh = '<%s class="%s">%s</%s>' % (D['b2'], c('mdur'), E(badge), D['b2']) if badge else ''
    H = b.H['card']
    cap = '<%s class="%s">%s</%s>' % (H, c('mcap'), ('<span>%s</span>' % E(t)) if D['ci'] else E(t), H)
    mtx = ['%s · %s' % (E(it['channel']), it['date']), '<span>%s</span> · <span>%s</span>' % (E(it['channel']), it['date']),
           '%s · <em>%s</em>' % (E(it['channel']), it['date'])][D['mi']]
    meta = '<%s class="%s">%s</%s>' % (D['mt'], c('mmeta'), mtx, D['mt'])
    text = '<div class="%s">%s</div>' % (c('mctx'), b.iw('wtg', cap + meta))
    F = D['cf']
    fig = lambda body: '<%s class="%s">%s</%s>' % (F, c('mcf'), body, F)
    pic = b.iw('wpg', im + tagh + durh)
    if v in ('poster', 'tall', 'polar', 'row', 'feat'):
        inner = fig(pic) + text
    elif v in ('over', 'wide', 'tile'):
        inner = fig(pic + text)
    elif v in ('plain', 'bar'):
        inner = tagh + text
    else:  # num
        inner = '<span class="%s">%02d</span>%s' % (c('mnum'), num or 1, text)
    o = D['co'] if ctx == 'list' else 'article'
    return '<%s class="%s %s" data-cat="%s" data-t="%s"><a href="%s" title="%s">%s</a></%s>' % (
        o, c('mc'), c('mc_' + v), E(it['channel']), E(t), it['href'], E(t), inner, o)


def mbox(b, role, inner):
    t = 'ul' if b.D['co'] == 'li' else b.D['gc']
    return '<%s class="%s %s">%s</%s>' % (t, b.c('mg'), b.c(role), inner, t)


def msec(b, title, body, more=None, sid=None):
    c = b.c
    idh = ' id="%s"' % sid if sid else ''
    mh = '<a href="%s">更多 ›</a>' % more if more else ''
    h = '<%s class="%s"%s>%s%s</%s>' % (b.H['sec'], c('msh'), idh, E(title), mh, b.H['sec'])
    h = b.iw('sh', h)
    body = b.iw('sb', body)
    return '<section class="%s"><div class="%s">%s%s</div></section>' % (c('ms'), c('mw'), h, body)


def _pool(b, ch, n):
    items = list(ch['items'])
    if len(items) < n:
        for it in b.by_date:
            if it not in items:
                items.append(it)
            if len(items) >= n:
                break
    return items


def block_html(b, form, ch):
    cv, fv, css = BLOCK[form]
    b.mforms.add(form)
    items = _pool(b, ch, NEED.get(form, 4))
    cards = ''
    for i, it in enumerate(items):
        v = fv if (i == 0 and fv) else cv
        cards += mcard(b, it, v, num=i + 1)
    body = mbox(b, 'g_' + form, cards) + '<p class="%s"><a href="%s">浏览全部 %d 部作品 ›</a></p>' % (b.c('mmore'), u_ch(ch['slug']), len(ch['items']))
    if ch['desc']:
        body = '<p class="%s">%s</p>' % (b.c('msub'), E(ch['desc'])) + body
    return msec(b, ch['name'], body, u_ch(ch['slug']), ch['slug'])


def list_block(b, title, form, items, sid=None, more=None):
    cv, fv, css = BLOCK[form]
    b.mforms.add(form)
    cards = ''.join(mcard(b, it, (fv if (i == 0 and fv) else cv), num=i + 1) for i, it in enumerate(items))
    return msec(b, title, mbox(b, 'g_' + form, cards), more, sid)


def cnav_html(b, M):
    c = b.c
    li = ''.join('<li>%s</li>' % b.iw('wcn', '<a href="%s">%s<small>%d 部作品</small></a>' % (u_ch(ch['slug']), E(ch['name']), len(ch['items']))) for ch in b.chans)
    ul = b.iw('tw', '<ul>%s</ul>' % li)
    return msec(b, b.line + '频道导览', '<nav class="%s" aria-label="频道导览">%s</nav>' % (c('mcn'), ul), None, 'channels')


def _form(b):
    return '<form class="%s" action="/sitemap.html" role="search"><input type="search" name="q" placeholder="搜索站内内容" aria-label="搜索"><button type="submit">搜索</button></form>' % b.c('msr')


def hero_html(b, M):
    c = b.c; key = M['hero']
    top = b.by_date[0]
    hv = b.hvid(top)
    fig1 = hv or '<figure class="%s"><img src="%s" alt="%s" width="%d" height="%d"></figure>' % (c('fig'), b.img(top), E(top['title']), b.S.W, b.S.H)
    title = '<h1>%s</h1>' % E(b.title_of(b.ct['theme']))
    sub = '<p>%s</p>' % E(b.sdesc)
    ch0 = b.chans[0]
    btns = '<a class="%s" href="/sitemap.html">浏览全部</a><a class="%s" href="%s">%s</a>' % (c('mbtn'), c('mbtn2'), u_ch(ch0['slug']), E(ch0['name']))
    tags = '<div class="%s">%s</div>' % (c('mtags'), b.tagsm())
    txt = '<div class="%s">%s%s%s</div>' % (c('mhx'), title, sub, btns)
    txt_t = '<div class="%s">%s%s%s%s</div>' % (c('mhx'), title, sub, btns, tags)
    wrap = lambda inner: '<div class="%s">%s</div>' % (c('mw'), inner)
    media = '<div class="%s">%s</div>' % (c('mhm'), fig1)

    def side(i):
        it = b.by_date[i % len(b.by_date)]
        return '<figure class="%s"><img src="%s" alt="%s" width="%d" height="%d" loading="lazy"></figure>' % (c('mcf'), b.img(it), E(it['title']), b.S.W, b.S.H)

    S_ = lambda inner: '<section class="%s">%s</section>' % (c('mh'), inner)
    if key == 'cinema':
        return S_(media + wrap(txt))
    if key in ('splitl', 'splitr', 'stack', 'column'):
        grid = '<div class="%s">%s%s</div>' % (c('mhg'), txt_t if key == 'splitl' else txt, media)
        return S_(wrap(grid))
    if key == 'center':
        return S_(wrap(txt_t + media))
    if key == 'trio':
        return S_(wrap(txt + '<div class="%s">%s%s%s</div>' % (c('mht'), side(3), media, side(5))))
    if key == 'cover':
        return S_(wrap('<div class="%s">%s%s</div>' % (c('mhg'), media, txt)))
    if key == 'ticker':
        names = ' · '.join([b.line] + [ch['name'] for ch in b.chans])
        strip = '<div class="%s"><span>%s</span></div>' % (c('mhs'), E((names + '   ★   ') * 8))
        return S_(strip + wrap('<div class="%s">%s%s</div>' % (c('mhg'), txt, media)))
    if key == 'framed':
        return S_(wrap('<div class="%s">%s%s</div>' % (c('mhf'), media, txt_t)))
    if key == 'bento':
        return S_(wrap('<div class="%s">%s%s%s%s</div>' % (c('mhb'), media, txt, side(2), side(4))))
    if key == 'type':
        return S_(wrap('<div class="%s">%s%s</div>' % (c('mhg'), txt, media)))
    if key == 'diag':
        return S_(media + wrap(txt))
    if key == 'stage':
        return S_(wrap(txt + media))
    if key == 'wall':
        wall = '<div class="%s">%s</div>' % (c('mwl'), ''.join(side(i) for i in range(12)))
        return S_(wall + wrap(txt + media))
    if key == 'search':
        tx = '<div class="%s">%s%s%s%s</div>' % (c('mhx'), title, sub, _form(b), tags)
        return S_(wrap(tx + media))
    if key == 'ribbon':
        return S_(wrap(media + txt))
    if key == 'arch':
        return S_(wrap('<div class="%s">%s%s<p class="%s">共 %d 个频道 · %d 部作品</p></div>' % (c('mhg'), txt, media, c('mhs2'), len(b.chans), len(b.items))))
    if key == 'poster':
        return S_(wrap('<div class="%s">%s%s</div>' % (c('mhg'), media, txt_t)))
    if key == 'outline':
        return S_(wrap(txt + media))
    if key == 'quilt':
        return S_(wrap('<div class="%s">%s%s%s%s</div>' % (c('mhb'), media, side(1), side(2), side(4))) + wrap(txt))
    if key == 'vertical':
        tx2 = '<div class="%s">%s<div class="%s">%s%s</div></div>' % (c('mhx'), title, c('mhy'), sub, btns)
        return S_(wrap('<div class="%s">%s%s</div>' % (c('mhg'), tx2, media)))
    if key == 'corner':
        return S_('<div class="%s">%s%s</div>' % (c('mhg'), media, txt))
    if key == 'split3':
        lst = '<ul class="%s">%s</ul>' % (c('mhl'), ''.join('<li><a href="%s">%s<small>%d</small></a></li>' % (u_ch(ch['slug']), E(ch['name']), len(ch['items'])) for ch in b.chans))
        return S_(wrap('<div class="%s">%s%s%s</div>' % (c('mhg'), txt, media, lst)))
    if key == 'curtain':
        return S_(txt + media)
    if key == 'numbers':
        nums = '<div class="%s"><div><b>%d</b><span>个频道</span></div><div><b>%d</b><span>部作品</span></div><div><b>%d</b><span>个标签</span></div></div>' % (c('mhn'), len(b.chans), len(b.items), len(b.tags))
        tx2 = '<div class="%s">%s%s%s%s</div>' % (c('mhx'), title, nums, sub, btns)
        return S_(wrap('<div class="%s">%s%s</div>' % (c('mhg'), tx2, media)))
    if key == 'filmstrip':
        return S_(wrap(txt + '<div class="%s">%s%s%s%s%s</div>' % (c('mhs3'), media, side(1), side(3), side(5), side(7))))
    if key == 'sticker':
        return S_(wrap(media + txt))
    if key == 'compact':
        tx2 = '<div class="%s">%s%s%s</div>' % (c('mhx'), title, sub, _form(b))
        return S_(wrap('<div class="%s">%s%s</div>' % (c('mhg'), media, tx2)))
    if key == 'duo':
        return S_(wrap(txt + '<div class="%s">%s%s</div>' % (c('mhd'), media, side(2))))
    return S_(wrap(txt + media))


def text_html(b, M):
    c = b.c
    paras = ''.join(b.iw('wtp', '<p>%s</p>' % E(p)) for p in b.ct['intro'].split('\n\n') if p.strip())
    inner = b.iw('wtx', '<article class="%s"><h2>关于%s</h2>%s</article><article class="%s">%s</article>' % (c('txt'), E(b.ct['name']), paras, c('txt'), b.faq()))
    return '<section class="%s"><div class="%s"><div class="%s">%s</div></div></section>' % (c('ms'), c('mw'), c('mtxt'), inner)


def index_home(b):
    M = b.M; c = b.c
    b.mused = set(); b.mforms = set()
    if M.get('rich'):
        from . import rich
        body = rich.index_body(b)
        hd = '%s官网，%s。%s按 %d 个频道整理全部内容，打开%s即可在线浏览片单与作品详情。' % (b.line, b.sdesc.rstrip('。'), b.line, len(b.chans), b.line)
        b.add('/', b.shell('/', '/', b.title_of(b.ct['theme']), hd, '<div class="%s">%s</div>' % (c('mm'), body), b.img(b.by_date[0])))
        return
    parts = [hero_html(b, M)]
    cn = cnav_html(b, M)
    prog = M['prog']
    blocks = [block_html(b, prog[i % len(prog)], ch) for i, ch in enumerate(b.chans)]
    xm = M.get('xmod', 'none')
    if xm == 'rank':
        extra = list_block(b, b.line + '精选榜单', 'numlist', b.by_date[:8], 'rank')
    elif xm == 'feed':
        extra = list_block(b, b.line + '最近更新', 'bars', b.by_date[:8], 'new')
    elif xm == 'timeline':
        extra = list_block(b, b.line + '更新时间线', 'rows', b.by_date[:6], 'new')
    elif xm == 'topics':
        extra = msec(b, b.line + '精选专题', b.topics(), None, 'topic')
    else:
        extra = ''
    seq = list(blocks)
    if extra:
        seq.insert(min(len(seq), M.get('xpos', 2)), extra)
    seq.insert(0 if M.get('cnpos', 0) == 0 else min(1, len(seq)), cn)
    parts += seq
    parts.append(text_html(b, M))
    body = ''.join(parts)
    hd = '%s官网，%s。%s按 %d 个频道整理全部内容，打开%s即可在线浏览片单与作品详情。' % (b.line, b.sdesc.rstrip('。'), b.line, len(b.chans), b.line)
    b.add('/', b.shell('/', '/', b.title_of(b.ct['theme']), hd, '<div class="%s">%s</div>' % (c('mm'), body), b.img(b.by_date[0])))


# ====================================================================== CSS 汇总
def macro_css(b):
    M = b.M
    rad = M['rad']; gap = M['gap']; pad = M['pad']
    maxw = '%dpx' % M['maxw'] if M['maxw'] else '100%'
    hh = {'s': 44, 'm': 62, 't': 84}[M['hh']]
    just = {'l': 'justify-content:flex-start', 'c': 'justify-content:center', 'r': 'justify-content:flex-end'}[M['hal']]
    rep = {'@ASP@': M['asp'], '@RAD@': str(rad), '@RAD2@': str(int(rad * 1.5)), '@GAP@': str(gap), '@PAD@': str(pad), '@PX@': '18' if M['maxw'] else '28',
           '@MAXW@': maxw, '@MAXWC@': maxw if M['maxw'] else '1200px', '@RW@': str(96 + (M['gap'] % 3) * 24), '@HH@': str(hh),
           '@BR@': '99' if rad >= 14 else str(rad), '@JUST@': just, '@HG@': str(10 + pad // 6),
           '@SHX@': '-18px 18px 0 -2px color-mix(in srgb,var(--%s) 40%%,transparent)' % b.S.vars['ac']}
    parts = ['~root~{background-color:$bg$;color:$tx$}', CARDBASE] + [CARD[v] for v in sorted(b.mused)]
    parts += [BLOCK[f][2] for f in sorted(b.mforms)]
    parts += [CNAV[M['cnav']], ('' if M.get('rich') else SECH[M['sech']]), CONT[M['cont']], BG[M['bg']], FOOTM[M['foot']], FRAME[M['frame']], HEROF[M['hero']], HEROCOMMON, MBASE]
    parts.append('~mtxt~{display:grid;gap:26px}@media(min-width:900px){~mtxt~{grid-template-columns:1fr 1fr;gap:44px}}~mg~{min-width:0}~msub~{color:$mu$;font-size:13px;margin:-4px 0 12px}~mcn~{display:block}')
    parts.append('~root~{font-size:%dpx;line-height:%s}' % (M['fs'], '1.55' if M['fs'] < 16 else '1.7'))
    parts.append('~mhx~{text-align:%s}' % {'l': 'left', 'c': 'center', 'r': 'right'}[M['hal']])
    if M.get('rich'):
        from . import rich
        parts.append(rich.css(b))
    parts.append('#hero-video video{display:block;width:100%;height:100%;object-fit:cover;background:#000}#hero-video{min-height:0}')
    css = '\n'.join(parts)
    for k, v in rep.items():
        css = css.replace(k, v)
    return css


# ====================================================================== 参数表
_TABLE = None


def macro_for(tp, idx):
    global _TABLE
    import os, json
    if _TABLE is None:
        p = os.environ.get('MACRO_TABLE') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'macro_table.json')
        _TABLE = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
    m = _TABLE.get('%s|%d' % (tp, idx))
    if m is None and idx >= 1001:
        rp = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'macro_rich.json')
        m = json.load(open(rp, encoding='utf-8')).get('%s|%d' % (tp, idx))
    if m is None:
        m = default_macro(tp, idx)
    return m


def default_macro(tp, idx):
    import random
    r = random.Random('%s-%d' % (tp, idx))
    M = {k: r.choice(v) for k, v in AX.items() if k != 'blocks'}
    M['prog'] = [r.choice(AX['blocks']) for _ in range(5)]
    M['cnpos'] = r.randrange(2)
    M['xpos'] = r.randrange(1, 4)
    if M['frame'] == 'overlay' and M['hero'] not in FULLBLEED:
        M['frame'] = 'bar'
    return M
