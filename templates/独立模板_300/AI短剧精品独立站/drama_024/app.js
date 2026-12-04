(function(){"use strict";
var hd=document.querySelector('.z_sehemw');if(hd){addEventListener('scroll',function(){hd.classList.toggle('u_ubcilk',scrollY>24)},{passive:true})}
document.querySelectorAll('.h_ns8p69').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect();n.style.setProperty('--q873',(e.clientX-r.left)+'px');n.style.setProperty('--p323',(e.clientY-r.top)+'px')})});
var pg=document.createElement('p');pg.className='p_j8v5g5';document.body.appendChild(pg);addEventListener('scroll',function(){var h=document.documentElement;pg.style.width=(h.scrollTop/(h.scrollHeight-h.clientHeight||1)*100)+'%'},{passive:true});
if(matchMedia('(hover:hover) and (pointer:fine)').matches){document.querySelectorAll('.h_ns8p69').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;n.style.transform='perspective(700px) rotateY('+x*8+'deg) rotateX('+(-y*8)+'deg)'});n.addEventListener('pointerleave',function(){n.style.transform=''})})}
})();
