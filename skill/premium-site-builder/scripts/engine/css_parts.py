# -*- coding: utf-8 -*-
# 令牌: ~role~ => .class   $var$ => var(--x)

BASE = """
*{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth;-webkit-text-size-adjust:100%}
~root~{background:$bg$;color:$tx$;font-family:$fb$;font-size:15px;line-height:1.65;min-height:100vh;overflow-x:hidden}
img{display:block;max-width:100%;height:auto}a{color:inherit;text-decoration:none}ul,ol{list-style:none}
button,input{font:inherit;color:inherit;background:none;border:0;outline:0}button{cursor:pointer}
~wrap~{width:min(100% - 28px,$wd$);margin-inline:auto}
~sec~{padding:20px 0}
~sech~{font-family:$fd$;font-size:19px;line-height:1.3;margin-bottom:14px;display:flex;align-items:center;gap:10px}
~sech~ a{margin-left:auto;font-size:12px;color:$mu$;font-weight:400;font-family:$fb$}
~sech~::before{content:"";flex:none;width:5px;height:1.1em;border-radius:3px;background:linear-gradient($ac$,$ac2$)}
~grid~{display:grid;grid-template-columns:repeat($cc$,minmax(0,1fr));gap:$gap$}
~fig~{position:relative;overflow:hidden;aspect-ratio:$ra$;background:$sf2$;border-radius:$rd$}
~fig~ img{width:100%;height:100%;object-fit:cover;transition:transform .5s ease}
~card~{position:relative;min-width:0}
~card~ a{display:block}
~card~:hover ~fig~ img{transform:scale(1.06)}
~tag~{position:absolute;left:8px;top:8px;padding:1px 9px;font-size:11px;background:$ac$;color:$act$;border-radius:99px;line-height:1.7;z-index:2}
~dur~{position:absolute;right:8px;bottom:8px;padding:0 7px;font-size:11px;background:rgba(0,0,0,.62);color:#fff;border-radius:4px;line-height:1.7;z-index:2}
~meta~{font-size:12px;color:$mu$;line-height:1.5}
~cap~{font-family:$fd$;font-size:14px;line-height:1.4;font-weight:600;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
~chips~{overflow-x:auto;scrollbar-width:none}
~chips~ ul{display:flex;gap:8px;width:max-content;padding-block:2px}
~chip~{flex:none;padding:5px 15px;border-radius:99px;border:1px solid $ln$;background:$sf$;font-size:13px;white-space:nowrap;transition:.2s}
~chip~:hover,~chip~.~on~{background:$ac$;color:$act$;border-color:$ac$}
~btn~{display:inline-block;padding:9px 22px;border-radius:99px;background:$ac$;color:$act$;font-weight:700;font-size:14px;transition:.2s}
~btn~:hover{filter:brightness(1.1);transform:translateY(-1px)}
~btn2~{display:inline-block;padding:9px 22px;border-radius:99px;border:1px solid $ln$;font-size:14px;margin-left:8px}
~hide~{display:none!important}
~num~{font-family:$fd$;font-weight:800;color:$ac$}
~rank~{counter-reset:rk;display:grid;gap:10px}
~rankrow~ a{display:flex;align-items:center;gap:12px;padding:8px;border-radius:$rd$;background:$sf$;border:1px solid $ln$;transition:.2s}
~rankrow~ a:hover{border-color:$ac$;transform:translateX(3px)}
~rankrow~ ~num~{width:30px;text-align:center;font-size:20px;flex:none}
~rankrow~:nth-child(-n+3) ~num~{color:$ac2$;font-size:24px}
~rankrow~ ~fig~{width:84px;flex:none;aspect-ratio:$ra$}
~rankrow~ hgroup{min-width:0}
~tags~ ul{display:flex;flex-wrap:wrap;gap:8px}
~tags~ a{display:block;padding:4px 13px;border-radius:99px;background:$sf2$;font-size:13px;color:$mu$;transition:.2s}
~tags~ a:hover{background:$ac$;color:$act$}
~txt~{color:$mu$;font-size:13px;line-height:1.9}
~txt~ h2{color:$tx$;font-family:$fd$;font-size:16px;margin-bottom:8px}
~pager~ ul{display:flex;justify-content:center;gap:8px;flex-wrap:wrap}
~pager~ a{display:block;min-width:36px;text-align:center;padding:6px 12px;border:1px solid $ln$;border-radius:$rd$;background:$sf$;font-size:13px}
~pager~ a.~on~,~pager~ a:hover{background:$ac$;color:$act$;border-color:$ac$}
~pagehead~{padding:26px 0 8px}
~pagehead~ h1,~pagehead~ h2{font-family:$fd$;font-size:26px;line-height:1.25}
~pagehead~ p{color:$mu$;font-size:13px}
~back~{position:fixed;right:14px;bottom:76px;width:42px;height:42px;border-radius:50%;background:$ac$;color:$act$;font-weight:800;opacity:0;pointer-events:none;transition:.3s;z-index:60}
~back~.~in~{opacity:1;pointer-events:auto}
~rv~{opacity:0;transform:translateY(18px);transition:opacity .6s ease,transform .6s ease}
~rv~.~in~{opacity:1;transform:none}
~prog~{position:fixed;left:0;top:0;height:3px;width:0;background:linear-gradient(90deg,$ac$,$ac2$);z-index:99}
~tick~{background:$ac$;color:$act$;font-size:12px;overflow:hidden;white-space:nowrap}
~tick~ p{display:inline-block;padding:3px 0;padding-left:100%;animation:~tickan~ 28s linear infinite}
@keyframes ~tickan~{to{transform:translateX(-100%)}}
~player~{position:relative;aspect-ratio:16/9;background:#000;border-radius:$rd$;overflow:hidden;display:block}
~player~ img{width:100%;height:100%;object-fit:cover;opacity:.85}
~play~{position:absolute;left:50%;top:50%;width:72px;height:72px;margin:-36px 0 0 -36px;border-radius:50%;background:$ac$;color:$act$;font-size:28px;line-height:72px;text-align:center;box-shadow:0 0 0 10px rgba(255,255,255,.12);transition:.3s}
~player~:hover ~play~{transform:scale(1.1)}
~info~{padding:16px 0}
~info~ h1,~info~ h2{font-family:$fd$;font-size:22px;line-height:1.3;margin-bottom:6px}
~info~ p{color:$mu$;font-size:14px}
~eps~ ul{display:grid;grid-template-columns:repeat(auto-fill,minmax(52px,1fr));gap:8px}
~eps~ a{display:block;text-align:center;padding:7px 0;border:1px solid $ln$;border-radius:$rd$;background:$sf$;font-size:13px}
~eps~ a.~on~,~eps~ a:hover{background:$ac$;color:$act$;border-color:$ac$}
~reader~{display:grid;gap:6px;max-width:680px;margin-inline:auto}
~reader~ ~fig~{aspect-ratio:3/4;border-radius:0}
~notice~{width:min(100% - 28px,$wd$);margin:8px auto 0;font-size:12px;color:$mu$;text-align:center}
~lay~{display:block}
~col~{min-width:0}

~lay~ ~sec~{width:100%}
~hdr~.~sm~{box-shadow:$sh$;backdrop-filter:blur(10px)}
~bt~{display:contents;font:inherit}
~side~{margin-top:22px}
~rkside~{display:none}
~rail~{display:flex;gap:$gap$;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;padding-bottom:6px}
~rail~ ~card~{flex:none;width:44%;max-width:240px;scroll-snap-align:start}
~rail~ ~card~ a{display:block;padding:0}
~rail~ ~card~ ~fig~{width:100%;max-width:none}
~rail~ ~card~ hgroup{display:block}
~topic~{display:grid;gap:16px}
~topic~ article{background:$sf$;border:1px solid $ln$;border-radius:$rd$;overflow:hidden}
~topic~ ~fig~{aspect-ratio:21/9;border-radius:0}
~topic~ header{padding:12px 14px 6px}
~topic~ h3{font-family:$fd$;font-size:18px;line-height:1.3}
~topic~ header p{color:$mu$;font-size:13px}
~topic~ ul{display:flex;gap:8px;overflow-x:auto;padding:6px 14px 14px;scrollbar-width:none}
~topic~ li{flex:none;width:30%;max-width:130px}
~topic~ li a{font-size:12px;color:$mu$;display:block}
~topic~ li img{aspect-ratio:$ra$;object-fit:cover;width:100%;border-radius:calc($rd$ / 2);margin-bottom:4px}
@media(min-width:900px){~topic~{grid-template-columns:repeat(3,1fr)}}
@media(min-width:1080px){~lay~.~hasside~ ~rkside~{display:block;position:sticky;top:80px}}
@media(min-width:720px){~root~{font-size:15.5px}:root{--cc:$ct$}~sech~{font-size:22px}~back~{bottom:24px}}
@media(min-width:1080px){:root{--cc:$cd$}~lay~.~hasside~{display:grid;grid-template-columns:240px minmax(0,1fr);gap:26px;align-items:start}~cap~{font-size:15px}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
"""

