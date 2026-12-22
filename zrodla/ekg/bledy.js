/* ===== Moje błędy =====
   Zapis: jeden klucz stk:ekg:bledy = {pozycja: [podejścia, trafienia, ostatnio dobrze 0/1, {kategoria: ile razy źle}]}.
   Pozycje: p:<k> rozpoznanie w losowaniu (liczone na patologię, nie na zapis, bo zapis jest za każdym razem inny),
   s:<k> zapis w symulatorze (błąd = mniej niż 7/7), h:<id> zapis w trybie trudnym,
   q:<rozdział>:<skrót treści> pytanie „Sprawdź się” (liczy się pierwsze kliknięcie), t:<typ> rodzaj zadania w treningu. */
const BL = {
  RODZ: {p:'Losowanie EKG', s:'Symulator', h:'Tryb trudny', q:'Pytania z rozdziałów', t:'Trening podstaw'},
  rodz: '', tylkoZle: false, ile: 30, kolejka: null,
  dane(){ try { const d = JSON.parse(store.get('ekg-bledy') || '{}'); return d && typeof d === 'object' ? d : {}; } catch (e) { return {}; } },
  kq(dzial, q){ let h = 5381; for (const c of q.q) h = (h*33 ^ c.codePointAt(0)) >>> 0; return `q:${dzial}:${h.toString(36)}`; },
  zapisz(key, ok, kat){
    const d = BL.dane(), r = Array.isArray(d[key]) ? d[key] : [0, 0, 0];
    r[0]++; if (ok) r[1]++; r[2] = ok ? 1 : 0;
    if (kat && kat.length){ r[3] = r[3] || {}; kat.forEach(k => { r[3][k] = (r[3][k] || 0) + 1; }); }
    d[key] = r; store.set('ekg-bledy', JSON.stringify(d));
    const m = $(`#bledy-w [data-bk="${key}"] .bl-meta`); if (m) m.innerHTML = BL.meta(BL.poz(key, r));
    return ok;
  },
  /* symulatory: po „Sprawdź” zawsze, przy zakończeniu serii tylko zapisy, w których coś zaznaczono */
  symul(i){ const c = EX.set[i], zle = CATS.filter(k => !isRight(c, k.id, EX.ans[i][k.id])).map(k => k.id); BL.zapisz('s:' + c.k, !zle.length, zle); },
  koniecSymul(){ EX.set.forEach((_, i) => { if (!EX.checked[i] && Object.keys(EX.ans[i]).length) BL.symul(i); }); },
  trudny(i){ BL.zapisz('h:' + HARD.set[i].c.id, hardOk(i)); },
  koniecTrudny(){ HARD.set.forEach((_, i) => { if (!HARD.chk[i] && HARD.ans[i].size) BL.trudny(i); }); },
  /* 10 zapisów do symulatora; po „Ćwicz” z tej zakładki najpierw te najczęściej mylone, reszta losowo */
  zestaw(typ, pula, id){
    const chce = BL.kolejka && BL.kolejka.typ === typ ? BL.kolejka.id : []; if (chce.length) BL.kolejka = null;
    const a = chce.map(k => pula.find(c => id(c) === k)).filter(Boolean).slice(0, 10);
    return shuffle(a.concat(shuffle(pula.filter(c => !a.includes(c))).slice(0, 10 - a.length)));
  },

  rozdzial(v){ const a = $(`#toc a[href="#${v}"]`); return a ? a.childNodes[0].textContent.trim() : v; },
  dzialy(k){ return Object.keys(DRAW_NAMES).filter(c => DRAW[c].m[k]); },
  poz(key, r){
    const typ = key[0], id = key.slice(2), x = {key, typ, id, proby:r[0], bledy:r[0] - r[1], dobrze:!!r[2], kat:r[3]};
    if (typ === 'p' || typ === 's'){ x.c = CASES.find(c => c.k === id); x.t = x.c && (id === 'afl' && typ === 'p' ? 'Trzepotanie przedsionków' : x.c.t); }
    else if (typ === 'h'){ x.c = HX.CASES.find(c => c.id === id); x.t = x.c && x.c.t; }
    else if (typ === 't') x.t = TTYPES[id] && TTYPES[id].n;
    else if (typ === 'q'){ x.dzial = id.split(':')[0]; x.q = (QUIZ[x.dzial] || []).find(q => BL.kq(x.dzial, q) === key); x.t = x.q && x.q.q; }
    return x;
  },
  /* od najczęściej mylonych: liczba błędów, potem odsetek; pozycje usunięte z notatki pomijamy */
  ranking(){
    const d = BL.dane();
    return Object.keys(d).filter(k => Array.isArray(d[k]) && d[k][0] > d[k][1]).map(k => BL.poz(k, d[k])).filter(x => x.t)
      .sort((a, b) => b.bledy - a.bledy || b.bledy/b.proby - a.bledy/a.proby || a.dobrze - b.dobrze || (a.key < b.key ? -1 : 1));
  },
  odm(n, a, b, c){ return n === 1 ? a : n % 10 >= 2 && n % 10 <= 4 && !(n % 100 >= 12 && n % 100 <= 14) ? b : c; },
  meta(x){
    const kat = x.kat ? CATS.filter(c => x.kat[c.id]).sort((a, b) => x.kat[b.id] - x.kat[a.id]).slice(0, 3).map(c => `${c.name.toLowerCase().replace(/^(qrs|st-t)/, s => s.toUpperCase())} (${x.kat[c.id]}×)`).join(', ') : '';
    return `<span class="bl-n">${x.bledy} ${BL.odm(x.bledy, 'błąd', 'błędy', 'błędów')} na ${x.proby} ${x.proby === 1 ? 'próbę' : BL.odm(x.proby, '', 'próby', 'prób')}</span>${x.dobrze ? '<span class="bl-ok">ostatnio dobrze</span>' : ''}<span class="pill">${x.typ === 'q' ? BL.rozdzial(x.dzial) : BL.RODZ[x.typ]}</span>${kat ? `<span class="hint bl-kat">Najczęściej źle: ${kat}</span>` : ''}`;
  },

  pokaz(){
    const el = $('#bledy-w'), wsz = BL.ranking(), typy = Object.keys(BL.RODZ).filter(t => wsz.some(x => x.typ === t));
    if (!wsz.length){ el.innerHTML = `<div class="card"><p>Lista jest jeszcze pusta. Błędy zapisują się od teraz: w <a href="#zaliczenie">symulatorze</a>, <a href="#trudne">trybie trudnym</a>, <a href="#trening">treningu podstaw</a>, losowaniu EKG i pytaniach na końcu rozdziałów.</p></div>`; return; }
    if (!typy.includes(BL.rodz)) BL.rodz = '';
    const lista = wsz.filter(x => (!BL.rodz || x.typ === BL.rodz) && (!BL.tylkoZle || !x.dobrze)), ma = t => lista.some(x => x.typ === t);
    const akcje = [['p', 'Losuj EKG z moich błędów'], ['s', 'Symulator z moich błędów'], ['h', 'Tryb trudny z moich błędów']].filter(a => ma(a[0]));
    el.innerHTML = `<div class="card"><div class="seg" role="group" aria-label="Rodzaj ćwiczenia"><button data-r="" class="${BL.rodz ? '' : 'on'}">Wszystkie (${wsz.length})</button>${typy.map(t => `<button data-r="${t}" class="${BL.rodz === t ? 'on' : ''}">${BL.RODZ[t]} (${wsz.filter(x => x.typ === t).length})</button>`).join('')}</div>
      <label class="bl-f"><input type="checkbox" id="bl-zle" ${BL.tylkoZle ? 'checked' : ''}> ukryj te, na które ostatnio odpowiadam dobrze</label>
      ${akcje.length ? `<div class="bl-akcje">${akcje.map((a, i) => `<button class="${i ? '' : 'primary'}" data-a="${a[0]}">${a[1]}</button>`).join('')}</div>` : ''}</div>
      ${lista.length ? '' : '<p class="hint">Brak pozycji przy tych ustawieniach. Na wszystkie odpowiadasz ostatnio dobrze.</p>'}
      <ol class="bl-lista">${lista.slice(0, BL.ile).map((x, i) => `<li data-bk="${x.key}"><span class="bl-nr">${i + 1}.</span><div><div class="bl-t">${x.t}</div><div class="bl-meta">${BL.meta(x)}</div>${x.typ === 't' ? `<button data-t="${x.id}">Ćwicz te zadania</button>` : `<details><summary>${x.typ === 'q' ? 'Odpowiedz jeszcze raz' : 'Pokaż zapis i opis'}</summary><div class="bl-d"></div></details>`}</div></li>`).join('')}</ol>
      ${lista.length > BL.ile ? '<div class="row"><button id="bl-wiecej">Pokaż więcej</button></div>' : ''}`;
    $$('.seg button', el).forEach(b => b.onclick = () => { BL.rodz = b.dataset.r; BL.ile = 30; BL.pokaz(); $(`.seg [data-r="${BL.rodz}"]`, el).focus(); });
    $('#bl-zle').onchange = e => { BL.tylkoZle = e.target.checked; BL.pokaz(); $('#bl-zle').focus(); };
    if ($('#bl-wiecej')) $('#bl-wiecej').onclick = () => { BL.ile += 30; BL.pokaz(); };
    $$('details', el).forEach(d => d.ontoggle = () => { if (d.open && !d.dataset.ok){ d.dataset.ok = 1; BL.szczegoly($('.bl-d', d), lista.find(x => x.key === d.closest('li').dataset.bk)); } });
    $$('[data-a]', el).forEach(b => b.onclick = () => BL.cwicz(b.dataset.a, lista.filter(x => x.typ === b.dataset.a).map(x => x.id)));
    $$('[data-t]', el).forEach(b => b.onclick = () => BL.idz('trening', () => $(`#tr-types [data-t="${b.dataset.t}"]`).click(), '#tr-q'));
  },
  szczegoly(el, x){
    if (x.typ === 'q'){ el.innerHTML = `<div class="quiz bl-q" data-quiz="${x.dzial}"></div>`; el.firstChild._qs = [x.q]; renderQuiz(el.firstChild); return; }
    let spec, o = {cap:'25 mm/s · 10 mm/mV'}, opis;
    if (x.typ === 'p'){ const w = WAR.losuj(x.id), v = BL.dzialy(x.id).find(c => x.id !== 'normal' || c === 'arytmie'); spec = w.spec; opis = `<p>${w.d}</p>` + (v && x.id !== 'normal' ? `<p>Rozdział: <a href="#${v}">${BL.rozdzial(v)}</a></p>` : ''); }
    else if (x.typ === 's'){ const A = caseAnswer(x.c); spec = x.id;
      opis = `<p>${x.c.d}</p><ul class="bl-kl">${CATS.map(c => { const n = x.kat && x.kat[c.id]; return `<li><b>${c.name}:</b> ${c.o[Array.isArray(A[c.id]) ? A[c.id][0] : A[c.id]]}${n ? ` <span class="bl-n">${n}× źle</span>` : ''}</li>`; }).join('')}</ul>`; }
    else { spec = HX.mkSpec(x.c); const mm = x.c.mm || 25; o = {mm, cap:`${mm} mm/s · 10 mm/mV`}; opis = `<p><b>Poprawne:</b> ${x.c.cor.join(' + ')}.</p><p>${hardWhy(x.c, spec)}</p>`; }
    el.innerHTML = '<div class="fig"></div>' + opis; mountFig($('.fig', el), spec, '12', o);
  },
  /* przejście do innego widoku i dopiero wtedy akcja (route() działa po zmianie adresu) */
  idz(v, fn, cel){ addEventListener('hashchange', () => { fn(); $(cel).scrollIntoView({block:'start'}); }, {once:true}); location.hash = v; },
  cwicz(typ, id){
    if (typ === 's' || typ === 'h'){
      const v = typ === 's' ? 'zaliczenie' : 'trudne'; BL.kolejka = {typ, id};
      BL.idz(v, () => { if (BL.kolejka) (typ === 's' ? newExam : hardNew)(); }, typ === 's' ? '#exam' : '#hard'); return;
    }
    /* losowanie: mylone patologie + 2 inne z tych samych działów, żeby sam skład puli nie podpowiadał */
    const chap = Object.keys(DRAW_NAMES), inc = chap.filter(c => id.some(k => k !== 'normal' && DRAW[c].m[k])), use = inc.length ? inc : chap;
    const inne = [...new Set(use.flatMap(c => Object.keys(DRAW[c].m)))].filter(k => !id.includes(k));
    const o = [...new Set(use.flatMap(c => DRAW[c].o))], m = {};
    id.concat(shuffle(inne).slice(0, 2)).forEach(k => {
      m[k] = k === 'normal' ? o.map((l, i) => /^(Zapis prawidłowy|Rytm zatokowy)$/.test(l) ? i : -1).filter(i => i >= 0)
        : [...new Set(use.filter(c => DRAW[c].m[k]).flatMap(c => DRAW[c].m[k].map(j => o.indexOf(DRAW[c].o[j]))))]; });
    DRAW.bledy = {o, m, any:new Set(['normal'])};
    const el = $('#bledy-w'); el.innerHTML = '<div class="row"><button id="bl-wroc">← Wróć do listy błędów</button></div><p class="hint">W puli są patologie z Twojej listy i dwie inne, żeby odpowiedź nie była oczywista.</p><div class="draw card" data-draw="bledy"></div>';
    $('#bl-wroc').onclick = () => { BL.pokaz(); scrollTo(0, 0); };
    initDraw($('.draw', el)); scrollTo(0, 0);
  }
};
