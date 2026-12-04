(function(){"use strict";
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('g_cge34w');io.unobserve(e.target)}})},{threshold:.08});document.querySelectorAll('.o_opkhm,.g_yrl6rxh,.p_q5jqac').forEach(function(n){n.classList.add('m_3kfwi');io.observe(n)});
var hd=document.querySelector('.x_0nkct');if(hd){addEventListener('scroll',function(){hd.classList.toggle('t_jv27y',scrollY>24)},{passive:true})}
document.querySelectorAll('.o_opkhm').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect();n.style.setProperty('--f754',(e.clientX-r.left)+'px');n.style.setProperty('--q856',(e.clientY-r.top)+'px')})});
})();
