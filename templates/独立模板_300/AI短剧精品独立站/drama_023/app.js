(function(){"use strict";
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('x_vrz18u');io.unobserve(e.target)}})},{threshold:.08});document.querySelectorAll('.n_rwj1ca,.m_f76pjh,.y_0kb18').forEach(function(n){n.classList.add('m_7h5biy');io.observe(n)});
var hd=document.querySelector('.v_sqqz98w');if(hd){addEventListener('scroll',function(){hd.classList.toggle('b_7gl3b',scrollY>24)},{passive:true})}
var bt=document.querySelector('.q_52niyh');if(bt){addEventListener('scroll',function(){bt.classList.toggle('x_vrz18u',scrollY>480)},{passive:true});bt.addEventListener('click',function(){scrollTo({top:0,behavior:'smooth'})})}
})();
