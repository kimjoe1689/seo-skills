(function(){"use strict";
var pg=document.createElement('p');pg.className='g_6u3add';document.body.appendChild(pg);addEventListener('scroll',function(){var h=document.documentElement;pg.style.width=(h.scrollTop/(h.scrollHeight-h.clientHeight||1)*100)+'%'},{passive:true});
document.querySelectorAll('.f_sfrvn1').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect();n.style.setProperty('--t527',(e.clientX-r.left)+'px');n.style.setProperty('--d683',(e.clientY-r.top)+'px')})});
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('o_ddwin16');io.unobserve(e.target)}})},{threshold:.08});document.querySelectorAll('.f_sfrvn1,.a_sva0gtn,.g_hrauwm').forEach(function(n){n.classList.add('u_vgaml4');io.observe(n)});
var cp=document.querySelectorAll('.a_fksp85');cp.forEach(function(b){b.addEventListener('click',function(){var f=b.getAttribute('data-f');cp.forEach(function(x){x.classList.toggle('a_wmw1b',x===b)});document.querySelectorAll('.f_sfrvn1,.a_sva0gtn').forEach(function(n){var ok=f==='全部'||n.getAttribute('data-cat')===f;n.classList.toggle('g_ahrg2ft',!ok)})})});
})();
