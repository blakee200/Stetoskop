/* Stetoskop – przeglądarka slajdów. Tematy: slajdy/dane.js (generuje zrodla/slajdy/build.py).
   Obrazy w /slajdy/pliki/ wydaje tylko middleware.js po sprawdzeniu sesji, dlatego token konta idzie tu
   w ciasteczku ograniczonym do tej ścieżki (<img> nie wyśle nagłówka).
   Adresy: #/<przedmiot>  lista tematów,  #/<przedmiot>/<temat>[/<prezentacja>/<nr strony w PDF>]  slajd.
   Ostatni slajd każdej prezentacji w temacie: stk:slajdy:poz = { "<przedmiot>/<temat>": [klucz, nr] }. */
(function () {
  'use strict';
  const $ = i => document.getElementById(i);
  const el = (t, c, txt) => { const e = document.createElement(t); if (c) e.className = c; if (txt != null) e.textContent = txt; return e; };
  const S = window.Stetoskop, D = window.STK_SLAJDY;
  const COOKIE = 'stk_slajdy', SCIEZKA = '/slajdy/pliki';
  const src = (k, n) => SCIEZKA + '/' + k + '/' + String(n).padStart(3, '0') + '.webp';
  const ile = x => x.do - x.od + 1;
  const slajdow = n => n + (n === 1 ? ' slajd' : n % 10 >= 2 && n % 10 <= 4 && (n % 100 < 12 || n % 100 > 14) ? ' slajdy' : ' slajdów');
  let p = null, t = null, pr = null, nr = 0; // przedmiot, temat, prezentacja, numer strony w PDF

  function ciastko() {
    const b = '; path=' + SCIEZKA + '; SameSite=Strict' + (location.protocol === 'https:' ? '; Secure' : '');
    document.cookie = COOKIE + '=' + (S.token ? encodeURIComponent(S.token) + '; max-age=2592000' : '; max-age=0') + b;
  }
  const logowanie = () => '/?zaloguj&wroc=' + encodeURIComponent('/slajdy/' + location.hash);
  const poz = () => S.getJSON('slajdy', 'poz', {});

  /* ---- lista tematów ---- */
  function lista() {
    const okr = $('okr').firstElementChild;
    okr.href = '/' + p.id + '/'; okr.textContent = '← ' + p.nazwa;
    $('zal').hidden = !!S.token; $('zal').querySelector('a').href = logowanie();
    const w = $('wyb'); w.textContent = '';
    for (const x of D) { const a = el('a', null, x.nazwa + ' · ' + x.zakres); a.href = '#/' + x.id; if (x === p) a.setAttribute('aria-current', 'true'); w.append(a); }
    const box = $('tem'), zap = poz(); box.textContent = '';
    let dz = null, ul = null;
    for (const x of p.tematy) {
      if (!ul || x.dz !== dz) { dz = x.dz; if (dz) box.append(el('h2', null, dz)); ul = el('ul', 'siatka'); box.append(ul); }
      const li = el('li'), a = el('a'); a.href = '#/' + p.id + '/' + x.id;
      a.append(el('b', null, x.t));
      a.append(el('span', null, slajdow(x.pr.reduce((s, y) => s + ile(y), 0)) + (x.pr.length > 1 ? ' · prezentacje: ' + x.pr.length : '')));
      const z = zap[p.id + '/' + x.id], y = z && x.pr.find(q => q.k === z[0]);
      if (y && z[1] > y.od && z[1] <= y.do) a.append(el('span', 'post', z[1] === y.do ? 'Przejrzane do końca' : 'Ostatnio: slajd ' + (z[1] - y.od + 1) + ' z ' + ile(y)));
      li.append(a); ul.append(li);
    }
    document.title = 'Slajdy: ' + p.nazwa + ' – Stetoskop';
  }

  /* ---- slajd ---- */
  function blad(txt, href, przycisk) {
    const b = $('blad'); b.textContent = ''; b.hidden = !txt; if (!txt) return;
    b.append(el('b', null, txt));
    if (href) { const a = el('a', 'btn', przycisk); a.href = href; b.append(a); }
    else { const x = el('button', 'btn', 'Spróbuj ponownie'); x.type = 'button'; x.onclick = e => { e.stopPropagation(); pokaz(nr); }; b.append(x); }
  }
  async function czemu(url) {
    let s = 0; try { s = (await fetch(url, { cache: 'no-store' })).status; } catch (e) {}
    if (url !== $('img').getAttribute('src')) return;
    if (s === 401) blad('Sesja wygasła. Zaloguj się ponownie, żeby zobaczyć slajdy.', logowanie(), 'Zaloguj się');
    else blad('Nie udało się wczytać slajdu.');
  }
  function pokaz(n) {
    nr = Math.min(pr.do, Math.max(pr.od, n));
    const i = nr - pr.od + 1, m = ile(pr), img = $('img'), url = src(pr.k, nr);
    $('licz').textContent = i + ' / ' + m;
    $('suw').max = m; $('suw').value = i; $('suw').setAttribute('aria-valuetext', 'slajd ' + i + ' z ' + m);
    $('wst').disabled = nr === pr.od; $('dal').disabled = nr === pr.do;
    $('opis').textContent = 'Prezentacja: ' + pr.n + (pr.od > 1 ? ' · slajd ' + nr + ' w całej prezentacji' : '');
    img.alt = t.t + ', slajd ' + i + ' z ' + m;
    for (const b of $('minis').children) { const on = +b.dataset.n === nr; if (on) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current'); }
    const h = '#/' + p.id + '/' + t.id + '/' + pr.k + '/' + nr;
    if (location.hash !== h) history.replaceState(null, '', h);
    if (!S.token) { img.removeAttribute('src'); blad('Slajdy są dostępne po zalogowaniu.', logowanie(), 'Zaloguj się'); return; }
    blad('');
    $('kadr').classList.add('czeka');
    img.removeAttribute('src'); img.src = url;
    const z = poz(), kl = p.id + '/' + t.id;
    if (!z[kl] || z[kl][0] !== pr.k || z[kl][1] !== nr) { z[kl] = [pr.k, nr]; S.set('slajdy', 'poz', JSON.stringify(z)); }
    for (const d of [1, 2, -1]) if (nr + d >= pr.od && nr + d <= pr.do) new Image().src = src(pr.k, nr + d);
  }
  function minis() {
    const b = $('minis'); b.textContent = '';
    if (b.hidden || !S.token) return;
    for (let n = pr.od; n <= pr.do; n++) {
      const x = el('button'), im = el('img'); x.type = 'button'; x.dataset.n = n; x.setAttribute('aria-label', 'Slajd ' + (n - pr.od + 1));
      if (n === nr) x.setAttribute('aria-current', 'true');
      im.loading = 'lazy'; im.alt = ''; im.src = src(pr.k, n);
      x.append(im, el('span', null, n - pr.od + 1));
      x.onclick = () => { pokaz(n); $('scena').scrollIntoView({ block: 'nearest' }); };
      b.append(x);
    }
  }
  function prezentacja(x, n) {
    pr = x;
    for (const b of $('pre').children) b.setAttribute('aria-pressed', String(b.dataset.k === pr.k));
    pokaz(n); minis();
  }
  function temat(k, n) {
    $('tyt').textContent = t.t; document.title = 'Slajdy: ' + t.t + ' – Stetoskop';
    $('wr').href = '#/' + p.id;
    $('nota').hidden = !t.nt; if (t.nt) $('nota').href = t.nt;
    const box = $('pre'); box.textContent = '';
    if (t.pr.length > 1) for (const x of t.pr) {
      const b = el('button', null, x.n + ' (' + ile(x) + ')'); b.type = 'button'; b.dataset.k = x.k;
      b.onclick = () => { if (x !== pr) prezentacja(x, x.od); }; box.append(b);
    }
    const s = $('sas'), i = p.tematy.indexOf(t); s.textContent = '';
    for (const [x, c] of [[p.tematy[i - 1], 'p'], [p.tematy[i + 1], 'n']]) if (x) { const a = el('a', 'wr ' + c, c === 'p' ? '← ' + x.t : x.t + ' →'); a.href = '#/' + p.id + '/' + x.id; s.append(a); }
    const z = poz()[p.id + '/' + t.id] || [], x = t.pr.find(q => q.k === (k || z[0])) || t.pr[0];
    prezentacja(x, k ? n || x.od : (x.k === z[0] && z[1]) || x.od);
  }

  /* ---- pełny ekran ---- */
  const pelny = () => $('scena').classList.contains('full');
  function pelnyUstaw(on) {
    $('scena').classList.toggle('full', on);
    $('pel').setAttribute('aria-pressed', String(on)); $('pel').textContent = on ? 'Zamknij' : 'Pełny ekran';
  }
  function przelaczPelny() {
    const on = !pelny(), s = $('scena'); pelnyUstaw(on);
    if (on && s.requestFullscreen) s.requestFullscreen().catch(() => {});
    if (!on && document.fullscreenElement) document.exitFullscreen().catch(() => {});
  }

  /* ---- adres ---- */
  function trasa() {
    const [a, b, k, n] = location.hash.replace(/^#\/?/, '').split('/');
    p = D.find(x => x.id === a) || D[0];
    t = p.tematy.find(x => x.id === b) || null;
    $('lista').hidden = !!t; $('prz').hidden = !t;
    if (!t && pelny()) przelaczPelny();
    if (t) temat(t.pr.some(x => x.k === k) ? k : '', parseInt(n, 10) || 0); else lista();
    scrollTo({ top: 0, behavior: 'instant' });
  }

  ciastko();
  $('img').addEventListener('load', () => $('kadr').classList.remove('czeka'));
  $('img').addEventListener('error', () => { $('kadr').classList.remove('czeka'); czemu($('img').getAttribute('src')); });
  $('wst').onclick = () => pokaz(nr - 1);
  $('dal').onclick = () => pokaz(nr + 1);
  $('suw').oninput = e => { $('licz').textContent = e.target.value + ' / ' + ile(pr); };
  $('suw').onchange = e => pokaz(pr.od + +e.target.value - 1);
  $('min').onclick = () => { const b = $('minis'); b.hidden = !b.hidden; $('min').setAttribute('aria-pressed', String(!b.hidden)); minis(); };
  $('pel').onclick = przelaczPelny;
  document.addEventListener('fullscreenchange', () => { if (!document.fullscreenElement && pelny()) pelnyUstaw(false); });
  document.addEventListener('keydown', e => {
    if (!t || e.ctrlKey || e.metaKey || e.altKey || e.target.closest('input')) return;
    const naPrzycisku = e.target.closest('button,a');
    if (e.key === 'ArrowRight' || e.key === 'PageDown' || (e.key === ' ' && !naPrzycisku)) pokaz(nr + 1);
    else if (e.key === 'ArrowLeft' || e.key === 'PageUp') pokaz(nr - 1);
    else if (e.key === 'Home') pokaz(pr.od);
    else if (e.key === 'End') pokaz(pr.do);
    else if (e.key === 'f' || e.key === 'F') przelaczPelny();
    else if (e.key === 'Escape' && pelny()) przelaczPelny();
    else return;
    e.preventDefault();
  });
  /* dotyk: przesunięcie w bok; mysz: klik w prawą / lewą część slajdu */
  let x0 = null, y0 = 0, przesuniecie = 0;
  const kadr = $('kadr');
  kadr.addEventListener('touchstart', e => { x0 = e.touches.length === 1 && !(window.visualViewport && visualViewport.scale > 1.05) ? e.touches[0].clientX : null; y0 = e.touches[0].clientY; }, { passive: true });
  kadr.addEventListener('touchmove', e => { if (e.touches.length > 1) x0 = null; }, { passive: true });
  kadr.addEventListener('touchend', e => {
    if (x0 === null) return;
    const c = e.changedTouches[0], dx = c.clientX - x0, dy = c.clientY - y0; x0 = null;
    if (Math.abs(dx) > 40 && Math.abs(dx) > 1.5 * Math.abs(dy)) { przesuniecie = Date.now(); pokaz(nr + (dx < 0 ? 1 : -1)); }
  });
  kadr.addEventListener('click', e => {
    if (e.target.closest('.blad') || Date.now() - przesuniecie < 500) return;
    const r = kadr.getBoundingClientRect(); pokaz(nr + (e.clientX - r.left < r.width / 3 ? -1 : 1));
  });
  /* ---- pad (kabel i Bluetooth) ----
     Domyślnie: A, RB, RT, krzyżak lub lewa gałka w prawo = następny; B, LB, LT, krzyżak lub gałka w lewo = poprzedni.
     Przez Bluetooth (zwłaszcza na Macu) przeglądarka często nie zna układu pada (mapping ''), numery są wtedy surowe z HID:
     - Xbox i 8BitDo: 0/1 = A/B, 6/7 = LB/RB, spusty na osiach 3 i 4 (w spoczynku -1), krzyżak na osi 9;
     - Switch, PlayStation i większość innych: 4/5 = L/R, 6/7 = ZL/ZR, krzyżak na osi 9.
     Dla pozostałych jest „Ustaw przyciski”; wybór zostaje w tej przeglądarce (pad-uklad), bo numery zależą od przeglądarki. */
  const UKLAD = 'pad-uklad';
  const wcisniete = {}; // numer pada -> kierunek trzymany w poprzedniej klatce (1, -1, 0), żeby jedno naciśnięcie = jeden slajd
  const srodek = {};    // numer pada -> lewa gałka była już w środku (oś, która w spoczynku stoi na końcu, to nie gałka)
  let petla = 0, pokazany = '', nauka = null; // nauka = { krok: 'n' | 'p', i: numer pada, baza: {numer pada: stan}, n }
  let uklady = {}; try { uklady = JSON.parse(localStorage.getItem(UKLAD)) || {}; } catch (e) {}

  function pady() { try { return Array.from(navigator.getGamepads()).filter(g => g && g.connected); } catch (e) { return []; } }
  const wcis = (g, i) => !!g.buttons[i] && (g.buttons[i].pressed || g.buttons[i].value > 0.5);
  const nazwaPada = g => g.id.replace(/\s*\(.*$/, '').replace(/^[0-9a-f]{1,4}-[0-9a-f]{1,4}-/i, '').replace(/( Extended)? Gamepad$/, '').trim() || 'bez nazwy';

  function kierunek(g, byl) {
    const w = uklady[g.id], prog = byl ? 0.3 : 0.6; // niższy próg puszczenia: drżąca gałka nie przeskakuje dwa razy
    if (w) return wybrany(g, w.n, prog) ? 1 : wybrany(g, w.p, prog) ? -1 : 0;
    const jest = l => l.some(i => wcis(g, i)), x = g.axes[0] || 0;
    if (Math.abs(x) < 0.3) srodek[g.index] = true;
    let n = srodek[g.index] && x > prog, p = srodek[g.index] && x < -prog;
    if (g.mapping === 'standard') { n = n || jest([0, 5, 7, 15]); p = p || jest([1, 4, 6, 14]); }
    else {
      const bitdo = /8bitdo|2dc8/i.test(g.id), xbox = bitdo || /xbox|045e/i.test(g.id), krz = g.axes[9];
      n = n || jest(xbox ? [0, 7] : [0, 5, 7]) || Math.abs(krz + 3 / 7) < 0.1;
      p = p || jest(xbox ? [1, 6] : [1, 4, 6]) || Math.abs(krz - 5 / 7) < 0.1;
      if (xbox && g.axes.length > 9) { n = n || g.axes[bitdo ? 3 : 4] > prog; p = p || g.axes[bitdo ? 4 : 3] > prog; }
    }
    return n ? 1 : p ? -1 : 0;
  }
  /* wybór użytkownika: { b: numer przycisku } albo { o: oś, r: położenie spoczynkowe, v: położenie po naciśnięciu } */
  function wybrany(g, c, prog) {
    if (c.b != null) return wcis(g, c.b);
    const x = g.axes[c.o];
    if (c.o === 9) return Math.abs(x - c.v) < 0.1; // krzyżak: każdy kierunek to inna wartość tej samej osi
    return (x - c.r) * Math.sign(c.v - c.r) > prog;
  }

  const stan = g => ({ b: g.buttons.map((_, i) => wcis(g, i)), o: Array.from(g.axes) });
  function ucz(g) {
    if (nauka.i != null && nauka.i !== g.index) return;
    const s = stan(g), baza = nauka.baza[g.index];
    if (!baza) { if (!s.b.includes(true)) nauka.baza[g.index] = s; return; } // czekaj, aż wszystko będzie puszczone
    let c = null, i = s.b.findIndex((x, k) => x && !baza.b[k]);
    if (i >= 0) c = { b: i };
    else if ((i = s.o.findIndex((x, k) => Math.abs(x - baza.o[k]) > 0.5)) >= 0) c = { o: i, r: baza.o[i], v: s.o[i] };
    if (!c) { nauka.wolne = true; return; }
    if (!nauka.wolne) return; // nadal trzymany przycisk z poprzedniego kroku
    if (nauka.krok === 'n') { nauka = { krok: 'p', i: g.index, baza: { [g.index]: baza }, n: c }; }
    else {
      if (c.b != null ? c.b === nauka.n.b : c.o === nauka.n.o && Math.abs(c.v - nauka.n.v) < 0.3) return; // ten sam co „następny”
      uklady[g.id] = { n: nauka.n, p: c }; zapiszUklady(); nauka = null; wcisniete[g.index] = -1;
    }
    opisPada(g);
  }
  function zapiszUklady() { try { localStorage.setItem(UKLAD, JSON.stringify(uklady)); } catch (e) {} }
  function opisPada(g) {
    pokazany = g ? g.id : ''; $('pady').hidden = !g; if (!g) return;
    $('padt').textContent = !nauka ? 'Pad: ' + nazwaPada(g) + (uklady[g.id] ? ' (własne przyciski)' : '')
      : nauka.krok === 'n' ? 'Naciśnij na padzie przycisk do następnego slajdu.' : 'Teraz naciśnij przycisk do poprzedniego slajdu.';
    $('padu').textContent = nauka ? 'Anuluj' : 'Ustaw przyciski';
    $('padd').hidden = !!nauka || !uklady[g.id];
  }
  const ostatniPad = () => pady().find(g => g.id === pokazany) || pady()[0];
  $('padu').onclick = () => { nauka = nauka ? null : { krok: 'n', i: null, baza: {}, wolne: true }; opisPada(ostatniPad()); };
  $('padd').onclick = () => { const g = ostatniPad(); if (g) { delete uklady[g.id]; zapiszUklady(); } opisPada(g); };

  function pad() {
    const l = pady();
    if (!l.length) { petla = 0; nauka = null; opisPada(null); return; }
    if (!l.some(g => g.id === pokazany)) opisPada(l[0]);
    for (const g of l) {
      if (nauka) { ucz(g); continue; }
      const byl = wcisniete[g.index] || 0, k = wcisniete[g.index] = kierunek(g, byl);
      if (!k || byl) continue;
      if (g.id !== pokazany) opisPada(g);
      if (t && nr + k >= pr.od && nr + k <= pr.do) pokaz(nr + k);
    }
    petla = requestAnimationFrame(pad);
  }
  const padStart = () => { if (!petla) petla = requestAnimationFrame(pad); };
  addEventListener('gamepadconnected', padStart);
  addEventListener('gamepaddisconnected', e => { delete wcisniete[e.gamepad.index]; delete srodek[e.gamepad.index]; });
  /* zdarzenie bywa zgubione albo przychodzi, zanim pad jest na liście (Bluetooth, powrót z uśpienia), więc też sprawdzaj */
  setInterval(() => { if (!petla && !document.hidden && pady().length) padStart(); }, 400);
  addEventListener('hashchange', trasa);
  S.on(ev => { if (ev.type === 'auth') { ciastko(); trasa(); } else if (ev.type === 'sync' && ev.synced && !t) lista(); });
  trasa();
  if (S.token) S.pull().catch(() => {});
})();
