(function(){"use strict";
var pg=document.createElement('p');pg.className='c_updfll';document.body.appendChild(pg);addEventListener('scroll',function(){var h=document.documentElement;pg.style.width=(h.scrollTop/(h.scrollHeight-h.clientHeight||1)*100)+'%'},{passive:true});
document.querySelectorAll('.s_eedgg').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect();n.style.setProperty('--j500',(e.clientX-r.left)+'px');n.style.setProperty('--b77',(e.clientY-r.top)+'px')})});
var bt=document.querySelector('.u_pgzj3');if(bt){addEventListener('scroll',function(){bt.classList.toggle('x_depimg5',scrollY>480)},{passive:true});bt.addEventListener('click',function(){scrollTo({top:0,behavior:'smooth'})})}
var cp=document.querySelectorAll('.w_naraez');cp.forEach(function(b){b.addEventListener('click',function(){var f=b.getAttribute('data-f');cp.forEach(function(x){x.classList.toggle('n_mu6tx',x===b)});document.querySelectorAll('.s_eedgg,.f_5m0bl8').forEach(function(n){var ok=f==='全部'||n.getAttribute('data-cat')===f;n.classList.toggle('b_8uhuh',!ok)})})});
})();
