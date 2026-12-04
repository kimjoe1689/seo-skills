(function(){"use strict";
var sf=document.querySelector('.h_t15sn2 input');if(sf){sf.addEventListener('input',function(){var q=sf.value.trim();document.querySelectorAll('.p_2ppvim').forEach(function(n){n.classList.toggle('o_zyd4sr',!!q&&(n.getAttribute('data-t')||'').indexOf(q)<0)})})}
if(matchMedia('(hover:hover) and (pointer:fine)').matches){document.querySelectorAll('.p_2ppvim').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;n.style.transform='perspective(700px) rotateY('+x*8+'deg) rotateX('+(-y*8)+'deg)'});n.addEventListener('pointerleave',function(){n.style.transform=''})})}
var hd=document.querySelector('.n_4lr9b');if(hd){addEventListener('scroll',function(){hd.classList.toggle('s_m5b3nw9',scrollY>24)},{passive:true})}
var bt=document.querySelector('.v_h8xrh4');if(bt){addEventListener('scroll',function(){bt.classList.toggle('v_zjrn8rr',scrollY>480)},{passive:true});bt.addEventListener('click',function(){scrollTo({top:0,behavior:'smooth'})})}
var sf=document.querySelector('.h_t15sn2 input');if(sf){sf.addEventListener('input',function(){var q=sf.value.trim();document.querySelectorAll('.p_2ppvim').forEach(function(n){n.classList.toggle('o_zyd4sr',!!q&&(n.getAttribute('data-t')||'').indexOf(q)<0)})})}
})();
