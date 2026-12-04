(function(){"use strict";
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('f_2jpbeyh');io.unobserve(e.target)}})},{threshold:.08});document.querySelectorAll('.s_sh1f3w0,.z_61zhg,.n_pvzx9').forEach(function(n){n.classList.add('y_4w4rwe');io.observe(n)});
var hd=document.querySelector('.o_i5ukmx');if(hd){addEventListener('scroll',function(){hd.classList.toggle('c_722f3',scrollY>24)},{passive:true})}
if(matchMedia('(hover:hover) and (pointer:fine)').matches){document.querySelectorAll('.s_sh1f3w0').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;n.style.transform='perspective(700px) rotateY('+x*8+'deg) rotateX('+(-y*8)+'deg)'});n.addEventListener('pointerleave',function(){n.style.transform=''})})}
})();
