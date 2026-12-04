(function(){"use strict";
var pg=document.createElement('p');pg.className='c_9ekv8p';document.body.appendChild(pg);addEventListener('scroll',function(){var h=document.documentElement;pg.style.width=(h.scrollTop/(h.scrollHeight-h.clientHeight||1)*100)+'%'},{passive:true});
document.querySelectorAll('.f_dovx1hr').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect();n.style.setProperty('--x-tr9',(e.clientX-r.left)+'px');n.style.setProperty('--x-zuc',(e.clientY-r.top)+'px')})});
var cp=document.querySelectorAll('.g_e0syyp');cp.forEach(function(b){b.addEventListener('click',function(){var f=b.getAttribute('data-f');cp.forEach(function(x){x.classList.toggle('i_5tbfg',x===b)});document.querySelectorAll('.f_dovx1hr,.t_td46cn').forEach(function(n){var ok=f==='全部'||n.getAttribute('data-cat')===f;n.classList.toggle('t_z1wn30',!ok)})})});
})();
