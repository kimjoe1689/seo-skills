(function(){"use strict";
var pg=document.createElement('p');pg.className='r_xt7jff';document.body.appendChild(pg);addEventListener('scroll',function(){var h=document.documentElement;pg.style.width=(h.scrollTop/(h.scrollHeight-h.clientHeight||1)*100)+'%'},{passive:true});
var bt=document.querySelector('.n_akl7xdf');if(bt){addEventListener('scroll',function(){bt.classList.toggle('n_v6sgq',scrollY>480)},{passive:true});bt.addEventListener('click',function(){scrollTo({top:0,behavior:'smooth'})})}
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('n_v6sgq');io.unobserve(e.target)}})},{threshold:.08});document.querySelectorAll('.e_uhfwo5k,.g_314x4y,.f_y8r779').forEach(function(n){n.classList.add('z_51cai');io.observe(n)});
})();
