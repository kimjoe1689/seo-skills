# -*- coding: utf-8 -*-
"""rich v3: 新首屏(grid/posters/duo)、视频位置、11 种卡片皮肤。"""

CSS_V3 = """
~rfh~{font-family:$fd$;font-size:20px;margin:0 0 12px}
~rfi~{display:block;border-radius:@RAD2@px;overflow:hidden;box-shadow:0 14px 40px rgba(0,0,0,.24)}
~rfi~ img{width:100%;aspect-ratio:16/10;object-fit:cover;display:block;transition:transform .6s}
~rfi~:hover img{transform:scale(1.04)}
#hero-video{max-width:640px;margin-inline:auto}
~rgv~ #hero-video,~rvm~ #hero-video,~rsb~ #hero-video{max-width:none;box-shadow:none;border-radius:@RAD@px}
~rvcap~{margin:10px 0 0;font-size:14px;line-height:1.6}
~rvd~{display:grid;gap:22px;align-items:center}
@media(min-width:860px){~rvd~{grid-template-columns:minmax(0,420px) minmax(0,1fr);gap:34px}}
~rvt~ h3{font-family:$fd$;font-size:clamp(18px,2.2vw,26px);line-height:1.35;margin:0 0 10px}
~rvt~ p{color:$mu$;line-height:1.8;margin:0 0 14px}

~rgd~{padding:18px 0 6px}
~rgh~{display:flex;flex-wrap:wrap;gap:14px 28px;align-items:center;justify-content:space-between;margin-bottom:16px}
~rgh~ >*:first-child{flex:1 1 380px}
~rgh~ h1{font-family:$fd$;font-size:clamp(18px,2.2vw,26px);line-height:1.35;margin:0;font-weight:800}
~rgh~ ~rsd~{margin-top:4px}
~rgg~{display:grid;gap:16px}
@media(min-width:960px){~rgg~{grid-template-columns:minmax(0,1.45fr) minmax(0,1fr)}}
~rgl~{position:relative;min-width:0}
~rsl2~{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;border-radius:@RAD2@px;scrollbar-width:none;box-shadow:0 14px 36px rgba(0,0,0,.22)}
~rgs~{flex:0 0 100%;scroll-snap-align:start;position:relative;display:block}
~rgs~ img{width:100%;aspect-ratio:16/10;object-fit:cover;display:block}
~rgs~ ~rfcap~{pointer-events:none}
~rdots~{position:absolute;right:16px;bottom:14px;display:flex;gap:6px;z-index:3}
~rdots~ i{width:7px;height:7px;border-radius:99px;background:rgba(255,255,255,.55)}~rdots~ i:first-child{background:#fff;width:20px}
~rgr~{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;align-content:start}
~rgr~ ~mcf~{aspect-ratio:4/3}
~rgv~{border-radius:@RAD@px;overflow:hidden;background:#000;align-self:stretch}
~rgv~ figure{margin:0;height:100%}

~rpo~{padding:clamp(22px,4vw,48px) 0 8px}
~rpot~{text-align:center;display:flex;flex-direction:column;align-items:center;gap:6px;margin-bottom:26px}
~rpot~ h1{font-family:$fd$;font-size:clamp(24px,3.4vw,42px);line-height:1.25;margin:0;font-weight:900;max-width:960px}
~rpot~ ~rsrch~{margin-top:12px}
~rpor~{list-style:none;margin:0;padding:0;display:flex;align-items:flex-end;justify-content:center;gap:clamp(8px,1.6vw,20px)}
~rpo1~{flex:0 1 17%}~rpo2~{flex:0 1 27%;position:relative}
~rpo1~ ~rpic~ img{aspect-ratio:2/3}
~rpo2~ ~rpic~ img{aspect-ratio:3/4}
~rpoc~{position:absolute;left:0;right:0;bottom:0;padding:50px 14px 14px;background:linear-gradient(0deg,rgba(0,0,0,.8),transparent);color:#fff;border-radius:0 0 @RAD2@px @RAD2@px;pointer-events:none}
~rpoc~ span{background:$ac$;color:$act$;font-size:11px;padding:2px 10px;border-radius:99px}
~rpoc~ b{display:block;margin-top:6px;font-size:15px;line-height:1.4}
@media(max-width:700px){~rpor~ li:nth-child(1),~rpor~ li:nth-child(5){display:none}~rpo1~{flex-basis:25%}~rpo2~{flex-basis:40%}}
~rpov~{max-width:520px;margin:26px auto 0}

~rdu~{padding:18px 0 6px}
~rdut~{display:flex;flex-wrap:wrap;gap:12px 26px;align-items:center;justify-content:space-between;margin-bottom:16px}
~rdut~ h1{font-family:$fd$;font-size:clamp(18px,2.2vw,26px);line-height:1.35;margin:0;font-weight:800}
~rdut~ ~rsd~{display:none}
~rdb2~{display:grid;gap:@GAP@px}
@media(min-width:760px){~rdb2~{grid-template-columns:1fr 1fr}}
~rdb~{display:block;position:relative;border-radius:@RAD2@px;overflow:hidden;box-shadow:0 14px 34px rgba(0,0,0,.2)}
~rdb~ img{width:100%;aspect-ratio:16/9;object-fit:cover;display:block;transition:.6s}~rdb~:hover img{transform:scale(1.05)}
~rdus~{list-style:none;margin:@GAP@px 0 0;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:@GAP@px}
@media(min-width:760px){~rdus~{grid-template-columns:repeat(5,minmax(0,1fr))}}

~sk1~ ~mcf~{box-shadow:none;border-radius:0}
~sk1~ ~mtag~{border-radius:0;left:0;top:0;padding:2px 12px}
~sk1~ ~mdur~{border-radius:0}
~sk2~ ~mc_poster~ a,~sk2~ ~mc_tall~ a,~sk2~ ~mc_over~ a,~sk2~ ~mc_wide~ a{background:$sf$;border:1px solid $ln$;border-radius:@RAD2@px;padding:8px}
~sk2~ ~mcf~{box-shadow:none}
~sk3~ ~mtag~{left:0;top:auto;bottom:0;border-radius:0 8px 0 0;padding:2px 12px}
~sk4~ ~mc~ ~mcf~{border-bottom:4px solid $ac$;border-radius:@RAD@px @RAD@px 0 0}
~sk4~ ~mcap~{text-align:center}
~sk5~ ~mcf~ img{filter:grayscale(.9) contrast(1.05);transition:filter .5s,transform .5s}~sk5~ ~mc~:hover ~mcf~ img{filter:none}
~sk6~ ~mcf~{border-radius:26px}
~sk6~ ~mtag~{background:rgba(255,255,255,.92);color:#111}
~sk7~ ~mcf~{border:6px solid #fff;box-shadow:0 8px 22px rgba(0,0,0,.25);border-radius:4px}
~sk8~ ~mcf~:before{content:"";position:absolute;inset:0;background:linear-gradient(135deg,$ac$,$ac2$);mix-blend-mode:soft-light;opacity:.6;z-index:1;pointer-events:none}
~sk9~ ~mcf~{outline:2px solid $ac$;outline-offset:3px}
~sk10~ ~mtag~{display:none}
~sk10~ ~mcap~{font-weight:800}
"""
