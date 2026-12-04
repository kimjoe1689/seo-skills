(function(){"use strict";
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('s_lvoqin');io.unobserve(e.target)}})},{threshold:.08});document.querySelectorAll('.z_1qhyp,.z_cvxyyn,.v_y5ybiw').forEach(function(n){n.classList.add('m_1dke0kf');io.observe(n)});
var cp=document.querySelectorAll('.n_qk15f');cp.forEach(function(b){b.addEventListener('click',function(){var f=b.getAttribute('data-f');cp.forEach(function(x){x.classList.toggle('a_kd4nxd0',x===b)});document.querySelectorAll('.z_1qhyp,.z_cvxyyn').forEach(function(n){var ok=f==='全部'||n.getAttribute('data-cat')===f;n.classList.toggle('b_ri52p',!ok)})})});
var pg=document.createElement('p');pg.className='j_4sxfo';document.body.appendChild(pg);addEventListener('scroll',function(){var h=document.documentElement;pg.style.width=(h.scrollTop/(h.scrollHeight-h.clientHeight||1)*100)+'%'},{passive:true});
})();
