/* Stetoskop – „Moje błędy”: zakładka quizu z listą pytań, na które użytkownik najczęściej odpowiada błędnie.
   Liczy z historii, którą quiz i tak zapisuje (hist: {idPytania: [podejścia, trafienia]}), więc działa też
   dla odpowiedzi sprzed dodania zakładki i nie tworzy żadnych nowych kluczy na koncie.
   Użycie w quizie: <section id="bledy" hidden></section>, <script src="/shared/bledy.js"></script> i
     const B = StkBledy.init({ host, stan: () => ({ D, hist, wrong }), tresc: q => html, sesja: () => opis|'' , cwicz: ids => {} });
     B.pokaz() – narysuj listę, B.ile() – liczba pytań z błędem. */
(function () {
  'use strict';
  const CSS = `
.bl h2{font-size:clamp(22px,2.6vw,28px)}
.bl .bl-opis{margin:8px 0 14px;color:var(--mut);font-size:15px;max-width:68ch}
.bl-pasek{display:flex;flex-wrap:wrap;gap:10px 18px;align-items:center;font-size:15px}
.bl-pasek label{display:inline-flex;gap:8px;align-items:center;min-height:44px;max-width:100%}
.bl-pasek select{background:var(--card);color:var(--ink);border:1.5px solid var(--line);border-radius:8px;padding:8px 10px;font-size:16px;max-width:100%}
.bl-pasek input{width:18px;height:18px;accent-color:var(--h);flex:none}
.bl-akcje{display:flex;flex-wrap:wrap;gap:10px;margin:12px 0 4px}
.bl-ile{margin:12px 0 0;color:var(--mut);font-size:14px}
.bl-lista{list-style:none;margin:10px 0 0;padding:0}
.bl-lista>li{display:grid;grid-template-columns:2.2em minmax(0,1fr);gap:4px 10px;border-top:1px solid var(--line);padding:16px 0}
.bl-nr{font-family:"Source Serif 4",Georgia,serif;font-size:20px;line-height:1.35;color:var(--mut);font-variant-numeric:tabular-nums}
.bl-lista h3{font:600 17px/1.45 "Atkinson Hyperlegible",Inter,system-ui,sans-serif;letter-spacing:0;overflow-wrap:break-word}
.bl-meta{display:flex;flex-wrap:wrap;gap:6px 8px;align-items:center;margin-top:8px}
.bl-lista details{margin-top:6px}
.bl-lista details.odp>summary{cursor:pointer;color:var(--h);font-weight:600;font-size:15px;padding:8px 0}
.bl .bi{border:0;padding:4px 0 0}
@media(max-width:600px){.bl-lista>li{grid-template-columns:minmax(0,1fr)}.bl-nr{font-size:15px}.bl-akcje .btn{flex:1 1 100%}}`;
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const odm = (n, a, b, c) => n === 1 ? a : (n % 10 >= 2 && n % 10 <= 4 && !(n % 100 >= 12 && n % 100 <= 14)) ? b : c;
  const TOP = 20, PORCJA = 30;

  /* [{q, proby, bledy, terazZle}] od najczęściej mylonych: liczba błędów, potem odsetek błędów */
  function ranking({ D, hist, wrong }) {
    if (!D) return [];
    return D.qs.map(q => {
      const h = Array.isArray(hist[q.id]) ? hist[q.id] : [0, 0], zle = wrong.has(q.id);
      const bledy = Math.max(h[0] - h[1], zle ? 1 : 0);
      return { q, bledy, proby: Math.max(h[0], bledy), terazZle: zle };
    }).filter(x => x.bledy > 0)
      .sort((a, b) => b.bledy - a.bledy || b.bledy / b.proby - a.bledy / a.proby || b.terazZle - a.terazZle || a.q.id - b.q.id);
  }

  function init({ host, stan, tresc, sesja, cwicz }) {
    if (!document.getElementById('bl-css')) { const s = document.createElement('style'); s.id = 'bl-css'; s.textContent = CSS; document.head.appendChild(s); }
    let dzial = '', tylkoZle = false, ile = PORCJA, lista = [];

    function pokaz() {
      const s = stan(), wsz = ranking(s);
      if (!wsz.length) {
        const byly = Object.keys(s.hist).length > 0;
        host.innerHTML = `<div class="card bl"><h2>Moje błędy</h2><p class="bl-opis">${byly ? 'Na razie nie masz żadnej błędnej odpowiedzi w tym quizie.' : 'Lista jest jeszcze pusta. Rozwiąż kilka pytań, a te, na które odpowiesz błędnie, pojawią się tutaj.'}</p></div>`;
        return;
      }
      const wDziale = {}; wsz.forEach(x => { wDziale[x.q.s] = (wDziale[x.q.s] || 0) + 1; });
      if (dzial !== '' && !wDziale[dzial]) dzial = '';
      lista = wsz.filter(x => (dzial === '' || x.q.s === +dzial) && (!tylkoZle || x.terazZle));
      const suma = lista.reduce((n, x) => n + x.bledy, 0), n = lista.length;
      host.innerHTML = `<div class="card bl"><h2>Moje błędy</h2>
<p class="bl-opis">Pytania, na które najczęściej odpowiadasz błędnie, od największej liczby pomyłek. Odpowiedź tylko częściowo dobra też liczy się jako błąd.</p>
<div class="bl-pasek"><label>Dział <select data-bl="dzial"><option value="">wszystkie (${wsz.length})</option>${s.D.sections.map((t, i) => wDziale[i] ? `<option value="${i}" ${dzial !== '' && +dzial === i ? 'selected' : ''}>${esc(t)} (${wDziale[i]})</option>` : '').join('')}</select></label>
<label><input type="checkbox" data-bl="zle" ${tylkoZle ? 'checked' : ''}> ukryj te, na które ostatnio odpowiadam dobrze</label></div>
${n ? `<div class="bl-akcje">${n > TOP ? `<button class="btn pri" data-bl="top">Ćwicz ${TOP} najczęstszych</button>` : ''}<button class="btn ${n > TOP ? '' : 'pri'}" data-bl="wsz">Ćwicz ${n > TOP ? 'wszystkie' : 'te pytania'} (${n})</button></div>
<p class="bl-ile">${n} ${odm(n, 'pytanie', 'pytania', 'pytań')}, łącznie ${suma} ${odm(suma, 'błąd', 'błędy', 'błędów')}</p>` : '<p class="bl-ile">Brak pytań przy tych ustawieniach. Na wszystkie odpowiadasz ostatnio dobrze.</p>'}
<ol class="bl-lista">${lista.slice(0, ile).map((x, i) => `<li><span class="bl-nr">${i + 1}.</span><div><h3>${esc(x.q.q)}</h3>
<div class="bl-meta"><span class="tag f">${x.bledy} ${odm(x.bledy, 'błąd', 'błędy', 'błędów')} na ${x.proby} ${odm(x.proby, 'odpowiedź', 'odpowiedzi', 'odpowiedzi')}</span>${x.terazZle ? '' : '<span class="tag sc">ostatnio dobrze</span>'}<span class="tag">${esc(s.D.sections[x.q.s])}</span></div>
<details class="odp" data-q="${x.q.id}"><summary>Pokaż odpowiedź</summary></details></div></li>`).join('')}</ol>
${n > ile ? '<div class="nav"><button class="btn" data-bl="wiecej">Pokaż więcej</button></div>' : ''}</div>`;
    }

    /* odpowiedź dopiero po otwarciu (lista bywa długa, a bloki „Szerzej” ciężkie) */
    host.addEventListener('toggle', e => {
      const d = e.target; if (!d.matches || !d.matches('details.odp') || !d.open || d.dataset.ok) return;
      d.dataset.ok = 1; d.insertAdjacentHTML('beforeend', `<div class="bi">${tresc(stan().D.qs[+d.dataset.q])}</div>`);
    }, true);
    host.addEventListener('change', e => {
      const b = e.target.dataset.bl; if (!b) return;
      if (b === 'dzial') dzial = e.target.value; else tylkoZle = e.target.checked;
      ile = PORCJA; pokaz(); host.querySelector(`[data-bl=${b}]`).focus();
    });
    host.addEventListener('click', e => {
      const b = e.target.closest('button[data-bl]'); if (!b) return;
      if (b.dataset.bl === 'wiecej') { ile += PORCJA; pokaz(); return; }
      /* nowa sesja zastępuje bieżącą, więc przy niedokończonej pytamy drugim kliknięciem */
      const trwa = sesja();
      if (trwa && !b.dataset.pewny) { b.dataset.pewny = 1; b.textContent = `Zastąpić rozpoczętą sesję (${trwa})? Kliknij ponownie`; return; }
      cwicz((b.dataset.bl === 'top' ? lista.slice(0, TOP) : lista).map(x => x.q.id));
    });
    return { pokaz() { ile = PORCJA; pokaz(); }, ile: () => ranking(stan()).length };
  }
  window.StkBledy = { init, ranking };
})();
