(function(){"use strict";
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('v_51c8d');io.unobserve(e.target)}})},{threshold:.08});document.querySelectorAll('.l_xitx30,.h_icm0whx,.k_sonyd').forEach(function(n){n.classList.add('k_2vu3py');io.observe(n)});
var bt=document.querySelector('.j_56r47y');if(bt){addEventListener('scroll',function(){bt.classList.toggle('v_51c8d',scrollY>480)},{passive:true});bt.addEventListener('click',function(){scrollTo({top:0,behavior:'smooth'})})}
if(matchMedia('(hover:hover) and (pointer:fine)').matches){document.querySelectorAll('.l_xitx30').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;n.style.transform='perspective(700px) rotateY('+x*8+'deg) rotateX('+(-y*8)+'deg)'});n.addEventListener('pointerleave',function(){n.style.transform=''})})}
})();
