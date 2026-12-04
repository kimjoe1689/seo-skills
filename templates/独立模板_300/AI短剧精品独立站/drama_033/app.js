(function(){"use strict";
var bt=document.querySelector('.u_hys2qh');if(bt){addEventListener('scroll',function(){bt.classList.toggle('d_ebl5u1',scrollY>480)},{passive:true});bt.addEventListener('click',function(){scrollTo({top:0,behavior:'smooth'})})}
var hd=document.querySelector('.g_r9nrmvb');if(hd){addEventListener('scroll',function(){hd.classList.toggle('f_hy1f9n',scrollY>24)},{passive:true})}
var cp=document.querySelectorAll('.u_gvby5');cp.forEach(function(b){b.addEventListener('click',function(){var f=b.getAttribute('data-f');cp.forEach(function(x){x.classList.toggle('j_ufsgnn',x===b)});document.querySelectorAll('.z_bgx6p,.n_dt54sw').forEach(function(n){var ok=f==='全部'||n.getAttribute('data-cat')===f;n.classList.toggle('j_4s5z7h',!ok)})})});
if(matchMedia('(hover:hover) and (pointer:fine)').matches){document.querySelectorAll('.z_bgx6p').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;n.style.transform='perspective(700px) rotateY('+x*8+'deg) rotateX('+(-y*8)+'deg)'});n.addEventListener('pointerleave',function(){n.style.transform=''})})}
})();
