(function(){"use strict";
var pg=document.createElement('p');pg.className='z_8ahdq9';document.body.appendChild(pg);addEventListener('scroll',function(){var h=document.documentElement;pg.style.width=(h.scrollTop/(h.scrollHeight-h.clientHeight||1)*100)+'%'},{passive:true});
var hd=document.querySelector('.x_9nvps');if(hd){addEventListener('scroll',function(){hd.classList.toggle('l_ozd0f',scrollY>24)},{passive:true})}
var cp=document.querySelectorAll('.k_l2a742');cp.forEach(function(b){b.addEventListener('click',function(){var f=b.getAttribute('data-f');cp.forEach(function(x){x.classList.toggle('g_843rjb',x===b)});document.querySelectorAll('.g_n0sl50,.r_8twtlbu').forEach(function(n){var ok=f==='全部'||n.getAttribute('data-cat')===f;n.classList.toggle('m_69k0ho6',!ok)})})});
if(matchMedia('(hover:hover) and (pointer:fine)').matches){document.querySelectorAll('.g_n0sl50').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;n.style.transform='perspective(700px) rotateY('+x*8+'deg) rotateX('+(-y*8)+'deg)'});n.addEventListener('pointerleave',function(){n.style.transform=''})})}
})();
