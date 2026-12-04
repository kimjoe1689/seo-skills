# -*- coding: utf-8 -*-
"""rich v2 样式(令牌同 macro: ~role~ / $var$ / @NAME@)。"""

CSS_COMMON = """
~rs~{padding:calc(@PAD@px * .55) 0}
~mm~ a{color:inherit}
~rsh~{display:flex;align-items:center;justify-content:space-between;gap:12px;margin:0 0 18px}
~rshl~{display:flex;align-items:center;gap:12px;min-width:0}
~rsh~ ~rst~{font-family:$fd$;font-size:clamp(19px,2.3vw,25px);line-height:1.25;margin:0;font-weight:800;background:none;box-shadow:none;border:0;padding:0;text-decoration:none}
~rsh~ ~rst~:before,~rsh~ ~rst~:after{content:none;display:none}
~rshl~ small{color:$mu$;font-size:13px;white-space:nowrap}
~rbd~{flex:none;display:inline-grid;place-items:center;width:36px;height:36px;border-radius:11px;background:hsl(var(--h) 68% 50%);color:#fff;font-style:normal;font-weight:800;font-size:17px;box-shadow:0 4px 12px hsl(var(--h) 68% 50% / .35)}
~rnm~{font-style:normal;font-family:$fd$;font-weight:900;font-size:34px;line-height:1;color:$ac$;opacity:.85;letter-spacing:-.02em}
~rh_bar~ ~rshl~{border-left:5px solid $ac$;padding-left:12px}
~rh_line~{border-bottom:2px solid $ln$;padding-bottom:0}
~rh_line~ ~rshl~{border-bottom:3px solid $ac$;margin-bottom:-2px;padding-bottom:9px}
~rh_pill~ ~rst~{background:$ac$;color:$act$;padding:5px 20px;border-radius:99px;font-size:clamp(16px,1.9vw,20px)}
~rbtn~{flex:none;padding:6px 15px;border:1px solid $ln$;border-radius:99px;background:$sf$;color:$tx$;font-size:13px;transition:.2s}
~rbtn~:hover{background:$ac$;color:$act$;border-color:$ac$}
~mcf~{box-shadow:0 3px 14px rgba(0,0,0,.14)}
~mcf~:after{content:"";position:absolute;left:50%;top:50%;width:46px;height:46px;margin:-23px 0 0 -23px;border-radius:50%;background:rgba(0,0,0,.5) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath fill='%23fff' d='M9 6.5v11l9-5.5z'/%3E%3C/svg%3E") center/26px no-repeat;backdrop-filter:blur(4px);opacity:0;transform:scale(.8);transition:.25s;pointer-events:none;z-index:3}
~mc~:hover ~mcf~:after{opacity:1;transform:scale(1)}
~mdur~:before{content:"▶ ";font-size:9px}
~mc~:hover ~mcap~{color:$ac$}
~rsrch~{display:flex;background:$sf$;border:1px solid $ln$;border-radius:99px;padding:4px;box-shadow:0 4px 16px rgba(0,0,0,.08);max-width:440px;width:100%}
~rsrch~ input{flex:1;min-width:0;border:0;background:transparent;color:$tx$;padding:8px 16px;font:inherit;font-size:14px;outline:0}
~rsrch~ button{border:0;border-radius:99px;background:$ac$;color:$act$;padding:8px 22px;font:inherit;font-size:14px;font-weight:700;cursor:pointer}
~rsd~{margin:8px 0 0;color:$mu$;font-size:14px;line-height:1.7}
~rkick~{display:inline-block;padding:4px 14px;border-radius:99px;background:$ac$;color:$act$;font-size:12px;font-weight:700;letter-spacing:.06em;margin-bottom:14px}
~rfig~{margin:0;display:block;aspect-ratio:16/9;border-radius:@RAD2@px;overflow:hidden}~rfig~ img{width:100%;height:100%;object-fit:cover;display:block}
#hero-video{border-radius:@RAD2@px;overflow:hidden;box-shadow:0 14px 40px rgba(0,0,0,.28);aspect-ratio:16/9!important;max-height:none!important;width:100%}#hero-video video{width:100%;height:100%;object-fit:cover}
~rpic~,~rcs~{display:block;border-radius:@RAD2@px;overflow:hidden;box-shadow:0 8px 24px rgba(0,0,0,.18)}
~rpic~ img,~rcs~ img{width:100%;height:100%;object-fit:cover;display:block;aspect-ratio:3/4}
~rpill~{display:flex;flex-wrap:wrap;gap:8px;list-style:none;margin:0;padding:0}
~rpill~ a{display:block;padding:6px 14px;border:1px solid $ln$;border-radius:@BR@px;font-size:13px;background:$sf$;color:$tx$;transition:.2s}
~rpill~ a:hover{background:$ac$;color:$act$;border-color:$ac$}
~rfd~{margin:0}~rfd~ dt{font-weight:700;padding:12px 0 4px;border-top:1px solid $ln$}~rfd~ dd{margin:0 0 12px;color:$mu$;line-height:1.8}
~rfq2~{padding:12px 0;border-top:1px solid $ln$}~rfq2~ h3{font-size:15px;margin:0 0 6px}~rfq2~ p{margin:0;color:$mu$;line-height:1.8}
~rfo~{margin:0;padding-left:22px}~rfo~ li{padding:10px 0;border-bottom:1px dashed $ln$}~rfo~ strong{display:block}~rfo~ span{color:$mu$;line-height:1.8}
~rfq~{border:1px solid $ln$;border-radius:@RAD@px;background:$sf$;margin:0 0 10px;padding:0 16px}
~rfq~ summary{cursor:pointer;padding:13px 0;font-weight:600;list-style:none}
~rfq~ summary::-webkit-details-marker{display:none}
~rfq~ summary:after{content:"+";float:right;color:$ac$}
~rfq~[open] summary:after{content:"−"}
~rfq~ p{margin:0 0 14px;color:$mu$;line-height:1.8}
~rabt~ h2{font-family:$fd$;font-size:20px;margin:0 0 12px}
~rabt~ p{color:$mu$;line-height:1.85;margin:0 0 12px}
~rtxt2~{display:grid;gap:30px;padding:calc(@PAD@px * .55) 0}
@media(min-width:900px){~rtxt2~{grid-template-columns:1fr 1fr;gap:48px}}
~rtop~{list-style:none;margin:0;padding:0;display:block}
~rtop~ li{display:block}
~rlist~{list-style:none;margin:0;padding:0;display:block}
~rtab~{display:block}
~rti~{position:absolute;opacity:0;pointer-events:none;width:0;height:0}
~rtl~{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 18px}
~rtl~ label{cursor:pointer;padding:6px 16px;border:1px solid $ln$;border-radius:@BR@px;font-size:13px;background:$sf$;color:$tx$;transition:.2s}
~rtl~ label:hover{border-color:$ac$}
~rtp~{display:none}
~rrail~{overflow-x:auto;scroll-snap-type:x mandatory;-webkit-overflow-scrolling:touch;padding-bottom:12px;scrollbar-width:thin}
~rrl~{display:flex;gap:@GAP@px;list-style:none;margin:0;padding:0;width:max-content}
~rri~{flex:none;width:clamp(150px,22vw,230px);scroll-snap-align:start}
~rg4~,~rg3~,~rgf~{display:grid;gap:@GAP@px;list-style:none;margin:0;padding:0}
~rg4~{grid-template-columns:repeat(auto-fill,minmax(min(100%,var(--cw,200px)),1fr))}
~rgf~{grid-template-columns:repeat(auto-fill,minmax(min(100%,calc(var(--cw,200px) * .78)),1fr))}
~rg3~{grid-template-columns:repeat(2,minmax(0,1fr))}
@media(min-width:760px){~rg3~{grid-template-columns:repeat(3,minmax(0,1fr))}}
~rpn_card~ ~rs~{background:$sf$;border:1px solid $ln$;border-radius:@RAD2@px;padding:clamp(16px,2.4vw,28px);margin-bottom:20px}
~rpn_band~ ~rs~:nth-of-type(even){background:$sf2$;border-radius:@RAD2@px;padding:clamp(16px,2.4vw,28px)}
~rtwo~{display:grid;gap:30px;padding-top:calc(@PAD@px * .6)}
@media(min-width:1000px){~rsd_right~{grid-template-columns:minmax(0,1fr) 320px;gap:36px}~rsd_left~{grid-template-columns:300px minmax(0,1fr);gap:36px}~rsd_left~ ~rside~{order:-1}~rside~{position:sticky;top:84px;align-self:start}}
~rmain~{min-width:0}
~rsb~{background:$sf$;border:1px solid $ln$;border-radius:@RAD2@px;padding:18px;margin-bottom:20px}
~rsb~ h3{font-family:$fd$;font-size:16px;margin:0 0 12px;padding-left:10px;border-left:3px solid $ac$;line-height:1.2}
~rcl~{list-style:none;margin:0;padding:0}
~rcl~ a{display:flex;justify-content:space-between;padding:9px 2px;border-bottom:1px dashed $ln$;font-size:14px}
~rcl~ small{color:$mu$}
~rct~{display:flex;gap:10px;overflow-x:auto;margin:14px 0;padding:12px;background:$sf$;border:1px solid $ln$;border-radius:@RAD2@px;scrollbar-width:none}
~rcti~{flex:none;display:grid;grid-template-columns:auto auto;column-gap:9px;align-items:center;padding:6px 14px 6px 8px;border-radius:14px;color:$tx$;transition:.2s}
~rcti~:hover{background:$sf2$}
~rcti~ i{grid-row:span 2}
~rcti~ b{font-size:14px;line-height:1.2}~rcti~ small{color:$mu$;font-size:11px;font-weight:400}
~rcall~{margin-left:auto;display:flex;border:1px solid $ln$;border-radius:99px;padding:8px 16px;font-size:13px;color:$mu$}
~rtabs~{display:flex;gap:6px;overflow-x:auto;scrollbar-width:none;border-bottom:1px solid $ln$;margin-top:20px}
~rtabs~ a{flex:none;padding:12px 20px;font-size:15px;color:$mu$;border-bottom:3px solid transparent;margin-bottom:-1px;transition:.2s}
~rtabs~ a:hover{color:$tx$;border-color:$ac$}
~rtabs~ sup{margin-left:4px;font-size:11px;color:$ac$}
~rcm~{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin-top:36px}
@media(min-width:900px){~rcm~{grid-template-columns:repeat(5,minmax(0,1fr))}}
~rcm~ a{display:block;padding:16px 18px;border-radius:@RAD2@px;background:$sf$;border:1px solid $ln$;transition:.25s;position:relative;overflow:hidden}
~rcm~ a:hover{transform:translateY(-4px);border-color:$ac$;box-shadow:0 12px 26px rgba(0,0,0,.14)}
~rcm~ em{font-style:normal;font-family:$fd$;font-size:34px;font-weight:900;color:$ac$;opacity:.22;position:absolute;right:12px;top:4px;line-height:1}
~rcm~ b{display:block;font-size:15px;position:relative}~rcm~ small{color:$mu$;font-size:12px}
"""

