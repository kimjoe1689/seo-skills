(function(){"use strict";
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('w_428aan3');io.unobserve(e.target)}})},{threshold:.08});document.querySelectorAll('.d_a2y6w4g,.z_s2ijyv,.d_7s8tbj').forEach(function(n){n.classList.add('v_wi9nun8');io.observe(n)});
var hd=document.querySelector('.p_h47ubw5');if(hd){addEventListener('scroll',function(){hd.classList.toggle('c_sct13e',scrollY>24)},{passive:true})}
document.querySelectorAll('.d_a2y6w4g').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect();n.style.setProperty('--mrm77',(e.clientX-r.left)+'px');n.style.setProperty('--mrm54',(e.clientY-r.top)+'px')})});
var cp=document.querySelectorAll('.z_3t6fl9');cp.forEach(function(b){b.addEventListener('click',function(){var f=b.getAttribute('data-f');cp.forEach(function(x){x.classList.toggle('j_0dmoay',x===b)});document.querySelectorAll('.d_a2y6w4g,.z_s2ijyv').forEach(function(n){var ok=f==='全部'||n.getAttribute('data-cat')===f;n.classList.toggle('p_jqg49',!ok)})})});
})();
