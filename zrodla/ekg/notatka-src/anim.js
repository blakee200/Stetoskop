/* --- animacja: droga impulsu przez układ bodźcoprzewodzący (rozdziały: bloki AV, przewodzenie, arytmie) --- */
function initConduct(){
  $$('.cond[data-cset]').forEach(r => { if (!r.dataset.ok && !r.closest('[hidden]')){ r.dataset.ok = '1'; mountConduct(r); } });
}
function mountConduct(root){
  /* prosty diagram pionowy (współrzędne serca; cała grupa przesunięta o 60 px w prawo, żeby zmieścić stymulator po lewej) */
  const SEG = {
    INT: 'M70 58L70 112L210 112L210 160', BACH: 'M100 40L300 40',
    AVN: 'M210 160L210 192', HIS: 'M210 192L210 236',
    RBB: 'M210 236L210 252L118 380', LBM: 'M210 252L255 292',
    LAF: 'M255 292L350 304', LPF: 'M255 292L296 378',
    INT2: 'M140 112L210 112L210 160',
    SPR: 'M112 392L112 300', SPL: 'M112 392L300 392',
    SVL: 'M330 365L330 330', SVR: 'M330 365L228 365',
    KENT: 'M60 152L60 240', DEL: 'M60 240L60 300', CRL: 'M228 345L112 345', CRR: 'M196 345L330 345'
  };
  const SPOT = { SA: [70, 58, 9], RAT: [45, 100, 8], RVT: [112, 392, 8], VTO: [330, 365, 9], AV: [210, 176, 9], HISP: [210, 214, 8], PAC: [140, 112, 8] };
  const PATHO = { AVN: [210, 176, 17], HIS: [210, 214, 15], VT: [330, 365, 24], SA: [70, 58, 15], RBB: [164, 316, 16], LBM: [232, 272, 15], LAF: [304, 298, 16], LPF: [277, 336, 16], RA: [112, 87, 54], LA: [307, 87, 54], KENT: [60, 196, 18], PAC: [140, 112, 16] };
  const XS = { AV: [210, 176], HISP: [210, 214], RBB: [164, 316], LBM: [232, 272], LAF: [304, 298], LPF: [277, 336], SA: [70, 58], KENT: [60, 196] };
  const rect = (id, cls, x, y, w, hh) => `<rect id="${id}" x="${x}" y="${y}" width="${w}" height="${hh}" rx="26" class="${cls}"/>`;
  let h = `<svg class="cd-heart" viewBox="0 0 480 420" role="img" aria-label="Schemat układu bodźcoprzewodzącego: węzeł SA, przedsionki, węzeł AV, pęczek Hisa, odnogi">
  <g transform="translate(60 0)">
  ${rect('cd-SHOCK', 'cd-shock', 0, 0, 420, 420)}
  ${rect('cd-RAb', 'cd-ch', 30, 22, 165, 130)}${rect('cd-LAb', 'cd-ch', 225, 22, 165, 130)}${rect('cd-RVb', 'cd-ch', 30, 240, 175, 165)}${rect('cd-LVb', 'cd-ch', 215, 240, 175, 165)}
  ${rect('cd-RA', 'cd-f', 30, 22, 165, 130)}${rect('cd-LA', 'cd-f', 225, 22, 165, 130)}${rect('cd-RV', 'cd-f', 30, 240, 175, 165)}${rect('cd-LV', 'cd-f', 215, 240, 175, 165)}`;
  Object.keys(SEG).forEach(k => { if (!/^(INT2|SPR|SPL|SVL|SVR|KENT|DEL|CRL|CRR)$/.test(k)) h += `<path d="${SEG[k]}" class="cd-sk"/>`; });
  h += `<circle cx="70" cy="58" r="6" class="cd-nd"/><circle cx="210" cy="176" r="7" class="cd-nd"/><circle cx="210" cy="214" r="6" class="cd-nd"/>`;
  h += `<path id="cd-kentsk" d="${SEG.KENT}" class="cd-sk cd-kent" style="display:none"/><text id="cd-kentlbl" x="86" y="200" class="cd-t" style="display:none">droga dodatkowa</text><g id="cd-patho"></g>`;
  Object.keys(SEG).forEach(k => h += `<path id="cd-s-${k}" d="${SEG[k]}" pathLength="1" class="cd-ac" opacity="0"/><circle id="cd-h-${k}" r="6" class="cd-hd" opacity="0"/>`);
  Object.keys(SPOT).forEach(k => h += `<circle id="cd-p-${k}" cx="${SPOT[k][0]}" cy="${SPOT[k][1]}" r="${SPOT[k][2]}" class="cd-sp" opacity="0"/>`);
  const X = (id, x, y) => `<g id="cd-x-${id}" opacity="0" class="cd-x"><path d="M${x-10} ${y-10}L${x+10} ${y+10}M${x+10} ${y-10}L${x-10} ${y+10}"/></g>`;
  Object.keys(XS).forEach(k => h += X(k, XS[k][0], XS[k][1]));
  h += `<g id="cd-ring" opacity="0"><circle id="cd-ringc" cx="210" cy="176" r="15" class="cd-rc"/><circle id="cd-ringd" r="6" class="cd-rd"/></g>`;
  h += `<g class="cd-lbl">
    <text x="86" y="72" class="cd-t">węzeł SA</text><text x="226" y="181" class="cd-t">węzeł AV</text><text x="226" y="219" class="cd-t">pęczek Hisa</text>
    <text x="128" y="316" class="cd-t" text-anchor="end">prawa odnoga</text><text x="226" y="312" class="cd-t" text-anchor="middle">lewa<tspan x="226" dy="15">odnoga</tspan></text>
    <text x="350" y="326" class="cd-t cd-ts" text-anchor="middle">przednia</text><text x="290" y="396" class="cd-t cd-ts" text-anchor="end">tylna</text>
    <text x="112" y="140" class="cd-t cd-ts" text-anchor="middle">prawy przedsionek</text><text x="307" y="100" class="cd-t cd-ts" text-anchor="middle">lewy przedsionek</text>
    <text x="80" y="262" class="cd-t cd-ts" text-anchor="middle">prawa komora</text><text x="352" y="262" class="cd-t cd-ts" text-anchor="middle">lewa komora</text>
    <text id="cd-lblvt" x="330" y="399" class="cd-t cd-tb" text-anchor="middle" opacity="0">blizna</text></g></g>
<g class="cd-leads" id="cd-leads">
    <rect x="4" y="8" width="48" height="36" rx="9" class="cd-can"/><text x="28" y="31" class="cd-t cd-tc">ICD</text>
    <path id="cd-ldA" d="M28 44L28 100L102 100" class="cd-lead"/>
    <path id="cd-ldV" d="M28 44L28 392L172 392" class="cd-lead"/>
    <path id="cd-ldC" d="M112 392L172 392" class="cd-coil"/></g></svg>`;
  /* ---------- scenariusze (czasy w ms „czasu EKG”) ---------- */
  const A0 = () => ({ A: [], E: { ps: [], qs: [], sp: [], pl: [] } });
  const act = (S, id, t0, t1, c, o) => S.A.push(Object.assign({ id, t0, t1, c, k: 'seg' }, o || {}));
  const fl = (S, id, t0, t1, c) => act(S, id, t0, t1, c, { k: 'flash' });
  const fill = (S, id, t0, t1, c) => act(S, id, t0, t1, c, { k: 'fill' });
  function atria(S, t, src, lab){
    const c = src === 'ap' ? 'p' : src === 'ect' ? 'e' : 'n';
    if (src === 'ap'){ S.E.sp.push(t); fl(S, 'RAT', t - 20, t + 70, c); } else if (src === 'ect') fl(S, 'PAC', t - 30, t + 50, c); else fl(S, 'SA', t - 30, t + 50, c);
    act(S, 'BACH', t, t + 70, c); act(S, src === 'ect' ? 'INT2' : 'INT', t, t + 70, c); fill(S, 'RA', t + 5, t + 80, c); fill(S, 'LA', t + 40, t + 110, c);
    S.E.ps.push(src === 'ap' ? t + 12 : t); S.E.pl.push([src === 'ap' ? t + 57 : t + 45, lab || '', lab === '✕' ? 'acc' : '']);
  }
  function tail(S, tv, c, wide){
    act(S, 'RBB', tv - 20, tv + 5, c); act(S, 'LBM', tv - 20, tv - 5, c); act(S, 'LAF', tv - 5, tv + 20, c); act(S, 'LPF', tv - 5, tv + 20, c);
    act(S, 'PR1', tv + 5, tv + 40, c); act(S, 'PR2', tv + 5, tv + 40, c); act(S, 'PLA', tv + 20, tv + 45, c); act(S, 'PLB', tv + 20, tv + 45, c);
    fill(S, 'RV', tv, tv + 90, c); fill(S, 'LV', tv + 10, tv + 100, c); S.E.qs.push({ t: tv });
  }
  function conduct(S, t, o){ // t = początek P (przedsionki); o: pq, blk ('avn'|'his'|'dis'), dly
    const c = o.c || 'n', ta = t + 55, tv = t + (o.pq || 160);
    if (o.blk === 'dis') return;
    if (o.blk === 'avn'){ act(S, 'AVN', ta, ta + o.dly, c, { maxp: .65 }); act(S, 'XAV', ta + o.dly * .65, ta + o.dly * .65 + (o.xl || 900), 'b', { k: 'x' }); return; }
    act(S, 'AVN', ta, tv - 45, c);
    if (o.blk === 'his'){ act(S, 'HIS', tv - 45, tv - 5, c, { maxp: .55 }); act(S, 'XHISP', tv - 25, tv + 900, 'b', { k: 'x' }); return; }
    act(S, 'HIS', tv - 45, tv - 20, c); tail(S, tv, c);
  }
  function vb(S, tv, kind, tw){ // pobudzenie komór spoza układu: 'pace' (stymulator) | 'ect' (ognisko)
    const c = kind === 'pace' ? 'p' : 'e';
    if (kind === 'pace'){ S.E.sp.push(tv); fl(S, 'RVT', tv - 20, tv + 60, c); act(S, 'SPR', tv, tv + 120, c); act(S, 'SPL', tv, tv + 130, c); }
    else { fl(S, 'VTO', tv - 20, tv + 60, c); act(S, 'SVL', tv, tv + 120, c); act(S, 'SVR', tv, tv + 120, c); }
    fill(S, 'RV', tv + 10, tv + 120, c); fill(S, 'LV', tv + 30, tv + 150, c);
    S.E.qs.push({ t: tv, k: 'wide', tw: tw || { a: -.35 } });
  }
  const rep = (a, step, n) => Array.from({ length: n }, (_, i) => a + step * i);
  const SC = {};
  SC.norma = () => { const S = A0(); S.dur = 3300; rep(200, 800, 4).forEach(t => { atria(S, t); conduct(S, t, { pq: 160 }); });
    S.notes = [[200, 'Węzeł SA odpala → fala pobudzenia rozchodzi się po przedsionkach (załamek P).'], [255, 'Węzeł AV zatrzymuje impuls na chwilę (PQ 120–200 ms), żeby przedsionki zdążyły opróżnić się do komór.'], [330, 'Pęczek Hisa → odnogi → Purkinje: komory pobudzone prawie jednocześnie, QRS wąski (<120 ms).']];
    S.title = 'Rytm prawidłowy'; S.how = 'SA → przedsionki → węzeł AV (opóźnienie) → pęczek Hisa → odnogi → włókna Purkinjego → komory. Każdy P przewiedziony, PQ stały, QRS wąski.'; S.where = 'Brak patologii. Zwróć uwagę, gdzie impuls „zwalnia”: tylko w węźle AV.'; S.lead = 'none'; S.patho = []; return S; };
  SC.avb1 = () => { const S = A0(); S.dur = 4000; rep(200, 1000, 4).forEach(t => { atria(S, t); conduct(S, t, { pq: 320 }); });
    S.notes = [[200, 'Węzeł SA i przedsionki działają normalnie.'], [255, 'Węzeł AV przewodzi BARDZO wolno: impuls „utknął” w węźle ponad 200 ms.'], [480, 'Po opóźnieniu dalej normalna droga: wąski QRS. PQ = 320 ms, ale każdy P przewiedziony.']];
    S.title = 'Blok AV I°'; S.how = 'Impuls dochodzi do komór za każdym razem, ale zwłoka w węźle AV jest zbyt duża: PQ > 200 ms i stały.'; S.where = 'Patologia: węzeł AV (przedłużone opóźnienie). Nic nie jest zablokowane, nie wypada żaden QRS.'; S.lead = 'none'; S.patho = ['AVN']; return S; };
  SC.wenck = () => { const S = A0(); S.dur = 6300; const pq = [200, 290, 340, 0];
    rep(200, 750, 8).forEach((t, i) => { const q = pq[i % 4]; if (q){ atria(S, t); conduct(S, t, { pq: q }); } else { atria(S, t, 0, '✕'); conduct(S, t, { blk: 'avn', dly: 420 }); } });
    S.notes = [[200, 'P-P stałe. 1. cykl: PQ 200 ms.'], [950, '2. cykl: węzeł AV męczy się, PQ 290 ms.'], [1700, '3. cykl: PQ 340 ms, jeszcze dłużej.'], [2450, 'Impuls ginie w węźle AV: P bez QRS (pauza). Patrz na X w węźle.'], [3200, 'Po pauzie węzeł AV odpoczął: PQ znów krótki. Cykl od nowa (Wenckebach 4:3).']];
    S.title = 'Mobitz I (Wenckebach)'; S.how = 'PQ wydłuża się z każdym pobudzeniem, aż jeden P nie zostanie przewiedziony (pauza). Potem PQ wraca do wyjściowego. Odstępy RR skracają się przed pauzą.'; S.where = 'Patologia: sam węzeł AV (poziom nadkomorowy). Zwykle łagodny, często przechodzi bez leczenia.'; S.lead = 'none'; S.patho = ['AVN']; return S; };
  SC.mobitz2 = () => { const S = A0(); S.dur = 5700;
    rep(200, 800, 6).forEach((t, i) => { if (i % 3 === 2){ atria(S, t, 0, '✕'); conduct(S, t, { pq: 180, blk: 'his' }); } else { atria(S, t); conduct(S, t, { pq: 180 }); } });
    S.notes = [[200, 'PQ stałe (180 ms), przewodzenie przez węzeł AV prawidłowe.'], [1000, 'Drugi P też przewiedziony: PQ bez zmian.'], [1800, 'Trzeci P: impuls przechodzi przez węzeł AV, ale zatrzymuje się w układzie His-Purkinje (X). Nagła pauza BEZ wcześniejszego wydłużania PQ.'], [2600, 'Cykl się powtarza: przewodzenie 2:1 lub 3:2 jest groźne, bo może przejść w blok III°.']];
    S.title = 'Mobitz II'; S.how = 'PQ stałe, a nagle jeden P nie jest przewiedziony (bez wcześniejszego wydłużania). Najczęściej z szerokim QRS.'; S.where = 'Patologia: poniżej węzła AV (pęczek Hisa / odnogi). Rokowniczo gorszy: wskazanie do stymulatora.'; S.lead = 'none'; S.patho = ['HIS']; return S; };
  SC.iii_v = () => { const S = A0(); S.dur = 6200; rep(200, 800, 7).forEach(t => { atria(S, t, 0, '✕'); conduct(S, t, { pq: 180, blk: 'his' }); });
    [450, 2000, 3550, 5100].forEach(t => vb(S, t, 'ect', { a: -.25 }));
    S.notes = [[200, 'Przedsionki pracują w swoim rytmie (SA ~75/min), ale żaden impuls nie przechodzi do komór (X).'], [450, 'Komory „ratują się” same: ognisko zastępcze w mięśniu komór (czerwone), ~40/min, szeroki QRS.'], [900, 'Brak związku między P a QRS: dysocjacja przedsionkowo-komorowa. P-P stałe, R-R stałe, ale inne.']];
    S.title = 'Blok AV III° z rytmem komorowym'; S.how = 'Całkowity brak przewodzenia z przedsionków do komór. Przedsionki (SA) i komory (rytm zastępczy) pracują niezależnie.'; S.where = 'Patologia: pęczek Hisa / układ His-Purkinje. Rytm zastępczy z komór: wolny (20–40/min), szeroki QRS, niestabilny: wskazanie do stymulatora.'; S.lead = 'none'; S.patho = ['HIS']; return S; };
  SC.iii_j = () => { const S = A0(); S.dur = 5400; rep(200, 800, 6).forEach(t => { atria(S, t, 0, '✕'); conduct(S, t, { blk: 'avn', dly: 300 }); });
    [500, 1800, 3100, 4400].forEach(tv => { act(S, 'HISP', tv - 60, tv - 10, 'e', { k: 'flash' }); tail(S, tv, 'e'); });
    S.notes = [[200, 'Blok w węźle AV: P nie wchodzą dalej (X).'], [500, 'Rytm zastępczy z okolicy łącza AV / pęczka Hisa (czerwone) przejmuje komory: ~45/min, WĄSKI QRS (impuls idzie normalną drogą w dół).']];
    S.title = 'Blok AV III° z rytmem łączowym'; S.how = 'Jak III°, ale ognisko zastępcze leży wysoko (łącze AV): wąski QRS, częstość 40–60/min, bardziej stabilne.'; S.where = 'Patologia: węzeł AV. Ognisko zastępcze tuż pod blokiem: stąd wąski QRS.'; S.lead = 'none'; S.patho = ['AVN']; return S; };
  SC.vvi = () => { const S = A0(); S.dur = 5700; rep(200, 800, 7).forEach(t => { atria(S, t, 0, '✕'); conduct(S, t, { blk: 'his', pq: 180 }); });
    rep(600, 1000, 5).forEach(t => vb(S, t, 'pace'));
    S.notes = [[200, 'Blok III°: P nie przechodzą do komór (X). Własny rytm komór jest za wolny lub go brak.'], [600, 'Elektroda w koniuszku PK wysyła impuls (kolec, bursztynowy): komory są pobudzane z pominięciem bloku. 60/min.'], [700, 'Pobudzenie idzie przez mięsień, nie przez odnogi → szeroki QRS (jak blok LBBB), kolec przed QRS.']];
    S.title = 'Stymulator VVI'; S.how = 'Jedna elektroda w prawej komorze: stymulator wyczuwa komorę (V), stymuluje komorę (V), reaguje hamowaniem (I). Przedsionki pracują same, bez synchronizacji.'; S.where = 'Elektroda w koniuszku PK. Kolec stymulatora tuż przed szerokim QRS. Blok nadal jest (X), stymulator go omija.'; S.lead = 'V'; S.patho = ['HIS']; return S; };
  SC.ddd_sense = () => { const S = A0(); S.dur = 4600;
    rep(200, 850, 5).forEach(t => { atria(S, t); fl(S, 'RAT', t - 10, t + 60, 's'); conduct(S, t, { blk: 'avn', dly: 140 }); vb(S, t + 170, 'pace'); });
    S.notes = [[200, 'Węzeł SA działa. Elektroda przedsionkowa WYCZUWA P (zielony błysk) i odlicza opóźnienie AV (~170 ms).'], [370, 'Blok AV: impuls sam nie przechodzi. Po 170 ms stymulator pobudza komorę (kolec, bursztynowy).'], [1050, 'Komory podążają za przedsionkami: tracking. Częstość rośnie z wysiłkiem, bo rośnie rytm zatokowy.']];
    S.title = 'Stymulator DDD: wyczuty P → stymulacja komory'; S.how = 'Dwie elektrody (PP + PK). Stymulator wyczuwa P, po zaprogramowanym PQ stymuluje komorę (tryb VDD/DDD „P-śledzący”). Fizjologicznie: przedsionek i komora skurczają się po kolei.'; S.where = 'Elektroda w PP wyczuwa, w PK stymuluje. Blok (X) ciągle jest. Kolec tylko komorowy.'; S.lead = 'AV'; S.patho = ['AVN']; return S; };
  SC.ddd_ap = () => { const S = A0(); S.dur = 4100;
    rep(200, 1000, 4).forEach(t => { atria(S, t, 'ap'); conduct(S, t, { blk: 'avn', dly: 140 }); vb(S, t + 180, 'pace'); });
    S.notes = [[200, 'Węzeł SA jest za wolny (lub chory): pierwszy kolec idzie z elektrody w przedsionku, pobudza przedsionki (mały P po kolcu).'], [380, 'Po AV delay (180 ms) drugi kolec z PK pobudza komory: szeroki QRS.'], [1200, 'Dwa kolce na stripie: A-pacing + V-pacing (AP-VP). Rytm 60/min.']];
    S.title = 'Stymulator DDD: stymulacja przedsionka i komory'; S.how = 'Choroba węzła zatokowego z blokiem AV: stymulator zastępuje obie części układu. Dwa kolce: przed P i przed QRS.'; S.where = 'Elektroda w PP (stymuluje przedsionek) i w PK (stymuluje komorę). Opóźnienie AV programowane (~180 ms).'; S.lead = 'AV'; S.patho = ['SA']; return S; };
  SC.avnrt = () => { const S = A0(); S.dur = 5400;
    atria(S, 200); conduct(S, 200, { pq: 160 });
    atria(S, 1000, 0, 'P′'); conduct(S, 1000, { pq: 400 });
    const tvs = rep(1400, 320, 7);
    tvs.forEach((tv, i) => { if (i){ act(S, 'HIS', tv - 45, tv - 20, 'e'); tail(S, tv, 'e'); S.E.qs.pop(); S.E.qs.push({ t: tv, tw: { a: .12 } }); }
      act(S, 'INT', tv, tv + 60, 'e', { rev: 1 }); fill(S, 'RA', tv + 10, tv + 80, 'e'); fill(S, 'LA', tv + 30, tv + 100, 'e'); });
    act(S, 'XAV', 3750, 4600, 'b', { k: 'x' });
    atria(S, 4300); conduct(S, 4300, { pq: 160 });
    S.ring = { cx: 210, cy: 176, r: 15, t0: 1100, t1: 3700, per: 320 };
    S.notes = [[200, 'Rytm zatokowy: droga jak zwykle.'], [1000, 'Przedwczesny impuls trafia w węźle AV na „wolną” drogę (PQ 400 ms): szybka droga jest jeszcze niedostępna.'], [1400, 'Impuls wraca „szybką” drogą w górę i znów w dół: kołowanie (re-entry) w węźle AV, ~190/min. QRS wąski, P schowany w QRS (przedsionki pobudzane wstecznie).'], [3750, 'Adenozyna / próba Valsalvy: blok w pętli (X) kończy tachykardię; wraca rytm zatokowy.']];
    S.title = 'AVNRT: re-entry w węźle AV'; S.how = 'Dwie drogi w węźle AV (wolna i szybka) tworzą pętlę. Impuls krąży, a przy każdym obrocie pobudza komory (w dół) i przedsionki (wstecz) jednocześnie. Częstość 150–220/min, wąski QRS.'; S.where = 'Patologia: pętla re-entry w obrębie węzła AV (czerwony okrąg). Brak widocznego P lub P′ tuż za QRS.'; S.lead = 'none'; S.patho = ['AVN']; return S; };
  SC.icd_vt = () => { const S = A0(); S.dur = 7700;
    [200, 1000].forEach(t => { atria(S, t); conduct(S, t, { pq: 160 }); });
    rep(1700, 330, 6).forEach(tv => vb(S, tv, 'ect', { a: 0 }));
    [1900, 2800].forEach(t => { atria(S, t); S.A.push({ id: 'XAV', t0: t + 40, t1: t + 700, c: 'b', k: 'x' }); });
    rep(3700, 290, 6).forEach(tv => vb(S, tv, 'pace', { a: 0 }));
    [5850, 6650].forEach(t => { atria(S, t); conduct(S, t, { pq: 160 }); });
    S.ring = { cx: 330, cy: 365, r: 20, lbl: 1, t0: 1700, t1: 5300, per: 330 };
    S.notes = [[200, 'Rytm zatokowy, narzędzie ICD tylko „słucha” (elektrody w PP i PK).'], [1700, 'Blizna w lewej komorze: pętla re-entry (czerwone kółko) generuje szybkie, szerokie QRS ~180/min = tachykardia komorowa (VT). P biegną niezależnie.'], [3000, 'ICD wykrywa szybki rytm i najpierw stara się go przerwać bezboleśnie.'], [3700, 'ATP (stymulacja antytachykardialna): seria kolców z PK, ~10% szybciej niż VT. Przechwytują komorę i rozbijają pętlę.'], [5300, 'Pętla przerwana: VT ustaje.'], [5850, 'Wraca rytm zatokowy z wąskim QRS. Gdyby ATP zawiodło, ICD wykonałby kardiowersję (wstrząs).']];
    S.title = 'ICD: VT i stymulacja antytachykardialna (ATP)'; S.how = 'ICD = stymulator + defibrylator. Wykrywa VT/VF po częstości. VT: najpierw ATP (szybkie kolce), potem kardiowersja prądem. VF: od razu defibrylacja.'; S.where = 'Patologia: blizna pozawałowa w LK z pętlą re-entry (czerwone kółko). Elektroda PK z cewką defibrylującą (gruba linia) i puszka ICD.'; S.lead = 'ICD'; S.patho = ['VT']; return S; };
  SC.icd_vf = () => { const S = A0(); S.dur = 7000;
    [200, 1000].forEach(t => { atria(S, t); conduct(S, t, { pq: 160 }); });
    S.vfw = [1750, 4400]; S.shock = 4400;
    act(S, 'SHOCK', 4400, 4560, 'sh', { k: 'flash' });
    [5300, 6100].forEach(t => { atria(S, t); conduct(S, t, { pq: 160 }); });
    S.notes = [[200, 'Rytm zatokowy.'], [1750, 'Migotanie komór (VF): wiele chaotycznych fal naraz, brak skurczu = zatrzymanie krążenia. Na EKG nieregularna falująca linia.'], [3200, 'ICD rozpoznaje VF i ładuje kondensator.'], [4400, 'WYŁADOWANIE (do ~40 J): prąd z cewki w PK do puszki depolaryzuje cały mięsień naraz i kasuje wszystkie fale re-entry.'], [4800, 'Chwila ciszy (asystolia poszokowa), potem węzeł SA przejmuje rytm.'], [5300, 'Rytm zatokowy wraca.']];
    S.title = 'ICD: migotanie komór i wstrząs'; S.how = 'W VF wiele ognisk re-entry krąży chaotycznie. Jedyny ratunek: defibrylacja. ICD robi to sam, w ciągu kilkunastu sekund.'; S.where = 'Patologia: cały mięsień komór (migotanie). Prąd płynie między cewką w PK a puszką ICD pod skórą.'; S.lead = 'ICD'; S.patho = ['VT']; return S; };
  /* ---------- odnogi i wiązki ---------- */
  const PM = { RBB: .47, LBM: .5, LAF: .45, LPF: .5 }, NT = { RBB: [-20, 5], LBM: [-20, -5], LAF: [-5, 20], LPF: [-5, 20] };
  function bun(S, t, o){ // o: b (zablokowane odcinki), skip, late [[id,od,do]], rv/lv [od,do,kolor], k, tw
    const tv = t + 160; atria(S, t); act(S, 'AVN', t + 55, tv - 45, 'n'); act(S, 'HIS', tv - 45, tv - 20, 'n');
    ['RBB', 'LBM', 'LAF', 'LPF'].forEach(id => { const a = NT[id][0], b = NT[id][1];
      if ((o.b || []).includes(id)){ act(S, id, tv + a, tv + b, 'n', { maxp: PM[id] }); act(S, 'X' + id, tv + a + 10, tv + 900, 'b', { k: 'x' }); }
      else if (!(o.skip || []).includes(id)) act(S, id, tv + a, tv + b, 'n'); });
    (o.late || []).forEach(l => act(S, l[0], tv + l[1], tv + l[2], 'e'));
    fill(S, 'RV', tv + o.rv[0], tv + o.rv[1], o.rv[2]); fill(S, 'LV', tv + o.lv[0], tv + o.lv[1], o.lv[2]);
    S.E.qs.push({ t: tv, k: o.k, tw: o.tw });
  }
  const bunSc = (title, how, where, lead2, o, notes, patho) => () => { const S = A0(); S.dur = 3000; rep(200, 900, 3).forEach(t => bun(S, t, o));
    S.notes = notes; S.title = title; S.how = how; S.where = where; S.lead = 'none'; S.patho = patho; S.lead2 = lead2; return S; };
  SC.rbbb = bunSc('Blok prawej odnogi (RBBB)', 'Impuls normalnie dochodzi do pęczka Hisa, ale prawa odnoga nie przewodzi. Lewa komora pobudza się pierwsza, prawa dopiero „z drugiej ręki”, przez mięsień przegrody. QRS ≥ 120 ms, w V1 rSR′ („uszy królika”), T ujemny.',
    'Patologia: prawa odnoga (czerwony X). Czerwona, wolna fala przez przegrodę = opóźnione pobudzenie prawej komory (drugi załamek R′).', 'V1',
    { b: ['RBB'], late: [['CRL', 25, 110]], rv: [60, 140, 'e'], lv: [10, 100, 'n'], k: 'rsr', tw: { a: -.3 } },
    [[200, 'SA → przedsionki → węzeł AV → pęczek Hisa: bez zmian.'], [340, 'Prawa odnoga zablokowana (X): impuls nie dociera nią do prawej komory.'], [390, 'Lewa komora pobudza się szybko (niebieska), prawa dopiero po chwili przez przegrodę (czerwona): późny zespół R′ w V1.']], ['RBB']);
  SC.lbbb = bunSc('Blok lewej odnogi (LBBB)', 'Zablokowany pień lewej odnogi. Prawa komora pobudza się pierwsza, a fala wędruje wolno przez przegrodę do lewej komory. QRS ≥ 120 ms, w V6 szeroki, wierzchołkowany R bez q, T ujemny. Zawsze szukaj przyczyny (zawał, kardiomiopatia).',
    'Patologia: pień lewej odnogi (czerwony X). Obie wiązki lewej odnogi są odcięte, więc lewa komora pobudza się „okrężną” drogą przez mięsień.', 'V6',
    { b: ['LBM'], skip: ['LAF', 'LPF'], late: [['CRR', 25, 120], ['LAF', 70, 110], ['LPF', 70, 110]], rv: [0, 90, 'n'], lv: [50, 150, 'e'], k: 'lb6', tw: { a: -.4 } },
    [[200, 'Impuls dociera do pęczka Hisa normalnie.'], [340, 'Lewa odnoga zablokowana (X). Prawa komora pobudza się pierwsza (niebieska).'], [400, 'Fala przechodzi powoli przez przegrodę do lewej komory (czerwona): szeroki QRS, zaburzona repolaryzacja.']], ['LBM']);
  SC.lafb = bunSc('Blok przedniej wiązki lewej (LAFB)', 'Zablokowana jest przednia wiązka lewej odnogi. Lewa komora pobudza się najpierw tylną wiązką (do dołu i do tyłu), a dopiero potem ściana przednio-górna. Wypadkowy wektor skręca w górę: oś lewa (ok. −45°), w II i III rS. QRS wąski.',
    'Patologia: wiązka przednia (czerwony X). Pobudzenie ściany przednio-górnej opóźnione, ale nadal przez układ, dlatego QRS pozostaje wąski.', 'II',
    { b: ['LAF'], rv: [0, 90, 'n'], lv: [10, 110, 'e'], k: 'lafbII' },
    [[200, 'Droga jak zwykle do pęczka Hisa i podziału na odnogi.'], [340, 'Wiązka przednia lewej odnogi nie przewodzi (X); wiązka tylna działa.'], [400, 'Ściana przednio-górna pobudza się z opóźnieniem (czerwona): oś lewa, QRS wąski.']], ['LAF']);
  SC.lpfb = bunSc('Blok tylnej wiązki lewej (LPFB)', 'Zablokowana jest tylna wiązka lewej odnogi (rzadki, bo wiązka jest gruba i dobrze ukrwiona). Pobudzenie rusza przednią wiązką, wektor skręca w dół i w prawo: oś prawa (> +90°), w I rS, w III qR. Rozpoznajesz po wykluczeniu przerostu prawej komory.',
    'Patologia: wiązka tylna (czerwony X). Ściana tylno-dolna pobudza się późno.', 'I',
    { b: ['LPF'], rv: [0, 90, 'n'], lv: [10, 110, 'e'], k: 'lafbII' },
    [[200, 'Droga jak zwykle do pęczka Hisa.'], [340, 'Wiązka tylna nie przewodzi (X); przednia działa.'], [400, 'Ściana tylno-dolna pobudza się z opóźnieniem: oś prawa, QRS wąski.']], ['LPF']);
  SC.bifasc = bunSc('Blok dwuwiązkowy: RBBB + LAFB', 'Zablokowane są prawa odnoga i przednia wiązka lewej. Do komór impuls dochodzi tylko jedną drogą: tylną wiązką lewej odnogi. Obraz: RBBB + oś lewa. Grozi blokiem III° (gdy padnie ostatnia wiązka), dlatego jest sygnałem alarmowym.',
    'Patologia: dwa zablokowane odcinki (czerwone X). Pozostała tylko wiązka tylna lewej: „ostatnia linia” przewodzenia.', 'V1',
    { b: ['RBB', 'LAF'], late: [['CRL', 25, 110]], rv: [60, 140, 'e'], lv: [10, 110, 'e'], k: 'rsr', tw: { a: -.3 } },
    [[200, 'Impuls dochodzi do pęczka Hisa.'], [340, 'Dwa odcinki zablokowane (X): prawa odnoga i wiązka przednia.'], [400, 'Cała praca spada na wiązkę tylną lewej odnogi. Gdy ona też padnie: blok AV III°.']], ['RBB', 'LAF']);
  /* ---------- przedsionki, drogi dodatkowe, ektopie ---------- */
  SC.sa_block = () => { const S = A0(); S.dur = 5800; [200, 1000, 4200, 5000].forEach(t => { atria(S, t); conduct(S, t, { pq: 160 }); });
    act(S, 'XSA', 1750, 2800, 'b', { k: 'x' }); act(S, 'HISP', 3040, 3090, 'e', { k: 'flash' }); tail(S, 3100, 'e');
    S.notes = [[200, 'Rytm zatokowy.'], [1750, 'Węzeł SA nie wytwarza lub nie przekazuje impulsu (X): brak P i brak QRS: pauza.'], [3040, 'Po ok. 2,3 s zastępczy ośrodek w łączu AV przejmuje rytm: wąski QRS bez P.'], [4200, 'Węzeł SA wraca do pracy.']];
    S.title = 'Zatrzymanie zatokowe / blok SA'; S.how = 'Węzeł SA przestaje wysyłać impulsy (zatrzymanie) lub impuls nie wychodzi z węzła do przedsionka (blok SA). Na EKG pauza bez P, w blok SA pauza jest wielokrotnością P-P. Zwykle ratuje rytm łączowy.'; S.where = 'Patologia: węzeł SA (czerwony X). Reszta układu jest zdrowa i „czeka na rozkaz”.'; S.lead = 'none'; S.patho = ['SA']; S.lead2 = 'II'; return S; };
  SC.wpw = () => { const S = A0(); S.dur = 3000; S.kent = 1;
    rep(200, 900, 3).forEach(t => { atria(S, t); const tv = t + 100; act(S, 'KENT', t + 55, t + 95, 'e'); act(S, 'AVN', t + 55, tv + 30, 'n'); act(S, 'HIS', tv + 30, tv + 55, 'n');
      act(S, 'DEL', tv, tv + 60, 'e'); fill(S, 'RV', tv, tv + 120, 'e'); fill(S, 'LV', tv + 50, tv + 140, 'n');
      act(S, 'RBB', tv + 55, tv + 80, 'n'); act(S, 'LBM', tv + 55, tv + 70, 'n'); act(S, 'LAF', tv + 70, tv + 95, 'n'); act(S, 'LPF', tv + 70, tv + 95, 'n'); S.E.qs.push({ t: tv, k: 'delta' }); });
    S.notes = [[200, 'Impuls z przedsionków rusza dwiema drogami naraz: węzłem AV (wolno) i pęczkiem Kenta (szybko, czerwony).'], [260, 'Droga dodatkowa nie zwalnia: komora zaczyna się pobudzać zbyt wcześnie (krótki PQ, fala delta).'], [330, 'Potem dołącza impuls z węzła AV i pobudzenie kończy się normalną drogą: QRS poszerzony, delta na początku.']];
    S.title = 'WPW: preekscytacja'; S.how = 'Dodatkowe połączenie przedsionek–komora (pęczek Kenta) omija opóźniający węzeł AV. Skutek: PQ < 120 ms, fala delta (łagodne wejście w QRS), poszerzony QRS. Groźne, bo w AF impulsy lecą do komór bez hamulca.'; S.where = 'Patologia: pęczek Kenta (czerwona droga po lewej, między przedsionkiem a komorą).'; S.lead = 'none'; S.patho = ['KENT']; S.lead2 = 'II'; return S; };
  SC.avrt = () => { const S = A0(); S.dur = 5000; S.kent = 1;
    const wp = t => { atria(S, t); const tv = t + 100; act(S, 'KENT', t + 55, t + 95, 'e'); act(S, 'AVN', t + 55, tv + 30, 'n'); act(S, 'HIS', tv + 30, tv + 55, 'n'); act(S, 'DEL', tv, tv + 60, 'e');
      fill(S, 'RV', tv, tv + 120, 'e'); fill(S, 'LV', tv + 50, tv + 140, 'n'); act(S, 'RBB', tv + 55, tv + 80, 'n'); act(S, 'LBM', tv + 55, tv + 70, 'n'); act(S, 'LAF', tv + 70, tv + 95, 'n'); act(S, 'LPF', tv + 70, tv + 95, 'n'); S.E.qs.push({ t: tv, k: 'delta' }); };
    wp(200);
    atria(S, 1000, 'ect', 'P′'); act(S, 'XKENT', 1050, 2100, 'b', { k: 'x' }); act(S, 'AVN', 1055, 1255, 'n'); act(S, 'HIS', 1255, 1280, 'n'); tail(S, 1300, 'n');
    rep(1300, 300, 5).forEach((tv, i) => { act(S, 'KENT', tv + 30, tv + 80, 'e', { rev: 1 }); fill(S, 'RA', tv + 70, tv + 130, 'e'); fill(S, 'LA', tv + 90, tv + 150, 'e');
      if (i < 4){ const n = tv + 300; act(S, 'AVN', n - 190, n - 45, 'e'); act(S, 'HIS', n - 45, n - 20, 'e'); tail(S, n, 'e'); } });
    act(S, 'XAV', 2900, 3600, 'b', { k: 'x' }); wp(3600);
    S.ring = null;
    S.notes = [[200, 'Rytm zatokowy z preekscytacją (delta) jak w WPW.'], [1000, 'Przedwczesny P′ trafia w pęczek Kenta w czasie refrakcji (X): idzie tylko przez węzeł AV.'], [1300, 'Pobudzone komory wracają do przedsionka pęczkiem Kenta (czerwona strzałka w górę) i znów przez węzeł AV w dół: pętla re-entry, ~190/min, wąski QRS.'], [2900, 'Adenozyna blokuje węzeł AV (X) i pętla się kończy.']];
    S.title = 'AVRT ortodromowy (WPW)'; S.how = 'Pętla: węzeł AV w dół, pęczek Kenta w górę. Wąski QRS, częstoskurcz miarowy 150–250/min. Po powrocie do rytmu zatokowego znów widać deltę.'; S.where = 'Patologia: pęczek Kenta (po lewej) razem z węzłem AV tworzą pętlę re-entry.'; S.lead = 'none'; S.patho = ['KENT', 'AVN']; S.lead2 = 'II'; return S; };
  SC.afl = () => { const S = A0(); S.dur = 3800; S.F = 200; S.ring = { cx: 130, cy: 98, r: 28, t0: 200, t1: 3600, per: 200 };
    for (let k = 0; k < 17; k++){ const f = 200 + 200 * k; fill(S, 'RA', f, f + 90, 'e'); fill(S, 'LA', f + 60, f + 130, 'e');
      if (k % 2 === 0) conduct(S, f, { pq: 170 }); else conduct(S, f, { blk: 'avn', dly: 100, xl: 160 }); }
    S.notes = [[200, 'W prawym przedsionku krąży fala re-entry (czerwony okrąg), ~300 obrotów/min: piłokształtne fale F.'], [370, 'Węzeł AV przepuszcza co drugą falę (przewodzenie 2:1): komory 150/min, miarowo.'], [1500, 'Węzeł AV chroni komory przed 300/min. Blok 2:1 to jego fizjologiczny filtr.']];
    S.title = 'Trzepotanie przedsionków 2:1'; S.how = 'Duża pętla re-entry w prawym przedsionku (wokół zastawki trójdzielnej). Przedsionki ~300/min, do komór dociera co 2. (lub 3., 4.) fala: częstość komór ~150/min, regularna.'; S.where = 'Patologia: pętla re-entry w prawym przedsionku (czerwony okrąg). Węzeł AV jest zdrowy i tylko filtruje.'; S.lead = 'none'; S.patho = []; S.lead2 = 'II'; return S; };
  SC.af = () => { const S = A0(); S.dur = 4200; S.afw = [150, 4100]; S.f = 1;
    [420, 900, 1150, 1750, 2100, 2800, 3150, 3700].forEach(tv => conduct(S, tv - 160, { pq: 160 }));
    S.notes = [[150, 'W przedsionkach wiele chaotycznych fal naraz (czerwone migotanie): brak skoordynowanego skurczu, brak P.'], [420, 'Do węzła AV bombarduje ~400-600 impulsów/min. Przepuszcza je nieregularnie.'], [1200, 'Skutek: QRS wąskie, ale całkowicie niemiarowe (RR zmienne), linia izoelektryczna drży (fale f).']];
    S.title = 'Migotanie przedsionków (AF)'; S.how = 'Chaotyczna czynność przedsionków (> 350/min, zwykle z żył płucnych). Brak załamków P, fale f, całkowicie niemiarowe RR. Zastój krwi w przedsionku: ryzyko zatorów, anty-koagulacja.'; S.where = 'Patologia: oba przedsionki (migotanie). Węzeł AV i komory są zdrowe: o rytmie komór decyduje to, ile impulsów węzeł AV przepuści.'; S.lead = 'none'; S.patho = []; S.lead2 = 'II'; return S; };
  SC.pac = () => { const S = A0(); S.dur = 4300; [200, 1000, 2350, 3150].forEach(t => { atria(S, t); conduct(S, t, { pq: 160 }); });
    atria(S, 1500, 'ect', 'P′'); conduct(S, 1500, { pq: 180 });
    S.notes = [[200, 'Rytm zatokowy.'], [1500, 'Ognisko w przedsionku (czerwone) odpala przedwcześnie: inny kształt P′ i krótsza przerwa. Dalej impuls idzie normalną drogą: wąski QRS.'], [1900, 'Ognisko „zerowało” węzeł SA, więc pauza po dodatkowym jest niepełna (węzeł zaczyna odliczać od nowa).']];
    S.title = 'Dodatkowe pobudzenie nadkomorowe (SVES/PAC)'; S.how = 'Przedwczesny P′ o innym kształcie, po nim wąski QRS (rzadko bez QRS, gdy węzeł AV jest w refrakcji). Pauza po nim jest niepełna.'; S.where = 'Patologia: ognisko ektopowe w przedsionku (czerwone). Reszta drogi prawidłowa.'; S.lead = 'none'; S.patho = ['PAC']; S.lead2 = 'II'; return S; };
  SC.pvc = () => { const S = A0(); S.dur = 4200; [200, 1000, 2600, 3400].forEach(t => { atria(S, t); conduct(S, t, { pq: 160 }); });
    vb(S, 1650, 'ect', { a: -.4 }); atria(S, 1800, 0, '✕'); conduct(S, 1800, { blk: 'avn', dly: 100, xl: 500 });
    S.notes = [[200, 'Rytm zatokowy.'], [1650, 'Ognisko w mięśniu komory (czerwone) odpala przedwcześnie: szeroki, dziwny QRS bez P przed nim, T przeciwny.'], [1800, 'Następny P trafia w refrakcję komór (X): nie przechodzi. Pauza kompensacyjna: PVC + pauza = dwa normalne odstępy RR.']];
    S.title = 'Dodatkowe pobudzenie komorowe (PVC/VES)'; S.how = 'Przedwczesne, szerokie QRS (> 120 ms) bez P, z przeciwnym T. Zwykle z pełną pauzą kompensacyjną. Pojedyncze są częste i zwykle łagodne.'; S.where = 'Patologia: ognisko w mięśniu komory (czerwone kółko), poza układem przewodzącym: stąd szeroki QRS.'; S.lead = 'none'; S.patho = ['VT']; S.lead2 = 'II'; return S; };
  SC.rsa = () => { const S = A0(); const iv = [1000, 880, 780, 740, 800, 920, 1040], ts = [200]; iv.forEach(d => ts.push(ts[ts.length - 1] + d)); S.dur = ts[ts.length - 1] + 700;
    ts.forEach(t => { atria(S, t); conduct(S, t, { pq: 160 }); });
    S.notes = [[200, 'Rytm zatokowy: każde pobudzenie startuje w węźle SA i idzie zwykłą drogą (P, PQ i QRS takie same).'], [1200, 'Wdech: nerw błędny słabnie, węzeł SA „ładuje się” szybciej → kolejne odstępy R–R coraz krótsze.'], [3800, 'Wydech: nerw błędny wraca, węzeł SA zwalnia → R–R coraz dłuższe. Nic nie przychodzi „za wcześnie”, nic nie wypada.']];
    S.title = 'Niemiarowość zatokowa oddechowa'; S.how = 'Zmienia się tylko tempo węzła SA (płynnie, z oddechem). P ma zawsze ten sam kształt, PQ jest stały, różnica P–P > 0,12 s. U młodych to norma; znika przy wstrzymaniu oddechu.'; S.where = 'Brak patologii: węzeł SA reaguje na nerw błędny, który „falując” z oddechem przyspiesza i zwalnia rytm.'; S.lead = 'none'; S.patho = []; S.lead2 = 'II'; return S; };
  SC.bigem = () => { const S = A0(); S.dur = 4300; [200, 1800, 3400].forEach(t => { atria(S, t); conduct(S, t, { pq: 160 }); });
    [840, 2440].forEach(tv => vb(S, tv, 'ect', { a: -.4 })); [1000, 2600].forEach(t => { atria(S, t, 0, '✕'); conduct(S, t, { blk: 'avn', dly: 100, xl: 500 }); });
    S.notes = [[200, 'Pobudzenie zatokowe.'], [840, 'Zaraz po nim ognisko w komorze odpala za wcześnie: szeroki QRS (VES).'], [1000, 'Zatokowe P przychodzi o czasie, ale komory są jeszcze w refrakcji (X): pauza pełna.'], [1800, 'I znowu: zatokowe → VES → pauza. Co drugie pobudzenie jest komorowe: bigeminia.']];
    S.title = 'Bigeminia komorowa'; S.how = 'Na zmianę: pobudzenie zatokowe i przedwczesne komorowe (N–V–N–V). Przy krótkim sprzężeniu VES słabo napełnia komorę: tętno obwodowe bywa o połowę wolniejsze (deficyt tętna).'; S.where = 'Patologia: ognisko w mięśniu komory (czerwone), które odpala po każdym pobudzeniu zatokowym.'; S.lead = 'none'; S.patho = ['VT']; S.lead2 = 'II'; return S; };
  SC.pacbl = () => { const S = A0(); S.dur = 4300; [200, 1000, 2350, 3150].forEach(t => { atria(S, t); conduct(S, t, { pq: 160 }); });
    atria(S, 1450, 'ect', 'P′'); conduct(S, 1450, { blk: 'avn', dly: 90, xl: 500 });
    S.notes = [[200, 'Rytm zatokowy.'], [1450, 'Ognisko w przedsionku odpala bardzo wcześnie: P′ wpada w załamek T poprzedniego pobudzenia.'], [1520, 'Węzeł AV jest jeszcze w refrakcji (X): P′ nie przechodzi do komór, brak QRS.'], [2350, 'P′ zresetował węzeł SA, więc następne P przychodzi po ok. 1 cyklu: pauza krótsza niż 2 × P–P.']];
    S.title = 'Zablokowane pobudzenie nadkomorowe'; S.how = 'Przedwczesny P′ (często schowany w T: „garb” na T) bez QRS i pauza. Nie mylić z blokiem AV II°: tam P–P są równe, a P bez QRS przychodzi o czasie.'; S.where = 'Patologia: ognisko w przedsionku (czerwone). Węzeł AV jest zdrowy, tylko jeszcze nie odpoczął po poprzednim pobudzeniu.'; S.lead = 'none'; S.patho = ['PAC']; S.lead2 = 'II'; return S; };
  const GSETS = { bloki: [['Przewodzenie', [['norma', 'Norma'], ['avb1', 'Blok AV I°'], ['wenck', 'Mobitz I'], ['mobitz2', 'Mobitz II'], ['iii_v', 'III° (rytm komorowy)'], ['iii_j', 'III° (rytm łączowy)']]],
    ['Stymulatory', [['vvi', 'VVI'], ['ddd_sense', 'DDD: P → V'], ['ddd_ap', 'DDD: A + V']]],
    ['Re-entry / ICD', [['avnrt', 'AVNRT'], ['icd_vt', 'VT + ATP'], ['icd_vf', 'VF + wstrząs']]], ['Węzeł SA', [['sa_block', 'Zatrzymanie zatokowe']]]],
    bbb: [['Odnogi i wiązki', [['norma', 'Norma'], ['rbbb', 'RBBB'], ['lbbb', 'LBBB'], ['lafb', 'LAFB'], ['lpfb', 'LPFB'], ['bifasc', 'RBBB + LAFB']]]],
    aryt: [['Przedsionki', [['af', 'AF'], ['afl', 'Trzepotanie 2:1'], ['pac', 'Dodatkowe nadkomorowe (SVES)'], ['avnrt', 'AVNRT']]], ['Droga dodatkowa', [['wpw', 'WPW'], ['avrt', 'AVRT']]], ['Komory / ICD', [['pvc', 'Dodatkowe komorowe (VES)'], ['icd_vt', 'VT + ATP'], ['icd_vf', 'VF + wstrząs']]]],
    niem: [['Rytm zatokowy', [['norma', 'Miarowy'], ['rsa', 'Niemiarowość oddechowa'], ['sa_block', 'Zatrzymanie / blok SA']]], ['Ekstrasystolie', [['pac', 'SVES'], ['pacbl', 'Zablokowany SVES'], ['pvc', 'VES'], ['bigem', 'Bigeminia komorowa']]], ['Do odróżnienia', [['wenck', 'Mobitz I'], ['af', 'AF']]]] };
  const GROUPS = GSETS[root.dataset.cset] || GSETS.bloki;
  /* ---------- EKG ---------- */
  function ecg(sc){
    const E = sc.E, S = { dur: sc.dur, ps: E.ps, qs: E.qs, sp: E.sp, lo: -.7, hi: 1.4, p: { a: .13 }, f: sc.f, F: sc.F, mx: 9, aria: 'Pasek EKG: ' + sc.title };
    const pts = trace(S);
    if (sc.vfw) pts.forEach(p => { const t = p[0]; if (t >= sc.vfw[0] && t < sc.vfw[1]){ const e = Math.min(1, (t - sc.vfw[0]) / 150) * Math.min(1, (sc.vfw[1] - t) / 100);
      p[1] += e * (.55 * Math.sin(t / 37) * (.6 + .4 * Math.sin(t / 290)) + .25 * Math.sin(t / 17 + 1) + .12 * Math.sin(t / 9)); }
      if (sc.shock && t >= sc.shock && t < sc.shock + 40) p[1] += (t - sc.shock < 14 ? 1.25 : -1.0) * Math.exp(-(t - sc.shock) / 30); });
    S.pts = pts;
    S.lab2 = E.pl.filter(l => l[1]).map(l => [l[0], l[1], l[2]]);
    S.lab = sc.lead2 ? [[150, 'odpr. ' + sc.lead2, null, 'acc']] : [];
    return ecgSVG(S);
  }
  /* ---------- UI ---------- */
  const LEG = '<span class="cd-lg"><i class="cn"></i>impuls własny</span><span class="cd-lg"><i class="cp"></i>stymulator</span><span class="cd-lg"><i class="ce"></i>ognisko / re-entry</span><span class="cd-lg"><i class="cb"></i>blok</span>';
  root.innerHTML = `<h3 class="cd-h">Animacja: droga impulsu i miejsce patologii</h3>
    <p class="hint cd-intro">Wybierz scenariusz: zobaczysz, którędy idzie impuls, gdzie jest blok lub ognisko i jak wygląda to na EKG. Czerwony pulsujący okrąg = miejsce patologii.</p>
    <div class="cd-pick" role="group" aria-label="Scenariusz">${GROUPS.map(g => `<div class="cd-grp"><span class="cd-gn">${g[0]}</span>${g[1].map(s => `<button type="button" data-sc="${s[0]}" aria-pressed="false">${s[1]}</button>`).join('')}</div>`).join('')}</div>
    <div class="cd-main"><div class="cd-hw">${h}<div class="cd-leg">${LEG}</div></div>
    <div class="cd-side"><h4 class="cd-title"></h4><p class="cd-how"></p><p class="cd-where"></p><div class="cd-cap" aria-live="polite"></div></div></div>
    <div class="cd-ecgw"><div class="cd-ecg"></div><div class="cd-cur"></div></div>
    <div class="cd-ctl"><button type="button" class="primary cd-play" aria-label="Odtwarzaj / pauza">⏸ Pauza</button><button type="button" class="cd-rst">⟲ Od początku</button>
      <label class="cd-spl">Tempo <select class="cd-spd"><option value="80">bardzo wolno</option><option value="160" selected>wolno</option><option value="320">normalnie (×0,3)</option><option value="1000">w czasie rzeczywistym</option></select></label>
      <input type="range" class="cd-rng" min="0" max="1000" value="0" aria-label="Pozycja w czasie"><span class="hint cd-tm"></span></div>`;
  const $q = s => root.querySelector(s);
  const els = {}; ['RA', 'LA', 'RV', 'LV'].forEach(k => els[k] = [[$q('#cd-' + k), 'fill']]);
  Object.keys(SEG).forEach(k => els[k] = [[$q('#cd-s-' + k), 'seg'], [$q('#cd-h-' + k), 'hd']]);
  Object.keys(SPOT).forEach(k => els[k] = [[$q('#cd-p-' + k), 'flash']]);
  Object.keys(XS).forEach(k => els['X' + k] = [[$q('#cd-x-' + k), 'x']]); els.SHOCK = [[$q('#cd-SHOCK'), 'shock']];
  const lens = {}; Object.keys(SEG).forEach(k => lens[k] = $q('#cd-s-' + k).getTotalLength());
  const ring = $q('#cd-ring'), ringc = $q('#cd-ringc'), ringd = $q('#cd-ringd'), ecgw = $q('.cd-ecgw'), cur = $q('.cd-cur'), rng = $q('.cd-rng'), capEl = $q('.cd-cap');
  const COL = { n: 'cd-n', p: 'cd-p', e: 'cd-e', b: 'cd-b', s: 'cd-s', sh: 'cd-sh' };
  const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
  let sc = null, name = 'norma', t = 0, playing = true, last = 0, speed = 160, lastCap = -1;
  function pathos(){
    const g = $q('#cd-patho'); g.innerHTML = '';
    sc.patho.forEach(k => { const p = PATHO[k]; g.insertAdjacentHTML('beforeend', `<circle cx="${p[0]}" cy="${p[1]}" r="${p[2]}" class="cd-pa"/><circle cx="${p[0]}" cy="${p[1]}" r="${p[2]}" class="cd-pa cd-pa2"/>`); });
    $q('#cd-kentsk').style.display = sc.kent ? '' : 'none'; $q('#cd-kentlbl').style.display = sc.kent ? '' : 'none';
    $q('.cd-heart').setAttribute('viewBox', sc.lead === 'none' ? '74 0 396 420' : '0 0 480 420');
    const L = $q('#cd-leads'); L.style.display = sc.lead === 'none' ? 'none' : '';
    $q('#cd-ldA').style.display = (sc.lead === 'AV' || sc.lead === 'ICD') ? '' : 'none';
    $q('#cd-ldC').style.display = sc.lead === 'ICD' ? '' : 'none';
    $q('.cd-tc').textContent = sc.lead === 'ICD' ? 'ICD' : 'PM';
    if (sc.ring){ ringc.setAttribute('cx', sc.ring.cx); ringc.setAttribute('cy', sc.ring.cy); ringc.setAttribute('r', sc.ring.r); }
    $q('#cd-lblvt').setAttribute('opacity', 0);
  }
  function frame(){
    const st = {};
    sc.A.forEach(a => { if (t < a.t0) return; const tl = a.k === 'x' ? 250 : 340; if (t > a.t1 + tl) return;
      const p = clamp((t - a.t0) / (a.t1 - a.t0), 0, 1), op = t <= a.t1 ? 1 : 1 - (t - a.t1) / tl; st[a.id] = { a, p: a.maxp ? p * a.maxp : p, op, full: p }; });
    if (sc.afw && t >= sc.afw[0] && t < sc.afw[1]){
      const f = Math.floor(t / 70), rn = n => { const x = Math.sin(f * 12.9898 + n * 78.233) * 43758.5453; return x - Math.floor(x); };
      ['RA', 'LA'].forEach((k, i) => st[k] = { a: { c: 'e', k: 'fill' }, p: 1, op: .15 + .6 * rn(i + 3), full: 1 });
      ['INT', 'BACH'].forEach((k, i) => { if (rn(i + 9) > .4) st[k] = { a: { c: 'e', k: 'seg' }, p: rn(i + 30), op: 1, full: 1 }; });
    }
    if (sc.vfw && t >= sc.vfw[0] && t < sc.vfw[1]){
      const f = Math.floor(t / 85); const rnd = n => { const x = Math.sin(f * 12.9898 + n * 78.233) * 43758.5453; return x - Math.floor(x); };
      ['RV', 'LV'].forEach((k, i) => st[k] = { a: { c: 'e', k: 'fill' }, p: 1, op: .25 + .75 * rnd(i + 1), full: 1 });
      ['SPR', 'SPL', 'SVL', 'SVR', 'RBB', 'LAF', 'LPF', 'PR1', 'PR2', 'PLA', 'PLB'].forEach((k, i) => { if (rnd(i + 5) > .45) st[k] = { a: { c: 'e', k: 'seg' }, p: rnd(i + 20), op: 1, full: 1 }; });
    }
    Object.keys(els).forEach(id => { const s = st[id];
      els[id].forEach(([el, ty]) => { if (!el) return;
        if (!s){ el.setAttribute('opacity', 0); return; }
        const cl = COL[s.a.c] || 'cd-n';
        if (ty === 'seg'){ el.setAttribute('class', 'cd-ac ' + cl); el.setAttribute('opacity', s.op); const rev = s.a.rev; el.style.strokeDasharray = '1 1'; el.style.strokeDashoffset = rev ? (s.p - 1) : (1 - s.p); }
        else if (ty === 'hd'){ const L = lens[id], seg = $q('#cd-s-' + id), shown = s.p > 0 && s.p < 1 && s.op === 1;
          if (shown){ const pt = seg.getPointAtLength((s.a.rev ? 1 - s.p : s.p) * L); el.setAttribute('cx', pt.x); el.setAttribute('cy', pt.y); el.setAttribute('class', 'cd-hd ' + cl); el.setAttribute('opacity', 1); } else el.setAttribute('opacity', 0); }
        else if (ty === 'fill'){ el.setAttribute('class', 'cd-f ' + cl); el.setAttribute('opacity', (s.op * .62).toFixed(2)); }
        else if (ty === 'flash'){ el.setAttribute('class', 'cd-sp ' + cl); el.setAttribute('opacity', (s.op * (1 - s.full * .3)).toFixed(2)); el.setAttribute('r', SPOT[id][2] * (1 + s.full * 1.3)); }
        else if (ty === 'x'){ el.setAttribute('opacity', Math.min(1, (t - s.a.t0) / 60) * (t <= s.a.t1 ? 1 : s.op)); }
        else if (ty === 'shock'){ el.setAttribute('opacity', (s.op * .7).toFixed(2)); }
      }); });
    const R = sc.ring;
    if (R && t >= R.t0 && t <= R.t1 + 120){ const on = t <= R.t1; ring.setAttribute('opacity', on ? 1 : 1 - (t - R.t1) / 120);
      const cx = +ringc.getAttribute('cx'), cy = +ringc.getAttribute('cy'), r = +ringc.getAttribute('r'), an = ((t - R.t0) / R.per) * 2 * Math.PI - Math.PI / 2;
      ringd.setAttribute('cx', cx + r * Math.cos(an)); ringd.setAttribute('cy', cy + r * Math.sin(an)); } else ring.setAttribute('opacity', 0);
    $q('#cd-lblvt').setAttribute('opacity', R && R.lbl && t >= R.t0 && t <= R.t1 ? 1 : 0);
    cur.style.left = (t / sc.dur * 100) + '%'; rng.value = Math.round(t / sc.dur * 1000);
    $q('.cd-tm').textContent = (t / 1000).toFixed(2).replace('.', ',') + ' s / ' + (sc.dur / 1000).toFixed(1).replace('.', ',') + ' s';
    let ci = -1; sc.notes.forEach((n, i) => { if (n[0] <= t) ci = i; });
    if (ci !== lastCap){ lastCap = ci; capEl.textContent = ci < 0 ? '' : sc.notes[ci][1]; }
  }
  function tick(ts){
    if (!root.isConnected) return;
    if (root.offsetParent === null){ last = 0; requestAnimationFrame(tick); return; }
    if (playing && last){ t += (ts - last) / 1000 * speed; if (t >= sc.dur + 400) t = 0; }
    last = ts; frame(); requestAnimationFrame(tick);
  }
  function setPlay(p){ playing = p; $q('.cd-play').textContent = p ? '⏸ Pauza' : '▶ Odtwarzaj'; }
  function pick(n){
    name = n; sc = SC[n](); t = 0; lastCap = -2;
    root.querySelectorAll('[data-sc]').forEach(b => b.setAttribute('aria-pressed', b.dataset.sc === n));
    $q('.cd-title').textContent = sc.title; $q('.cd-how').innerHTML = '<b>Jak to działa:</b> ' + sc.how; $q('.cd-where').innerHTML = '<b>Gdzie jest patologia:</b> ' + sc.where;
    $q('.cd-ecg').innerHTML = ecg(sc); pathos(); frame();
  }
  root.querySelectorAll('[data-sc]').forEach(b => b.onclick = () => { pick(b.dataset.sc); setPlay(true); });
  $q('.cd-play').onclick = () => setPlay(!playing);
  $q('.cd-rst').onclick = () => { t = 0; setPlay(true); };
  $q('.cd-spd').onchange = e => speed = +e.target.value;
  rng.oninput = () => { setPlay(false); t = rng.value / 1000 * sc.dur; frame(); };
  ecgw.onclick = e => { const r = ecgw.getBoundingClientRect(); setPlay(false); t = clamp((e.clientX - r.left) / r.width, 0, 1) * sc.dur; frame(); };
  pick(GROUPS[0][1][0][0]); requestAnimationFrame(tick);
}
