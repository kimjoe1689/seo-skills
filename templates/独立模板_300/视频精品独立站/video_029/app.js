(function(){"use strict";
var sf=document.querySelector('.c_iqktdn input');if(sf){sf.addEventListener('input',function(){var q=sf.value.trim();document.querySelectorAll('.z_n578za').forEach(function(n){n.classList.toggle('m_fjjcoj',!!q&&(n.getAttribute('data-t')||'').indexOf(q)<0)})})}
document.querySelectorAll('.z_n578za').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect();n.style.setProperty('--x600',(e.clientX-r.left)+'px');n.style.setProperty('--e339',(e.clientY-r.top)+'px')})});
var cp=document.querySelectorAll('.r_wlotu');cp.forEach(function(b){b.addEventListener('click',function(){var f=b.getAttribute('data-f');cp.forEach(function(x){x.classList.toggle('e_o0mtq',x===b)});document.querySelectorAll('.z_n578za,.p_30m7hr').forEach(function(n){var ok=f==='全部'||n.getAttribute('data-cat')===f;n.classList.toggle('m_fjjcoj',!ok)})})});
var pg=document.createElement('p');pg.className='k_a27bp';document.body.appendChild(pg);addEventListener('scroll',function(){var h=document.documentElement;pg.style.width=(h.scrollTop/(h.scrollHeight-h.clientHeight||1)*100)+'%'},{passive:true});
var hd=document.querySelector('.h_f9pkl0');if(hd){addEventListener('scroll',function(){hd.classList.toggle('j_lwygtd',scrollY>24)},{passive:true})}
var sf=document.querySelector('.c_iqktdn input');if(sf){sf.addEventListener('input',function(){var q=sf.value.trim();document.querySelectorAll('.z_n578za').forEach(function(n){n.classList.toggle('m_fjjcoj',!!q&&(n.getAttribute('data-t')||'').indexOf(q)<0)})})}
})();
