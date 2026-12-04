(function(){"use strict";
var pg=document.createElement('p');pg.className='m_0v8c20j';document.body.appendChild(pg);addEventListener('scroll',function(){var h=document.documentElement;pg.style.width=(h.scrollTop/(h.scrollHeight-h.clientHeight||1)*100)+'%'},{passive:true});
var hd=document.querySelector('.d_yog5p');if(hd){addEventListener('scroll',function(){hd.classList.toggle('u_3lhyxb6',scrollY>24)},{passive:true})}
var sf=document.querySelector('.h_ral39 input');if(sf){sf.addEventListener('input',function(){var q=sf.value.trim();document.querySelectorAll('.h_j1v0ay2').forEach(function(n){n.classList.toggle('w_djhwd2',!!q&&(n.getAttribute('data-t')||'').indexOf(q)<0)})})}
if(matchMedia('(hover:hover) and (pointer:fine)').matches){document.querySelectorAll('.h_j1v0ay2').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;n.style.transform='perspective(700px) rotateY('+x*8+'deg) rotateX('+(-y*8)+'deg)'});n.addEventListener('pointerleave',function(){n.style.transform=''})})}
var sf=document.querySelector('.h_ral39 input');if(sf){sf.addEventListener('input',function(){var q=sf.value.trim();document.querySelectorAll('.h_j1v0ay2').forEach(function(n){n.classList.toggle('w_djhwd2',!!q&&(n.getAttribute('data-t')||'').indexOf(q)<0)})})}
})();
