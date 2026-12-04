(function(){"use strict";
var hd=document.querySelector('.c_zrspn');if(hd){addEventListener('scroll',function(){hd.classList.toggle('e_f6sdi',scrollY>24)},{passive:true})}
var bt=document.querySelector('.k_qe4f4');if(bt){addEventListener('scroll',function(){bt.classList.toggle('r_wu97q',scrollY>480)},{passive:true});bt.addEventListener('click',function(){scrollTo({top:0,behavior:'smooth'})})}
document.querySelectorAll('.p_1aki7').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect();n.style.setProperty('--g803',(e.clientX-r.left)+'px');n.style.setProperty('--y184',(e.clientY-r.top)+'px')})});
})();
