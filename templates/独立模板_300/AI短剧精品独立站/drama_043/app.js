(function(){"use strict";
var bt=document.querySelector('.q_e07jw4');if(bt){addEventListener('scroll',function(){bt.classList.toggle('i_a34tn',scrollY>480)},{passive:true});bt.addEventListener('click',function(){scrollTo({top:0,behavior:'smooth'})})}
document.querySelectorAll('.a_62j1e3').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect();n.style.setProperty('--s530',(e.clientX-r.left)+'px');n.style.setProperty('--q921',(e.clientY-r.top)+'px')})});
var cp=document.querySelectorAll('.u_a4h9pai');cp.forEach(function(b){b.addEventListener('click',function(){var f=b.getAttribute('data-f');cp.forEach(function(x){x.classList.toggle('t_841l31',x===b)});document.querySelectorAll('.a_62j1e3,.t_jleowg').forEach(function(n){var ok=f==='全部'||n.getAttribute('data-cat')===f;n.classList.toggle('l_am262',!ok)})})});
})();
