/* Stetoskop – motyw jasny / ciemny / automatyczny (jak w systemie).
   Ładować w <head>, żeby nie było mignięcia. Wybór jest w localStorage „stk:ust:motyw”
   (light | dark | brak = auto) i zapisuje się na koncie razem z resztą postępu.
   Każdy element z atrybutem data-motyw-btn staje się przełącznikiem. */
(function () {
  'use strict';
  const K = 'stk:ust:motyw';
  const NAMES = { '': 'auto', light: 'jasny', dark: 'ciemny' };
  const SVG = p => '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + p + '</svg>';
  const ICON = {
    '': SVG('<circle cx="12" cy="12" r="8.5"/><path d="M12 3.5v17a8.5 8.5 0 0 0 0-17z" fill="currentColor"/>'),
    light: SVG('<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2M12 19.5v2M2.5 12h2M19.5 12h2M5.3 5.3l1.4 1.4M17.3 17.3l1.4 1.4M5.3 18.7l1.4-1.4M17.3 6.7l1.4-1.4"/>'),
    dark: SVG('<path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5z"/>')
  };
  const get = () => { try { const v = localStorage.getItem(K); return v === 'light' || v === 'dark' ? v : ''; } catch (e) { return ''; } };
  const root = document.documentElement;
  const css = document.createElement('style');
  css.textContent = ':root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}';
  document.head.appendChild(css);
  function paint() {
    const v = get();
    if (v) root.dataset.theme = v; else delete root.dataset.theme;
    document.querySelectorAll('[data-motyw-btn]').forEach(b => {
      b.innerHTML = ICON[v];
      b.title = 'Motyw: ' + NAMES[v] + ' (kliknij, aby zmienić)';
      b.setAttribute('aria-label', b.title);
    });
  }
  function cycle() {
    const next = { '': 'light', light: 'dark', dark: '' }[get()];
    try { if (next) localStorage.setItem(K, next); else localStorage.removeItem(K); } catch (e) {}
    paint();
    if (window.Stetoskop) window.Stetoskop.scheduleSave();
    else if (window.patoSave) window.patoSave();
  }
  paint();
  document.addEventListener('DOMContentLoaded', () => {
    paint();
    document.querySelectorAll('[data-motyw-btn]').forEach(b => b.addEventListener('click', cycle));
  });
  window.addEventListener('storage', e => { if (e.key === K || e.key === null) paint(); });
  window.StkMotyw = { paint, cycle };
})();