NAV = {}
NAV['n1'] = """
~hdr~{position:sticky;top:0;z-index:50;background:$sf$;border-bottom:1px solid $ln$}
~hdrin~{display:flex;align-items:center;gap:12px;height:$hh$}
~brand~{display:flex;align-items:center;gap:9px;font-family:$fd$;font-weight:800;font-size:18px;white-space:nowrap;flex:none}
~brand~ img{width:30px;height:30px}
~nav~{margin-left:auto;overflow-x:auto;scrollbar-width:none;min-width:0}
~nav~ ul{display:flex;gap:2px}
~nav~ a{display:block;padding:6px 12px;border-radius:99px;font-size:14px;white-space:nowrap;color:$mu$}
~nav~ a:hover,~nav~ a.~on~{color:$tx$;background:$sf2$}
"""
NAV['n2'] = """
~hdr~{background:$sf$;border-bottom:1px solid $ln$;position:relative;z-index:50}
~hdrin~{display:flex;flex-direction:column;align-items:center;padding:14px 0 6px;gap:6px}
~brand~{display:flex;align-items:center;gap:10px;font-family:$fd$;font-weight:800;font-size:24px;letter-spacing:.08em}
~brand~ img{width:36px;height:36px}
~nav~{max-width:100%;overflow-x:auto;scrollbar-width:none}
~nav~ ul{display:flex;gap:18px;justify-content:center}
~nav~ a{display:block;padding:6px 2px;font-size:14px;white-space:nowrap;color:$mu$;border-bottom:2px solid transparent}
~nav~ a:hover,~nav~ a.~on~{color:$tx$;border-color:$ac$}
"""
NAV['n3'] = """
~hdr~{position:sticky;top:0;z-index:50;background:$sf$;border-bottom:1px solid $ln$}
~hdrin~{display:flex;align-items:center;justify-content:space-between;height:$hh$}
~brand~{display:flex;align-items:center;gap:9px;font-family:$fd$;font-weight:800;font-size:18px}
~brand~ img{width:30px;height:30px}
~burger~{width:40px;height:40px;border-radius:$rd$;background:$sf2$;display:grid;place-content:center;gap:5px;z-index:70}
~burger~ i{display:block;width:20px;height:2px;background:$tx$;transition:.3s}
~burger~.~open~ i:nth-child(1){transform:translateY(7px) rotate(45deg)}
~burger~.~open~ i:nth-child(2){opacity:0}
~burger~.~open~ i:nth-child(3){transform:translateY(-7px) rotate(-45deg)}
~nav~{position:fixed;top:0;right:0;bottom:0;width:min(78vw,320px);background:$sf$;border-left:1px solid $ln$;padding:80px 26px 30px;transform:translateX(100%);transition:transform .35s ease;z-index:65;box-shadow:$sh$}
~nav~.~open~{transform:none}
~nav~ ul{display:grid;gap:4px}
~nav~ a{display:block;padding:12px 6px;font-family:$fd$;font-size:20px;border-bottom:1px solid $ln$}
~nav~ a:hover,~nav~ a.~on~{color:$ac$;padding-left:14px}
~mask~{position:fixed;inset:0;background:rgba(0,0,0,.5);opacity:0;pointer-events:none;transition:.3s;z-index:60}
~mask~.~open~{opacity:1;pointer-events:auto}
"""
NAV['n4'] = """
~hdr~{position:sticky;top:0;z-index:50;background:$sf$;border-bottom:1px solid $ln$}
~hdrin~{display:flex;align-items:center;gap:16px;height:$hh$}
~brand~{display:flex;align-items:center;gap:9px;font-family:$fd$;font-weight:800;font-size:18px;flex:none}
~brand~ img{width:30px;height:30px}
~nav~{display:none;margin-left:auto}
~nav~ ul{display:flex;gap:6px}
~nav~ a{display:block;padding:6px 14px;font-size:14px;color:$mu$;border-radius:$rd$}
~nav~ a:hover,~nav~ a.~on~{background:$ac$;color:$act$}
~tabbar~{position:fixed;left:0;right:0;bottom:0;z-index:55;background:$sf$;border-top:1px solid $ln$;padding-bottom:env(safe-area-inset-bottom)}
~tabbar~ ul{display:grid;grid-template-columns:repeat(5,1fr)}
~tabbar~ a{display:block;text-align:center;padding:8px 0 7px;font-size:11px;color:$mu$;line-height:1.3}
~tabbar~ a b{display:block;font-size:17px;line-height:1.2}
~tabbar~ a.~on~{color:$ac$}
~root~{padding-bottom:58px}
~hdrin~ ~tickbtn~{margin-left:auto}
@media(min-width:720px){~nav~{display:block}~tabbar~{display:none}~root~{padding-bottom:0}}
"""
NAV['n5'] = """
~hdr~{position:fixed;top:10px;left:50%;transform:translateX(-50%);width:min(100% - 20px,900px);z-index:50;background:$sf$;border:1px solid $ln$;border-radius:99px;box-shadow:$sh$;backdrop-filter:blur(14px)}
~hdrin~{display:flex;align-items:center;gap:8px;height:52px;padding:0 8px 0 16px}
~brand~{display:flex;align-items:center;gap:8px;font-family:$fd$;font-weight:800;font-size:16px;white-space:nowrap}
~brand~ img{width:26px;height:26px}
~nav~{margin-left:auto;overflow-x:auto;scrollbar-width:none;min-width:0}
~nav~ ul{display:flex;gap:2px}
~nav~ a{display:block;padding:7px 14px;border-radius:99px;font-size:13px;white-space:nowrap;color:$mu$}
~nav~ a:hover{color:$tx$}
~nav~ a.~on~{background:$ac$;color:$act$}
~root~{padding-top:74px}
"""
NAV['n6'] = """
~hdr~{position:sticky;top:0;z-index:50;background:$sf$;border-bottom:1px solid $ln$}
~hdrin~{display:flex;align-items:center;gap:12px;height:$hh$}
~brand~{display:flex;align-items:center;gap:9px;font-family:$fd$;font-weight:800;font-size:18px;flex:none}
~brand~ img{width:28px;height:28px}
~nav~{margin-left:auto;overflow-x:auto;scrollbar-width:none;min-width:0}
~nav~ ul{display:flex;gap:2px}
~nav~ a{display:block;padding:6px 12px;font-size:14px;white-space:nowrap;color:$mu$}
~nav~ a.~on~{color:$ac$}
@media(min-width:1080px){
~root~{padding-left:220px}
~hdr~{position:fixed;left:0;top:0;bottom:0;width:220px;border:0;border-right:1px solid $ln$}
~hdrin~{flex-direction:column;align-items:stretch;height:100%;padding:26px 18px;gap:26px}
~brand~{font-size:21px}
~nav~{margin:0;overflow:visible}
~nav~ ul{flex-direction:column;gap:4px}
~nav~ a{padding:11px 14px;border-radius:$rd$;font-size:15px}
~nav~ a:hover,~nav~ a.~on~{background:$sf2$;color:$ac$}
}
"""