CSS_BLOCKS = """
~rduo~{display:grid;gap:@GAP@px}
@media(min-width:760px){~rduo~{grid-template-columns:minmax(0,1.5fr) minmax(0,1fr)}}
~rduo2~{display:grid;gap:@GAP@px;align-content:start}
~rch~{display:flex;flex-direction:column;gap:10px;justify-content:center;height:100%}
~rch~ b{font-family:$fd$;font-size:clamp(22px,3vw,32px);line-height:1.2}
~rch~ p{margin:0;color:$mu$;line-height:1.7;display:-webkit-box;-webkit-line-clamp:5;-webkit-box-orient:vertical;overflow:hidden}
~rch~ a{color:$ac$;font-size:14px}
~rsplit~{display:grid;gap:18px;border-top:1px solid $ln$}
@media(min-width:900px){~rsplit~{grid-template-columns:260px minmax(0,1fr);gap:36px;align-items:center}~rrev~{grid-template-columns:minmax(0,1fr) 260px}~rrev~ ~rsl~{order:2}~rrev~ ~rsr~{order:1}}
~rsl~,~rsr~{min-width:0}
~rbento~{display:grid;gap:@GAP@px;grid-template-columns:repeat(2,minmax(0,1fr))}
~rbento~ >*:first-child{grid-column:span 2}
@media(min-width:900px){~rbento~{grid-template-columns:repeat(4,minmax(0,1fr))}~rbento~ >*:first-child{grid-row:span 2}
~rbento~ >*:first-child ~mcf~{aspect-ratio:auto;height:100%;min-height:100%}~rbento~ >*:first-child a{height:100%}}
~rrk~{display:grid;gap:@GAP@px}
@media(min-width:800px){~rrk~{grid-template-columns:minmax(0,1fr) minmax(0,1.25fr)}}
~rmag~{display:grid;gap:22px;align-items:center;margin-bottom:@GAP@px}
@media(min-width:800px){~rmag~{grid-template-columns:minmax(0,1.2fr) minmax(0,1fr)}}
~rmgi~{display:block;border-radius:@RAD2@px;overflow:hidden}~rmgi~ img{width:100%;aspect-ratio:16/10;object-fit:cover;display:block}
~rmgt~ span{display:inline-block;background:$ac$;color:$act$;font-size:12px;padding:2px 12px;border-radius:99px;font-weight:700;margin-bottom:10px}
~rmgt~ h3{font-family:$fd$;font-size:clamp(18px,2.2vw,26px);line-height:1.35;margin:0 0 10px}
~rmgt~ p{color:$mu$;line-height:1.8;margin:0 0 12px;display:-webkit-box;-webkit-line-clamp:4;-webkit-box-orient:vertical;overflow:hidden}
~rmgt~ a{color:$ac$;font-size:14px}
~rdsc~{margin:-6px 0 14px;color:$mu$;font-size:14px;line-height:1.7}
~r3c~{display:grid;gap:26px}
@media(min-width:900px){~r3c~{grid-template-columns:repeat(3,minmax(0,1fr));gap:34px}}
~rcol~ h3{font-family:$fd$;font-size:17px;margin:0 0 6px;padding-bottom:8px;border-bottom:2px solid $ac$}
~rtl2~{list-style:none;margin:0;padding:0 0 0 18px;border-left:2px solid $ln$;display:grid;gap:14px}
~rtli~{position:relative}
~rtli~:before{content:"";position:absolute;left:-25px;top:12px;width:12px;height:12px;border-radius:99px;background:$ac$;border:3px solid $bg$}
~rtli~ time{display:block;font-size:12px;color:$mu$;margin-bottom:4px}
~rtl2~ ~mc_row~ a{grid-template-columns:min(220px,38vw) minmax(0,1fr)}~rtl2~ ~mcf~{aspect-ratio:16/9}
~rwall~{column-count:2;column-gap:@GAP@px}
@media(min-width:760px){~rwall~{column-count:3}}@media(min-width:1100px){~rwall~{column-count:5}}
~rwall~ >*{break-inside:avoid;margin-bottom:@GAP@px;display:block}
~r2c~{display:grid;gap:0 36px}
@media(min-width:900px){~r2c~{grid-template-columns:1fr 1fr}}
~rstt~{display:grid;grid-template-columns:repeat(2,1fr);gap:1px;background:$ln$;border:1px solid $ln$;border-radius:@RAD2@px;overflow:hidden}
@media(min-width:760px){~rstt~{grid-template-columns:repeat(4,1fr)}}
~rstt~ >*{background:$sf$;padding:18px 10px;text-align:center}
~rstt~ b{display:block;font-family:$fd$;font-size:28px;color:$ac$;line-height:1.1}
~rstt~ span{font-size:12px;color:$mu$}
"""

