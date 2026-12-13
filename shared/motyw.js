/* Stetoskop – motyw jasny / ciemny / automatyczny (jak w systemie).
   Ładować w <head>, żeby nie było mignięcia. Wybór jest w localStorage „stk:ust:motyw”
   (light | dark | brak = auto) i zapisuje się na koncie razem z resztą postępu.
   Każdy element z atrybutem data-motyw-btn staje się przełącznikiem. */
(function () {
  'use strict';
  const K = 'stk:ust:motyw';
  const NAMES = { '': 'auto', light: 'jasny', dark: 'ciemny' };
  const ICON = { '': '◐', light: '☀', dark: '☾' };
  const get = () => { try { const v = localStorage.getItem(K); return v === 'light' || v === 'dark' ? v : ''; } catch (e) { return ''; } };
  const root = document.documentElement;
  const css = document.createElement('style');
  css.textContent = ':root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}';
  document.head.appendChild(css);
  function paint() {
    const v = get();
    if (v) root.dataset.theme = v; else delete root.dataset.theme;
    document.querySelectorAll('[data-motyw-btn]').forEach(b => {
      b.textContent = ICON[v];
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
