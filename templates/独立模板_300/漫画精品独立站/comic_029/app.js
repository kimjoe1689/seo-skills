(function(){"use strict";
var hd=document.querySelector('.l_zrytnz');if(hd){addEventListener('scroll',function(){hd.classList.toggle('l_dvuzm',scrollY>24)},{passive:true})}
document.querySelectorAll('.w_r0okfu').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect();n.style.setProperty('--u_mx',(e.clientX-r.left)+'px');n.style.setProperty('--u_my',(e.clientY-r.top)+'px')})});
if(matchMedia('(hover:hover) and (pointer:fine)').matches){document.querySelectorAll('.w_r0okfu').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;n.style.transform='perspective(700px) rotateY('+x*8+'deg) rotateX('+(-y*8)+'deg)'});n.addEventListener('pointerleave',function(){n.style.transform=''})})}
})();
