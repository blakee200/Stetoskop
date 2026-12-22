
/* --- tryb prosty --- */
function setSimple(on){
  document.body.classList.toggle('simple', on);
  $$('.simpleT').forEach(c => c.checked = on);
  store.set('ekg-simple', on ? '1' : '0');
}
function initSimple(){
  $$('.simple-only').forEach(s => {
    const sec = s.closest('[data-view]'); sec.setAttribute('data-has-simple', '');
    const seen = new Set();
    const uniq = $$('figure.sch[data-sch]', s).filter(p => !seen.has(p.dataset.sch) && seen.add(p.dataset.sch));
    if (!uniq.length) return;
    const d = document.createElement('details'); d.className = 'full-pics';
    d.innerHTML = `<summary>Schematy w pigułce (${uniq.length})</summary>`;
    uniq.forEach(p => d.appendChild(p.cloneNode(true)));
    const anchor = $(':scope > .lead', sec) || $(':scope > h2, :scope > h1', sec);
    anchor.after(d);
  });
  $$('.simpleT').forEach(c => c.onchange = () => { setSimple(c.checked); window.scrollTo(0, 0); });
  setSimple(store.get('ekg-simple') === '1');
}
initSimple();
