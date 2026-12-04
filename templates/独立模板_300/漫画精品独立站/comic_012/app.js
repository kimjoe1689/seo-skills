(function(){"use strict";
var pg=document.createElement('p');pg.className='m_fgchw8';document.body.appendChild(pg);addEventListener('scroll',function(){var h=document.documentElement;pg.style.width=(h.scrollTop/(h.scrollHeight-h.clientHeight||1)*100)+'%'},{passive:true});
document.querySelectorAll('.e_jvrabq').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect();n.style.setProperty('--w_mx',(e.clientX-r.left)+'px');n.style.setProperty('--w_my',(e.clientY-r.top)+'px')})});
if(matchMedia('(hover:hover) and (pointer:fine)').matches){document.querySelectorAll('.e_jvrabq').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;n.style.transform='perspective(700px) rotateY('+x*8+'deg) rotateX('+(-y*8)+'deg)'});n.addEventListener('pointerleave',function(){n.style.transform=''})})}
})();
