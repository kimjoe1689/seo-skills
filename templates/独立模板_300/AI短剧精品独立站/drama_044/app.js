(function(){"use strict";
if(matchMedia('(hover:hover) and (pointer:fine)').matches){document.querySelectorAll('.j_52tsgi').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;n.style.transform='perspective(700px) rotateY('+x*8+'deg) rotateX('+(-y*8)+'deg)'});n.addEventListener('pointerleave',function(){n.style.transform=''})})}
var sf=document.querySelector('.a_vyvei input');if(sf){sf.addEventListener('input',function(){var q=sf.value.trim();document.querySelectorAll('.j_52tsgi').forEach(function(n){n.classList.toggle('i_rc5a5a',!!q&&(n.getAttribute('data-t')||'').indexOf(q)<0)})})}
var hd=document.querySelector('.k_df20xeo');if(hd){addEventListener('scroll',function(){hd.classList.toggle('g_mxqvgo',scrollY>24)},{passive:true})}
var sf=document.querySelector('.a_vyvei input');if(sf){sf.addEventListener('input',function(){var q=sf.value.trim();document.querySelectorAll('.j_52tsgi').forEach(function(n){n.classList.toggle('i_rc5a5a',!!q&&(n.getAttribute('data-t')||'').indexOf(q)<0)})})}
})();
