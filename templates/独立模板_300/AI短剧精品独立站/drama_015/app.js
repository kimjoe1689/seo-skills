(function(){"use strict";
if(matchMedia('(hover:hover) and (pointer:fine)').matches){document.querySelectorAll('.r_2xb3b').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;n.style.transform='perspective(700px) rotateY('+x*8+'deg) rotateX('+(-y*8)+'deg)'});n.addEventListener('pointerleave',function(){n.style.transform=''})})}
document.querySelectorAll('.r_2xb3b').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect();n.style.setProperty('--u260',(e.clientX-r.left)+'px');n.style.setProperty('--q205',(e.clientY-r.top)+'px')})});
})();
