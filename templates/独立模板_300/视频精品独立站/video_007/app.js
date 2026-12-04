(function(){"use strict";
var sf=document.querySelector('.j_3z62jl input');if(sf){sf.addEventListener('input',function(){var q=sf.value.trim();document.querySelectorAll('.d_5goj9l').forEach(function(n){n.classList.toggle('t_3fac05',!!q&&(n.getAttribute('data-t')||'').indexOf(q)<0)})})}
document.querySelectorAll('.d_5goj9l').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect();n.style.setProperty('--rmm36',(e.clientX-r.left)+'px');n.style.setProperty('--rmm58',(e.clientY-r.top)+'px')})});
if(matchMedia('(hover:hover) and (pointer:fine)').matches){document.querySelectorAll('.d_5goj9l').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;n.style.transform='perspective(700px) rotateY('+x*8+'deg) rotateX('+(-y*8)+'deg)'});n.addEventListener('pointerleave',function(){n.style.transform=''})})}
var hd=document.querySelector('.e_0jrxcuq');if(hd){addEventListener('scroll',function(){hd.classList.toggle('u_20b1b',scrollY>24)},{passive:true})}
var sf=document.querySelector('.j_3z62jl input');if(sf){sf.addEventListener('input',function(){var q=sf.value.trim();document.querySelectorAll('.d_5goj9l').forEach(function(n){n.classList.toggle('t_3fac05',!!q&&(n.getAttribute('data-t')||'').indexOf(q)<0)})})}
})();
