(function(){"use strict";
document.querySelectorAll('.e_n86w2l').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect();n.style.setProperty('--b-pgc',(e.clientX-r.left)+'px');n.style.setProperty('--b-apg',(e.clientY-r.top)+'px')})});
var bt=document.querySelector('.u_0cwcl9q');if(bt){addEventListener('scroll',function(){bt.classList.toggle('h_1wcab',scrollY>480)},{passive:true});bt.addEventListener('click',function(){scrollTo({top:0,behavior:'smooth'})})}
var cp=document.querySelectorAll('.g_17k45k');cp.forEach(function(b){b.addEventListener('click',function(){var f=b.getAttribute('data-f');cp.forEach(function(x){x.classList.toggle('p_i4ve3w',x===b)});document.querySelectorAll('.e_n86w2l,.y_onzthho').forEach(function(n){var ok=f==='全部'||n.getAttribute('data-cat')===f;n.classList.toggle('x_kg3vp7y',!ok)})})});
})();
