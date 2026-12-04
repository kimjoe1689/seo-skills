(function(){"use strict";
var pg=document.createElement('p');pg.className='z_pgzfaxp';document.body.appendChild(pg);addEventListener('scroll',function(){var h=document.documentElement;pg.style.width=(h.scrollTop/(h.scrollHeight-h.clientHeight||1)*100)+'%'},{passive:true});
document.querySelectorAll('.f_ubln3a').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect();n.style.setProperty('--u42',(e.clientX-r.left)+'px');n.style.setProperty('--j343',(e.clientY-r.top)+'px')})});
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('e_l6izt6');io.unobserve(e.target)}})},{threshold:.08});document.querySelectorAll('.f_ubln3a,.m_vzdewy,.u_5aebj').forEach(function(n){n.classList.add('w_dvv8tu');io.observe(n)});
var cp=document.querySelectorAll('.z_fwjucb');cp.forEach(function(b){b.addEventListener('click',function(){var f=b.getAttribute('data-f');cp.forEach(function(x){x.classList.toggle('v_lv5o6',x===b)});document.querySelectorAll('.f_ubln3a,.m_vzdewy').forEach(function(n){var ok=f==='全部'||n.getAttribute('data-cat')===f;n.classList.toggle('f_uhm9j',!ok)})})});
})();
