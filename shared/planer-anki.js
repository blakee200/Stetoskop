/* Stetoskop – fiszki z Anki w planerze. Dane wysyła dodatek do Anki (zrodla/anki/) do klucza konta „anki:stan”; strona tylko je czyta
   (ODCZYT w konto.js). Format, liczony w zrodla/anki/stetoskop_planer/rdzen.py:
     { kiedy: ms, d: 'dzień według Anki', wer, pow: [powtórki zostało, zrobione], powt: [[przedmiot, [[temat, ile zostało]]]] (od 1.2),
       dop: dzisiejsze dopasowanie planu { d, zm: [[id, z dnia, na dzień, dawna kolejność]], min, cap: minuty zadań i miejsca dziś, brak: [przedmioty] } (od 1.3),
       dni: { 'RRRR-MM-DD': [nowe, powtórki, sekundy, powtórki dobrze za pierwszym razem, wszystkie powtórki] },
       prz: { przedmiot: [fiszek w planie, nowe, utrwalone (odstęp od 21 dni)] },
       zad: { id zadania: { t: razem, n: nowe, u: w nauce, tal: [talie], pw: 0 = niepewne dopasowanie, k: [[treść, 0 nowa | 1 w nauce | 2 poznana]] } } } */
(function () {
  'use strict';
  const S = window.Stetoskop, P = window.StkPlan, WERSJA = '1.10', PLIK = '/planer/stetoskop.ankiaddon';
  const el = (t, c, txt) => { const e = document.createElement(t); if (c) e.className = c; if (txt != null) e.textContent = txt; return e; };
  const ODM = (n, a, b, c) => n === 1 ? a : n % 10 >= 2 && n % 10 <= 4 && (n % 100 < 12 || n % 100 > 14) ? b : c;
  let tekst = null, dane = null;
  function stan() {
    const t = S.token ? S.odczyt('anki:stan') : null;
    if (t !== tekst) { tekst = t; try { dane = JSON.parse(t || 'null'); } catch (e) { dane = null; } if (!dane || typeof dane !== 'object' || !dane.zad) dane = null; }
    return dane;
  }
  const otwarte = new Set(); // rozwinięte listy fiszek przetrwają przerysowanie po synchronizacji
  const pasek = (ile, z, opis) => { const p = el('div', 'pas'), i = el('i'); i.style.width = (z ? ile / z * 100 : 0) + '%'; p.setAttribute('role', 'img'); p.setAttribute('aria-label', opis); p.append(i); return p; };
  const STAT = ['nowa', 'w nauce', 'poznana'];

  /* z czego są dzisiejsze powtórki: przedmiot (suma) → tematy */
  function podzial(a, klucz) {
    if (!a.powt || !a.powt.length) return null;
    const d = el('details', 'zpo'); d.open = otwarte.has(klucz);
    d.append(el('summary', null, 'Z czego powtórki'));
    for (const [p, tem] of a.powt) {
      const g = el('div', 'zpp'), u = el('ul'); g.append(el('b', null, p), el('b', null, tem.reduce((s, t) => s + t[1], 0)));
      for (const [t, n] of tem) { const li = el('li'); li.append(el('span', null, t), el('span', null, n)); u.append(li); }
      d.append(g, u);
    }
    d.ontoggle = () => { if (d.open) otwarte.add(klucz); else otwarte.delete(klucz); };
    return d;
  }

  /* dopisek pod zadaniem planera; null, gdy zadanie nie ma nic wspólnego z Anki albo dodatek nie jest połączony */
  function przy(w) {
    const a = stan(); if (!a) return null;
    if (/^powt[oó]rki\b.*\banki\b/i.test(w.t || '')) {
      if (w.d !== a.d || !a.pow) return null;
      const [zo, zr] = a.pow, b = el('div', 'za');
      b.append(el('span', 'zi', !zo && !zr ? 'Anki: dziś nie ma powtórek' : zo ? 'Anki: zostało ' + zo + ', zrobione ' + zr : 'Anki: ✓ wszystkie powtórki zrobione (' + zr + ')'));
      if (zo + zr) b.append(pasek(zr, zo + zr, 'Zrobione ' + zr + ' z ' + (zo + zr)));
      const pd = podzial(a, 'powt:' + w.id); if (pd) b.append(pd);
      return b;
    }
    const s = a.zad[w.id]; if (!s) return null;
    const b = el('div', 'za');
    if (!s.t) { b.append(el('span', 'zi', 'Nie znalazłem talii w Anki. Wskaż ją w Anki: Stetoskop → Dopasowanie talii.')); return b; }
    const pozn = s.t - s.n - s.u;
    b.append(el('span', 'zi', 'Anki: ' + (pozn === s.t ? '✓ poznane wszystkie ' + s.t : 'poznane ' + pozn + ' z ' + s.t + (s.u ? ', w nauce ' + s.u : '')) + (s.pw === 0 ? ' (sprawdź talię: ' + s.tal.join(', ') + ')' : '')));
    b.append(pasek(pozn, s.t, 'Poznane ' + pozn + ' z ' + s.t));
    if (s.k && s.k.length) {
      const d = el('details'), o = el('ol', 'zk'); d.open = otwarte.has(w.id);
      d.append(el('summary', null, 'Pokaż ' + s.k.length + ' ' + ODM(s.k.length, 'fiszkę', 'fiszki', 'fiszek')), o);
      const wypelnij = () => { if (!o.children.length) for (const [t, st] of s.k) { const li = el('li', 's' + st); li.append(el('span', 'zs', STAT[st]), el('span', null, t)); o.append(li); } };
      if (d.open) wypelnij();
      d.ontoggle = () => { if (d.open) { otwarte.add(w.id); wypelnij(); } else otwarte.delete(w.id); };
      b.append(d);
    }
    return b;
  }

  /* co dodatek dziś przesunął w planie (dopasowanie.py); znika po cofnięciu. null, gdy nic */
  function zmiany() {
    const a = stan(), dzis = P.ymd(new Date()), Z = window.StkPlaner; if (!a || !a.dop || a.dop.d !== dzis) return null;
    const m = {}; for (const w of Z.list(() => true)) m[w.id] = w;
    const zm = a.dop.zm.filter(([id, , na]) => m[id] && m[id].d === na && !m[id].x); if (!zm.length) return null;
    const d = el('details', 'note zal'), grupa = (t, l, opis) => { if (!l.length) return; const u = el('ul', 'zmi'); for (const x of l) u.append(el('li', null, m[x[0]].t + opis(x))); d.append(el('b', null, t), u); };
    const dzien = x => P.fmt(P.parse(x));
    d.open = otwarte.has('dop'); d.ontoggle = () => { if (d.open) otwarte.add('dop'); else otwarte.delete('dop'); };
    d.append(el('summary', null, 'Plan dopasowany do Anki: ' + zm.length + ' ' + ODM(zm.length, 'przesunięte zadanie', 'przesunięte zadania', 'przesuniętych zadań')));
    grupa('Zaległe', zm.filter(x => x[1] < dzis), x => x[2] === dzis ? ', na dziś' : ', na ' + dzien(x[2]));
    grupa('Przesunięte, żeby wszystko się zmieściło', zm.filter(x => x[1] >= dzis), x => ', z ' + dzien(x[1]) + ' na ' + dzien(x[2]));
    if (a.dop.brak && a.dop.brak.length) d.append(el('p', null, 'Nie wszystko zmieści się przed terminem: ' + a.dop.brak.join(', ') + '.'));
    const b = el('button', 'btn sm', 'Cofnij przesunięcia'); b.type = 'button';
    b.onclick = () => { const ch = {}; for (const [id, z, , o] of zm) ch[id] = { d: z, o }; Z.change(ch); };
    d.append(b); return d;
  }

  /* karta „Anki” w planerze: podsumowanie dnia i postęp w przedmiotach, a bez połączenia instrukcja */
  function panel(box) {
    const a = stan(), bylo = box.querySelector('.zhi'), rozw = bylo && bylo.open; box.textContent = '';
    const pobierz = () => { const l = el('a', 'btn sm', 'Pobierz dodatek'); l.href = PLIK; l.setAttribute('download', ''); return l; };
    if (!a) {
      box.append(el('p', 'muted', 'Połącz planer z Anki na komputerze. Przy zadaniach „Fiszki: …” zobaczysz konkretne fiszki na dany dzień i ile już umiesz.'));
      const o = el('ol', 'zak');
      for (const t of ['Pobierz dodatek i otwórz plik, gdy Anki jest włączone.', 'Uruchom Anki ponownie.', 'Kliknij „Stetoskop” na górze okna Anki i zaloguj się swoim kontem ze strony. Nowe wersje dodatek pobiera potem sam.']) o.append(el('li', null, t));
      box.append(o, pobierz()); return;
    }
    const kiedy = new Date(a.kiedy), godz = kiedy.toTimeString().slice(0, 5), dz = P.ymd(kiedy), dzis = P.ymd(new Date());
    const n = a.dni[a.d] || [0, 0, 0, 0, 0], l = el('div', 'zal1');
    const pole = (x, op) => { const d = el('div'); d.append(el('b', null, x), el('span', null, op)); l.append(d); };
    pole(n[0], ODM(n[0], 'nowa', 'nowe', 'nowych')); pole(n[1], ODM(n[1], 'powtórka', 'powtórki', 'powtórek')); pole(Math.round(n[2] / 60), 'min nauki'); if (n[4]) pole(Math.round(n[3] / n[4] * 100) + '%', 'dobrze');
    box.append(el('p', 'muted', (a.d === dzis ? 'Dziś' : P.fmt(P.parse(a.d))) + ', stan z ' + (dz === dzis ? '' : P.fmt(kiedy) + ', ') + godz), l);
    const pd = podzial(a, 'powt:panel'); if (pd) box.append(pd);
    for (const p in a.prz) {
      const [t, nw] = a.prz[p], r = el('div', 'zpr'), g = el('div'); g.append(el('b', null, p), el('span', null, (t - nw) + ' z ' + t));
      r.append(g, pasek(t - nw, t, p + ': zaczęte ' + (t - nw) + ' z ' + t + ' fiszek z planu')); box.append(r);
    }
    const dni = Object.keys(a.dni).sort().reverse().slice(0, 7);
    if (dni.length > 1) {
      const d = el('details', 'zhi'), tb = el('table'), h = el('tr'); d.open = !!rozw; d.append(el('summary', null, 'Ostatnie dni'));
      for (const t of ['Dzień', 'Nowe', 'Powt.', 'Min']) h.append(el('th', null, t)); tb.append(h);
      for (const ds of dni) { const r = el('tr'), v = a.dni[ds]; for (const t of [P.fmt(P.parse(ds)), v[0], v[1], Math.round(v[2] / 60)]) r.append(el('td', null, t)); tb.append(r); }
      d.append(tb); box.append(d);
    }
    if (a.wer && a.wer.localeCompare(WERSJA, 'pl', { numeric: true }) < 0) { box.append(el('p', 'muted', 'Jest nowsza wersja dodatku (' + WERSJA + ').' + (a.wer.localeCompare('1.5', 'pl', { numeric: true }) < 0 ? ' Kolejne dodatek pobierze już sam.' : ' Dodatek pobierze ją sam, gdy uruchomisz Anki.')), pobierz()); }
  }
  window.StkPlanerAnki = { stan, przy, panel, zmiany };
})();