HERO = {}
HERO['split'] = """
~hero~{padding:22px 0 8px}
~hero~ ~wrap~{display:grid;gap:18px;align-items:center}
~herotxt~ ~kicker~{display:inline-block;font-size:12px;letter-spacing:.14em;color:$ac$;margin-bottom:8px}
~herotxt~ h1,~herotxt~ h2,~herotxt~ strong{display:block;font-family:$fd$;font-size:30px;line-height:1.2;margin-bottom:10px}
~herotxt~ p{color:$mu$;font-size:14px;margin-bottom:16px}
~hero~ ~fig~{aspect-ratio:16/10;box-shadow:$sh$}
@media(min-width:900px){~hero~{padding:44px 0 16px}~hero~ ~wrap~{grid-template-columns:1fr 1.15fr;gap:40px}~herotxt~ h1,~herotxt~ h2,~herotxt~ strong{font-size:46px}}
"""
HERO['full'] = """
~hero~{position:relative;min-height:62vw;max-height:620px;display:flex;align-items:flex-end;overflow:hidden}
~hero~ ~fig~{position:absolute;inset:0;aspect-ratio:auto;border-radius:0}
~hero~::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,color-mix(in srgb,$bg$ 38%,transparent) 0%,color-mix(in srgb,$bg$ 72%,transparent) 55%,$bg$ 98%)}
~hero~ ~wrap~{position:relative;z-index:2;padding-bottom:26px}
~herotxt~ ~kicker~{display:inline-block;font-size:12px;letter-spacing:.14em;color:$ac$;margin-bottom:6px}
~herotxt~ h1,~herotxt~ h2,~herotxt~ strong{display:block;font-family:$fd$;font-size:30px;line-height:1.2;margin-bottom:8px}
~herotxt~ p{color:$tx$;opacity:.8;font-size:14px;margin-bottom:14px;max-width:560px}
@media(min-width:900px){~hero~{min-height:460px}~herotxt~ h1,~herotxt~ h2,~herotxt~ strong{font-size:52px}~hero~ ~wrap~{padding-bottom:50px}}
"""
HERO['slider'] = """
~hero~{position:relative;height:60vw;min-height:260px;max-height:560px;overflow:hidden;background:$sf2$}
~slide~{position:absolute;inset:0;opacity:0;transition:opacity .9s ease;display:flex;align-items:flex-end}
~slide~.~on~{opacity:1;z-index:2}
~slide~ ~fig~{position:absolute;inset:0;aspect-ratio:auto;border-radius:0}
~slide~::after{content:"";position:absolute;inset:0;background:linear-gradient(0deg,rgba(0,0,0,.78),transparent 62%)}
~herotxt~{position:relative;z-index:3;padding:0 18px 36px;color:#fff;max-width:760px}
~herotxt~ h1,~herotxt~ h2,~herotxt~ strong{display:block;font-family:$fd$;font-size:26px;line-height:1.25;margin-bottom:6px}
~herotxt~ ~kicker~{display:inline-block;font-size:12px;letter-spacing:.14em;color:$ac$;margin-bottom:4px}
~herotxt~ p{font-size:13px;opacity:.85;margin-bottom:10px}
~dots~{position:absolute;right:16px;bottom:14px;z-index:5;display:flex;gap:7px}
~dots~ button{width:9px;height:9px;border-radius:99px;background:rgba(255,255,255,.5);transition:.3s}
~dots~ button.~on~{width:26px;background:$ac$}
@media(min-width:900px){~herotxt~{padding:0 8vw 70px}~herotxt~ h1,~herotxt~ h2,~herotxt~ strong{font-size:44px}}
"""
HERO['searchc'] = """
~hero~{text-align:center;padding:40px 0 22px;background:radial-gradient(600px 240px at 50% 0,$ac$38,transparent),radial-gradient(500px 220px at 90% 100%,$ac2$2e,transparent)}
~hero~ h1,~hero~ h2,~hero~ strong{display:block;font-family:$fd$;font-size:30px;line-height:1.2;margin-bottom:8px}
~hero~ p{color:$mu$;font-size:14px;margin-bottom:18px}
~search~{display:flex;max-width:620px;margin:0 auto 14px;background:$sf$;border:1px solid $ln$;border-radius:99px;padding:5px;box-shadow:$sh$}
~search~ input{flex:1;min-width:0;padding:0 16px;font-size:15px}
~search~ button{padding:9px 24px;border-radius:99px;background:$ac$;color:$act$;font-weight:700}
~hero~ ~tags~ ul{justify-content:center}
@media(min-width:900px){~hero~{padding:70px 0 36px}~hero~ h1,~hero~ h2,~hero~ strong{font-size:48px}}
"""
HERO['searchl'] = """
~hero~{padding:28px 0 12px}
~hero~ ~wrap~{display:grid;gap:20px;border:1px solid $ln$;border-radius:calc($rd$ + 6px);padding:22px;background:linear-gradient(135deg,$sf$,$sf2$);position:relative;overflow:hidden}
~hero~ h1,~hero~ h2,~hero~ strong{display:block;font-family:$fd$;font-size:28px;line-height:1.2;margin-bottom:8px}
~hero~ p{color:$mu$;font-size:14px;margin-bottom:14px}
~search~{display:flex;background:$bg$;border:2px solid $ac$;border-radius:$rd$;margin-bottom:12px}
~search~ input{flex:1;min-width:0;padding:12px 14px}
~search~ button{padding:0 22px;background:$ac$;color:$act$;font-weight:700}
~hero~ ~fig~{display:none;aspect-ratio:4/3}
@media(min-width:900px){~hero~ ~wrap~{grid-template-columns:1.2fr .8fr;padding:40px;align-items:center}~hero~ ~fig~{display:block;transform:rotate(3deg)}~hero~ h1,~hero~ h2,~hero~ strong{font-size:42px}}
"""
HERO['wallg'] = """
~hero~{position:relative;overflow:hidden}
~wall~{display:grid;grid-template-columns:repeat(3,1fr);gap:2px}
~wall~ ~fig~{aspect-ratio:1/1;border-radius:0}
~wall~ ~fig~:nth-child(n+7){display:none}
~hero~::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.35),$bg$)}
~herotxt~{position:absolute;inset:0;z-index:3;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:16px}
~herotxt~ h1,~herotxt~ h2,~herotxt~ strong{font-family:$fd$;font-size:30px;line-height:1.2;color:#fff;text-shadow:0 4px 24px rgba(0,0,0,.6);margin-bottom:10px}
~herotxt~ p{color:#eee;font-size:13px;margin-bottom:14px}
@media(min-width:900px){~wall~{grid-template-columns:repeat(6,1fr)}~wall~ ~fig~:nth-child(n+7){display:block}~wall~ ~fig~{aspect-ratio:3/4}~herotxt~ h1,~herotxt~ h2,~herotxt~ strong{font-size:54px}}
"""
HERO['wallr'] = """
~hero~{padding:18px 0 6px;overflow:hidden}
~wall~{display:flex;gap:10px;overflow-x:auto;scrollbar-width:none;padding:0 14px 6px;scroll-snap-type:x mandatory}
~wall~ ~fig~{flex:none;width:44vw;max-width:230px;scroll-snap-align:start}
~wall~ ~fig~:nth-child(2n){margin-top:22px}
~herotxt~{padding:0 14px 14px;text-align:left}
~herotxt~ h1,~herotxt~ h2,~herotxt~ strong{display:block;font-family:$fd$;font-size:28px;line-height:1.2;margin-bottom:6px}
~herotxt~ p{color:$mu$;font-size:13px}
@media(min-width:900px){~herotxt~{padding:0 max(14px,calc((100vw - $wd$)/2)) 20px}~herotxt~ h1,~herotxt~ h2,~herotxt~ strong{font-size:44px}~wall~{padding-inline:max(14px,calc((100vw - $wd$)/2))}~wall~ ~fig~{width:200px}}
"""
HERO['strip'] = """
~hero~{padding:18px 0 4px}
~hero~ ~wrap~{border-left:4px solid $ac$;padding-left:14px}
~hero~ h1,~hero~ h2,~hero~ strong{display:block;font-family:$fd$;font-size:24px;line-height:1.25;margin-bottom:4px}
~hero~ p{color:$mu$;font-size:13px}
@media(min-width:900px){~hero~{padding:30px 0 6px}~hero~ h1,~hero~ h2,~hero~ strong{font-size:34px}}
"""

