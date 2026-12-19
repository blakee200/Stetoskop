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
    if (window.stkTemat) window.stkTemat.reveal(el, true);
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

/* Wybór tematu: na stronach, gdzie #main-nowa składa się z kilku rozdziałów (.chap), zamiast jednej długiej notatki
   pokazujemy listę tematów. Wybrany temat otwiera tylko swój rozdział; „Pokaż wszystko” wraca do pełnej notatki.
   Stan siedzi w adresie (#c-id = temat, #wszystko = całość, brak = lista), więc przycisk Wstecz i linki ze spisu działają. */
(function () {
  'use strict';
  var main = document.getElementById('main-nowa');
  if (!main) return;
  var chaps = [].filter.call(main.children, function (e) { return e.classList.contains('chap') && e.id; });
  if (chaps.length < 2) return;
  var body = document.body, toc = document.getElementById('toc');
  function txt(e, sel) { var n = e.querySelector(sel); return n ? n.textContent.trim() : ''; }
  var info = chaps.map(function (c) {
    return { el: c, id: c.id, num: txt(c, '.chead>span'), title: txt(c, '.chead h2') || c.id, desc: txt(c, '.chead p'), steps: c.querySelectorAll('.step').length };
  });
  function mk(tag, cls, html) { var e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  var pick = mk('section', 'tp'); pick.id = 'tematy';
  pick.appendChild(mk('h2', '', 'Wybierz temat'));
  pick.appendChild(mk('p', 'tp-lead', 'Otwórz jeden temat zamiast całej notatki (' + info.length + ' tematów). Spis treści z boku też przełącza tematy.'));
  var grid = mk('div', 'tp-grid');
  info.forEach(function (c, i) {
    var n = c.steps ? c.steps + (c.steps === 1 ? ' krok' : (c.steps % 10 >= 2 && c.steps % 10 <= 4 && (c.steps % 100 < 10 || c.steps % 100 >= 20) ? ' kroki' : ' kroków')) : '';
    grid.appendChild(mk('a', 'tp-card', '<span class="tp-n">' + esc(c.num || ('Temat ' + (i + 1))) + '</span><b>' + esc(c.title) + '</b>' + (c.desc ? '<small>' + esc(c.desc) + '</small>' : '') + (n ? '<em>' + n + '</em>' : '')));
    grid.lastChild.href = '#' + c.id;
  });
  pick.appendChild(grid);
  var all = mk('a', 'tp-all', 'Pokaż wszystkie tematy naraz (jedna długa notatka)'); all.href = '#wszystko'; pick.appendChild(all);

  var nav = mk('nav', 'tp-nav'); nav.setAttribute('aria-label', 'Temat');
  var back = mk('a', 'tp-back', '← Wszystkie tematy'); back.href = '#tematy';
  var cur = mk('span', 'tp-cur');
  nav.appendChild(back); nav.appendChild(cur);
  var foot = mk('nav', 'tp-foot'); foot.setAttribute('aria-label', 'Sąsiednie tematy');
  var prev = mk('a', 'tp-prev'), next = mk('a', 'tp-next'), list = mk('a', 'tp-list', 'Wszystkie tematy'); list.href = '#tematy';
  foot.appendChild(prev); foot.appendChild(list); foot.appendChild(next);
  main.parentNode.insertBefore(pick, main); main.parentNode.insertBefore(nav, main); main.parentNode.appendChild(foot);

  function owner(el) { for (var e = el; e && e !== main; e = e.parentNode) if (e.parentNode === main) return e; return null; }
  var state = '';
  function setState(s) {
    state = s;
    body.classList.toggle('tp-pick', s === 'pick'); body.classList.toggle('tp-one', s !== 'pick' && s !== 'all'); body.classList.toggle('tp-all', s === 'all');
    var idx = -1;
    info.forEach(function (c, i) { var on = s === 'all' || c.id === s; c.el.classList.toggle('tp-off', !on); if (c.id === s) idx = i; });
    pick.hidden = s !== 'pick'; nav.hidden = s === 'pick'; foot.hidden = s === 'pick' || s === 'all';
    cur.textContent = s === 'all' ? 'Cała notatka' : (idx >= 0 ? (info[idx].num ? info[idx].num + ': ' : '') + info[idx].title : '');
    if (idx >= 0) {
      var p = info[idx - 1], n = info[idx + 1];
      prev.hidden = !p; next.hidden = !n;
      if (p) { prev.href = '#' + p.id; prev.textContent = '← ' + p.title; }
      if (n) { next.href = '#' + n.id; next.textContent = n.title + ' →'; }
    }
    if (toc) [].forEach.call(toc.querySelectorAll('.tc'), function (g) {
      var h = g.querySelector('.tch'), on = s === 'all' || (h && h.getAttribute('href') === '#' + s);
      g.classList.toggle('tp-fold', !on);
    });
    try { sessionStorage.setItem('stk:temat:' + location.pathname, s); } catch (e) {}
  }
  /* pokaż to, co wskazuje element/hash; zwraca element docelowy */
  function reveal(el, push) {
    var o = el && owner(el);
    if (o && o.id && state !== 'all' && state !== o.id) {
      setState(o.id);
      if (push) { try { history.pushState(null, '', '#' + o.id); } catch (e) {} } /* Wstecz wraca do poprzedniego tematu / listy */
    }
    return el;
  }
  function fromHash(scroll) {
    var id = ''; try { id = decodeURIComponent(location.hash.slice(1)); } catch (e) {}
    var el = id && document.getElementById(id);
    if (!id || id === 'tematy') { setState('pick'); if (scroll) scrollTo({ top: 0, behavior: 'instant' }); return; }
    if (id === 'wszystko') { setState('all'); if (scroll) scrollTo({ top: 0, behavior: 'instant' }); return; }
    if (el && owner(el)) {
      reveal(el);
      if (scroll) { if (el.parentNode === main) scrollTo({ top: 0, behavior: 'instant' }); else el.scrollIntoView({ block: 'start', behavior: 'instant' }); }
      return;
    }
    setState('pick');
  }
  window.stkTemat = { reveal: reveal };
  addEventListener('hashchange', function () { fromHash(true); });
  fromHash(true);
})();
