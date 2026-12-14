/* Stetoskop – zachowanie notatek „v2”: chowanie spisu treści (zapamiętywane) i pasek postępu czytania.
   Wymaga: <button id="tocbtn">, <aside id="toc" class="side">, <div class="wrap">, <div class="bar"><div class="in">. */
(function () {
  'use strict';
  var KEY = 'stk:notatki:spis';
  var wrap = document.querySelector('.wrap'), toc = document.getElementById('toc'), btn = document.getElementById('tocbtn');
  if (!wrap || !toc || !btn) return;
  var desk = matchMedia('(min-width:901px)');
  function get() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function set(v) { try { localStorage.setItem(KEY, v); } catch (e) {} }
  function render() {
    var open = desk.matches ? !wrap.classList.contains('noside') : toc.classList.contains('open');
    btn.setAttribute('aria-expanded', String(open));
    btn.title = open ? 'Schowaj spis treści' : 'Pokaż spis treści';
    btn.querySelector('span').textContent = open ? 'Schowaj spis' : 'Spis treści';
  }
  btn.innerHTML = '<span></span>';
  if (get() === 'ukryty') wrap.classList.add('noside');
  btn.onclick = function () {
    if (desk.matches) { var h = wrap.classList.toggle('noside'); set(h ? 'ukryty' : 'widoczny'); }
    else toc.classList.toggle('open');
    render();
  };
  toc.addEventListener('click', function (e) { if (!desk.matches && e.target.closest('a')) { toc.classList.remove('open'); render(); } });
  desk.addEventListener('change', function () { toc.classList.remove('open'); render(); });
  render();
  /* pasek postępu */
  var bar = document.querySelector('.bar'), pr = document.createElement('div'), tick = false;
  pr.className = 'prog'; bar && bar.appendChild(pr);
  function upd() { tick = false; var h = document.documentElement.scrollHeight - innerHeight; pr.style.width = (h > 0 ? Math.min(100, scrollY / h * 100) : 0) + '%'; }
  addEventListener('scroll', function () { if (!tick) { tick = true; requestAnimationFrame(upd); } }, { passive: true });
  upd();
})();