CARD = {}
CARD['ovl'] = """
~card~ a{position:relative;display:block;border-radius:$rd$;overflow:hidden}
~card~ ~cap~{position:absolute;left:0;right:0;bottom:0;z-index:2;padding:34px 10px 9px;background:linear-gradient(transparent,rgba(0,0,0,.82));color:#fff;font-size:13.5px}
~card~ ~meta~{position:absolute;left:10px;top:34px;z-index:2;color:#fff;opacity:0;transition:.3s}
~card~:hover ~meta~{opacity:.9}
"""
CARD['blw'] = """
~card~ ~cap~{margin:8px 0 2px}
~card~:hover ~cap~{color:$ac$}
"""
CARD['tlt'] = """
~card~ a{background:$sf$;border:1px solid $ln$;border-radius:$rd$;padding:8px}
~card~ ~cap~{margin-bottom:8px;padding-bottom:7px;border-bottom:1px dashed $ln$}
~card~ ~fig~{border-radius:calc($rd$ - 3px)}
~card~ ~meta~{margin-top:6px}
"""
CARD['sid'] = """
~grid~{grid-template-columns:repeat(1,minmax(0,1fr))}
~card~ a{display:flex;gap:12px;align-items:stretch;background:$sf$;border:1px solid $ln$;border-radius:$rd$;padding:8px}
~card~ ~fig~{flex:none;width:42%;max-width:190px}
~card~ hgroup{display:flex;flex-direction:column;justify-content:center;gap:6px;min-width:0}
~card~ ~cap~{font-size:15px}
@media(min-width:720px){~grid~{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(min-width:1080px){~grid~{grid-template-columns:repeat(3,minmax(0,1fr))}}
"""
CARD['frm'] = """
~card~ a{padding:7px;border:2px solid $tx$;border-radius:$rd$;background:$sf$;box-shadow:4px 4px 0 $ac$;transition:.2s}
~card~ a:hover{transform:translate(-2px,-2px);box-shadow:7px 7px 0 $ac$}
~card~ ~fig~{border-radius:calc($rd$ / 2)}
~card~ ~cap~{margin:8px 2px 2px;text-transform:uppercase;letter-spacing:.02em}
~card~ ~num~{position:absolute;left:0;bottom:0;z-index:2;background:$ac$;color:$act$;padding:0 9px;font-size:15px;line-height:1.7}
~card~ ~meta~{margin-inline:2px}
"""
CARD['min'] = """
~card~ ~fig~{border-radius:0}
~card~ ~cap~{font-weight:500;margin:7px 0 1px;font-size:14px}
~card~ ~cap~{background:linear-gradient($ac$,$ac$) 0 100%/0 2px no-repeat;transition:background-size .35s;display:inline;-webkit-line-clamp:unset}
~card~:hover ~cap~{background-size:100% 2px}
~card~ ~tag~{background:$bg$;color:$tx$;border-radius:0}
"""
CARD['pil'] = """
~card~ a{text-align:center}
~card~ ~fig~{border-radius:99px 99px $rd$ $rd$}
~card~ ~tag~{left:50%;top:auto;bottom:8px;transform:translateX(-50%);white-space:nowrap}
~card~ ~cap~{margin:9px 4px 2px;-webkit-line-clamp:1}
~card~ ~meta~{padding-bottom:2px}
"""
CARD['gls'] = """
~card~ a{background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.16);backdrop-filter:blur(10px);border-radius:calc($rd$ + 4px);padding:6px 6px 10px;box-shadow:0 10px 30px rgba(0,0,0,.18)}
~card~ ~fig~{border-radius:calc($rd$ + 1px)}
~card~ ~cap~{margin:8px 6px 2px}
~card~ ~meta~{margin-inline:6px}
~card~::before{content:"";position:absolute;inset:-1px;border-radius:inherit;background:radial-gradient(160px circle at $mx$ $my$,$ac$55,transparent 60%);opacity:0;transition:.3s;pointer-events:none;z-index:3}
~card~:hover::before{opacity:1}
"""

