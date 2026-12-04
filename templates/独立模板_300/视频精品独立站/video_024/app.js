(function(){"use strict";
var bt=document.querySelector('.s_pijimj');if(bt){addEventListener('scroll',function(){bt.classList.toggle('o_tisugjd',scrollY>480)},{passive:true});bt.addEventListener('click',function(){scrollTo({top:0,behavior:'smooth'})})}
if(matchMedia('(hover:hover) and (pointer:fine)').matches){document.querySelectorAll('.g_vabd1h').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;n.style.transform='perspective(700px) rotateY('+x*8+'deg) rotateX('+(-y*8)+'deg)'});n.addEventListener('pointerleave',function(){n.style.transform=''})})}
})();
