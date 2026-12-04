(function(){"use strict";
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('p_jrr4u');io.unobserve(e.target)}})},{threshold:.08});document.querySelectorAll('.l_szy7xr,.p_q27wvhn,.q_xzps4').forEach(function(n){n.classList.add('i_lc1ueb');io.observe(n)});
var bt=document.querySelector('.m_0pl5i');if(bt){addEventListener('scroll',function(){bt.classList.toggle('p_jrr4u',scrollY>480)},{passive:true});bt.addEventListener('click',function(){scrollTo({top:0,behavior:'smooth'})})}
var cp=document.querySelectorAll('.p_u3adix');cp.forEach(function(b){b.addEventListener('click',function(){var f=b.getAttribute('data-f');cp.forEach(function(x){x.classList.toggle('p_h79v9y',x===b)});document.querySelectorAll('.l_szy7xr,.p_q27wvhn').forEach(function(n){var ok=f==='全部'||n.getAttribute('data-cat')===f;n.classList.toggle('r_56ztiw',!ok)})})});
})();
