(function(){"use strict";
document.querySelectorAll('.u_3jvgnj').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect();n.style.setProperty('--e_mx',(e.clientX-r.left)+'px');n.style.setProperty('--e_my',(e.clientY-r.top)+'px')})});
var bt=document.querySelector('.i_0qfda86');if(bt){addEventListener('scroll',function(){bt.classList.toggle('w_mzzhh',scrollY>480)},{passive:true});bt.addEventListener('click',function(){scrollTo({top:0,behavior:'smooth'})})}
if(matchMedia('(hover:hover) and (pointer:fine)').matches){document.querySelectorAll('.u_3jvgnj').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;n.style.transform='perspective(700px) rotateY('+x*8+'deg) rotateX('+(-y*8)+'deg)'});n.addEventListener('pointerleave',function(){n.style.transform=''})})}
})();
