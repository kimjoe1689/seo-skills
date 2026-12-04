# -*- coding: utf-8 -*-
"""rich 首页的公共样式与三种首屏样式(令牌同 macro: ~role~ / $var$ / @NAME@)。"""

CSS_COMMON = """
~rsh~{display:flex;align-items:center;justify-content:space-between;gap:12px;margin:0 0 18px}
~rshl~{display:flex;align-items:center;gap:12px;min-width:0}
~rst~{font-family:$fd$;font-size:clamp(19px,2.3vw,25px);line-height:1.25;margin:0;font-weight:800}
~rst~{background:none!important;box-shadow:none!important;border:0!important;padding:0!important;text-decoration:none!important}~rst~:before,~rst~:after{content:none!important;display:none!important}
~rshl~ small{color:$mu$;font-size:13px;white-space:nowrap}
~rbd~{flex:none;display:inline-grid;place-items:center;width:36px;height:36px;border-radius:11px;background:hsl(var(--h) 68% 50%);color:#fff;font-style:normal;font-weight:800;font-size:17px;box-shadow:0 4px 12px hsl(var(--h) 68% 50% / .35)}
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
"""

CSS_HP = """
~rhp~{padding:20px 0 6px}
~rbn~{display:flex;flex-wrap:wrap;gap:18px;align-items:center;justify-content:space-between;padding:clamp(18px,3vw,30px) clamp(18px,3vw,36px);border-radius:@RAD2@px;background:linear-gradient(105deg,$ac$,$ac2$);color:$act$;position:relative;overflow:hidden}
~rbn~:after{content:"";position:absolute;right:-60px;top:-80px;width:320px;height:320px;border-radius:50%;background:rgba(255,255,255,.14)}
~rbnl~{flex:1 1 420px;min-width:0;position:relative;z-index:1}
~rbn~ h1{font-family:$fd$;font-size:clamp(20px,2.6vw,30px);line-height:1.3;margin:0;font-weight:800}
~rbn~ ~rsd~{color:inherit;opacity:.85}
~rbn~ ~rsrch~{position:relative;z-index:1}
~rct~{display:flex;gap:10px;overflow-x:auto;margin:14px 0;padding:12px;background:$sf$;border:1px solid $ln$;border-radius:@RAD2@px;scrollbar-width:none}
~rcti~{flex:none;display:grid;grid-template-columns:auto auto;column-gap:9px;align-items:center;padding:6px 14px 6px 8px;border-radius:14px;color:$tx$;transition:.2s}
~rcti~:hover{background:$sf2$}
~rcti~ i{grid-row:span 2}
~rcti~ b{font-size:14px;line-height:1.2}~rcti~ small{color:$mu$;font-size:11px;font-weight:400}
~rcall~{margin-left:auto;display:flex;border:1px solid $ln$;border-radius:99px;padding:8px 16px;font-size:13px;color:$mu$}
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
"""

CSS_HR = """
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
~rtabs~{display:flex;gap:6px;overflow-x:auto;scrollbar-width:none;border-bottom:1px solid $ln$}
~rtabs~ a{flex:none;padding:12px 20px;font-size:15px;color:$mu$;border-bottom:3px solid transparent;margin-bottom:-1px;transition:.2s}
~rtabs~ a:hover{color:$tx$;border-color:$ac$}
~rtabs~ sup{margin-left:4px;font-size:11px;color:$ac$}
~rstripw~{padding-top:22px}
~rstrip~{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:@GAP@px;list-style:none;margin:0;padding:0}
@media(min-width:760px){~rstrip~{grid-template-columns:repeat(3,minmax(0,1fr))}}@media(min-width:1100px){~rstrip~{grid-template-columns:repeat(6,minmax(0,1fr))}}
"""

CSS_HM = """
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
~rcm~{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin-top:44px}
@media(min-width:900px){~rcm~{grid-template-columns:repeat(5,minmax(0,1fr))}}
~rcm~ a{display:block;padding:16px 18px;border-radius:@RAD2@px;background:$sf$;border:1px solid $ln$;transition:.25s;position:relative;overflow:hidden}
~rcm~ a:hover{transform:translateY(-4px);border-color:$ac$;box-shadow:0 12px 26px rgba(0,0,0,.14)}
~rcm~ em{font-style:normal;font-family:$fd$;font-size:34px;font-weight:900;color:$ac$;opacity:.22;position:absolute;right:12px;top:4px;line-height:1}
~rcm~ b{display:block;font-size:15px;position:relative}~rcm~ small{color:$mu$;font-size:12px}
"""

HERO_CSS = {'P': CSS_HP, 'R': CSS_HR, 'M': CSS_HM}
