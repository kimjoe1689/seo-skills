(function(){"use strict";
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('r_1z7wf0q');io.unobserve(e.target)}})},{threshold:.08});document.querySelectorAll('.l_9p5bt,.u_wgo71nc,.b_5v9jf').forEach(function(n){n.classList.add('x_w2vykq8');io.observe(n)});
var hd=document.querySelector('.k_x1ceml');if(hd){addEventListener('scroll',function(){hd.classList.toggle('b_5qo33m',scrollY>24)},{passive:true})}
var bt=document.querySelector('.l_8y8hef3');if(bt){addEventListener('scroll',function(){bt.classList.toggle('r_1z7wf0q',scrollY>480)},{passive:true});bt.addEventListener('click',function(){scrollTo({top:0,behavior:'smooth'})})}
if(matchMedia('(hover:hover) and (pointer:fine)').matches){document.querySelectorAll('.l_9p5bt').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;n.style.transform='perspective(700px) rotateY('+x*8+'deg) rotateX('+(-y*8)+'deg)'});n.addEventListener('pointerleave',function(){n.style.transform=''})})}
})();
