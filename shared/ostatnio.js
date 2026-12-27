/* Stetoskop – „ostatnio otwarte”: zapamiętuje ostatnio używane strony z materiałami (notatki, quiz, pula, fiszki)
   w localStorage pod stk:hub:ostatnio (synchronizuje się z kontem). Hub pokazuje je na górze strony głównej.
   Dokładne miejsce w notatkach odtwarza sama strona notatek (jej własna pozycja czytania). */
(function () {
  'use strict';
  if (window.top !== window) return; // quiz w ramce zapisuje strona nadrzędna
  var KEY = 'stk:hub:ostatnio', MAX = 5;
  function read() { try { var v = JSON.parse(localStorage.getItem(KEY) || '[]'); return Array.isArray(v) ? v : []; } catch (e) { return []; } }
  var MODES = { quiz: 'Quiz', lite: '80/20', nowa: 'Nowa wersja', mapa: 'Mapa' };
  function entry() {
    var p = location.pathname.replace(/index\.html$/, ''), t = (document.title || '').replace(/\s*[–-]\s*Stetoskop\s*$/, '').trim(), h = '';
    if (/^\/patomorfologia\/kolokwium-2\/$/.test(p)) {
      var m = null; try { m = localStorage.getItem('pato-mode'); } catch (e) {}
      if (m && MODES[m]) { h = '#' + m; t += ' · ' + MODES[m]; }
    }
    if (p === '/slajdy/') h = location.hash; // temat i slajd są w adresie
    return { u: p + location.search + h, t: t || p, ts: Date.now() };
  }
  function save() {
    var e = entry(), base = e.u.split('#')[0], l = read().filter(function (x) { return x && x.u && x.u.split('#')[0] !== base; });
    l.unshift(e);
    try { localStorage.setItem(KEY, JSON.stringify(l.slice(0, MAX))); } catch (x) {}
    try { window.Stetoskop && window.Stetoskop.scheduleSave(); } catch (x) {}
  }
  var t0 = setTimeout(save, 4000); // krótkie wejścia (< 4 s) nie nadpisują listy
  document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'hidden') { clearTimeout(t0); save(); } });
  addEventListener('pagehide', save);
})();
