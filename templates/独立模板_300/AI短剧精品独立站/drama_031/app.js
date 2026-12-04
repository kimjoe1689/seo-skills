(function(){"use strict";
document.querySelectorAll('.a_2zfgqs').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect();n.style.setProperty('--t_mx',(e.clientX-r.left)+'px');n.style.setProperty('--t_my',(e.clientY-r.top)+'px')})});
var cp=document.querySelectorAll('.w_9vsknb');cp.forEach(function(b){b.addEventListener('click',function(){var f=b.getAttribute('data-f');cp.forEach(function(x){x.classList.toggle('d_x7uhvx',x===b)});document.querySelectorAll('.a_2zfgqs,.j_5uhf3sf').forEach(function(n){var ok=f==='全部'||n.getAttribute('data-cat')===f;n.classList.toggle('b_rfnyz',!ok)})})});
})();
