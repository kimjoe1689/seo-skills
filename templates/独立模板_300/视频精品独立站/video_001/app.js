(function(){"use strict";
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('a_j724t2');io.unobserve(e.target)}})},{threshold:.08});document.querySelectorAll('.m_06ehqk,.g_tbjgl9,.v_ov6p884').forEach(function(n){n.classList.add('h_14te4');io.observe(n)});
document.querySelectorAll('.m_06ehqk').forEach(function(n){n.addEventListener('pointermove',function(e){var r=n.getBoundingClientRect();n.style.setProperty('--w847',(e.clientX-r.left)+'px');n.style.setProperty('--t440',(e.clientY-r.top)+'px')})});
})();
