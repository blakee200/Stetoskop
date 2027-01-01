/* Stetoskop – planer nauki: zadania do odhaczenia i bloki nauki na konkretny dzień.
   Używany przez /planer/, stronę główną i kalendarz. Wymaga konto.js i plan.js; odnośniki do slajdów, notatek i pytań daje planer-linki.js, a stan fiszek planer-anki.js.
   Dane: stk:plan:zadania = {id: wpis}, na koncie razem z resztą postępu.
     zadanie: { d:'2026-12-28', t:'tekst', p:'przedmiot', n:'notatka', o:kolejność, x:czas odhaczenia, z:czas zmiany }
     blok:    { d, k:'b', od:'10:00', do:'16:00', m:'miejsce', z }
     usunięte: { u:1, z } (ślad, żeby inne urządzenie nie przywróciło wpisu)
   konto.js scala ten klucz wpis po wpisie (wygrywa nowsze „z”), więc odhaczenia z telefonu i komputera się nie kasują. */
(function () {
  'use strict';
  const S = window.Stetoskop, P = window.StkPlan, OB = 'plan', KL = 'zadania';
  const read = () => { const v = S.getJSON(OB, KL, {}); return v && typeof v === 'object' && !Array.isArray(v) ? v : {}; };
  const newId = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
  function write(m) {
    const old = Date.now() - 120 * 864e5;
    for (const id in m) if (m[id].u && m[id].z < old) delete m[id];
    S.set(OB, KL, JSON.stringify(m));
    document.dispatchEvent(new CustomEvent('stk-planer'));
  }
  /* zmiany: {id: pola}; null = usuń. Znacznik „z” zawsze rośnie, nawet gdy zegar urządzenia się spieszył lub cofnął. */
  function change(ch) {
    const m = read(), now = Date.now();
    for (const id in ch) { const z = Math.max(now, (m[id] && m[id].z || 0) + 1); m[id] = ch[id] === null ? { u: 1, z } : { ...m[id], ...ch[id], z }; if (ch[id] !== null) delete m[id].u; }
    write(m);
  }
  const list = f => { const m = read(), out = []; for (const id in m) if (!m[id].u && m[id].d && f(m[id])) out.push({ id, ...m[id] }); return out; };
  const byOrder = (a, b) => (a.o || 0) - (b.o || 0) || (a.id < b.id ? -1 : 1);
  const zadania = d => list(w => w.k !== 'b' && w.d === d).sort(byOrder);
  const bloki = d => list(w => w.k === 'b' && w.d === d).sort((a, b) => (a.od || '').localeCompare(b.od || ''));
  /* stare „Powtórki Anki” nie są zaległością: z połączonym Anki te karty są w dzisiejszych powtórkach */
  const zalegle = d => list(w => w.k !== 'b' && w.d < d && !w.x && !(/^powt[oó]rki\b.*\banki\b/i.test(w.t || '') && window.StkPlanerAnki && window.StkPlanerAnki.stan())).sort((a, b) => a.d.localeCompare(b.d) || byOrder(a, b));
  const licz = d => { const l = zadania(d); return { n: l.length, z: l.filter(w => w.x).length }; };
  const koniec = d => zadania(d).reduce((o, w) => Math.max(o, w.o || 0), 0) + 1;
  const odhacz = (id, on) => change({ [id]: { x: on ? Date.now() : 0 } });
  /* przeniesienie na inny dzień, na koniec listy, z zachowaniem kolejności */
  function przenies(ids, d) { let o = koniec(d); const ch = {}; for (const id of ids) ch[id] = { d, o: o++ }; change(ch); }
  /* rodzaj zadania z początku treści: kolor i etykieta (kolory w planer.css); inne zadania zostają bez koloru */
  const RODZAJE = [['pre', 'Prezentacja', /^(prezentacj|slajdy|wykład|seminarium)/i], ['fis', 'Fiszki', /^(fiszki|talia)|\banki\b/i], ['pul', 'Pula', /^(pula|pule|pytania|quiz|testy?\b)/i]];
  const IKONY = {
    pre: '<rect x="2.5" y="3" width="15" height="10.5" rx="1.5"/><path d="M10 13.5V17M6.5 17h7"/>',
    fis: '<rect x="2.5" y="6.5" width="11" height="10.5" rx="1.5"/><path d="M6.5 3.5h9.5a1.5 1.5 0 0 1 1.5 1.5v8.5"/>',
    pul: '<path d="M3 5l1.5 1.5L7 3.8M3 11.5L4.5 13 7 10.3M10 5.5h7.5M10 12h7.5M10 16.5h5"/>'
  };
  const rodzaj = t => RODZAJE.find(r => r[2].test(t || '')) || null;
  /* „Pytania: skóra (79)” → etykieta „Pula” i sama nazwa „Skóra (79)” */
  function bezRodzaju(t) { const n = t.replace(/^(prezentacja|fiszki|pytania|pula): */i, ''); return n && n !== t ? n[0].toUpperCase() + n.slice(1) : t; }
  /* wiersz z polem do odhaczenia (planer i strona główna) */
  function wiersz(w, opis) {
    const el = (t, c, txt) => { const e = document.createElement(t); if (c) e.className = c; if (txt != null) e.textContent = txt; return e; };
    const r = el('div', 'zad' + (w.x ? ' ok' : '')); r.dataset.id = w.id;
    const rk = rodzaj(w.t); if (rk) r.dataset.r = rk[0];
    const l = el('label'), c = el('input'); c.type = 'checkbox'; c.checked = !!w.x; c.onchange = () => odhacz(w.id, c.checked);
    const b = el('span', 'zt'); if (rk) {
      const e = el('span', 'zr'); e.innerHTML = '<svg viewBox="0 0 20 20" aria-hidden="true">' + IKONY[rk[0]] + '</svg>';
      e.append(rk[1]); b.append(e, ' ');
    } b.append(el('span', 'zn', rk ? bezRodzaju(w.t) : w.t));
    const krotka = w.n && w.n.length < 40, inf = [opis, w.p, krotka && w.n].filter(Boolean).join(' · '); if (inf) b.append(el('span', 'zi', inf));
    if (w.n && !krotka) b.append(el('span', 'zi', w.n));
    l.append(c, b); r.append(l);
    const gr = window.StkPlanerLinki ? window.StkPlanerLinki(w) : [];
    if (gr.length) {
      const z = el('div', 'zl');
      for (const g of gr) {
        const kilka = g.l.length > 1, s = el('span', kilka ? 'zg' : ''); if (kilka) s.append(el('span', 'zi', g.n + ':'));
        for (const [n, u] of g.l) { const a = el('a', null, kilka ? n : g.n); a.href = u; a.setAttribute('aria-label', g.n + ': ' + (n || w.t)); s.append(a); }
        z.append(s);
      }
      r.append(z);
    }
    const an = window.StkPlanerAnki && window.StkPlanerAnki.przy(w); if (an) r.append(an);
    return r;
  }
  window.addEventListener('storage', e => { if (e.key === 'stk:plan:zadania' || e.key === null) document.dispatchEvent(new CustomEvent('stk-planer')); });
  window.StkPlaner = { newId, change, list, zadania, bloki, zalegle, licz, koniec, odhacz, przenies, wiersz, dzis: () => P.ymd(new Date()) };
})();
