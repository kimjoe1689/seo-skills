(function(){"use strict";
var hd=document.querySelector('.e_pue2n8k');if(hd){addEventListener('scroll',function(){hd.classList.toggle('i_0kwge8',scrollY>24)},{passive:true})}
var cp=document.querySelectorAll('.h_15yule');cp.forEach(function(b){b.addEventListener('click',function(){var f=b.getAttribute('data-f');cp.forEach(function(x){x.classList.toggle('c_j2g563',x===b)});document.querySelectorAll('.w_l4mxb,.l_dhpvb').forEach(function(n){var ok=f==='全部'||n.getAttribute('data-cat')===f;n.classList.toggle('u_1i3a7c',!ok)})})});
if(matchMedia('(hover:hover) and (pointer:fine)').matches){document.querySelectorAll('.w_l4mxb').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;n.style.transform='perspective(700px) rotateY('+x*8+'deg) rotateX('+(-y*8)+'deg)'});n.addEventListener('pointerleave',function(){n.style.transform=''})})}
})();
