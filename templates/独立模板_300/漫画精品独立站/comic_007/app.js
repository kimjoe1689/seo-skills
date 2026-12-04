(function(){"use strict";
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('d_35ryc');io.unobserve(e.target)}})},{threshold:.08});document.querySelectorAll('.l_jgb44h,.h_8po9em,.c_yfuaqa').forEach(function(n){n.classList.add('a_rennr6');io.observe(n)});
var hd=document.querySelector('.d_v5cj2ea');if(hd){addEventListener('scroll',function(){hd.classList.toggle('k_h1z26sv',scrollY>24)},{passive:true})}
document.querySelectorAll('.l_jgb44h').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect();n.style.setProperty('--gd-ba4',(e.clientX-r.left)+'px');n.style.setProperty('--gd-zyv',(e.clientY-r.top)+'px')})});
})();
