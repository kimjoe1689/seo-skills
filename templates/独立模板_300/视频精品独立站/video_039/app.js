(function(){"use strict";
var pg=document.createElement('p');pg.className='w_yzhr5';document.body.appendChild(pg);addEventListener('scroll',function(){var h=document.documentElement;pg.style.width=(h.scrollTop/(h.scrollHeight-h.clientHeight||1)*100)+'%'},{passive:true});
var hd=document.querySelector('.u_03zjjg');if(hd){addEventListener('scroll',function(){hd.classList.toggle('b_u5uld',scrollY>24)},{passive:true})}
document.querySelectorAll('.e_qjoa5l').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect();n.style.setProperty('--d-opo',(e.clientX-r.left)+'px');n.style.setProperty('--d-edb',(e.clientY-r.top)+'px')})});
var cp=document.querySelectorAll('.x_28mos');cp.forEach(function(b){b.addEventListener('click',function(){var f=b.getAttribute('data-f');cp.forEach(function(x){x.classList.toggle('x_0jhqvh',x===b)});document.querySelectorAll('.e_qjoa5l,.a_rrzen').forEach(function(n){var ok=f==='全部'||n.getAttribute('data-cat')===f;n.classList.toggle('s_pzka1z',!ok)})})});
})();
