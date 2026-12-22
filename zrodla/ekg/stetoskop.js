/* --- prawdziwe zapisy: sygnał z przyklady/*.json rysowany w tej samej geometrii co ECG.render12 / renderStrip --- */
const REAL = {
  dek(a){ let s = 0; return a.map(d => (s += d) / 200); },
  sciezka(v, fs, x, y, up, dn){ const k = 25 / fs; return 'M' + v.map((u, i) => `${(x + i*k).toFixed(2)} ${(y - Math.max(-dn, Math.min(up, u*10))).toFixed(2)}`).join('L'); },
  tlo(id, W, H){ return `<defs><pattern id="${id}s" width="1" height="1" patternUnits="userSpaceOnUse"><path d="M1 0H0V1" fill="none" stroke="var(--grid-s)" stroke-width=".1"/></pattern><pattern id="${id}" width="5" height="5" patternUnits="userSpaceOnUse"><rect width="5" height="5" fill="url(#${id}s)"/><path d="M5 0H0V5" fill="none" stroke="var(--grid-l)" stroke-width=".2"/></pattern></defs><rect width="${W}" height="${H}" fill="var(--paper)"/><rect width="${W}" height="${H}" fill="url(#${id})"/>`; },
  svg(d, id, opis){
    const UK = [['I','aVR','V1','V4'], ['II','aVL','V2','V5'], ['III','aVF','V3','V6']], W = 262, cal = y => `<path class="tr cal" d="M2 ${y}h1v-10h5v10h1"/>`;
    const wiersze = [];
    if (d.k) UK.forEach(r => wiersze.push(r.map((n, i) => ({n, v: REAL.dek(d.k[n]), x: 10 + i*62.5}))));
    Object.keys(d.r).forEach(n => wiersze.push([{n, v: REAL.dek(d.r[n]), x: 10}]));
    /* odstępy wierszy zależą od wysokości załamków, żeby sąsiednie odprowadzenia się nie zlewały */
    const lim = d.fs > 250 ? 25 : 60;   /* 500 Hz = zapisy ze szpilkami stymulatora: szpilki przycinamy */
    const roz = wiersze.map(w => { const a = w.flatMap(s => s.v); return [Math.min(lim, Math.max(11, Math.max(...a)*10)), Math.min(lim, Math.max(6, -Math.min(...a)*10))]; });
    let y = 6, g = '';
    wiersze.forEach((w, j) => {
      y += roz[j][0] + 4; g += cal(y);
      w.forEach((s, i) => { g += `<path class="tr" d="${REAL.sciezka(s.v, d.fs, s.x, y, roz[j][0], roz[j][1])}"/><text class="ll" x="${s.x + 1.2}" y="${y - roz[j][0] - .5}">${s.n}</text>`; if (i) g += `<path class="sep" d="M${s.x} ${y - 4}v8"/>`; });
      y += roz[j][1];
    });
    const H = Math.ceil((y + 7) / 5) * 5;
    return `<svg class="ecg" data-k="40" viewBox="0 0 ${W} ${H}" role="img" aria-label="${opis}">${REAL.tlo(id, W, H)}${g}<text class="meta" x="${W - 2}" y="${H - 1.5}" text-anchor="end">25 mm/s · 10 mm/mV</text></svg>`;
  },
  async wczytaj(f){
    const box = $('.rs', f);
    try {
      const r = await fetch(f.dataset.real); if (!r.ok) throw 0;
      box.innerHTML = REAL.svg(await r.json(), 'rz-' + f.id, 'Prawdziwy zapis EKG: ' + $('.rt', f).textContent.replace(/"/g, ''));
      box.style.minHeight = 0; caliper(f);
      const b = $('.fsbtn', f); b.hidden = false; b.onclick = () => openFS(f);
    } catch (e) { box.innerHTML = '<p class="err">Nie udało się wczytać zapisu. <button type="button">Spróbuj ponownie</button></p>'; $('button', box).onclick = () => REAL.wczytaj(f); }
  },
  start(){
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting){ io.unobserve(e.target); REAL.wczytaj(e.target); } }), {rootMargin: '600px 0px'});
    $$('.fig[data-real]').forEach(f => io.observe(f));
  }
};
REAL.start();

/* --- Stetoskop: po zalogowaniu na innym urządzeniu przywróć tryb prosty i ukrywanie odpowiedzi --- */
{ const S = window.Stetoskop;
  if (S && S.token) S.pull().then(() => {
    const p = store.get('ekg-simple') === '1'; if (p !== document.body.classList.contains('simple')) setSimple(p);
    const c = $('#pam-hide'), h = store.get('ekg-pam-hide') === '1'; if (c && c.checked !== h){ c.checked = h; c.onchange(); }
    if (location.hash === '#bledy' && !$('#bledy-w .draw')) BL.pokaz();
  }).catch(() => {});
}