FOOT = {}
FOOT['f1'] = """
~foot~{margin-top:30px;padding:22px 0 26px;border-top:1px solid $ln$;text-align:center;color:$mu$;font-size:12px}
~foot~ p{margin-top:4px}
"""
FOOT['f2'] = """
~foot~{margin-top:36px;background:$sf$;border-top:1px solid $ln$;padding:30px 0 18px}
~footgrid~{display:grid;grid-template-columns:repeat(2,1fr);gap:20px}
~footgrid~ h2,~footgrid~ h3,~footgrid~ h4,~footgrid~ strong{display:block;font-family:$fd$;font-size:14px;margin-bottom:8px}
~footgrid~ li{margin:4px 0}
~footgrid~ a{font-size:13px;color:$mu$}
~footgrid~ a:hover{color:$ac$}
~foot~ small{display:block;margin-top:22px;padding-top:14px;border-top:1px solid $ln$;color:$mu$;font-size:12px;text-align:center}
@media(min-width:900px){~footgrid~{grid-template-columns:1.6fr 1fr 1fr 1fr}}
"""
FOOT['f3'] = """
~foot~{margin-top:36px;background:$tx$;color:$bg$;padding:30px 0 20px}
~foot~ a{opacity:.75}~foot~ a:hover{opacity:1;color:$ac$}
~footgrid~{display:grid;gap:14px}
~footgrid~ h2,~footgrid~ h3,~footgrid~ h4,~footgrid~ strong{display:block;font-family:$fd$;font-size:24px}
~footgrid~ ul{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:13px}
~foot~ small{display:block;margin-top:18px;opacity:.6;font-size:12px}
@media(min-width:900px){~footgrid~{grid-template-columns:1fr 2fr;align-items:center}}
"""
FOOT['f4'] = """
~foot~{margin-top:30px;padding:16px 0 70px;border-top:1px solid $ln$}
~foot~ ~wrap~{display:flex;flex-wrap:wrap;gap:8px 16px;align-items:center;font-size:12px;color:$mu$}
~foot~ ul{display:flex;flex-wrap:wrap;gap:6px}
~foot~ ul a{display:block;padding:3px 12px;border-radius:99px;background:$sf2$}
~foot~ ul a:hover{background:$ac$;color:$act$}
~foot~ small{margin-left:auto}
"""
FOOT['f5'] = """
~foot~{margin-top:40px;padding:36px 0 22px;background:linear-gradient(135deg,$ac$,$ac2$);color:$act$;text-align:center}
~foot~ h2,~foot~ h3,~foot~ h4,~foot~ strong{display:block;font-family:$fd$;font-size:24px;margin-bottom:6px}
~foot~ p{font-size:13px;opacity:.85;margin-bottom:14px}
~foot~ ul{display:flex;flex-wrap:wrap;justify-content:center;gap:6px 20px;font-size:13px;margin-bottom:16px}
~foot~ small{display:block;opacity:.7;font-size:12px}
"""
FOOT['f6'] = """
~foot~{margin-top:36px;border-top:3px solid $ac$;background:$sf$;padding:22px 0}
~footgrid~{display:grid;gap:18px}
~footgrid~ section:first-child p{color:$mu$;font-size:12px;margin-top:6px}
~footgrid~ h2,~footgrid~ h3,~footgrid~ h4,~footgrid~ strong{display:block;font-family:$fd$;font-size:17px}
~footgrid~ ul{display:grid;grid-template-columns:repeat(3,auto);justify-content:start;gap:4px 22px;font-size:13px;color:$mu$}
~foot~ small{display:block;margin-top:16px;color:$mu$;font-size:11px;line-height:1.7}
@media(min-width:900px){~footgrid~{grid-template-columns:1fr 1fr;gap:60px}}
"""

