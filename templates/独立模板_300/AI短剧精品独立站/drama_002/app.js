(function(){"use strict";
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('z_eoqnch2');io.unobserve(e.target)}})},{threshold:.08});document.querySelectorAll('.t_1hulu3,.f_d5zfs2,.h_p9615sz').forEach(function(n){n.classList.add('v_4dldwf7');io.observe(n)});
var hd=document.querySelector('.i_n9h7pr');if(hd){addEventListener('scroll',function(){hd.classList.toggle('n_noalg',scrollY>24)},{passive:true})}
document.querySelectorAll('.t_1hulu3').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect();n.style.setProperty('--f89',(e.clientX-r.left)+'px');n.style.setProperty('--g405',(e.clientY-r.top)+'px')})});
})();
