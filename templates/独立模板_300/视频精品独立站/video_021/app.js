(function(){"use strict";
var pg=document.createElement('p');pg.className='n_w0cgsq';document.body.appendChild(pg);addEventListener('scroll',function(){var h=document.documentElement;pg.style.width=(h.scrollTop/(h.scrollHeight-h.clientHeight||1)*100)+'%'},{passive:true});
var hd=document.querySelector('.u_uoksbaj');if(hd){addEventListener('scroll',function(){hd.classList.toggle('w_cbgord',scrollY>24)},{passive:true})}
var bt=document.querySelector('.u_whg5gg');if(bt){addEventListener('scroll',function(){bt.classList.toggle('h_yghux8',scrollY>480)},{passive:true});bt.addEventListener('click',function(){scrollTo({top:0,behavior:'smooth'})})}
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('h_yghux8');io.unobserve(e.target)}})},{threshold:.08});document.querySelectorAll('.t_vdi5o,.d_c2ur3m,.h_wk21u2').forEach(function(n){n.classList.add('s_n5ir5f');io.observe(n)});
})();
