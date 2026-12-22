/* ===== Zaliczenie: tryb trudny (osobny zestaw, nie zastępuje symulatora powyżej) ===== */
const HX = (() => {
  const rnd = (a, b) => a + Math.random()*(b - a), ri = (a, b) => Math.round(rnd(a, b)), pick = a => a[Math.floor(Math.random()*a.length)];
  const hrOf = spec => { const ev = ECG.build(spec); return Math.round(ev.V.filter(v => v.t >= 0 && v.t < 10000).length*6); };
  const vesBp = qt => ECG.build({rhythm:'sinus', qrs:'vesc', qt:qt || 400, seed:3, dur:1000}).V[0].bp;
  /* indeksy uderzeń (rosnąco, odstęp >= 3), z zakresu widocznego w 10 s zapisu */
  const ix = (rate, n) => { const hi = Math.max(4, Math.floor(rate/6) - 1), out = []; let tries = 0;
    while (out.length < n && tries++ < 60){ const i = ri(3, hi); if (out.every(o => Math.abs(o - i) >= 3)) out.push(i); }
    return out.sort((a, b) => a - b); };
  const pvc = (idx, frac, qt) => (ev) => { const bp = vesBp(qt); idx.forEach(i => { const v = ev.V[i], pv = ev.V[i - 1]; if (!v || !pv) return; v.t -= (v.t - pv.t)*frac; v.bp = bp; }); };
  const pac = (idx, frac) => (ev) => { idx.forEach(i => { const v = ev.V[i], pv = ev.V[i - 1], p = ev.P[i]; if (!v || !pv || p == null) return;
    const rr = v.t - pv.t, sh = rr*frac, shift = sh - .05*rr; ev.V[i].t -= sh; ev.P[i] -= sh;
    for (let j = i + 1; j < ev.V.length; j++){ ev.V[j].t -= shift; if (ev.P[j] != null) ev.P[j] -= shift; } }); };
  const afb = fa => (ev, bp, R) => { const ph = [R()*6, R()*6, R()*6], fq = [5.7 + R(), 7.1 + R(), 8.3 + R()];
    ev.base = (t, L) => fa*(Math.sin(2*Math.PI*fq[0]*t/1000 + ph[0]) + .7*Math.sin(2*Math.PI*fq[1]*t/1000 + ph[1]) + .5*Math.sin(2*Math.PI*fq[2]*t/1000 + ph[2]))*(.75 + .25*Math.sin(t/700))*(.4 + .6*Math.abs(.1*L[0] + .6*L[1] + .8*L[2])); };
  const seq = (...f) => (ev, bp, R) => f.forEach(g => g(ev, bp, R));

  /* a = pojedyncze twierdzenia; cor = poprawne (1–2), dis = wiarygodne dystraktory */
  const CASES = [
    {id:'af_avb3', t:'AF + blok AV III°', mm:25,
     mk:() => ({rhythm:'af', rrMin:1360, rrMax:1420 + ri(0, 80), qrs:pick(['vesc','normal']), qt:440, seed:0, P:{a:0}, fa:rnd(.05, .09)}),
     cor:['Migotanie przedsionków','Blok przedsionkowo-komorowy III°'],
     dis:['Rytm zatokowy z blokiem AV II°','Trzepotanie przedsionków','Bradykardia zatokowa','Rytm stymulatora (VVI)','Częstoskurcz komorowy','Blok przedsionkowo-komorowy II° typu Mobitz II'],
     why:'Brak załamków P, drobna falująca linia izoelektryczna (fale f): migotanie przedsionków. Mimo AF komory pracują <b>miarowo i wolno</b> (ok. {hr}/min): przy AF rytm komór jest normalnie nieregularny, więc regularny wolny rytm oznacza przerwane przewodzenie, czyli blok AV III° z rytmem zastępczym.'},
    {id:'af_lbbb', t:'AF + LBBB', mm:25,
     mk:() => ({rhythm:'af', rrMin:380, rrMax:900 + ri(0, 150), qrs:'lbbb', qt:420, seed:0, P:{a:0}, fa:rnd(.05, .08), st:{v:[-.65,-.1,.75], a:.12}}),
     cor:['Migotanie przedsionków','Blok lewej odnogi pęczka Hisa'],
     dis:['Częstoskurcz komorowy','Rytm stymulatora (VVI)','Blok prawej odnogi pęczka Hisa','Zespół WPW','Trzepotanie przedsionków','Przerost lewej komory'],
     why:'Szerokie QRS typu LBBB (QS/rS w V1, szeroki zazębiony R w I i V6), ale <b>całkowicie niemiarowe</b> RR bez P: to AF z blokiem lewej odnogi, nie VT (VT jest miarowy). Nie mylić z AF w WPW: tam QRS są zmiennej szerokości i z falą delta.'},
    {id:'af_oldinf', t:'AF + przebyty zawał dolny', mm:25,
     mk:() => ({rhythm:'af', rrMin:420, rrMax:950 + ri(0, 150), qwave:'inferior', qt:400, seed:0, P:{a:0}, fa:rnd(.05, .09), T:{v:[.85,-.45,.45], a:.28}}),
     cor:['Migotanie przedsionków','Przebyty zawał ściany dolnej'],
     dis:['STEMI ściany dolnej','Trzepotanie przedsionków','Blok przedsionkowo-komorowy II°','Przebyty zawał ściany przedniej','Blok przedniej wiązki lewej odnogi','Rytm zatokowy z pobudzeniami przedwczesnymi'],
     why:'Niemiarowe RR bez P: AF. Dodatkowo patologiczne Q w II, III, aVF z ujemnymi T, ale <b>bez uniesienia ST</b>: martwica ściany dolnej sprzed czasu (przebyty zawał), nie świeży STEMI.'},
    {id:'afl_pvc', t:'AFL 3:1 + PVC', mm:25,
     mk:() => { const f = ri(195, 210); return {rhythm:'afl', ratio:3, fcyc:f, qt:360, seed:0, T:{a:.18}, fa:rnd(.26, .34), extra:pvc(ix(100, 2), rnd(.3, .42), 380)}; },
     cor:['Trzepotanie przedsionków','Pobudzenia przedwczesne komorowe'],
     dis:['Migotanie przedsionków','Blok przedsionkowo-komorowy II° typu Mobitz I','Częstoskurcz nadkomorowy z wąskimi QRS','Rytm zatokowy','Blok przedsionkowo-komorowy III°','Pobudzenia przedwczesne nadkomorowe'],
     why:'Miarowa „piła” (fale F ok. 300/min) w II, III, aVF; komory odpowiadają co trzecią falę (3:1, ok. {hr}/min). Pojedyncze <b>przedwczesne, szerokie QRS bez poprzedzającej fali F</b> z następczą pauzą to pobudzenia komorowe (PVC).'},
    {id:'afl21', t:'AFL 2:1 (miarowo 150/min)', mm:25,
     mk:() => ({rhythm:'afl', ratio:2, fcyc:rnd(196, 206), qt:300, seed:0, T:{a:.16}, fa:rnd(.24, .34)}),
     cor:['Trzepotanie przedsionków'],
     dis:['Blok przedsionkowo-komorowy II° 2:1','Częstoskurcz nadkomorowy z wąskimi QRS (AVNRT)','Tachykardia zatokowa','Migotanie przedsionków','Częstoskurcz komorowy'],
     why:'Miarowy wąski częstoskurcz ok. {hr}/min: <b>zawsze myśl o AFL 2:1</b>, bo druga fala F chowa się w odcinku ST/T i P „nie ma”. Szukaj regularnych zębów piły w II, III, aVF i V1; wolniejszy blok adenozyną by je ujawnił. AVNRT jest zwykle szybszy (170–200/min) i bez fal F.'},
    {id:'avb21', t:'Blok AV II° 2:1', mm:25,
     mk:() => ({rhythm:'mobitz2', conducted:1, rate:ri(80, 96), pr:ri(170, 220), qt:420, seed:0}),
     cor:['Blok przedsionkowo-komorowy II° (przewodzenie 2:1)'],
     dis:['Bradykardia zatokowa','Blok przedsionkowo-komorowy III°','Trzepotanie przedsionków','Migotanie przedsionków','Blok przedsionkowo-komorowy I°','Blok zatokowo-przedsionkowy'],
     why:'Co drugi załamek P jest bez QRS (wypada w T poprzedniego pobudzenia, dlatego łatwo go przeoczyć), a PQ przewiedzionych jest stały. Rytm komór ok. {hr}/min wygląda jak bradykardia, ale <b>przedsionki biją szybciej</b> (ok. {atr}/min). Przy 2:1 nie rozstrzygniesz Mobitz I vs II z samego zapisu (szerokie QRS sugerują poziom podwęzłowy).'},
    {id:'rbbb_lpfb_sves', t:'RBBB + LPFB + SVES', mm:25,
     mk:() => { const r = ri(66, 78); return {rhythm:'sinus', rate:r, pr:ri(150, 185), qrs:'rbbb_lpfb', qt:420, seed:0, extra:pac(ix(r, 2), rnd(.28, .4))}; },
     cor:['Blok prawej odnogi z blokiem tylnej wiązki (RBBB + LPFB)','Niemiarowość ekstrasystoliczna (pobudzenia nadkomorowe)'],
     dis:['Blok prawej odnogi z blokiem przedniej wiązki (RBBB + LAFB)','Przerost prawej komory','Migotanie przedsionków','Blok przedsionkowo-komorowy II° typu Mobitz I','Blok lewej odnogi pęczka Hisa','Przebyty zawał ściany bocznej'],
     why:'QRS ≥ 120 ms z rsR′ w V1 i szerokim S w I, V6 (RBBB) <b>plus prawogram</b> (rS w I, qR w III/aVF): blok tylnej wiązki. Sam prawogram z wysokim R w V1 sugerowałby RVH, ale przy <b>szerokim QRS (≥ 120 ms)</b> i rsR′ w V1 to blok odnogi. Przedwczesne zespoły o <b>takiej samej wąskiej morfologii</b> (tu: z RBBB, bo przewodzą jak zwykle) z P′ i niepełną pauzą to pobudzenia nadkomorowe.'},
    {id:'wenck_rbbb_lad', t:'Mobitz I + RBBB + lewogram', mm:25,
     mk:() => ({rhythm:'wenck', rate:ri(84, 100), prs:[ri(190, 215), ri(270, 300), ri(330, 360)], qrs:'rbbb_lafb', qt:400, seed:0}),
     cor:['Blok przedsionkowo-komorowy II° typu Mobitz I','Blok prawej odnogi z lewogramem (RBBB + LAFB)'],
     dis:['Blok przedsionkowo-komorowy II° typu Mobitz II','Blok przedsionkowo-komorowy III°','Blok prawej odnogi z prawogramem (RBBB + LPFB)','Blok lewej odnogi pęczka Hisa','Blok przedsionkowo-komorowy I°','Przerost lewej komory'],
     why:'PQ narasta z cyklu na cykl, aż P jest bez QRS (okresowość Wenckebacha), a po pauzie PQ jest znów najkrótszy: Mobitz I. Szerokie QRS z rsR′ w V1 = RBBB, a <b>oś w lewo (rS w II, III, aVF)</b> dodaje blok przedniej wiązki (blok dwuwiązkowy). Mobitz I w obecności bloku dwuwiązkowego nie jest „nieszkodliwy”: pytanie, czy blok nie leży poniżej węzła.'},
    {id:'stemi_ant_tachy', t:'STEMI ściany przedniej + tachykardia zatokowa', mm:25,
     mk:() => ({rhythm:'sinus', rate:ri(102, 116), pr:150, qt:340, st:{v:[.15,-.25,1], a:rnd(.26, .36)}, T:{v:[.3,.05,1], a:.6}, seed:0}),
     cor:['STEMI ściany przedniej','Tachykardia zatokowa'],
     dis:['Przebyty zawał ściany przedniej','STEMI ściany dolnej','Przerost lewej komory','Blok lewej odnogi pęczka Hisa','Zapalenie osierdzia','Rytm zatokowy prawidłowy'],
     why:'Uniesienie ST wypukłe ku górze w V1–V5 z wysokimi T i lustrzanym obniżeniem w odprowadzeniach dolnych: <b>świeży</b> STEMI ściany przedniej (LAD). Przy rytmie zatokowym &gt; 100/min ({hr}/min) dochodzi tachykardia zatokowa (reakcja na ból, niewydolność). Przebyty zawał miałby Q/QS i ujemne T bez uniesienia ST.'},
    {id:'oldinf_brady', t:'Przebyty zawał dolny + bradykardia', mm:25,
     mk:() => ({rhythm:'sinus', rate:ri(50, 57), pr:ri(160, 190), qwave:'inferior', qt:420, T:{v:[.85,-.45,.45], a:.28}, seed:0}),
     cor:['Przebyty zawał ściany dolnej','Bradykardia zatokowa'],
     dis:['STEMI ściany dolnej','Blok przedniej wiązki lewej odnogi','Przebyty zawał ściany przedniej','Zespół WPW','Hipokaliemia','Blok przedsionkowo-komorowy II° typu Mobitz II'],
     why:'Patologiczne Q w II, III, aVF (≥ 40 ms lub ≥ 1/4 R) i ujemne T, a odcinek ST wrócił do linii: blizna po zawale dolnym. Rytm zatokowy ok. {hr}/min. LAFB daje podobny „lewogram” i rS w ścianie dolnej, ale tam nie ma szerokiego Q, tylko małe początkowe r.'},
    {id:'lbbb50', t:'LBBB przy 50 mm/s', mm:50,
     mk:() => ({rhythm:'sinus', rate:ri(58, 74), pr:ri(160, 190), qrs:'lbbb', qt:440, st:{v:[-.65,-.1,.75], a:.12}, seed:0}),
     cor:['Blok lewej odnogi pęczka Hisa'],
     dis:['Stymulacja z prawej komory (bez widocznych iglic)','Przerost lewej komory','Zespół WPW','Blok prawej odnogi pęczka Hisa','Częstoskurcz komorowy','Przebyty zawał ściany przedniej'],
     why:'<b>Uwaga na 50 mm/s</b>: jedna mała kratka to 20 ms, więc wszystko wygląda dwa razy szerzej (QRS 150 ms to 7,5 mm, a nie 3,75 mm), a RR 2 razy dłuższe: częstość liczysz 600 / liczba dużych kratek. QS/rS w V1, szeroki zazębiony R bez q w I, V6 i wtórne zmiany ST-T: LBBB. Czas do szczytu R (VAT) w V5–V6 &gt; 60 ms (zakres do potwierdzenia z wykładem).'},
    {id:'wpw50', t:'WPW przy 50 mm/s', mm:50,
     mk:() => ({rhythm:'sinus', rate:ri(62, 80), pr:ri(90, 110), qrs:'wpw', qt:400, seed:0}),
     cor:['Zespół WPW (preekscytacja)'],
     dis:['Blok lewej odnogi pęczka Hisa','Blok przedsionkowo-komorowy I°','Przebyty zawał ściany bocznej','Przyspieszony rytm komorowy','Przerost lewej komory','Pobudzenia przedwczesne komorowe'],
     why:'Przy 50 mm/s PQ ma 5 mm tylko jeśli trwa 100 ms (a nie 2,5 mm jak się „wydaje”): <b>krótki PQ (&lt; 120 ms) + fala delta</b> (powolny początek R) + poszerzone QRS ze wtórnymi zmianami ST-T. Zespół jest „szeroki” przez drogę dodatkową, nie przez blok odnogi.'},
    {id:'avb3_n', t:'Blok AV III° z wąskimi QRS', mm:0,
     mk:() => ({rhythm:'avb3', rate:ri(78, 92), vrate:ri(40, 48), qt:430, seed:0}),
     cor:['Blok przedsionkowo-komorowy III°'],
     dis:['Blok przedsionkowo-komorowy II° typu Mobitz II','Blok przedsionkowo-komorowy II° 2:1','Bradykardia zatokowa','Blok przedsionkowo-komorowy I°','Blok zatokowo-przedsionkowy','Migotanie przedsionków'],
     why:'Przedsionki (P ok. {atr}/min) i komory (ok. {hr}/min) biją <b>niezależnie od siebie</b>: odstępy PQ są losowe, P „wędrują” przez QRS i T. Wąskie QRS wskazują na rytm zastępczy z łącza AV (rokowanie lepsze niż przy szerokich).'},
    {id:'pvc_sinus', t:'Rytm zatokowy + PVC', mm:0,
     mk:() => { const r = ri(68, 90); return {rhythm:'sinus', rate:r, pr:160, qt:390, seed:0, extra:pvc(ix(r, ri(2, 3)), rnd(.32, .45), 390)}; },
     cor:['Rytm zatokowy','Pobudzenia przedwczesne komorowe'],
     dis:['Migotanie przedsionków','Trzepotanie przedsionków','Pobudzenia przedwczesne nadkomorowe','Blok przedsionkowo-komorowy II° typu Mobitz I','Częstoskurcz komorowy','Rytm stymulatora (brak przechwycenia)'],
     why:'Podstawowy rytm zatokowy ({hr}/min), co jakiś czas <b>przedwczesne, bardzo szerokie QRS bez poprzedzającego P</b>, z przeciwstawnym ST-T i <b>pełną pauzą wyrównawczą</b> (odstęp między sąsiednimi normalnymi QRS ≈ 2 × RR). To PVC. Pobudzenie nadkomorowe miałoby wąskie QRS i niepełną pauzę.'},
    {id:'vvi_af', t:'AF + stymulacja VVI', mm:0,
     mk:() => ({rhythm:'vvi', rate:ri(58, 70), qrs:'paced', qt:440, arate:0, seed:0, extra:afb(rnd(.05, .09))}),
     cor:['Migotanie przedsionków','Rytm stymulatora (VVI)'],
     dis:['Blok przedsionkowo-komorowy III° z rytmem zastępczym','Blok lewej odnogi pęczka Hisa','Stymulacja dwujamowa (DDD)','Trzepotanie przedsionków','Częstoskurcz komorowy','Rytm zatokowy'],
     why:'<b>Iglice stymulatora</b> przed każdym szerokim QRS (typu LBBB, bo elektroda leży w prawej komorze), miarowy rytm równy dolnej granicy stymulatora (ok. {hr}/min) i <b>brak P</b> z drobną falującą linią: AF z komorą stymulowaną „na żądanie” (VVI). Bez iglic myślałbyś o LBBB lub bloku AV III°.'},
    {id:'noncap', t:'Stymulacja VVI z brakiem przechwycenia', mm:0,
     mk:() => ({rhythm:'noncapture', rate:ri(60, 72), qrs:'paced', qt:420, seed:0}),
     cor:['Rytm stymulatora (VVI)','Brak przechwycenia (iglica bez QRS)'],
     dis:['Blok przedsionkowo-komorowy II° typu Mobitz II','Pobudzenia przedwczesne komorowe','Blok zatokowo-przedsionkowy','Rytm zatokowy','Blok lewej odnogi pęczka Hisa','Brak wyczuwania (undersensing)'],
     why:'Regularne iglice stymulatora, ale <b>co trzecia iglica nie wywołuje QRS</b> (brak przechwycenia: za mała energia, przemieszczona elektroda, wysoki próg). Nie mylić z brakiem wyczuwania, gdzie iglica pojawia się „za wcześnie”, mimo własnego QRS.'},
    {id:'hyperk_avb1', t:'Hiperkaliemia + blok AV I°', mm:25,
     mk:() => ({rhythm:'sinus', rate:ri(58, 70), pr:ri(235, 270), qt:370, P:{a:.06}, T:{v:[.3,.55,.8], a:rnd(.85, 1.0), wl:28, wr:25}, seed:0}),
     cor:['Hiperkaliemia','Blok przedsionkowo-komorowy I°'],
     dis:['Hiperkalcemia','Hipokaliemia','Ostry zawał ściany przedniej (hiperostre T)','Blok lewej odnogi pęczka Hisa','Przerost lewej komory','Zespół WPW'],
     why:'Wysokie, wąskie, symetryczne i szpiczaste T (wąska podstawa, brak uniesienia ST) oraz wydłużony PQ ({pr} ms) i spłaszczone P: kolejne piętra hiperkaliemii. W hiperostrym T w zawale podstawa jest szeroka i ST już uniesione.'},
    {id:'hypok_pvc', t:'Hipokaliemia + PVC', mm:25,
     mk:() => { const r = ri(70, 84); return {rhythm:'sinus', rate:r, pr:170, qt:350, T:{a:.1}, U:{a:.2, t:445, w:42}, st:{v:[.6,.7,.35], a:-.06, shape:'flat'}, seed:0, extra:pvc(ix(r, 2), rnd(.34, .45), 400)}; },
     cor:['Hipokaliemia','Pobudzenia przedwczesne komorowe'],
     dis:['Hipokalcemia','Hiperkaliemia','Przerost lewej komory','Blok przedsionkowo-komorowy I°','Przebyty zawał ściany dolnej','Zespół długiego QT'],
     why:'Płaskie T, obniżony ST i <b>wyraźna fala U</b> (QT „wydłużone” przez zlanie T z U: tak naprawdę QU): hipokaliemia. Hipokaliemia sprzyja ektopii komorowej, stąd PVC. Hipokalcemia dawałaby długi odcinek ST z prawidłowym T, bez fali U.'},
    {id:'lvh', t:'Przerost lewej komory (strain)', mm:0,
     mk:() => ({rhythm:'sinus', rate:ri(60, 76), pr:ri(165, 190), qrs:'lvh', qt:420, st:{v:[-.6,.25,.6], a:.09}, P:{a:.12, t1:40, t2:98, w:17}, seed:0}),
     cor:['Przerost lewej komory'],
     dis:['Blok lewej odnogi pęczka Hisa','Zawał ściany bocznej (niedokrwienie)','Przebyty zawał ściany przedniej','Przerost prawej komory','Hipokaliemia','Zapalenie osierdzia'],
     why:'Bardzo wysokie R w I, aVL, V5–V6 i głębokie S w V1–V2 (Sokolow-Lyon &gt; 35 mm) przy <b>QRS poniżej 120 ms</b>, z obniżeniem ST i ujemnym T w V5–V6 (strain) oraz dwugarbnym P (lewy przedsionek). LBBB ma QRS ≥ 120 ms i brak q w V6.'},
    {id:'rvh', t:'Przerost prawej komory', mm:0,
     mk:() => ({rhythm:'sinus', rate:ri(76, 92), pr:150, qrs:'rvh', qt:370, P:{a:.17, v1:[.15,.95,.4], v2:[.25,.95,.1], t1:44, t2:58, w:15}, seed:0}),
     cor:['Przerost prawej komory','Prawogram'],
     dis:['Blok prawej odnogi pęczka Hisa','Blok tylnej wiązki lewej odnogi (LPFB)','Przebyty zawał ściany tylnej','Zespół WPW','Przerost lewej komory','Oś prawidłowa'],
     why:'Prawogram (≥ +110°), R &gt; S w V1 przy <b>wąskim QRS</b>, głęboki S w V6, ujemne T w V1–V3 i wysokie P (P pulmonale). Wysokie R w V1 ma też RBBB (ale QRS szeroki), zawał tylny (ST obniżone w V1–V3, potem Q w V7–V9), WPW typu B i LPFB.'},
    {id:'bifasc_avb1', t:'Blok dwuwiązkowy + AV I°', mm:25,
     mk:() => ({rhythm:'sinus', rate:ri(62, 78), pr:ri(240, 290), qrs:'rbbb_lafb', qt:420, seed:0}),
     cor:['Blok dwuwiązkowy (RBBB + LAFB)','Blok przedsionkowo-komorowy I°'],
     dis:['Blok lewej odnogi pęczka Hisa','Blok przedsionkowo-komorowy II° typu Mobitz II','Przerost prawej komory','Blok przedsionkowo-komorowy III°','Zespół WPW','Przerost lewej komory'],
     why:'RBBB (rsR′ w V1, szeroki S w I i V6) + oś w lewo (LAFB) = blok dwuwiązkowy; do tego PQ stały ok. {pr} ms. Zestaw „dwie wiązki + wydłużone PQ” bywa nazywany (niesłusznie) blokiem trójwiązkowym: ryzyko progresji do bloku AV III° jest realne, wymaga obserwacji.'},
    {id:'lafb_oldant', t:'LAFB + przebyty zawał przedni', mm:25,
     mk:() => ({rhythm:'sinus', rate:ri(62, 78), pr:165, qrs:'lafb', qwave:'anterior', qt:410, T:{v:[.75,.3,.4]}, seed:0}),
     cor:['Blok przedniej wiązki lewej odnogi','Przebyty zawał ściany przedniej'],
     dis:['Blok lewej odnogi pęczka Hisa','Przerost lewej komory','STEMI ściany przedniej','Blok tylnej wiązki lewej odnogi','Blok dwuwiązkowy (RBBB + LAFB)','Przebyty zawał ściany dolnej'],
     why:'Oś w lewo z wąskim QRS (qR w aVL, rS w II, III, aVF): LAFB. W V1–V3 <b>utrata R / patologiczne Q</b> bez uniesienia ST: blizna po zawale przednim. LBBB wykluczasz szerokością QRS (&lt; 120 ms) i obecnością q w V6.'},
    {id:'wellens', t:'Cechy zespołu Wellensa', mm:0,
     mk:() => ({rhythm:'sinus', rate:ri(60, 76), pr:160, qt:430, T:{v:[.55,.45,-.9], a:rnd(.42, .55), wl:42, wr:40}, seed:0}),
     cor:['Zespół Wellensa (krytyczne zwężenie LAD)'],
     dis:['STEMI ściany przedniej','Przebyty zawał ściany przedniej','Hipokaliemia','Zapalenie osierdzia','Przerost lewej komory ze strainem','Blok lewej odnogi pęczka Hisa'],
     why:'Głębokie, symetryczne ujemne T w V2–V3 (czasem dwufazowe), bez patologicznego Q i bez istotnego uniesienia ST, u chorego często <b>bez bólu</b>: zespół Wellensa = krytyczne zwężenie proksymalnej LAD; nie wykonuje się próby wysiłkowej, tylko pilna koronarografia. Przebyty zawał miałby Q/QS.'},
    {id:'nste_tachy', t:'Rozlane niedokrwienie (NSTE-ACS)', mm:0,
     mk:() => ({rhythm:'sinus', rate:ri(94, 106), pr:150, qt:350, st:{v:[-.7,-.6,-.35], a:rnd(.14, .2), shape:'flat'}, T:{a:.22}, seed:0}),
     cor:['Rozlane obniżenie ST z uniesieniem w aVR (niedokrwienie)'],
     dis:['STEMI ściany dolnej','Zapalenie osierdzia','Hipokaliemia','Przerost lewej komory ze strainem','Efekt naparstnicy (digoksyna)','Przebyty zawał ściany przedniej'],
     why:'Obniżenie ST w wielu odprowadzeniach (I, II, aVF, V3–V6) i uniesienie w aVR: niedokrwienie podwsierdziowe (pień LCA, choroba wielonaczyniowa, ciężkie niedokrwienie). Zapalenie osierdzia: <b>wklęsłe</b> ST uniesione wszędzie i obniżone PQ.'},
    {id:'svt', t:'Częstoskurcz nadkomorowy', mm:0,
     mk:() => ({rhythm:'svt', rate:ri(172, 205), qt:270, T:{a:.28}, seed:0}),
     cor:['Częstoskurcz nadkomorowy z wąskimi QRS (AVNRT/AVRT)'],
     dis:['Trzepotanie przedsionków 2:1','Tachykardia zatokowa','Częstoskurcz komorowy','Migotanie przedsionków z szybką czynnością komór','Zespół WPW'],
     why:'Bardzo miarowy, wąski częstoskurcz ok. {hr}/min <b>bez widocznych P</b> i bez fal F. Powyżej ok. 170–180/min tachykardia zatokowa jest mało prawdopodobna, a AFL 2:1 ma 150/min i piłę. AF jest niemiarowe.'},
    {id:'vt', t:'Częstoskurcz z szerokimi QRS', mm:50,
     mk:() => ({rhythm:'vt', rate:ri(150, 185), qrs:'vt', arate:ri(74, 90), qt:350, P:{a:.1}, seed:0}),
     cor:['Częstoskurcz komorowy'],
     dis:['Częstoskurcz nadkomorowy z aberracją (blok odnogi)','Migotanie przedsionków z blokiem odnogi','Rytm stymulatora','Zespół WPW (AVRT antydromowy)','Trzepotanie przedsionków z blokiem odnogi'],
     why:'Miarowy, <b>szeroki</b> częstoskurcz (ok. {hr}/min) z osią skrajną i <b>dysocjacją AV</b> (niezależne P bijące wolniej). Przy szerokim, szybkim rytmie domyślnie zakładasz VT, dopóki nie wykażesz inaczej. Przy 50 mm/s pamiętaj: wszystko jest 2× rzadsze niż „w głowie”.'},
    {id:'lafb', t:'LAFB (nietypowa oś)', mm:0,
     mk:() => ({rhythm:'sinus', rate:ri(62, 80), pr:ri(150, 180), qrs:'lafb', qt:390, T:{v:[.75,.3,.4]}, seed:0}),
     cor:['Blok przedniej wiązki lewej odnogi','Lewogram'],
     dis:['Przebyty zawał ściany dolnej','Oś prawidłowa','Przerost lewej komory','Blok lewej odnogi pęczka Hisa','Prawogram','Blok tylnej wiązki lewej odnogi'],
     why:'Wąski QRS i oś ok. −50° (dodatni w I i aVL, ujemny w II, III, aVF z rS): LAFB, lewogram. Różnicowanie z przebytym zawałem dolnym: tam dominuje <b>głębokie Q</b>, w LAFB jest tylko małe początkowe r.'},
    {id:'avb1_brady', t:'Bradykardia zatokowa + blok AV I°', mm:0,
     mk:() => ({rhythm:'avb1', rate:ri(46, 56), pr:ri(260, 320), qt:440, seed:0}),
     cor:['Bradykardia zatokowa','Blok przedsionkowo-komorowy I°'],
     dis:['Blok przedsionkowo-komorowy II° typu Mobitz I','Blok przedsionkowo-komorowy III°','Rytm z łącza przedsionkowo-komorowego','Blok zatokowo-przedsionkowy','Rytm zatokowy prawidłowy'],
     why:'Przed każdym QRS jest P, <b>PQ stały i wydłużony</b> ({pr} ms): AV I°. Częstość ok. {hr}/min &lt; 60: bradykardia. Brak wypadania QRS wyklucza blok II°.'},
    {id:'rsa', t:'Niemiarowość zatokowa oddechowa', mm:25,
     mk:() => ({rhythm:'sinus', rate:ri(58, 72), pr:ri(150, 175), qt:400, seed:0, jitter:0, extra:NM.rsa(rnd(.15, .2), rnd(3800, 5200))}),
     cor:['Niemiarowość zatokowa oddechowa'],
     dis:['Niemiarowość ekstrasystoliczna (pobudzenia nadkomorowe)','Migotanie przedsionków','Blok zatokowo-przedsionkowy','Blok przedsionkowo-komorowy II° typu Mobitz I','Wędrujący rozrusznik nadkomorowy','Rytm zatokowy miarowy'],
     why:'Przed każdym QRS ten sam P, PQ stały: rytm zatokowy. Odstępy R–R zmieniają się <b>płynnie i cyklicznie</b> (kilka coraz krótszych, potem coraz dłuższych), różnica &gt; 0,12 s, bez pobudzeń przedwczesnych i bez pauz: niemiarowość zatokowa oddechowa (wdech przyspiesza, wydech zwalnia). Ekstrasystoliczna wymagałaby pobudzenia „za wcześnie”, wędrujący rozrusznik zmiany kształtu P.'},
    {id:'bigem', t:'Rytm zatokowy + bigeminia komorowa', mm:25,
     mk:() => { const r = ri(68, 84); return {rhythm:'sinus', rate:r, pr:160, qt:390, seed:0, jitter:.01, extra:NM.pvc([1,3,5,7,9,11,13,15,17], rnd(.36, .44))}; },
     cor:['Rytm zatokowy','Bigeminia komorowa'],
     dis:['Blok przedsionkowo-komorowy II° 2:1','Naprzemienny blok odnóg','Migotanie przedsionków','Pobudzenia przedwczesne nadkomorowe','Częstoskurcz komorowy','Trigeminia komorowa'],
     why:'QRS układają się w pary: zatokowe (wąskie, z P) i zaraz po nim <b>przedwczesne, szerokie, bez P</b>, z przeciwstawnym T, po nim pauza pełna. Co drugie pobudzenie komorowe = bigeminia komorowa. Tętno obwodowe może być o połowę niższe (deficyt tętna).'},
    {id:'pacbl', t:'Zablokowany SVES', mm:25,
     mk:() => ({rhythm:'sinus', rate:ri(66, 80), pr:ri(150, 180), qt:400, seed:0, jitter:.01, extra:NM.pac([ri(4, 7)], rnd(.52, .6), true)}),
     cor:['Rytm zatokowy','Zablokowane pobudzenie przedwczesne nadkomorowe'],
     dis:['Blok przedsionkowo-komorowy II° typu Mobitz II','Blok zatokowo-przedsionkowy','Blok przedsionkowo-komorowy II° typu Mobitz I','Zatrzymanie zatokowe','Pobudzenia przedwczesne komorowe','Migotanie przedsionków'],
     why:'Rytm zatokowy i jedna nagła pauza bez QRS. <b>Załamek T przed pauzą jest zniekształcony</b> (schowany w nim przedwczesny P′), a P–P nie są równe: to zablokowany SVES. W bloku AV II° P bez QRS przychodzi o czasie (P–P równe); w bloku SA w pauzie nie ma żadnego P.'},
    {id:'sab2', t:'Blok SA II°', mm:25,
     mk:() => ({rhythm:'sinus', rate:ri(64, 80), pr:ri(150, 180), qt:400, seed:0, jitter:.004, extra:NM.sab([ri(4, 8)])}),
     cor:['Blok zatokowo-przedsionkowy'],
     dis:['Blok przedsionkowo-komorowy II° typu Mobitz II','Zablokowane pobudzenie przedwczesne nadkomorowe','Niemiarowość zatokowa oddechowa','Blok przedsionkowo-komorowy III°','Zatrzymanie zatokowe','Migotanie przedsionków'],
     why:'Rytm zatokowy, nagle pauza, w której <b>nie ma ani P, ani QRS</b>, i która trwa dokładnie <b>2 × P–P</b>: impuls powstał w węźle SA, ale z niego nie wyszedł, czyli blok SA II° (typ 2). Zatrzymanie zatokowe dawałoby pauzę niebędącą wielokrotnością P–P, a blok AV miałby w pauzie P.'},
    {id:'noise', t:'Rytm zatokowy z zakłóceniami', mm:0,
     mk:() => ({rhythm:'sinus', rate:ri(66, 82), pr:160, qt:390, seed:0, noise:rnd(.03, .045), wander:rnd(.1, .17), amp:rnd(.18, .3)}),
     cor:['Rytm zatokowy'],
     dis:['Migotanie przedsionków','Trzepotanie przedsionków','Częstoskurcz komorowy','Hiperkaliemia','Blok przedsionkowo-komorowy II° typu Mobitz I'],
     why:'Linia izoelektryczna „faluje” i jest poszarpana (oddychanie, drżenie mięśni, słaby kontakt elektrod), a amplituda QRS się zmienia, ale <b>P przed każdym QRS jest zachowane, a RR miarowe</b>: to artefakt, nie AF ani AFL. Przy artefaktach oceniaj odprowadzenie z najczystszą linią i rytm miarowy.'}
  ];
  const mkSpec = c => { const s = Object.assign({noise:rnd(.005, .016), wander:rnd(0, .06), amp:rnd(0, .14)}, c.mk()); s.seed = ri(1, 9000); return s; };
  return {CASES, mkSpec, hrOf, rnd, ri, pick};
})();
const HARD = {mode:'learn', set:[], ans:[], chk:[], cur:0, done:false};
function hardNew(){
  HARD.set = shuffle(HX.CASES.slice()).slice(0, 10).map(c => {
    const spec = HX.mkSpec(c), mm = c.mm || (Math.random() < .3 ? 50 : 25);
    const nc = c.cor.length, dis = shuffle(c.dis.slice()).slice(0, 5 - nc);
    const opts = shuffle(c.cor.map(t => ({t, ok:true})).concat(dis.map(t => ({t, ok:false}))));
    const hr = HX.hrOf(spec);
    const why = c.why.replace(/\{hr\}/g, hr).replace(/\{atr\}/g, spec.rate || '').replace(/\{pr\}/g, spec.pr || '');
    return {c, spec, mm, opts, why};
  });
  HARD.ans = HARD.set.map(() => new Set()); HARD.chk = HARD.set.map(() => false); HARD.cur = 0; HARD.done = false; hardDraw();
}
const hardOk = i => { const q = HARD.set[i], a = HARD.ans[i]; return q.opts.every((o, j) => o.ok === a.has(j)); };
function hardDraw(){
  const el = $('#hard'); if (!el) return;
  if (HARD.done) return hardResults();
  const i = HARD.cur, q = HARD.set[i], chk = HARD.chk[i];
  const dots = HARD.set.map((_, j) => { let cls = j === i ? 'cur' : ''; if (HARD.chk[j] && HARD.mode === 'learn') cls += hardOk(j) ? ' g' : ' b'; else if (HARD.ans[j].size) cls += ' done'; return `<span class="${cls}" data-j="${j}">${j + 1}</span>`; }).join('');
  let h = `<div class="exhead"><div class="dots">${dots}</div><div class="hint">EKG ${i + 1} z 10</div></div><div class="fig" id="hd-fig"></div>`;
  h += `<div class="cat" style="margin-top:12px"><h4>Zapis EKG ${q.mm} mm/s. W powyższym zapisie rozpoznasz:</h4><div class="hint" style="margin-bottom:6px">Zaznacz wszystko, co widać (poprawna jest 1 lub 2 opcje).</div>`;
  q.opts.forEach((o, j) => { let cls = ''; if (chk){ if (o.ok) cls = 'right'; else if (HARD.ans[i].has(j)) cls = 'wrong'; }
    h += `<label class="${cls}"><input type="checkbox" value="${j}" ${HARD.ans[i].has(j) ? 'checked' : ''} ${chk ? 'disabled' : ''}><span><b>${j + 1}.</b> ${o.t}</span></label>`; });
  if (chk){ const nums = q.opts.map((o, j) => o.ok ? j + 1 : 0).filter(Boolean).join(', ');
    h += `<div class="ex">${hardOk(i) ? '<b style="color:var(--ok)">Dobrze.</b>' : '<b style="color:var(--bad)">Nie do końca.</b>'} Poprawne są odpowiedzi: <b>${nums}</b>. <b>${q.c.t}.</b> ${q.why}</div>`; }
  h += `</div><div class="row" style="margin-top:16px;justify-content:space-between"><button id="hd-prev" ${i === 0 ? 'disabled' : ''}>← Poprzednie</button>`;
  if (HARD.mode === 'learn' && !chk) h += `<button class="primary" id="hd-check">Sprawdź to EKG</button>`;
  h += i < 9 ? `<button ${HARD.mode === 'exam' || chk ? 'class="primary"' : ''} id="hd-next">Następne →</button>` : `<button class="primary" id="hd-end">Zakończ i pokaż wynik</button>`;
  h += `</div>`;
  el.innerHTML = h;
  mountFig($('#hd-fig', el), q.spec, '12', {mm:q.mm, cap:`EKG nr ${i + 1} · ${q.mm} mm/s · 10 mm/mV`});
  $$('.cat input', el).forEach(inp => inp.onchange = () => { const s = HARD.ans[i]; inp.checked ? s.add(+inp.value) : s.delete(+inp.value); });
  $$('.dots span', el).forEach(d => d.onclick = () => { HARD.cur = +d.dataset.j; hardDraw(); });
  const go = j => { HARD.cur = j; hardDraw(); el.scrollIntoView({block:'start'}); };
  if ($('#hd-prev')) $('#hd-prev').onclick = () => go(i - 1);
  if ($('#hd-next')) $('#hd-next').onclick = () => go(i + 1);
  if ($('#hd-check')) $('#hd-check').onclick = () => { HARD.chk[i] = true; hardDraw(); };
  if ($('#hd-end')) $('#hd-end').onclick = () => { HARD.chk = HARD.chk.map(() => true); HARD.done = true; hardDraw(); el.scrollIntoView({block:'start'}); };
}
function hardResults(){
  const el = $('#hard'), n = HARD.set.filter((_, i) => hardOk(i)).length;
  el.innerHTML = `<div class="card"><div class="score">${n} / 10</div><p>${n >= 8 ? 'Bardzo dobry wynik jak na ten poziom.' : n >= 6 ? 'Dobrze. Zobacz, które współistniejące zmiany umykają.' : 'To celowo trudniejszy zestaw. Przejrzyj opisy poniżej i wylosuj kolejny.'} Zaliczenie liczone jest za cały zestaw odpowiedzi do EKG: trzeba zaznaczyć wszystkie poprawne i żadnej błędnej.</p></div>
    <h3>Przegląd zapisów</h3><div class="result-list">${HARD.set.map((q, i) => `<div data-j="${i}"><span>${i + 1}. ${q.c.t} <span class="hint">(${q.mm} mm/s)</span></span><span class="num">${hardOk(i) ? '✓' : '✗'}</span></div>`).join('')}</div>`;
  $$('.result-list div', el).forEach(d => d.onclick = () => { HARD.done = false; HARD.cur = +d.dataset.j; hardDraw(); el.scrollIntoView({block:'start'}); });
  const back = document.createElement('div'); back.className = 'row'; back.style.marginTop = '14px'; back.innerHTML = '<button class="primary">Losuj nowe 10 EKG</button>'; back.firstChild.onclick = hardNew; el.appendChild(back);
}
/* panel odpowiedzi w widoku pełnoekranowym (tryb trudny) */
function hardQP(){
  const el = $('#hard'); if (!el) return;
  el.classList.add('hardq');
  el._qp = {
    onclose: () => hardDraw(),
    render(box, close, swap){
      const i = HARD.cur, q = HARD.set[i], chk = HARD.chk[i], me = this;
      let h = `<h4>Zapis ${i + 1} z 10 · ${q.mm} mm/s. W zapisie rozpoznasz:</h4><div class="hint" style="margin-bottom:6px">Zaznacz wszystko, co widać (1 lub 2 poprawne).</div>`;
      q.opts.forEach((o, j) => { let cls = ''; if (chk){ if (o.ok) cls = 'right'; else if (HARD.ans[i].has(j)) cls = 'wrong'; }
        h += `<label class="${cls}"><input type="checkbox" value="${j}" ${HARD.ans[i].has(j) ? 'checked' : ''} ${chk ? 'disabled' : ''}><span><b>${j + 1}.</b> ${o.t}</span></label>`; });
      if (chk){ const nums = q.opts.map((o, j) => o.ok ? j + 1 : 0).filter(Boolean).join(', ');
        h += `<div class="ex">${hardOk(i) ? '<b style="color:var(--ok)">Dobrze.</b>' : '<b style="color:var(--bad)">Nie do końca.</b>'} Poprawne są odpowiedzi: <b>${nums}</b>. <b>${q.c.t}.</b> ${q.why}</div>`; }
      h += `<div class="row" style="align-items:center;margin-top:8px"><button class="qprev" ${i === 0 ? 'disabled' : ''}>←</button>`;
      if (HARD.mode === 'learn' && !chk) h += `<button class="primary qchk">Sprawdź</button>`;
      h += i < 9 ? `<button class="qnext ${HARD.mode === 'exam' || chk ? 'primary' : ''}">Następne EKG →</button>` : `<button class="primary qend">Zakończ i pokaż wynik</button>`;
      h += `</div>`;
      box.innerHTML = h;
      $$('input', box).forEach(inp => inp.onchange = () => { const s = HARD.ans[i]; inp.checked ? s.add(+inp.value) : s.delete(+inp.value); });
      const go = j => { HARD.cur = j; hardDraw(); swap($('#hd-fig', el)); me.render(box, close, swap); box.scrollTop = 0; };
      if ($('.qprev', box)) $('.qprev', box).onclick = () => go(i - 1);
      if ($('.qnext', box)) $('.qnext', box).onclick = () => go(i + 1);
      if ($('.qchk', box)) $('.qchk', box).onclick = () => { HARD.chk[i] = true; hardDraw(); me.render(box, close, swap); };
      if ($('.qend', box)) $('.qend', box).onclick = () => { HARD.chk = HARD.chk.map(() => true); HARD.done = true; close(); };
    }
  };
}

function initHard(){
  hardQP();
  $$('#hd-mode button').forEach(b => b.onclick = () => { HARD.mode = b.dataset.m; $$('#hd-mode button').forEach(x => x.classList.toggle('on', x === b)); store.set('ekg-hmode', HARD.mode); hardNew(); });
  if (store.get('ekg-hmode') === 'exam'){ HARD.mode = 'exam'; $$('#hd-mode button').forEach(x => x.classList.toggle('on', x.dataset.m === 'exam')); }
  $('#hd-new').onclick = hardNew; hardNew();
}