LAYOUT = {}
LAYOUT['A'] = """
~mas~{columns:2;column-gap:$gap$}
~mas~ ~card~{break-inside:avoid;margin-bottom:$gap$}
~mas~ ~card~:nth-child(3n+1) ~fig~{aspect-ratio:3/4}
~mas~ ~card~:nth-child(3n+2) ~fig~{aspect-ratio:1/1}
~mas~ ~card~:nth-child(3n) ~fig~{aspect-ratio:4/5}
~catside~{margin-top:18px}
~catside~ h2,~catside~ h3,~catside~ strong{display:none}
~catside~ ul{display:flex;gap:8px;overflow-x:auto;scrollbar-width:none}
~catside~ a{display:block;padding:6px 14px;border-radius:99px;background:$sf$;border:1px solid $ln$;white-space:nowrap;font-size:13px}
@media(min-width:720px){~mas~{columns:3}}
@media(min-width:1080px){~mas~{columns:4}
~catside~{position:sticky;top:20px;padding:16px;border:1px solid $ln$;border-radius:$rd$;background:$sf$;margin-top:26px}
~catside~ h2,~catside~ h3,~catside~ strong{display:block;font-family:$fd$;margin-bottom:10px}
~catside~ ul{flex-direction:column;gap:4px;overflow:visible}
~catside~ a{border:0;background:none;border-radius:$rd$;padding:8px 10px}
~catside~ a:hover{background:$sf2$;color:$ac$}}
"""
LAYOUT['B'] = """
~grid~{gap:calc($gap$ - 2px)}
~sec~ + ~sec~{border-top:1px solid $ln$}
"""
LAYOUT['C'] = """
~sec~:nth-of-type(odd) ~sech~{font-size:24px}
~grid~ ~card~:first-child{grid-column:span 2}
@media(min-width:720px){~grid~ ~card~:first-child ~fig~{aspect-ratio:auto;height:100%}}
~rail~{display:flex;gap:$gap$;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;padding-bottom:6px}
~rail~ ~card~{flex:none;width:44%;max-width:240px;scroll-snap-align:start}
"""
LAYOUT['D'] = """
~mag~{display:grid;gap:18px}
~mag~ > article:first-child ~fig~{aspect-ratio:16/9}
~mag~ > article:first-child h3{font-family:$fd$;font-size:26px;line-height:1.25;margin:12px 0 6px}
~mag~ > article:first-child p{color:$mu$;font-size:14px}
~mag~ > ul{display:grid;gap:14px;align-content:start}
~mag~ > ul li{padding-bottom:12px;border-bottom:1px solid $ln$}
~topic~ article{background:none;border:0;border-top:3px double $tx$;border-radius:0;padding-top:10px;overflow:visible}
~topic~ ~fig~{aspect-ratio:16/9;border-radius:$rd$}
~topic~ header{padding:0}
~topic~ h3{font-size:19px;line-height:1.35;margin:8px 0 4px}
~topic~ header p::first-letter{float:left;font-size:2.6em;line-height:.9;padding:3px 7px 0 0;color:$ac$;font-family:$fd$}
~topic~ ul{display:block;padding:8px 0 0;overflow:visible}
~topic~ li{width:auto;max-width:none;border-bottom:1px solid $ln$;padding:5px 0}
~topic~ li img{display:none}
@media(min-width:900px){~mag~{grid-template-columns:1.6fr 1fr;gap:30px}~topic~{gap:26px}}
"""
LAYOUT['E'] = """
~rail~{display:flex;gap:$gap$;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;padding:4px 0 8px;scroll-padding-left:14px}
~rail~ ~card~{flex:none;width:42%;max-width:230px;scroll-snap-align:start;transition:transform .3s}
~rail~ ~card~:hover{transform:scale(1.07);z-index:3}
~sec~{padding:14px 0}
@media(min-width:900px){~rail~ ~card~{width:19%;max-width:260px}}
"""
LAYOUT['F'] = """
~rank~ ~rankrow~ a{padding:10px 12px}
~rank~ ~rankrow~:nth-child(1) a{background:linear-gradient(90deg,$ac$33,$sf$);border-color:$ac$}
~rank~ ~rankrow~:nth-child(-n+3) ~fig~{width:110px}
~rank~ ~cap~{font-size:15px}
@media(min-width:900px){~rank~{grid-template-columns:1fr 1fr;grid-auto-flow:column;grid-template-rows:repeat(5,auto)}}
"""
LAYOUT['G'] = """
~tl~{position:relative;margin-left:8px;padding-left:22px;border-left:2px solid $ln$;display:grid;gap:18px}
~tl~ li{position:relative}
~tl~ li::before{content:"";position:absolute;left:-30px;top:6px;width:14px;height:14px;border-radius:50%;background:$bg$;border:3px solid $ac$}
~tl~ time{display:block;font-family:$fd$;font-size:13px;color:$ac$;margin-bottom:6px}
~tl~ ~card~ a{display:flex;gap:12px}
~tl~ ~fig~{width:42%;max-width:220px;flex:none}
~tl~ hgroup{min-width:0;align-self:center}
@media(min-width:900px){~tl~{margin-left:0;border:0;padding:0;grid-template-columns:1fr 1fr;gap:0 60px;position:relative}
~tl~::before{content:"";position:absolute;left:50%;top:0;bottom:0;width:2px;background:$ln$}
~tl~ li::before{left:auto;right:-67px;top:10px}
~tl~ li:nth-child(even)::before{right:auto;left:-67px}
~tl~ li:nth-child(even){margin-top:50px}
~tl~ li{margin-bottom:24px}}
"""
LAYOUT['H'] = """
~portal~{display:grid;gap:14px}
~portal~ article{background:$sf$;border:1px solid $ln$;border-radius:$rd$;padding:14px}
~portal~ h3{font-family:$fd$;font-size:16px;margin-bottom:8px;display:flex;justify-content:space-between}
~portal~ ul{display:grid;gap:4px;margin-top:10px}
~portal~ li a{font-size:13px;color:$mu$;display:block;padding:2px 0;border-bottom:1px dashed $ln$}
~portal~ li a:hover{color:$ac$}
~portal~ ~fig~{aspect-ratio:16/8}
@media(min-width:720px){~portal~{grid-template-columns:repeat(2,1fr)}}
@media(min-width:1080px){~portal~{grid-template-columns:repeat(3,1fr)}}
"""
LAYOUT['I'] = """
~tiles~{display:grid;grid-template-columns:repeat(2,1fr);gap:$gap$}
~tiles~ a{position:relative;display:block;overflow:hidden;border-radius:$rd$;aspect-ratio:16/10;color:#fff}
~tiles~ img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transition:.5s}
~tiles~ a:hover img{transform:scale(1.1)}
~tiles~ a::after{content:"";position:absolute;inset:0;background:linear-gradient(135deg,rgba(0,0,0,.6),transparent)}
~tiles~ strong{position:absolute;left:12px;bottom:10px;z-index:2;font-family:$fd$;font-size:17px}
~tiles~ small{position:absolute;right:12px;top:10px;z-index:2;font-size:11px;opacity:.85}
@media(min-width:900px){~tiles~{grid-template-columns:repeat(4,1fr)}~tiles~ a:nth-child(1),~tiles~ a:nth-child(6){grid-column:span 2}}
"""
LAYOUT['J'] = """
~wallgrid~{display:grid;grid-template-columns:repeat(3,1fr);gap:2px}
~wallgrid~ ~card~:nth-child(7n+1){grid-column:span 2;grid-row:span 2}
~wallgrid~ ~fig~{border-radius:0;aspect-ratio:auto;height:100%;min-height:33vw}
~wallgrid~ ~card~ a{height:100%}
~wallgrid~ ~card~ a{position:relative;display:block;height:100%}
~wallgrid~ ~cap~{position:absolute;left:0;right:0;bottom:0;z-index:2;padding:22px 8px 6px;background:linear-gradient(transparent,rgba(0,0,0,.8));color:#fff;font-size:12px}
~wallgrid~ ~meta~{display:none}
@media(min-width:900px){~wallgrid~{grid-template-columns:repeat(6,1fr)}~wallgrid~ ~fig~{min-height:17vw}}
"""
LAYOUT['K'] = """
~portal~{display:grid;gap:12px}
~portal~ article{border:1px solid $ln$;border-top:3px solid $ac$;background:$sf$;padding:12px;border-radius:0 0 $rd$ $rd$}
~portal~ h3{font-family:$fd$;font-size:16px;margin-bottom:8px}
~portal~ ul{display:grid;grid-template-columns:1fr 1fr;gap:4px 12px;margin-top:10px}
~portal~ li a{font-size:12.5px;color:$mu$;display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
~portal~ li a:hover{color:$ac$}
~portal~ ~fig~{aspect-ratio:16/7}
@media(min-width:900px){~portal~{grid-template-columns:repeat(4,1fr)}~portal~ ul{grid-template-columns:1fr}}
"""
LAYOUT['L'] = """
~topic~{grid-template-columns:1fr}
~topic~ ~fig~{aspect-ratio:21/9}
~topic~ h3{font-size:20px}
@media(min-width:900px){~topic~ article{display:grid;grid-template-columns:1fr 1.5fr;align-items:center}~topic~ ~fig~{aspect-ratio:auto;height:100%;min-height:200px;grid-row:span 2}~topic~ ul{padding-top:6px}}
~rail~{display:flex;gap:$gap$;overflow-x:auto;scrollbar-width:none}
~rail~ ~card~{flex:none;width:42%;max-width:220px}
"""
LAYOUT['M'] = """
~duo~{display:grid;gap:22px}
~duo~ > section{min-width:0}
~ed~{display:grid;gap:12px}
~ed~ article:first-child ~fig~{aspect-ratio:16/10}
~ed~ article:not(:first-child) a{display:flex;gap:10px;align-items:center}
~ed~ article:not(:first-child) ~fig~{width:96px;flex:none}
@media(min-width:900px){~duo~{grid-template-columns:1fr 1fr;gap:34px}}
"""
LAYOUT['N'] = """
~root~{background:#07080c;color:#e9e9ef}
~feed~{display:grid;gap:14px}
~feed~ ~card~ a{display:grid;grid-template-columns:1fr;gap:10px}
~feed~ ~fig~{aspect-ratio:16/9}
~feed~ ~cap~{font-size:17px}
~chips~.~stick~{position:sticky;top:0;z-index:30;background:linear-gradient(#07080c,#07080ccc);padding:10px 0;margin-inline:-14px;padding-inline:14px}
~rail~{display:flex;gap:$gap$;overflow-x:auto;scrollbar-width:none}
~rail~ ~card~{flex:none;width:42%;max-width:230px}
@media(min-width:720px){~feed~ ~card~ a{grid-template-columns:320px 1fr;align-items:center}}
@media(min-width:1080px){~feed~{grid-template-columns:1fr 1fr}}
"""
LAYOUT['O'] = """
~root~::before,~root~::after{content:"";position:fixed;z-index:-1;border-radius:50%;filter:blur(90px);opacity:.55;pointer-events:none}
~root~::before{width:420px;height:420px;left:-120px;top:-60px;background:$ac$}
~root~::after{width:480px;height:480px;right:-140px;bottom:-80px;background:$ac2$}
~sec~{margin:14px auto;width:min(100% - 20px,$wd$);padding:18px 14px;border-radius:calc($rd$ + 8px);background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.15);backdrop-filter:blur(18px);box-shadow:0 18px 50px rgba(0,0,0,.18)}
@media(min-width:900px){~sec~{padding:26px 28px}}
"""
