(function(){"use strict";
var hd=document.querySelector('.l_pvejdy0');if(hd){addEventListener('scroll',function(){hd.classList.toggle('w_3kx4o',scrollY>24)},{passive:true})}
document.querySelectorAll('.j_z9i5jsa').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect();n.style.setProperty('--ys_mx',(e.clientX-r.left)+'px');n.style.setProperty('--ys_my',(e.clientY-r.top)+'px')})});
var cp=document.querySelectorAll('.c_nrxjk');cp.forEach(function(b){b.addEventListener('click',function(){var f=b.getAttribute('data-f');cp.forEach(function(x){x.classList.toggle('c_nagn2h',x===b)});document.querySelectorAll('.j_z9i5jsa,.e_801q1tn').forEach(function(n){var ok=f==='全部'||n.getAttribute('data-cat')===f;n.classList.toggle('a_65xvxq9',!ok)})})});
})();
