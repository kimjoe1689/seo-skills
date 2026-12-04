(function(){"use strict";
var sf=document.querySelector('.c_72nldr4 input');if(sf){sf.addEventListener('input',function(){var q=sf.value.trim();document.querySelectorAll('.d_78p78e').forEach(function(n){n.classList.toggle('m_ny1mwv',!!q&&(n.getAttribute('data-t')||'').indexOf(q)<0)})})}
var bt=document.querySelector('.f_eqlxvg1');if(bt){addEventListener('scroll',function(){bt.classList.toggle('c_dhiw1',scrollY>480)},{passive:true});bt.addEventListener('click',function(){scrollTo({top:0,behavior:'smooth'})})}
if(matchMedia('(hover:hover) and (pointer:fine)').matches){document.querySelectorAll('.d_78p78e').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;n.style.transform='perspective(700px) rotateY('+x*8+'deg) rotateX('+(-y*8)+'deg)'});n.addEventListener('pointerleave',function(){n.style.transform=''})})}
var sf=document.querySelector('.c_72nldr4 input');if(sf){sf.addEventListener('input',function(){var q=sf.value.trim();document.querySelectorAll('.d_78p78e').forEach(function(n){n.classList.toggle('m_ny1mwv',!!q&&(n.getAttribute('data-t')||'').indexOf(q)<0)})})}
})();
