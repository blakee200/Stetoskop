/* Stetoskop – zachowanie notatek „v2”: chowanie spisu treści (zapamiętywane) i pasek postępu czytania.
   Pasek postępu działa na każdej stronie z .bar; chowanie spisu wymaga: <button id="tocbtn">, <aside id="toc" class="side">, <div class="wrap">, <div class="bar"><div class="in">. */
(function () {
  'use strict';
  var KEY = 'stk:notatki:spis';
  /* pasek postępu */
  var bar = document.querySelector('.bar'), pr = document.createElement('div'), tick = false;
  pr.className = 'prog'; bar && bar.appendChild(pr);
  function upd() { tick = false; var h = document.documentElement.scrollHeight - innerHeight; pr.style.width = (h > 0 ? Math.min(100, scrollY / h * 100) : 0) + '%'; }
  addEventListener('scroll', function () { if (!tick) { tick = true; requestAnimationFrame(upd); } }, { passive: true });
  upd();
  var wrap = document.querySelector('.wrap'), toc = document.getElementById('toc'), btn = document.getElementById('tocbtn');
  /* Spis treści: obrazki ładowane leniwie zmieniają wysokość strony podczas przewijania, więc cel „uciekał”.
     Ładujemy obrazki od razu, skaczemy do celu i korygujemy pozycję po każdym doładowaniu obrazka (do ręcznego przewinięcia). */
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('.side a[href^="#"]');
    if (!a || e.defaultPrevented || e.metaKey || e.ctrlKey || e.shiftKey) return;
    var id = decodeURIComponent(a.getAttribute('href').slice(1)), el = id && document.getElementById(id);
    if (!el) return;
    e.preventDefault();
    var imgs = [].slice.call(document.images);
    imgs.forEach(function (im) { if (im.loading === 'lazy') im.loading = 'eager'; });
    function go() { el.scrollIntoView({ block: 'start', behavior: 'instant' }); }
    var stop = false, t;
    function end() { stop = true; clearTimeout(t); imgs.forEach(function (im) { im.removeEventListener('load', go); }); ['wheel', 'touchstart', 'keydown', 'mousedown'].forEach(function (ev) { removeEventListener(ev, end, true); }); }
    function arm() { ['wheel', 'touchstart', 'keydown', 'mousedown'].forEach(function (ev) { addEventListener(ev, end, { capture: true, once: true, passive: true }); }); }
    imgs.forEach(function (im) { if (!im.complete) im.addEventListener('load', go); });
    go();
    try { history.replaceState(null, '', '#' + id); } catch (x) {}
    setTimeout(arm, 50);
    t = setTimeout(end, 4000);
  });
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
})();

/* Active recall: klik w odpowiedź pokazuje, czy była dobra, i wyjaśnienie; „Jeszcze raz” zeruje pytanie */
document.addEventListener('click', function (e) {
  var b = e.target.closest && e.target.closest('.ar button');
  if (!b) return;
  var q = b.closest('.arq');
  if (b.classList.contains('again')) {
    q.querySelectorAll('button.o').forEach(function (x) { x.disabled = false; x.classList.remove('ok', 'bad'); });
    q.querySelector('.are').hidden = true; b.remove(); return;
  }
  if (!b.classList.contains('o') || b.disabled) return;
  q.querySelectorAll('button.o').forEach(function (x) {
    x.disabled = true;
    if (x.dataset.ok === '1') x.classList.add('ok');
  });
  if (b.dataset.ok !== '1') b.classList.add('bad');
  q.querySelector('.are').hidden = false;
  var r = document.createElement('button'); r.type = 'button'; r.className = 'again'; r.textContent = 'Jeszcze raz';
  q.appendChild(r);
});
