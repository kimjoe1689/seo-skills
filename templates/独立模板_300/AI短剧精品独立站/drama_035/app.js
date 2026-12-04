(function(){"use strict";
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('n_dopnx1');io.unobserve(e.target)}})},{threshold:.08});document.querySelectorAll('.g_v59d3p7,.j_4gm5s2j,.l_7eob1u').forEach(function(n){n.classList.add('o_z7lzpsa');io.observe(n)});
document.querySelectorAll('.g_v59d3p7').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect();n.style.setProperty('--c879',(e.clientX-r.left)+'px');n.style.setProperty('--k172',(e.clientY-r.top)+'px')})});
var pg=document.createElement('p');pg.className='a_wxr4n4';document.body.appendChild(pg);addEventListener('scroll',function(){var h=document.documentElement;pg.style.width=(h.scrollTop/(h.scrollHeight-h.clientHeight||1)*100)+'%'},{passive:true});
})();
