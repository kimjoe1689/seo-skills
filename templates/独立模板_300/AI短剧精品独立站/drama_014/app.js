(function(){"use strict";
var hd=document.querySelector('.w_0y2zhfr');if(hd){addEventListener('scroll',function(){hd.classList.toggle('k_ehktys5',scrollY>24)},{passive:true})}
if(matchMedia('(hover:hover) and (pointer:fine)').matches){document.querySelectorAll('.w_f4om2u').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;n.style.transform='perspective(700px) rotateY('+x*8+'deg) rotateX('+(-y*8)+'deg)'});n.addEventListener('pointerleave',function(){n.style.transform=''})})}
})();
