(function(){"use strict";
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('i_kxisv3x');io.unobserve(e.target)}})},{threshold:.08});document.querySelectorAll('.j_k14aib,.p_18r5yr,.o_fgf6z').forEach(function(n){n.classList.add('b_zkl16a');io.observe(n)});
if(matchMedia('(hover:hover) and (pointer:fine)').matches){document.querySelectorAll('.j_k14aib').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;n.style.transform='perspective(700px) rotateY('+x*8+'deg) rotateX('+(-y*8)+'deg)'});n.addEventListener('pointerleave',function(){n.style.transform=''})})}
})();
