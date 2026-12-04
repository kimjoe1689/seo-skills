(function(){"use strict";
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('o_mpyxqo');io.unobserve(e.target)}})},{threshold:.08});document.querySelectorAll('.j_fl9o9m,.k_baifd0,.s_t5yf6e').forEach(function(n){n.classList.add('k_odso0');io.observe(n)});
var hd=document.querySelector('.v_woga01');if(hd){addEventListener('scroll',function(){hd.classList.toggle('p_uxlxw',scrollY>24)},{passive:true})}
var pg=document.createElement('p');pg.className='k_b00rjdb';document.body.appendChild(pg);addEventListener('scroll',function(){var h=document.documentElement;pg.style.width=(h.scrollTop/(h.scrollHeight-h.clientHeight||1)*100)+'%'},{passive:true});
var cp=document.querySelectorAll('.b_qs6xz');cp.forEach(function(b){b.addEventListener('click',function(){var f=b.getAttribute('data-f');cp.forEach(function(x){x.classList.toggle('y_r891yv',x===b)});document.querySelectorAll('.j_fl9o9m,.k_baifd0').forEach(function(n){var ok=f==='全部'||n.getAttribute('data-cat')===f;n.classList.toggle('t_xsl513x',!ok)})})});
})();
