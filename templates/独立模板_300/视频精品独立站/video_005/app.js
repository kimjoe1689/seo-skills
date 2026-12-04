(function(){"use strict";
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('y_zq6rl');io.unobserve(e.target)}})},{threshold:.08});document.querySelectorAll('.v_n0tw9r,.q_ob4v2l,.q_n49tvsb').forEach(function(n){n.classList.add('a_tbzimb');io.observe(n)});
var hd=document.querySelector('.l_8uzzijr');if(hd){addEventListener('scroll',function(){hd.classList.toggle('k_9u7th6t',scrollY>24)},{passive:true})}
var cp=document.querySelectorAll('.s_9rn09');cp.forEach(function(b){b.addEventListener('click',function(){var f=b.getAttribute('data-f');cp.forEach(function(x){x.classList.toggle('m_dou3u',x===b)});document.querySelectorAll('.v_n0tw9r,.q_ob4v2l').forEach(function(n){var ok=f==='全部'||n.getAttribute('data-cat')===f;n.classList.toggle('d_gn1md4',!ok)})})});
})();
