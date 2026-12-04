(function(){"use strict";
var hd=document.querySelector('.e_g2y48');if(hd){addEventListener('scroll',function(){hd.classList.toggle('h_5tsgx',scrollY>24)},{passive:true})}
var pg=document.createElement('p');pg.className='n_1x87d3';document.body.appendChild(pg);addEventListener('scroll',function(){var h=document.documentElement;pg.style.width=(h.scrollTop/(h.scrollHeight-h.clientHeight||1)*100)+'%'},{passive:true});
if(matchMedia('(hover:hover) and (pointer:fine)').matches){document.querySelectorAll('.w_ri8gdo7').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;n.style.transform='perspective(700px) rotateY('+x*8+'deg) rotateX('+(-y*8)+'deg)'});n.addEventListener('pointerleave',function(){n.style.transform=''})})}
})();
