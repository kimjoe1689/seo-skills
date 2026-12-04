(function(){"use strict";
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('e_xf4xl9e');io.unobserve(e.target)}})},{threshold:.08});document.querySelectorAll('.q_zd3o2j,.g_0nc0pzm,.i_tirs1w').forEach(function(n){n.classList.add('v_3u6j1');io.observe(n)});
var bt=document.querySelector('.f_8zfp59');if(bt){addEventListener('scroll',function(){bt.classList.toggle('e_xf4xl9e',scrollY>480)},{passive:true});bt.addEventListener('click',function(){scrollTo({top:0,behavior:'smooth'})})}
if(matchMedia('(hover:hover) and (pointer:fine)').matches){document.querySelectorAll('.q_zd3o2j').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;n.style.transform='perspective(700px) rotateY('+x*8+'deg) rotateX('+(-y*8)+'deg)'});n.addEventListener('pointerleave',function(){n.style.transform=''})})}
})();
