(function(){"use strict";
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('m_bkufvu');io.unobserve(e.target)}})},{threshold:.08});document.querySelectorAll('.j_3snak,.i_5skaz,.i_y5gg1').forEach(function(n){n.classList.add('l_xsbne0');io.observe(n)});
document.querySelectorAll('.j_3snak').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect();n.style.setProperty('--ezk-3qr',(e.clientX-r.left)+'px');n.style.setProperty('--ezk-0qs',(e.clientY-r.top)+'px')})});
if(matchMedia('(hover:hover) and (pointer:fine)').matches){document.querySelectorAll('.j_3snak').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;n.style.transform='perspective(700px) rotateY('+x*8+'deg) rotateX('+(-y*8)+'deg)'});n.addEventListener('pointerleave',function(){n.style.transform=''})})}
})();
