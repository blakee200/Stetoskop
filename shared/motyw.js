/* Stetoskop – motyw jasny / ciemny / automatyczny (jak w systemie).
   Ładować w <head>, żeby nie było mignięcia. Wybór jest w localStorage „stk:ust:motyw”
   (light | dark | brak = auto) i zapisuje się na koncie razem z resztą postępu.
   Każdy element z atrybutem data-motyw-btn staje się przełącznikiem.
   Ten sam plik obsługuje też rozmiar tekstu („stk:ust:rozmiar”: 90 | 100 | 112 | 125 w procentach)
   i paletę barw („stk:ust:paleta”: nord | mocha | gruvbox | rose | forest; brak = domyślna).
   Paleta nadpisuje zmienne CSS stron (--bg, --ink, --he, --eo …), więc działa na każdej podstronie.
   Wszystko ustawia się w zakładce Ustawienia (/ustawienia/). */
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

  /* ---------- rozmiar tekstu ---------- */
  const KS = 'stk:ust:rozmiar', KP = 'stk:ust:paleta';
  const SIZES = [[90, 'Mały'], [100, 'Normalny'], [112, 'Duży'], [125, 'Bardzo duży']];
  const getSize = () => { try { const v = +localStorage.getItem(KS); return SIZES.some(s => s[0] === v) ? v : 100; } catch (e) { return 100; } };

  /* ---------- palety barw ----------
     Gotowe zestawy popularne wśród projektantów (Nord, Catppuccin, Gruvbox, Rosé Pine, Everforest).
     Każda wartość to [jasny, ciemny]. Odcienie tekstowe są lekko przyciemnione względem oryginałów,
     żeby zachować kontrast co najmniej 4,5:1 (WCAG AA). */
  const PALETTES = {
    nord: { name: 'Nord', desc: 'Chłodny, arktyczny błękit i szarość. Spokojny, bardzo czytelny.',
      bg: ['#eceff4', '#2e3440'], card: ['#ffffff', '#3b4252'], side: ['#e5e9f0', '#292e39'], ink: ['#2e3440', '#eceff4'], mute: ['#4c566a', '#a9b3c6'], line: ['#d1d8e4', '#4c566a'],
      he: ['#2f5f8f', '#88c0d0'], heBg: ['#e1e9f2', '#33425a'], eo: ['#a5513a', '#e0a58f'], eoBg: ['#f4e7e2', '#41353a'],
      ok: ['#3f7348', '#a3be8c'], okBg: ['#e3eee2', '#34423a'], bad: ['#a63f4c', '#e39aa2'], badBg: ['#f4e3e5', '#47353c'],
      violet: ['#7a5586', '#c9a6d6'], violetBg: ['#efe6f1', '#413848'], warn: ['#7d6320', '#ebcb8b'], warnBg: ['#f3edda', '#44403a'],
      hero: [['#2f5f8f', '#4c566a'], ['#2b4259', '#3b4252']] },
    mocha: { name: 'Catppuccin', desc: 'Pastelowy fiolet z różem i brzoskwinią. Miękki, nowoczesny.',
      bg: ['#eff1f5', '#1e1e2e'], card: ['#ffffff', '#2a2b3c'], side: ['#e6e9ef', '#181825'], ink: ['#4c4f69', '#cdd6f4'], mute: ['#5c5f77', '#a6adc8'], line: ['#ccd0da', '#45475a'],
      he: ['#7a2fdb', '#cba6f7'], heBg: ['#ece4fb', '#34304a'], eo: ['#b5460a', '#fab387'], eoBg: ['#fbeadf', '#3d3236'],
      ok: ['#2e7a1f', '#a6e3a1'], okBg: ['#e2f0df', '#2d3d36'], bad: ['#c00f35', '#f38ba8'], badBg: ['#fbe3e8', '#41303d'],
      violet: ['#4f57d6', '#b4befe'], violetBg: ['#e6e8fb', '#313350'], warn: ['#8a5a00', '#f9e2af'], warnBg: ['#f6ecd6', '#413c36'],
      hero: [['#7a2fdb', '#4a56c8'], ['#4a3a78', '#2f3766']] },
    gruvbox: { name: 'Gruvbox', desc: 'Ciepłe, ziemiste barwy w stylu retro: kremowe tło, pomarańcz i zgaszony zielony.',
      bg: ['#fbf1c7', '#282828'], card: ['#fffbe6', '#32302f'], side: ['#f2e5bc', '#1d2021'], ink: ['#3c3836', '#ebdbb2'], mute: ['#5f554d', '#bdae93'], line: ['#d5c4a1', '#504945'],
      he: ['#076678', '#83a598'], heBg: ['#e5e8c9', '#2a3538'], eo: ['#a73a02', '#fe8019'], eoBg: ['#f8e3c0', '#3e3225'],
      ok: ['#5f6a0b', '#b8bb26'], okBg: ['#eaeac4', '#35381f'], bad: ['#9d0006', '#fb7a69'], badBg: ['#f6d9c8', '#432b27'],
      violet: ['#8f3f71', '#dd98ab'], violetBg: ['#f1dcd0', '#40303a'], warn: ['#8a5a00', '#fabd2f'], warnBg: ['#f3e2b0', '#40371f'],
      hero: [['#076678', '#427b58'], ['#2f4a4e', '#3d4a35']] },
    rose: { name: 'Rosé Pine', desc: 'Przygaszony róż, malina i szarofiolet. Elegancki, przytulny.',
      bg: ['#faf4ed', '#191724'], card: ['#fffaf3', '#1f1d2e'], side: ['#f2e9e1', '#16141f'], ink: ['#575279', '#e0def4'], mute: ['#6a6585', '#a09cb8'], line: ['#e2d9d2', '#34304a'],
      he: ['#a2475f', '#ebbcba'], heBg: ['#f4e1e2', '#33263a'], eo: ['#286983', '#9ccfd8'], eoBg: ['#e0eaec', '#233039'],
      ok: ['#3d7456', '#a8d4b4'], okBg: ['#e1ece4', '#233431'], bad: ['#b4234a', '#eb6f92'], badBg: ['#f6dfe4', '#3a2433'],
      violet: ['#6f5598', '#c4a7e7'], violetBg: ['#eae3f1', '#322b47'], warn: ['#8a5a14', '#f6c177'], warnBg: ['#f5e8d2', '#3b3138'],
      hero: [['#a2475f', '#7a60a3'], ['#4d2c43', '#35305a']] },
    forest: { name: 'Everforest', desc: 'Leśna zieleń na ciepłym, kremowym lub głębokim zielono-szarym tle. Kojący dla oczu.',
      bg: ['#fdf6e3', '#2d353b'], card: ['#fffcee', '#343f44'], side: ['#f4efd8', '#232a2e'], ink: ['#44525a', '#d3c6aa'], mute: ['#5e6e72', '#a2aea3'], line: ['#e4dfc6', '#475258'],
      he: ['#4a6a12', '#a7c080'], heBg: ['#e8eccb', '#3a4a3a'], eo: ['#a24814', '#e69875'], eoBg: ['#f8e5d0', '#443b36'],
      ok: ['#266b50', '#83c092'], okBg: ['#dcefdf', '#2f4a40'], bad: ['#a8302f', '#ee9092'], badBg: ['#f7dcd8', '#47363a'],
      violet: ['#8a4f78', '#d699b6'], violetBg: ['#f1e0e6', '#42343f'], warn: ['#7e6208', '#dbbc7f'], warnBg: ['#f3ebca', '#443f33'],
      hero: [['#4a6a12', '#2f7a5c'], ['#34452e', '#2b4a40']] }
  };
  const getPal = () => { try { const v = localStorage.getItem(KP); return PALETTES[v] ? v : ''; } catch (e) { return ''; } };
  const LD = a => 'light-dark(' + a[0] + ',' + a[1] + ')';
  function palCSS(id) {
    const p = PALETTES[id]; if (!p) return '';
    const v = {};
    const set = (names, val) => names.forEach(n => v['--' + n] = val);
    set(['bg'], LD(p.bg)); set(['card'], LD(p.card)); set(['side', 'top'], LD(p.side));
    set(['ink'], LD(p.ink)); set(['mute', 'mut'], LD(p.mute)); set(['line'], LD(p.line));
    set(['he', 'h', 'acc'], LD(p.he)); set(['he-bg', 'hl'], LD(p.heBg)); set(['hon'], 'light-dark(#ffffff,' + p.bg[1] + ')');
    set(['eo', 'e'], LD(p.eo)); set(['eo-bg', 'el'], LD(p.eoBg));
    set(['ok'], LD(p.ok)); set(['ok-bg', 'okl'], LD(p.okBg));
    set(['bad'], LD(p.bad)); set(['bad-bg'], LD(p.badBg));
    set(['violet'], LD(p.violet)); set(['violet-bg'], LD(p.violetBg));
    set(['warn'], LD(p.warn)); set(['warnl'], LD(p.warnBg));
    const body = Object.keys(v).map(k => k + ':' + v[k]).join(';');
    const hg = 'light-dark(linear-gradient(135deg,' + p.hero[0][0] + ',' + p.hero[0][1] + '),linear-gradient(135deg,' + p.hero[1][0] + ',' + p.hero[1][1] + '))';
    return ':root:root:not([data-theme]){color-scheme:light dark}'
      + ':root:root,:root:root body.nv2{' + body + '}'
      + ':root:root body.nv2 .hero{background:' + hg + '}'
      + ':root:root body.nv2{background:var(--bg);color:var(--ink)}';
  }
  const dyn = document.createElement('style');
  dyn.id = 'stk-wyglad';
  document.head.appendChild(dyn);
  function paintLook() {
    const pal = getPal(), sz = getSize();
    /* Automatyczna skala wg urządzenia: na laptopie (ok. 1100–1919 px) strona jest zmniejszona do 86%,
       na telefonie, tablecie i dużym monitorze zostaje 100%. W ramce (quiz w zakładce) nie mnożymy drugi raz. */
    const w = window.innerWidth, auto = (window.self === window.top && w >= 1100 && w < 1920) ? 0.86 : 1;
    const z = Math.round(sz * auto) / 100;
    dyn.textContent = palCSS(pal) + (z !== 1 ? 'html{zoom:' + z + ';--zoom:' + z + '}' : '');
    if (pal) root.dataset.paleta = pal; else delete root.dataset.paleta;
  }
  let rt; window.addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(paintLook, 150); });
  function setSize(n) {
    try { if (n === 100) localStorage.removeItem(KS); else localStorage.setItem(KS, String(n)); } catch (e) {}
    paintLook(); save();
  }
  function setPalette(id) {
    try { if (PALETTES[id]) localStorage.setItem(KP, id); else localStorage.removeItem(KP); } catch (e) {}
    paintLook(); save();
  }
  function setTheme(v) {
    try { if (v === 'light' || v === 'dark') localStorage.setItem(K, v); else localStorage.removeItem(K); } catch (e) {}
    paint(); save();
  }
  function save() {
    if (window.Stetoskop) window.Stetoskop.scheduleSave();
    else if (window.patoSave) window.patoSave();
  }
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
    document.dispatchEvent(new CustomEvent('stk-wyglad'));
    if (window.Stetoskop) window.Stetoskop.scheduleSave();
    else if (window.patoSave) window.patoSave();
  }
  paint(); paintLook();
  document.addEventListener('DOMContentLoaded', () => {
    paint(); paintLook();
    document.querySelectorAll('[data-motyw-btn]').forEach(b => b.addEventListener('click', cycle));
  });
  window.addEventListener('storage', e => { if (e.key === K || e.key === KS || e.key === KP || e.key === null) { paint(); paintLook(); } });
  window.StkMotyw = { paint, paintLook, cycle, get, getSize, getPal, setSize, setPalette, setTheme, SIZES, PALETTES };
})();
