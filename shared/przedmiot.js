/* Stetoskop – strona przedmiotu: lista kolokwiów z zakresem, materiałami i postępem.
   Strona ma <body data-przedmiot="<id>">; dane z shared/przedmioty.js. Wymaga konto.js, plan.js. */
(function () {
  'use strict';
  const $ = i => document.getElementById(i);
  const el = (t, c, txt) => { const e = document.createElement(t); if (c) e.className = c; if (txt != null) e.textContent = txt; return e; };
  const S = window.Stetoskop, P = window.StkPlan;
  let p = null;

  function terminy() {
    const box = $('term'); box.textContent = '';
    if (!S || !P) return;
    const n = p.nazwa.toLowerCase();
    const list = S.getJSON('hub', 'terminy', []).filter(t => (t.przedmiot || '').toLowerCase() === n && P.daysUntil(t.data) >= 0)
      .sort((a, b) => (a.data + (a.godz || '')).localeCompare(b.data + (b.godz || ''))).slice(0, 3);
    for (const t of list) {
      const d = P.daysUntil(t.data), r = el('div', 'tli' + (d <= 7 ? ' soon' : ''));
      r.append(el('b', null, d === 0 ? 'dziś' : d === 1 ? 'jutro' : 'za ' + d + ' dni'));
      r.append(el('span', null, t.typ + ', ' + P.fmt(P.parse(t.data)) + (t.godz ? ', ' + t.godz : '') + (t.opis ? ' · ' + t.opis : '')));
      box.append(r);
    }
    box.hidden = !list.length;
  }

  function render() {
    const box = $('kol'); box.textContent = '';
    for (const k of p.kolokwia || []) {
      const a = el('article', 'kol' + (k.sciezka ? '' : ' soon')); a.id = 'kolokwium-' + k.nr;
      const hd = el('header');
      const h = el('h2'); if (k.sciezka) { const l = el('a', null, k.nazwa || 'Kolokwium ' + k.nr); l.href = k.sciezka; h.append(l); } else h.textContent = k.nazwa || 'Kolokwium ' + k.nr;
      hd.append(h, el('span', 'pill' + (k.sciezka ? ' ok' : ''), k.sciezka ? 'materiały' : 'w przygotowaniu'));
      a.append(hd);
      if (k.zakres && k.zakres.length) { const ul = el('ul', 'zak'); for (const z of k.zakres) ul.append(el('li', null, z)); a.append(ul); }
      else a.append(el('p', 'muted', 'Zakres pojawi się razem z materiałami.'));
      if (k.sciezka) {
        if (k.hist && k.pytania && S && S.token) {
          const n = window.STK_PRZEDMIOTY.przerobione(k);
          if (n) { const pr = el('div', 'prog'); pr.append(el('span', null, 'Przerobione pytania: ' + n + ' z ' + k.pytania)); const bar = el('i'); bar.style.width = Math.min(100, n / k.pytania * 100) + '%'; const t = el('span', 'bar'); t.append(bar); pr.append(t); a.append(pr); }
        }
        if (k.linki && k.linki.length) { const ls = el('div', 'links'); for (const [t, hh] of k.linki) { const x = el('a', null, t); x.href = hh[0] === '/' ? hh : k.sciezka + hh; ls.append(x); } a.append(ls); }
        const go = el('a', 'btn go', (k.nazwa ? 'Otwórz materiały' : 'Otwórz kolokwium ' + k.nr)); go.href = k.sciezka; a.append(go);
      }
      box.append(a);
    }
  }
  document.addEventListener('DOMContentLoaded', () => {
    p = (window.STK_PRZEDMIOTY || []).find(x => x.id === document.body.dataset.przedmiot);
    if (!p) return;
    render(); terminy();
    if (S) S.on(ev => { if (ev.type === 'auth' || (ev.type === 'sync' && ev.synced)) { render(); terminy(); } });
  });
})();
