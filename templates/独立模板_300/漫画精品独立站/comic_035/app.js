(function(){"use strict";
var hd=document.querySelector('.v_ee9ueu');if(hd){addEventListener('scroll',function(){hd.classList.toggle('o_9x4d38',scrollY>24)},{passive:true})}
var cp=document.querySelectorAll('.x_q5906q8');cp.forEach(function(b){b.addEventListener('click',function(){var f=b.getAttribute('data-f');cp.forEach(function(x){x.classList.toggle('h_3kk3l',x===b)});document.querySelectorAll('.c_k3ngtn,.t_x6oeq').forEach(function(n){var ok=f==='全部'||n.getAttribute('data-cat')===f;n.classList.toggle('p_o9wqvo',!ok)})})});
if(matchMedia('(hover:hover) and (pointer:fine)').matches){document.querySelectorAll('.c_k3ngtn').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;n.style.transform='perspective(700px) rotateY('+x*8+'deg) rotateX('+(-y*8)+'deg)'});n.addEventListener('pointerleave',function(){n.style.transform=''})})}
})();
