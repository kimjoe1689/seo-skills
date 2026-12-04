(function(){"use strict";
var bt=document.querySelector('.m_qsgh02e');if(bt){addEventListener('scroll',function(){bt.classList.toggle('b_wcfrcui',scrollY>480)},{passive:true});bt.addEventListener('click',function(){scrollTo({top:0,behavior:'smooth'})})}
var pg=document.createElement('p');pg.className='w_6gz6k2';document.body.appendChild(pg);addEventListener('scroll',function(){var h=document.documentElement;pg.style.width=(h.scrollTop/(h.scrollHeight-h.clientHeight||1)*100)+'%'},{passive:true});
if(matchMedia('(hover:hover) and (pointer:fine)').matches){document.querySelectorAll('.e_kh3e6p').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;n.style.transform='perspective(700px) rotateY('+x*8+'deg) rotateX('+(-y*8)+'deg)'});n.addEventListener('pointerleave',function(){n.style.transform=''})})}
})();