CSS_HEROES = """
~rhp~{padding:20px 0 6px}
~rbn~{display:flex;flex-wrap:wrap;gap:18px;align-items:center;justify-content:space-between;padding:clamp(18px,3vw,30px) clamp(18px,3vw,36px);border-radius:@RAD2@px;background:linear-gradient(105deg,$ac$,$ac2$);color:$act$;position:relative;overflow:hidden}
~rbn~:after{content:"";position:absolute;right:-60px;top:-80px;width:320px;height:320px;border-radius:50%;background:rgba(255,255,255,.14)}
~rbnl~{flex:1 1 420px;min-width:0;position:relative;z-index:1}
~rbn~ h1{font-family:$fd$;font-size:clamp(20px,2.6vw,30px);line-height:1.3;margin:0;font-weight:800}
~rbn~ ~rsd~{color:inherit;opacity:.85}
~rbn~ ~rsrch~{position:relative;z-index:1}
~rfg~{display:grid;gap:18px;margin-top:6px}
@media(min-width:960px){~rfg~{grid-template-columns:minmax(0,1.55fr) minmax(0,1fr)}}
~rfeat~{position:relative;min-width:0}
~rfcap~{position:absolute;left:0;right:0;bottom:0;padding:70px 22px 18px;background:linear-gradient(0deg,rgba(0,0,0,.78),transparent);color:#fff;border-radius:0 0 @RAD2@px @RAD2@px;display:flex;flex-direction:column;gap:6px;pointer-events:none}
~rfcap~ span{align-self:flex-start;background:$ac$;color:$act$;font-size:12px;padding:2px 12px;border-radius:99px;font-weight:700}
~rfcap~ b{font-family:$fd$;font-size:clamp(16px,2vw,22px);line-height:1.35}
~rfcap~ a{align-self:flex-start;pointer-events:auto;color:#fff;font-size:13px;border-bottom:1px solid rgba(255,255,255,.6)}
~rhl~{background:$sf$;border:1px solid $ln$;border-radius:@RAD2@px;padding:16px 18px}
~rhl~ h3{font-family:$fd$;font-size:17px;margin:0 0 8px;padding-left:10px;border-left:4px solid $ac$;line-height:1.1}
~rhl~ ol{list-style:none;margin:0;padding:0}
~rhl~ a{display:grid;grid-template-columns:24px minmax(0,1fr);gap:2px 8px;padding:9px 0;border-bottom:1px dashed $ln$;align-items:baseline}
~rhl~ i{font-style:normal;font-weight:800;color:$mu$;font-size:15px;text-align:center}
~rhl~ li:nth-child(-n+3) i{color:$ac$}
~rhl~ span{font-size:14px;line-height:1.45;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
~rhl~ small{grid-column:2;color:$mu$;font-size:11px}

~rhr~{position:relative;overflow:hidden;padding:clamp(28px,5vw,64px) 0 clamp(40px,6vw,70px);color:#fff;isolation:isolate}
~rhrbg~{position:absolute;inset:-30px;background:var(--bgi) center/cover;filter:blur(34px) brightness(.45) saturate(1.4);z-index:-2}
~rhr~:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.15),$bg$ 98%);z-index:-1}
~rhrg~{display:grid;gap:28px;align-items:center}
@media(min-width:960px){~rhrg~{grid-template-columns:minmax(0,1fr) minmax(0,1.1fr);gap:48px}}
~rhrt~ h1{font-family:$fd$;font-size:clamp(24px,3.4vw,42px);line-height:1.25;margin:0;font-weight:800;text-shadow:0 2px 20px rgba(0,0,0,.5)}
~rhrt~ ~rsd~{color:rgba(255,255,255,.8);font-size:15px}
~rbs~{display:flex;flex-wrap:wrap;gap:12px;margin-top:22px}
~rb1~,~rb2~{padding:11px 28px;border-radius:99px;font-weight:700;font-size:14px;transition:.2s}
~rb1~{background:$ac$;color:$act$}~rb2~{border:1px solid rgba(255,255,255,.5);color:#fff;background:rgba(255,255,255,.08)}
~rb1~:hover,~rb2~:hover{transform:translateY(-2px)}
~rstripw~{padding-top:22px}
~rstrip~{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:@GAP@px;list-style:none;margin:0;padding:0}
@media(min-width:760px){~rstrip~{grid-template-columns:repeat(3,minmax(0,1fr))}}@media(min-width:1100px){~rstrip~{grid-template-columns:repeat(6,minmax(0,1fr))}}

~rhm~{padding:clamp(22px,4vw,56px) 0 10px;background:radial-gradient(900px 420px at 85% -10%,color-mix(in srgb,$ac$ 22%,transparent),transparent),radial-gradient(700px 360px at -5% 20%,color-mix(in srgb,$ac2$ 16%,transparent),transparent)}
~rhmg~{display:grid;gap:34px;align-items:center}
@media(min-width:1000px){~rhmg~{grid-template-columns:minmax(0,1fr) minmax(0,1.12fr);gap:56px}}
~rhmt~ h1{font-family:$fd$;font-size:clamp(26px,3.6vw,46px);line-height:1.22;margin:0;font-weight:900;letter-spacing:-.01em}
~rhmt~ ~rsrch~{margin-top:22px}
~rchip~{display:flex;flex-wrap:wrap;gap:10px;margin-top:20px}
~rchip~ span{padding:8px 16px;border-radius:12px;background:$sf$;border:1px solid $ln$;font-size:12px;color:$mu$}
~rchip~ b{font-family:$fd$;font-size:20px;color:$ac$;margin-right:5px}
~rhmv~{position:relative;padding:0 0 26px 0}
~rhf~{position:absolute;width:30%;aspect-ratio:3/4;border-radius:@RAD2@px;overflow:hidden;border:4px solid $bg$;box-shadow:0 12px 30px rgba(0,0,0,.28);transition:.3s;z-index:2}
~rhf~ img{width:100%;height:100%;object-fit:cover;display:block}
~rhf1~{left:-22px;bottom:-4px;transform:rotate(-5deg)}~rhf2~{right:-14px;bottom:-14px;transform:rotate(4deg)}
@media(max-width:999px){~rhf~{display:none}}

~rca~{padding:22px 0 6px}
~rcah~ h1{font-family:$fd$;font-size:clamp(22px,3vw,36px);line-height:1.3;margin:0 0 4px;font-weight:800;text-align:center}
~rcah~ ~rsd~{text-align:center;max-width:820px;margin:8px auto 18px}
~rcav~{max-width:980px;margin:0 auto}
~rcat~{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;list-style:none;margin:14px 0 0;padding:0}
@media(min-width:760px){~rcat~{grid-template-columns:repeat(8,minmax(0,1fr))}}
~rcat~ a{display:block;position:relative;border-radius:@RAD@px;overflow:hidden}
~rcat~ img{width:100%;aspect-ratio:3/4;object-fit:cover;display:block;transition:.4s}
~rcat~ a:hover img{transform:scale(1.08)}
~rcat~ span{position:absolute;left:0;right:0;bottom:0;padding:16px 6px 5px;font-size:11px;line-height:1.3;color:#fff;background:linear-gradient(0deg,rgba(0,0,0,.8),transparent);display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}

~rmg~{padding:0 0 6px}
~rmqe~{overflow:hidden;white-space:nowrap;border-block:1px solid $ln$;background:$sf$;padding:9px 0;font-size:13px;letter-spacing:.14em;color:$mu$}
~rmqe~ span{display:inline-block;padding-left:100%;animation:rmq 60s linear infinite}
@keyframes rmq{to{transform:translateX(-100%)}}
~rmgg~{display:grid;gap:34px;align-items:center;padding-top:clamp(24px,4vw,50px)}
@media(min-width:1000px){~rmgg~{grid-template-columns:minmax(0,1fr) minmax(0,1.25fr);gap:50px}}
~rmgl~ h1{font-family:$fd$;font-size:clamp(28px,4vw,54px);line-height:1.15;margin:0;font-weight:900;letter-spacing:-.02em}
~rmgp~{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:22px;max-width:360px}
~rmgp~ ~rpic~:nth-child(2){margin-top:26px}

~rcn~{padding:clamp(24px,4vw,56px) 0 8px;text-align:center}
~rcnt~{display:flex;flex-direction:column;align-items:center;gap:6px}
~rcnt~ h1{font-family:$fd$;font-size:clamp(26px,3.8vw,48px);line-height:1.2;margin:0;font-weight:900;max-width:980px}
~rcnt~ ~rsrch~{max-width:620px;margin-top:14px;padding:6px}
~rcnt~ ~rpill~{justify-content:center;margin-top:14px}
~rcnm~{display:grid;grid-template-columns:minmax(0,1fr);gap:18px;align-items:center;margin-top:34px}
@media(min-width:900px){~rcnm~{grid-template-columns:16% minmax(0,1fr) 16%}}
~rcs~{display:none}
@media(min-width:900px){~rcs~{display:block}~rcs~ img{aspect-ratio:2/3}}

~rht~{padding:22px 0 6px}
~rht~ h1{font-family:$fd$;font-size:clamp(22px,3vw,34px);line-height:1.3;margin:0;font-weight:800}
~rht~ ~rtl~{margin:16px 0 14px}
~rhtg~{display:grid;gap:@GAP@px}
@media(min-width:900px){~rhtg~{grid-template-columns:minmax(0,1.7fr) minmax(0,1fr)}}
~rhtf~{display:block;position:relative;border-radius:@RAD2@px;overflow:hidden}
~rhtf~ img{width:100%;aspect-ratio:16/9;object-fit:cover;display:block}
~rhts~{list-style:none;margin:0;padding:0;display:grid;gap:12px;align-content:start}

~rw~{position:relative;padding:clamp(30px,5vw,70px) 0 0;overflow:hidden;isolation:isolate}
~rwi~{position:absolute;inset:0;display:grid;grid-template-columns:repeat(6,1fr);gap:6px;opacity:.38;z-index:-1;filter:saturate(1.2)}
~rwi~ img{width:100%;height:100%;object-fit:cover;display:block;aspect-ratio:3/4}
~rw~:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,transparent 30%,$bg$ 96%);z-index:-1}
~rwb~{max-width:760px;margin:0 auto;padding:clamp(22px,4vw,40px);background:color-mix(in srgb,$bg$ 78%,transparent);backdrop-filter:blur(14px);border:1px solid $ln$;border-radius:@RAD2@px;text-align:center;display:flex;flex-direction:column;align-items:center}
~rwb~ h1{font-family:$fd$;font-size:clamp(24px,3.2vw,40px);line-height:1.25;margin:0;font-weight:900}
~rwb~ ~rsrch~{margin-top:16px}
~rwm~{max-width:900px;margin-top:30px}
"""
