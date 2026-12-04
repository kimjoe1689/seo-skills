(function(){"use strict";
var pg=document.createElement('p');pg.className='s_b78no1';document.body.appendChild(pg);addEventListener('scroll',function(){var h=document.documentElement;pg.style.width=(h.scrollTop/(h.scrollHeight-h.clientHeight||1)*100)+'%'},{passive:true});
document.querySelectorAll('.g_f54pfu').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect();n.style.setProperty('--gtjm59',(e.clientX-r.left)+'px');n.style.setProperty('--gtjm96',(e.clientY-r.top)+'px')})});
var cp=document.querySelectorAll('.r_wy3cg');cp.forEach(function(b){b.addEventListener('click',function(){var f=b.getAttribute('data-f');cp.forEach(function(x){x.classList.toggle('p_bq3kymw',x===b)});document.querySelectorAll('.g_f54pfu,.t_0tiy6f').forEach(function(n){var ok=f==='全部'||n.getAttribute('data-cat')===f;n.classList.toggle('b_7y39d1c',!ok)})})});
})();
