(function(){"use strict";
var hd=document.querySelector('.r_ciqf0');if(hd){addEventListener('scroll',function(){hd.classList.toggle('m_npckd',scrollY>24)},{passive:true})}
var cp=document.querySelectorAll('.v_1ew5i');cp.forEach(function(b){b.addEventListener('click',function(){var f=b.getAttribute('data-f');cp.forEach(function(x){x.classList.toggle('a_lbhb38',x===b)});document.querySelectorAll('.v_thowa,.b_riju06').forEach(function(n){var ok=f==='全部'||n.getAttribute('data-cat')===f;n.classList.toggle('t_lqahp17',!ok)})})});
if(matchMedia('(hover:hover) and (pointer:fine)').matches){document.querySelectorAll('.v_thowa').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;n.style.transform='perspective(700px) rotateY('+x*8+'deg) rotateX('+(-y*8)+'deg)'});n.addEventListener('pointerleave',function(){n.style.transform=''})})}
})();
