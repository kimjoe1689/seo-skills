(function(){"use strict";
var sf=document.querySelector('.i_nk8kjzo input');if(sf){sf.addEventListener('input',function(){var q=sf.value.trim();document.querySelectorAll('.r_osc751').forEach(function(n){n.classList.toggle('k_iamu0f6',!!q&&(n.getAttribute('data-t')||'').indexOf(q)<0)})})}
var bt=document.querySelector('.v_fe9erb');if(bt){addEventListener('scroll',function(){bt.classList.toggle('t_86khs',scrollY>480)},{passive:true});bt.addEventListener('click',function(){scrollTo({top:0,behavior:'smooth'})})}
var hd=document.querySelector('.q_8065e95');if(hd){addEventListener('scroll',function(){hd.classList.toggle('p_k7xz56',scrollY>24)},{passive:true})}
if(matchMedia('(hover:hover) and (pointer:fine)').matches){document.querySelectorAll('.r_osc751').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;n.style.transform='perspective(700px) rotateY('+x*8+'deg) rotateX('+(-y*8)+'deg)'});n.addEventListener('pointerleave',function(){n.style.transform=''})})}
var sf=document.querySelector('.i_nk8kjzo input');if(sf){sf.addEventListener('input',function(){var q=sf.value.trim();document.querySelectorAll('.r_osc751').forEach(function(n){n.classList.toggle('k_iamu0f6',!!q&&(n.getAttribute('data-t')||'').indexOf(q)<0)})})}
})();
