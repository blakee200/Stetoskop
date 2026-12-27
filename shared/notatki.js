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
  var slajdy = mk('a', 'tp-back tp-slajdy', 'Slajdy z prezentacji'); slajdy.hidden = true;
  nav.appendChild(back); nav.appendChild(slajdy); nav.appendChild(cur);
  var foot = mk('nav', 'tp-foot'); foot.setAttribute('aria-label', 'Sąsiednie tematy');
  var prev = mk('a', 'tp-prev'), next = mk('a', 'tp-next'), list = mk('a', 'tp-list', 'Wszystkie tematy'); list.href = '#tematy';
  foot.appendChild(prev); foot.appendChild(list); foot.appendChild(next);
  main.parentNode.insertBefore(pick, main); main.parentNode.insertBefore(nav, main); main.parentNode.appendChild(foot);

  /* temat ma slajdy w przeglądarce (/slajdy/dane.js, pole nt = adres rozdziału) -> link obok „Wszystkie tematy” */
  function linkSlajdy() {
    var adres = location.pathname.replace(/index\.html$/, '') + '#' + state, h = '';
    (window.STK_SLAJDY || []).forEach(function (p) { p.tematy.forEach(function (t) { if (t.nt === adres) h = '/slajdy/#/' + p.id + '/' + t.id; }); });
    slajdy.hidden = !h; if (h) slajdy.href = h;
  }
  var ds = document.createElement('script'); ds.src = '/slajdy/dane.js'; ds.onload = linkSlajdy; document.head.appendChild(ds);

  function owner(el) { for (var e = el; e && e !== main; e = e.parentNode) if (e.parentNode === main) return e; return null; }
  var state = '';
  function setState(s) {
    state = s;
    body.classList.toggle('tp-pick', s === 'pick'); body.classList.toggle('tp-one', s !== 'pick' && s !== 'all'); body.classList.toggle('tp-all', s === 'all');
    var idx = -1;
    info.forEach(function (c, i) { var on = s === 'all' || c.id === s; c.el.classList.toggle('tp-off', !on); if (c.id === s) idx = i; });
    pick.hidden = s !== 'pick'; nav.hidden = s === 'pick'; foot.hidden = s === 'pick' || s === 'all';
    linkSlajdy();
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

/* Wybór tematu w hubie patomorfologii K2 (tryby Pełne i Nowa wersja): zamiast całości lista notatek (06–10, pula),
   wybrana notatka pokazuje się sama. Adresy: #spis / #nw-start = lista, #wszystko-full / #nw-wszystko = całość, #n06 / #nw06 = notatka. */
(function () {
  'use strict';
  if (!document.getElementById('v-full') || !document.getElementById('v-nowa')) return;
  function mk(tag, cls, html) { var e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  var cfgs = [
    { view: 'v-full', main: 'main', cls: 'note', intro: 'spis', pick: 'spis', all: 'wszystko-full' },
    { view: 'v-nowa', main: 'main-nowa', cls: 'nnote', intro: 'nw-start', pick: 'nw-start', all: 'nw-wszystko' }
  ];
  var ctl = [];
  cfgs.forEach(function (c) {
    var main = document.getElementById(c.main), view = document.getElementById(c.view);
    if (!main || !view) return;
    var units = [].filter.call(main.children, function (e) { return e.classList.contains(c.cls) && e.id && e.id !== c.intro; });
    if (units.length < 2) return;
    var info = units.map(function (u) {
      var dt = (u.getAttribute('data-title') || u.id).trim(), m = /^(\d{2})\s+(.*)$/.exec(dt), p = u.querySelector('p');
      return { el: u, id: u.id, num: m ? 'Notatka ' + m[1] : '', title: m ? m[2] : dt, desc: p ? p.textContent.trim() : '' };
    });
    var pick = mk('section', 'tp'); pick.appendChild(mk('h2', '', 'Wybierz temat'));
    pick.appendChild(mk('p', 'tp-lead', 'Otwórz jedną notatkę zamiast całości (' + info.length + ' pozycji). Spis treści z boku też przełącza notatki.'));
    var grid = mk('div', 'tp-grid');
    info.forEach(function (i) {
      var a = mk('a', 'tp-card', (i.num ? '<span class="tp-n">' + esc(i.num) + '</span>' : '<span class="tp-n">Pytania</span>') + '<b>' + esc(i.title) + '</b>' + (i.desc ? '<small>' + esc(i.desc) + '</small>' : ''));
      a.href = '#' + i.id; grid.appendChild(a);
    });
    pick.appendChild(grid);
    var all = mk('a', 'tp-all', 'Pokaż wszystko naraz (jedna długa notatka)'); all.href = '#' + c.all; pick.appendChild(all);
    var nav = mk('nav', 'tp-nav'), back = mk('a', 'tp-back', '← Wszystkie tematy'), cur = mk('span', 'tp-cur');
    back.href = '#' + c.pick; nav.appendChild(back); nav.appendChild(cur);
    var foot = mk('nav', 'tp-foot'), prev = mk('a', 'tp-prev'), next = mk('a', 'tp-next'), list = mk('a', 'tp-list', 'Wszystkie tematy');
    list.href = '#' + c.pick; foot.appendChild(prev); foot.appendChild(list); foot.appendChild(next);
    main.insertBefore(nav, main.firstChild); main.insertBefore(pick, main.firstChild); main.appendChild(foot);
    var o = { c: c, main: main, view: view, units: info, intro: document.getElementById(c.intro), pick: pick, nav: nav, foot: foot, cur: cur, prev: prev, next: next, state: 'pick' };
    ctl.push(o); setState(o, 'pick');
  });
  if (!ctl.length) return;
  function setState(o, s) {
    o.state = s;
    var idx = -1;
    o.units.forEach(function (u, i) { var on = s === 'all' || u.id === s; u.el.classList.toggle('tp-off', !on); if (u.id === s) idx = i; });
    if (o.intro) o.intro.classList.toggle('tp-off', s !== 'pick' && s !== 'all');
    o.pick.hidden = s !== 'pick'; o.nav.hidden = s === 'pick'; o.foot.hidden = s !== 'pick' && s !== 'all' ? false : true;
    o.cur.textContent = s === 'all' ? 'Całość' : (idx >= 0 ? (o.units[idx].num ? o.units[idx].num + ': ' : '') + o.units[idx].title : '');
    if (idx >= 0) {
      var p = o.units[idx - 1], n = o.units[idx + 1];
      o.prev.hidden = !p; o.next.hidden = !n;
      if (p) { o.prev.href = '#' + p.id; o.prev.textContent = '← ' + p.title; }
      if (n) { o.next.href = '#' + n.id; o.next.textContent = n.title + ' →'; }
    }
  }
  function find(el) {
    for (var i = 0; i < ctl.length; i++) if (ctl[i].main.contains(el)) {
      for (var e = el; e && e !== ctl[i].main; e = e.parentNode) if (e.parentNode === ctl[i].main) return { o: ctl[i], top: e };
    }
    return null;
  }
  function reveal(el, push) {
    var f = el && find(el); if (!f) return el;
    var u = f.o.units.filter(function (x) { return x.el === f.top; })[0], s = u ? u.id : (f.top === f.o.intro ? 'pick' : null);
    if (!s || f.o.state === 'all' || f.o.state === s) return el;
    setState(f.o, s);
    if (push) { try { history.pushState(null, '', '#' + (u ? u.id : f.o.c.pick)); } catch (e) {} }
    return el;
  }
  function sync(scroll) {
    var id = ''; try { id = decodeURIComponent(location.hash.slice(1)); } catch (e) {}
    var act = ctl.filter(function (o) { return !o.view.hidden; })[0]; if (!act) return;
    var el = id && document.getElementById(id);
    if (!id || id === act.c.pick) { setState(act, 'pick'); if (scroll) scrollTo({ top: 0, behavior: 'instant' }); return; }
    if (id === act.c.all) { setState(act, 'all'); if (scroll) scrollTo({ top: 0, behavior: 'instant' }); return; }
    var f = el && find(el);
    if (f && f.o === act) {
      reveal(el);
      if (scroll) { if (f.top === el) scrollTo({ top: 0, behavior: 'instant' }); else el.scrollIntoView({ block: 'start', behavior: 'instant' }); }
    }
  }
  window.stkTopic = { reveal: reveal };
  addEventListener('hashchange', function () { sync(true); });
  /* kliknięcie w spis treści (ten sam adres → brak hashchange): pokaż notatkę, potem przewiń */
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('.side a[href^="#"]'); if (!a) return;
    var el = document.getElementById(decodeURIComponent(a.getAttribute('href').slice(1)));
    if (el) { var was = location.hash; reveal(el, true); if (was === a.getAttribute('href')) el.scrollIntoView({ block: 'start', behavior: 'instant' }); }
  });
  sync(true);
})();

/* pasek chowa się przy przewijaniu w dół (telefon/tablet), wraca przy ruchu w górę; zostaje, gdy jest otwarte wyszukiwanie, menu konta lub pole w fokusie */
(function () {
  'use strict';
  var bar = document.querySelector('.nv2 .bar') || document.querySelector('.bar');
  if (!bar || !document.body.classList.contains('nv2')) return;
  var last = window.scrollY, tick = false;
  function sticky() {
    var a = document.activeElement;
    return document.body.classList.contains('so') || (a && bar.contains(a) && /INPUT|TEXTAREA/.test(a.tagName)) ||
      !!document.querySelector('.amenu:not([hidden])');
  }
  function upd() {
    tick = false;
    var y = window.scrollY, d = y - last;
    if (y < 80 || sticky()) bar.classList.remove('gone');
    else if (d > 8) bar.classList.add('gone');
    else if (d < -8) bar.classList.remove('gone');
    if (Math.abs(d) > 8) last = y;
  }
  window.addEventListener('scroll', function () { if (!tick) { tick = true; requestAnimationFrame(upd); } }, { passive: true });
  bar.addEventListener('focusin', function () { bar.classList.remove('gone'); });
})();
