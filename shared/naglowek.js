/* Stetoskop – część „konto” w pasku podstron (kalendarz, oceny). Wymaga konto.js.
   Logowanie jest na stronie głównej (/?zaloguj).
   <html data-cichy-zapis>: pasek pokazuje tylko nieudany zapis (strony, które zapisują co chwilę, np. slajdy). */
(function () {
  'use strict';
  function paint() {
    const a = document.getElementById('acct'); if (!a) return;
    const S = window.Stetoskop; a.textContent = '';
    if (S.token) {
      const l = document.createElement('span'); l.className = 'lbl'; l.textContent = 'Konto: '; a.append(l);
      const b = document.createElement('b'); b.textContent = S.user; a.append(b);
      const s = document.createElement('span'); s.id = 'sync'; a.append(s);
    } else {
      const l = document.createElement('a'); l.className = 'btn sm'; l.href = '/?zaloguj'; l.textContent = 'Zaloguj się'; a.append(l);
    }
  }
  const TXT = { saving: 'zapisywanie…', pending: '…', ok: '✓', err: 'nie zapisano', offline: 'offline' };
  if (document.documentElement.hasAttribute('data-cichy-zapis')) for (const k of ['saving', 'pending', 'ok']) delete TXT[k];
  document.addEventListener('DOMContentLoaded', () => {
    paint();
    window.Stetoskop.on(ev => {
      if (ev.type === 'auth') paint();
      if (ev.type === 'sync') { const s = document.getElementById('sync'); if (s) { s.textContent = TXT[ev.state] || ''; s.title = TXT.ok && ev.state === 'ok' ? 'zapisano na koncie' : ''; } }
    });
  });
})();
