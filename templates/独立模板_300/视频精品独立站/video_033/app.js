(function(){"use strict";
var pg=document.createElement('p');pg.className='m_4yqlt4';document.body.appendChild(pg);addEventListener('scroll',function(){var h=document.documentElement;pg.style.width=(h.scrollTop/(h.scrollHeight-h.clientHeight||1)*100)+'%'},{passive:true});
var hd=document.querySelector('.q_c93qc');if(hd){addEventListener('scroll',function(){hd.classList.toggle('k_kjmlbk',scrollY>24)},{passive:true})}
var bt=document.querySelector('.h_fu4dmmq');if(bt){addEventListener('scroll',function(){bt.classList.toggle('m_6i17v1x',scrollY>480)},{passive:true});bt.addEventListener('click',function(){scrollTo({top:0,behavior:'smooth'})})}
if(matchMedia('(hover:hover) and (pointer:fine)').matches){document.querySelectorAll('.x_iv0o1e').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;n.style.transform='perspective(700px) rotateY('+x*8+'deg) rotateX('+(-y*8)+'deg)'});n.addEventListener('pointerleave',function(){n.style.transform=''})})}
})();
