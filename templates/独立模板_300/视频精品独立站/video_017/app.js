(function(){"use strict";
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('u_cnmc6');io.unobserve(e.target)}})},{threshold:.08});document.querySelectorAll('.y_s68fze,.k_get4fz,.o_ybgsvle').forEach(function(n){n.classList.add('e_w7u6h');io.observe(n)});
var hd=document.querySelector('.p_5lxoo8');if(hd){addEventListener('scroll',function(){hd.classList.toggle('t_qxavgt',scrollY>24)},{passive:true})}
if(matchMedia('(hover:hover) and (pointer:fine)').matches){document.querySelectorAll('.y_s68fze').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;n.style.transform='perspective(700px) rotateY('+x*8+'deg) rotateX('+(-y*8)+'deg)'});n.addEventListener('pointerleave',function(){n.style.transform=''})})}
})();
