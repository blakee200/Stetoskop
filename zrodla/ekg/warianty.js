/* ===== Warianty do losowania =====
   Każde losowanie rysuje nowy zapis tej samej patologii tym samym silnikiem (ECG): inna częstość, oś, odstępy, wysokość
   załamków, nasilenie zmian, miejsce ekstrasystolii. mk() losuje parametry, ok(m, s) sprawdza kryteria na zmierzonym
   zapisie (nietrafiony wariant losujemy od nowa), d(m, s) pisze wyjaśnienie z wartości tego konkretnego zapisu. */
const WAR = (() => {
  const {rnd, ri, pick} = HX, LN = ['I','II','III','aVR','aVL','aVF','V1','V2','V3','V4','V5','V6'];
  const pl = (x, n) => x.toFixed(n == null ? 1 : n).replace('.', ',').replace('-', '−');
  const st = ax => (ax > 0 ? '+' : ax < 0 ? '−' : '') + Math.abs(ax) + '°';
  const sorted = (rate, qtc) => Math.round(qtc*Math.sqrt(60/rate)/5)*5;      // QT dla zadanego QTc (Bazett)
  const lista = a => a.join(', ');

  /* pomiar pojedynczego pobudzenia bez szumu: R, S (mm), początkowe Q, ST 40 ms za punktem J (mm), szczyt T (mm) */
  function pomiar(s){
    const pr = 200, dur = ECG.qrsDur(s), qt = s.qt || 380;
    const ev = ECG.build(Object.assign({}, s, {rhythm:'sinus', rate:40, pr, start:0, jitter:0, noise:0, wander:0, amp:0, extra:null, P:{a:0}, dur:1400}));
    const o = {};
    LN.forEach(n => {
      const p = ECG.sample(ev, n, pr - 40, pr + qt + 60, 2).pts.map(v => v*10), at = t => p[Math.round((t + 40)/2)], b = at(-30);
      let R = 0, S = 0, tR = 0, tS = 0, q = 0, T = 0;
      for (let t = -16; t <= dur + 10; t += 2){ const v = at(t) - b; if (v > R){ R = v; tR = t; } if (v < S){ S = v; tS = t; } }
      for (let t = -16; t < tR; t += 2) q = Math.min(q, at(t) - b);
      for (let t = dur + 60; t <= qt + 40; t += 2){ const v = at(t) - b; if (Math.abs(v) > Math.abs(T)) T = v; }
      o[n] = {R, S:-S, q:-q, net:R + S, ST:at(dur + 40) - b, T, qs:R < .8 && -S > 2};
    });
    return o;
  }
  const ste = (m, x) => LN.filter(n => n !== 'aVR' && m[n].ST >= (x || 1)), std = (m, x) => LN.filter(n => n !== 'aVR' && m[n].ST <= -(x || .5));
  const ma = (m, l, f) => l.every(n => f(m[n]));
  /* indeksy ekstrasystolii: widoczne w 10 s, w odstępie >= 3 uderzeń, nie na samym brzegu */
  const ix = (rate, n) => { const hi = Math.floor(rate/6) - 2; n = Math.min(n, Math.floor((hi - 3)/3) + 1); for (;;){ const a = Array.from({length:n}, () => ri(3, hi)).sort((x, y) => x - y); if (a.every((v, i) => !i || v - a[i - 1] >= 3)) return a; } };
  const widoczne = m => Math.max(m.II.R, m.II.S) >= 6;   // II to odprowadzenie rytmu
  /* VES z różnych ognisk: inny kształt i oś w każdym losowaniu */
  const ves = () => { let o; do o = {rhythm:'sinus', qrs:'vesc', rot:ri(-60, 95), qt:ri(385, 415), seed:3, dur:1000}; while (!widoczne(pomiar(o))); return ECG.build(o).V[0].bp; };
  const pvc = (idx, frac) => { const bp = ves(); return ev => idx.forEach(i => { const v = ev.V[i], pv = ev.V[i - 1]; if (!v || !pv) return; v.t -= (v.t - pv.t)*frac; v.bp = bp; }); };
  const co = (od, krok) => { const a = []; for (let i = od; i < 24; i += krok) a.push(i); return a; };
  const zmienne = r => (ev, bp) => { const c = ev.spec.fcyc, t0 = ev.V[0].t; ev.V = []; let t = t0, i = 0; while (t < 10400){ ev.V.push({t, bp}); t += c*r[i++ % r.length]; } };
  const zat = (a, b) => ({rhythm:'sinus', rate:ri(a, b), pr:ri(140, 185)});
  const ile = n => n === 1 ? 'jedno' : n === 2 ? 'dwa' : 'trzy';
  const oś = s => ECG.axisOf(s);

  const W = {
    normal:{mk:() => { const r = ri(62, 96); return {rhythm:'sinus', rate:r, pr:ri(130, 190), qt:sorted(r, ri(385, 425)), rot:ri(-35, 38), T:{a:rnd(.25, .42)}}; },
      ok:(m, s) => oś(s) >= -15 && oś(s) <= 85 && ma(m, ['I','II','V4','V5','V6'], x => x.T > 1),
      d:(m, s) => `Rytm zatokowy ok. ${s.rate}/min, oś prawidłowa (ok. ${st(oś(s))}), PQ ${s.pr} ms, QRS 90 ms, QT ${s.qt} ms, ST-T bez zmian.`},

    /* elektrolity */
    hyperk_mild:{mk:() => pick([
        () => ({w:1, rhythm:'sinus', rate:ri(60, 92), pr:ri(150, 195), qt:ri(355, 380), rot:ri(-25, 25), T:{v:[rnd(.2, .45), .55, .8], a:rnd(.75, 1.05), wl:ri(27, 32), wr:ri(23, 27)}}),
        () => ({w:2, rhythm:'sinus', rate:ri(56, 80), pr:ri(215, 260), qrs:'hyperk', qt:ri(365, 385), rot:ri(-20, 20), P:{a:rnd(.035, .055)}, T:{v:[rnd(.2, .4), .55, .8], a:rnd(.85, 1.1), wl:ri(26, 30), wr:ri(23, 26)}}),
        () => ({w:3, rhythm:'sinus', rate:ri(48, 66), pr:240, qrs:'vesc', qt:ri(430, 455), rot:ri(-15, 40), P:{a:0}, T:{v:[.2, .6, .6], a:rnd(.75, .95), wl:ri(64, 74), wr:ri(54, 64)}})])(),
      ok:(m, s) => s.w === 3 || (m.V3.T >= 9 && m.V2.T >= 7),
      d:(m, s) => s.w === 1 ? `Wysokie, wąskie, symetryczne T z wąską podstawą (w V3 ok. ${pl(m.V3.T, 0)} mm), bez uniesienia ST; PQ ${s.pr} ms i QRS jeszcze w normie: wczesny etap hiperkaliemii.`
        : s.w === 2 ? `Szpiczaste T (w V3 ok. ${pl(m.V3.T, 0)} mm), do tego spłaszczone P, długi PQ (ok. ${s.pr} ms) i poszerzony QRS (ok. 130 ms): bardziej zaawansowana hiperkaliemia.`
        : `Brak P, bardzo szeroki QRS zlewający się z szerokim T (obraz zbliżony do fali sinusoidalnej), ok. ${s.rate}/min: ciężka hiperkaliemia, stan zagrożenia życia.`},
    hypok:{mk:() => { const qt = ri(340, 360); return {rhythm:'sinus', rate:ri(60, 84), pr:ri(155, 190), qt, rot:ri(-25, 25), T:{a:rnd(.05, .11)}, U:{a:rnd(.16, .26), t:qt + ri(85, 105), w:ri(38, 45)}, st:{v:[.6, .7, .35], a:-rnd(.055, .1), shape:'flat'}}; },
      ok:(m, s) => m.V5.ST <= -.4 && m.V5.T < 3.5,
      d:(m, s) => `Spłaszczone T, obniżenie ST (w V5 ok. ${pl(-m.V5.ST)} mm), za T wyraźna fala U (najlepiej V2–V3), przez co QT wydaje się długi (to QU). Rytm zatokowy ok. ${s.rate}/min.`},
    hypoca:{mk:() => { const r = ri(58, 80), q = ri(520, 600); return {rhythm:'sinus', rate:r, pr:ri(140, 175), qtc:q, qt:sorted(r, q), rot:ri(-28, 28), T:{a:rnd(.26, .4)}}; },
      ok:(m, s) => s.qt < 60000/s.rate - s.pr - 40,
      d:(m, s) => `QT ok. ${s.qt} ms przy ${s.rate}/min (QTc ok. ${Math.round(s.qt/Math.sqrt(60/s.rate))} ms) przez długi, płaski odcinek ST; sam T ma prawidłowy kształt.`},
    hyperca:{mk:() => { const r = ri(60, 92); return {rhythm:'sinus', rate:r, pr:ri(145, 185), qt:sorted(r, ri(305, 335)), rot:ri(-28, 28), T:{a:rnd(.28, .42), wl:ri(38, 44), wr:ri(30, 35)}}; },
      ok:(m, s) => s.qt >= 255,
      d:(m, s) => `QT ok. ${s.qt} ms przy ${s.rate}/min (QTc ok. ${Math.round(s.qt/Math.sqrt(60/s.rate))} ms), T zaczyna się tuż za QRS (prawie brak odcinka ST).`},

    /* bloki AV i stymulacja */
    avb1:{mk:() => { const r = ri(54, 84); return {rhythm:'avb1', rate:r, pr:ri(230, 350), qt:sorted(r, 405), rot:ri(-30, 32), T:{a:rnd(.26, .4)}}; },
      ok:(m, s) => s.pr + s.qt < 60000/s.rate - 60,
      d:(m, s) => `Rytm zatokowy ok. ${s.rate}/min, PQ stały, ok. ${s.pr} ms (&gt; 200 ms), każdy P przewiedziony.`},
    wenck:{mk:() => { const n = ri(2, 4), p = [ri(180, 215)]; let k = ri(75, 105); for (let i = 1; i < n; i++){ p.push(p[i - 1] + k); k = Math.round(k*.5); } return {rhythm:'wenck', rate:ri(74, 96), prs:p, qt:ri(355, 385), rot:ri(-30, 30)}; },
      ok:(m, s) => s.prs[s.prs.length - 1] < 380,
      d:(m, s) => { const n = s.prs.length; return `P miarowo ok. ${s.rate}/min, PQ narasta ${s.prs.join(' → ')} ms, potem P nieprzewiedziony (${n + 1}:${n}); po pauzie PQ znów najkrótszy. Komory ok. ${Math.round(s.rate*n/(n + 1))}/min, zespoły w grupach.`; }},
    mobitz2:{mk:() => ({rhythm:'mobitz2', rate:ri(72, 94), pr:ri(150, 195), conducted:ri(2, 4), qrs:'rbbb', qt:ri(390, 415), rot:ri(-18, 22)}),
      ok:() => true,
      d:(m, s) => { const n = s.conducted; return `P miarowo ok. ${s.rate}/min, stały PQ ${s.pr} ms, co ${['', '', 'trzeci', 'czwarty', 'piąty'][n]} P nieprzewiedziony (${n + 1}:${n}); komory ok. ${Math.round(s.rate*n/(n + 1))}/min. QRS szerokie z rsR′ w V1: RBBB (poziom podwęzłowy).`; }},
    avb3:{mk:() => Math.random() < .6 ? {rhythm:'avb3', rate:ri(70, 100), vrate:ri(28, 39), qrs:'vesc', qt:ri(450, 490), rot:pick([0, ri(-20, 60)])} : {rhythm:'avb3', rate:ri(72, 100), vrate:ri(41, 50), qt:ri(410, 440), rot:ri(-30, 30)},
      ok:(m, s) => widoczne(m) && Math.abs(s.rate/s.vrate - Math.round(s.rate/s.vrate)) > .15,   // inaczej w 10 s PQ wyglądałby na stały
      d:(m, s) => s.qrs ? `P ok. ${s.rate}/min, szerokie QRS ok. ${s.vrate}/min, bez związku z P (PQ za każdym razem inny): blok AV III° z komorowym rytmem zastępczym.` : `P ok. ${s.rate}/min, wąskie QRS ok. ${s.vrate}/min, bez związku z P (PQ za każdym razem inny): blok AV III° z rytmem zastępczym z łącza AV.`},
    ddd:{mk:() => ({rhythm:'ddd', rate:ri(60, 84), avd:ri(140, 200), qrs:'paced', qt:ri(405, 430), rot:ri(-12, 18), T:{a:rnd(.36, .5)}}),
      ok:() => true,
      d:(m, s) => `Iglica przedsionkowa → P, po ok. ${s.avd} ms iglica komorowa → szeroki QRS typu LBBB, ${s.rate}/min: stymulacja dwujamowa (DDD).`},

    /* niedokrwienie i zawał */
    stemi_inf:{mk:() => ({rhythm:'sinus', rate:ri(56, 98), pr:ri(145, 190), qt:ri(355, 385), rot:ri(-15, 20), st:{v:[pick([rnd(-.35, -.15), rnd(.08, .22)]), 1, rnd(-.3, 0)], a:rnd(.2, .4)}, T:{v:[0, 1, .15], a:rnd(.35, .6)}, qwave:Math.random() < .3 ? 'inferior' : undefined}),
      ok:(m) => ma(m, ['II','III','aVF'], x => x.ST >= 1.2) && m.aVL.ST <= -.5 && ma(m, ['V2','V3','V4','V5'], x => x.ST < 1),
      d:(m, s) => `Uniesienie ST w II (${pl(m.II.ST)} mm), III (${pl(m.III.ST)} mm) i aVF, przeciwstawne obniżenie w ${lista(['I','aVL'].filter(n => m[n].ST <= -.4))}: STEMI ściany dolnej. ${m.III.ST > m.II.ST ? 'III &gt; II przemawia za RCA.' : 'II ≥ III: możliwa też gałąź okalająca (Cx).'}${s.qwave ? ' W odprowadzeniach dolnych są już załamki Q.' : ''}`},
    stemi_ant:{mk:() => ({rhythm:'sinus', rate:ri(66, 108), pr:ri(140, 175), qt:ri(345, 370), rot:ri(-20, 20), st:{v:[rnd(-.02, .22), rnd(-.3, -.1), 1], a:rnd(.22, .4)}, T:{v:[.3, .05, 1], a:rnd(.42, .7)}}),
      ok:(m, s) => ma(m, ['V2','V3','V4'], x => x.ST >= 2) && s.qt < 60000/s.rate - 130 && m.III.ST <= -.3,
      d:(m, s) => { const e = ste(m).filter(n => n[0] === 'V'); return `Uniesienie ST w ${e[0]}–${e[e.length - 1]} (w V3 ok. ${pl(m.V3.ST)} mm) z wysokimi T, obniżenie w ${lista(['II','III','aVF'].filter(n => m[n].ST <= -.3))}; rytm zatokowy ok. ${s.rate}/min: STEMI ściany przedniej (LAD).`; }},
    stemi_lat:{mk:() => ({rhythm:'sinus', rate:ri(62, 100), pr:ri(140, 180), qt:ri(350, 380), rot:ri(-15, 22), st:{v:[1, rnd(-.55, -.35), rnd(-.25, 0)], a:rnd(.19, .32)}, T:{v:[.95, -.3, .1], a:rnd(.32, .5)}}),
      ok:(m) => ma(m, ['I','aVL','V5','V6'], x => x.ST >= 1) && ma(m, ['III','aVF'], x => x.ST <= -.5) && ma(m, ['V1','V2','V3'], x => x.ST < 1),
      d:(m, s) => `Uniesienie ST w ${lista(ste(m))} (w aVL ok. ${pl(m.aVL.ST)} mm), obniżenie w III i aVF: STEMI ściany bocznej (Cx / gałąź diagonalna). Rytm zatokowy ok. ${s.rate}/min.`},
    old_ant:{mk:() => ({rhythm:'sinus', rate:ri(56, 90), pr:ri(145, 190), qt:ri(385, 405), rot:ri(-18, 18), qwave:'anterior', T:{v:[.8, .55, rnd(-.75, -.5)], a:rnd(.22, .38), wl:45, wr:40}}),
      ok:(m) => ma(m, ['V1','V2'], x => x.R < 1 && x.S > 3) && m.V3.q > 3 && m.V3.R < 4 && ma(m, ['V2','V3'], x => x.T < -.7) && ma(m, ['V1','V2','V3','V4'], x => Math.abs(x.ST) < 1),
      d:(m, s) => `Zespoły QS w V1–V2 i głęboki Q z małym r w V3 (utrata R), ujemne T w ${lista(['V1','V2','V3','V4'].filter(n => m[n].T < -.5))}, ST na linii: przebyty zawał ściany przedniej. Rytm zatokowy ok. ${s.rate}/min.`},
    nste:{mk:() => ({rhythm:'sinus', rate:ri(72, 112), pr:ri(140, 170), qt:ri(335, 355), rot:ri(-18, 18), st:{v:[rnd(-.8, -.6), rnd(-.7, -.5), rnd(-.45, -.25)], a:rnd(.13, .22), shape:'flat'}, T:{a:rnd(.16, .26)}}),
      ok:(m) => m.aVR.ST >= .8 && std(m, .5).length >= 6 && ste(m).length === 0,
      d:(m, s) => `Obniżenie ST w ${lista(std(m))} (w V5 ok. ${pl(-m.V5.ST)} mm) i uniesienie w aVR (${pl(m.aVR.ST)} mm): rozlane niedokrwienie podwsierdziowe (pień LCA / choroba wielonaczyniowa). Rytm zatokowy ok. ${s.rate}/min.`},

    /* arytmie */
    af:{mk:() => { const [a, b] = pick([[340, 640], [340, 640], [520, 1050], [800, 1600]]); return {rhythm:'af', rrMin:a + ri(-10, 30), rrMax:b + ri(-20, 60), qt:a < 500 ? 320 : a < 700 ? 365 : 410, P:{a:0}, fa:rnd(.045, .09), rot:ri(-32, 32), T:{a:rnd(.22, .34)}}; },
      ok:(m, s) => { const t = ECG.build(s).V.map(v => v.t).filter(t => t >= 0 && t < 10000), rr = t.slice(1).map((x, i) => x - t[i]); return Math.max(...rr) - Math.min(...rr) > .3*(rr.reduce((a, b) => a + b)/rr.length); },
      d:(m, s) => { const h = HX.hrOf(s); return `Brak P, fale f, całkowicie niemiarowe RR; ${h/6} QRS w 10 s, czyli ok. ${h}/min: AF ${h > 100 ? 'z szybką odpowiedzią komór' : h < 60 ? 'z wolną odpowiedzią komór' : 'z prawidłową częstością komór'}.`; }},
    afl:{mk:() => { const c = ri(190, 222), v = Math.random() < .25, r = v ? shuffle([2, 4, 3, 4]) : null, k = pick([2, 2, 3, 4]); return {rhythm:'afl', fcyc:c, ratio:v ? 2 : k, w:v, qt:v || k === 2 ? 300 : 350, fa:rnd(.25, .36), rot:ri(-25, 25), T:{a:rnd(.13, .19)}, extra:v ? zmienne(r) : undefined}; },
      ok:() => true,
      d:(m, s) => { const f = Math.round(60000/s.fcyc); return s.w ? `Fale F ok. ${f}/min (II, III, aVF: „zęby piły”), przewodzenie zmienne (2:1–4:1), dlatego RR są nierówne, ale zawsze są wielokrotnością odstępu F–F; komory ok. ${HX.hrOf(s)}/min.` : `Fale F ok. ${f}/min (II, III, aVF: „zęby piły”), przewodzenie ${s.ratio}:1, komory ok. ${Math.round(f/s.ratio)}/min, miarowo.`; }},
    svt:{mk:() => { const r = ri(162, 215); return {rhythm:'svt', rate:r, qt:Math.min(280, Math.round(60000/r*.88)), rot:ri(-28, 32), T:{a:rnd(.2, .32)}}; },
      ok:() => true,
      d:(m, s) => `Miarowy częstoskurcz z wąskimi QRS ok. ${s.rate}/min bez widocznych P: częstoskurcz nadkomorowy (najpewniej AVNRT).`},
    wpw:{mk:() => ({rhythm:'sinus', rate:ri(60, 92), pr:ri(88, 112), qrs:'wpw', qt:ri(375, 400), rot:ri(-32, 22), T:{a:rnd(.16, .28)}}),
      ok:() => true,
      d:(m, s) => `Rytm zatokowy ${s.rate}/min, PQ ok. ${s.pr} ms (&lt; 120 ms), fala delta, QRS ok. 120 ms: preekscytacja. QRS jest szeroki z powodu drogi dodatkowej, nie bloku odnogi.`},
    vt:{mk:() => { const r = ri(142, 188); return {rhythm:'vt', rate:r, qrs:'vt', arate:ri(68, 94), qt:Math.min(355, Math.round(60000/r*.97)), rot:ri(-28, 28), P:{a:rnd(.09, .13)}, T:{a:rnd(.4, .55)}}; },
      ok:(m, s) => Math.abs(s.rate/s.arate - Math.round(s.rate/s.arate)) > .08 && m.aVR.net > 0,
      d:(m, s) => `Miarowy, szeroki częstoskurcz ok. ${s.rate}/min, ${oś(s) < -90 || oś(s) > 180 ? 'oś skrajna' : 'oś nieprawidłowa'} (dodatni QRS w aVR), dysocjacja AV (drobne P niezależne od QRS): VT.`},

    /* przewodzenie i przerosty */
    rbbb:{mk:() => ({rhythm:'sinus', rate:ri(56, 94), pr:ri(140, 190), qrs:'rbbb', qt:ri(390, 415), rot:ri(-35, 30), T:{a:rnd(.22, .36)}}),
      ok:(m, s) => oś(s) > -25 && oś(s) < 88 && m.V1.R > 3 && m.V6.S > 1 && m.I.S > 1 && m.V1.T < 0,
      d:(m, s) => `QRS ok. 140 ms, rsR′ w V1–V2, szeroki S w I i V6, ujemne T w ${lista(['V1','V2','V3'].filter(n => m[n].T < -.3))} (zmiany wtórne), oś ok. ${st(oś(s))}. Rytm zatokowy ok. ${s.rate}/min.`},
    lbbb:{mk:() => ({rhythm:'sinus', rate:ri(58, 94), pr:ri(145, 195), qrs:'lbbb', qt:ri(410, 440), rot:ri(-42, 28), T:{a:rnd(.36, .52)}, st:{v:[-.65, -.1, .75], a:rnd(.09, .16)}}),
      ok:(m) => ma(m, ['I','V6'], x => x.net > 3 && x.q < .8) && ma(m, ['V1','V2'], x => x.net < -4),
      d:(m, s) => `QRS ok. 150 ms, głębokie QS/rS w V1–V3, szeroki zazębiony R w I i V6 bez q, przeciwstawne zmiany ST-T (wtórne), oś ok. ${st(oś(s))}. Rytm zatokowy ok. ${s.rate}/min.`},
    lafb:{mk:() => ({rhythm:'sinus', rate:ri(56, 94), pr:ri(140, 190), qrs:'lafb', qt:ri(375, 400), rot:ri(-16, 12), T:{v:[.75, .3, .4], a:rnd(.26, .4)}}),
      ok:(m, s) => oś(s) <= -45 && oś(s) >= -80 && ma(m, ['II','III','aVF'], x => x.net < -1.5 && x.R > .5) && ma(m, ['I','aVL'], x => x.net > 1.5),
      d:(m, s) => `Oś ok. ${st(oś(s))}, qR w aVL, rS w II, III, aVF, QRS &lt; 120 ms: blok przedniej wiązki lewej odnogi. Rytm zatokowy ok. ${s.rate}/min.`},
    lpfb:{mk:() => ({rhythm:'sinus', rate:ri(56, 92), pr:ri(140, 190), qrs:'lpfb', qt:ri(375, 400), rot:ri(-10, 16), T:{v:[.1, .9, .3], a:rnd(.26, .4)}}),
      ok:(m, s) => oś(s) >= 100 && oś(s) <= 135 && ma(m, ['I','aVL'], x => x.net < -1 && x.R > .5) && m.III.net > 4,
      d:(m, s) => `Oś ok. ${st(oś(s))}, rS w I i aVL, qR w III i aVF, QRS wąskie, brak cech RVH: blok tylnej wiązki lewej odnogi. Rytm zatokowy ok. ${s.rate}/min.`},
    bifasc:{mk:() => ({rhythm:'sinus', rate:ri(56, 92), pr:ri(145, 195), qrs:'rbbb_lafb', qt:ri(395, 415), rot:ri(-6, 26), T:{a:rnd(.22, .36)}}),
      ok:(m, s) => oś(s) <= -45 && oś(s) >= -89 && m.V1.R > 3 && m.V6.S > 1 && ma(m, ['II','III','aVF'], x => x.net < -1),
      d:(m, s) => `RBBB (rsR′ w V1, szeroki S w I i V6) + oś ok. ${st(oś(s))} (LAFB: rS w II, III, aVF): blok dwuwiązkowy. Rytm zatokowy ok. ${s.rate}/min.`},
    bbb_rlp:{mk:() => ({rhythm:'sinus', rate:ri(56, 92), pr:ri(145, 190), qrs:'rbbb_lpfb', qt:ri(395, 415), rot:ri(-20, 10), T:{a:rnd(.22, .36)}}),
      ok:(m, s) => oś(s) >= 100 && oś(s) <= 150 && m.V1.R > 3 && m.V6.S > 1 && m.I.net < -1 && m.III.net > 3,
      d:(m, s) => `RBBB (rsR′ w V1, szeroki S w I i V6) + oś w prawo, ok. ${st(oś(s))} (LPFB: rS w I, qR w III i aVF): blok dwuwiązkowy RBBB + LPFB. Rytm zatokowy ok. ${s.rate}/min.`},
    lvh:{mk:() => ({rhythm:'sinus', rate:ri(56, 88), pr:ri(150, 190), qrs:'lvh', qt:ri(395, 420), rot:ri(-28, 18), gain:rnd(1, 1.22), T:{a:rnd(.28, .42)}, st:{v:[-.6, .25, .6], a:rnd(.08, .14)}, P:{a:.12, t1:40, t2:98, w:17}}),
      ok:(m) => m.V1.S + Math.max(m.V5.R, m.V6.R) > 36 && m.V6.ST < -.4 && m.V6.T < -.5 && m.I.T < 0,
      d:(m, s) => `Wysokie R w V5–V6 i głębokie S w V1 (Sokolow-Lyon: S V1 + R ${m.V5.R >= m.V6.R ? 'V5' : 'V6'} ok. ${pl(m.V1.S + Math.max(m.V5.R, m.V6.R), 0)} mm, &gt; 35 mm), obniżenie ST i ujemne T w I i V6 (strain), P mitrale. QRS &lt; 120 ms, rytm zatokowy ok. ${s.rate}/min.`},
    rvh:{mk:() => ({rhythm:'sinus', rate:ri(68, 104), pr:ri(140, 175), qrs:'rvh', qt:ri(345, 370), rot:ri(-10, 16), T:{a:rnd(.24, .36)}, P:{a:rnd(.155, .195), v1:[.15, .95, .4], v2:[.25, .95, .1], t1:44, t2:58, w:15}}),
      ok:(m, s) => oś(s) >= 100 && oś(s) <= 140 && m.V1.R > m.V1.S && m.V1.R >= 5 && m.V6.S > 2 && ma(m, ['V1','V2'], x => x.T < 0),
      d:(m, s) => `Oś ok. ${st(oś(s))}, R/S w V1 &gt; 1 (R ok. ${pl(m.V1.R, 0)} mm) przy wąskim QRS, głęboki S w V6, ujemne T w ${lista(['V1','V2','V3'].filter(n => m[n].T < -.3))}, P pulmonale. Rytm zatokowy ok. ${s.rate}/min.`},

    /* niemiarowości */
    pvc1:{mk:() => { const r = ri(64, 88), i = ix(r, ri(1, 3)), n = i.length; return {...zat(r, r), n, qt:sorted(r, 405), jitter:.01, rot:ri(-30, 30), extra:pvc(i, rnd(.34, .45))}; },
      ok:() => true,
      d:(m, s) => `Rytm zatokowy ok. ${s.rate}/min, ${ile(s.n)} przedwczesne, szerokie QRS bez P, z przeciwstawnym T i pauzą pełną (2 × RR): pobudzenia przedwczesne komorowe, niemiarowość ekstrasystoliczna.`},
    pac1:{mk:() => { const r = ri(60, 84), i = ix(r, ri(1, 3)), n = i.length; return {...zat(r, r), n, qt:sorted(r, 400), jitter:.01, rot:ri(-30, 30), extra:NM.pac(i, rnd(.24, .36))}; },
      ok:() => true,
      d:(m, s) => `Rytm zatokowy ok. ${s.rate}/min, ${ile(s.n)} przedwczesne, wąskie QRS poprzedzone P′ o innym kształcie, pauza niepełna (&lt; 2 × RR): pobudzenia przedwczesne nadkomorowe.`},
    bigem:{mk:() => { const r = ri(66, 90); return {...zat(r, r), qt:sorted(r, 405), jitter:.01, rot:ri(-30, 30), extra:pvc(co(ri(1, 2), 2), rnd(.35, .43))}; },
      ok:() => true,
      d:(m, s) => `Co drugie pobudzenie to przedwczesny, szeroki QRS bez P (VES), po każdym pauza pełna: bigeminia komorowa. Rytm podstawowy zatokowy ok. ${s.rate}/min.`},
    trigem:{mk:() => { const r = ri(66, 92); return {...zat(r, r), qt:sorted(r, 400), jitter:.01, rot:ri(-30, 30), extra:pvc(co(ri(1, 3), 3), rnd(.35, .43))}; },
      ok:() => true,
      d:(m, s) => `Dwa pobudzenia zatokowe, potem VES (szeroki, przedwczesny, bez P), i tak w kółko: trigeminia komorowa. Rytm podstawowy ok. ${s.rate}/min.`},
    pacbl:{mk:() => { const r = ri(60, 82), i = ix(r, ri(1, 2)), n = i.length; return {...zat(r, r), n, qt:sorted(r, 405), jitter:.01, rot:ri(-28, 28), extra:NM.pac(i, rnd(.52, .6), true)}; },
      ok:() => true,
      d:(m, s) => `${s.n === 1 ? 'Przedwczesny P′ wpada w T (zniekształca go) i nie przewodzi do komór, stąd pauza krótsza' : 'Dwa razy przedwczesny P′ wpada w T (zniekształca go) i nie przewodzi do komór, stąd pauzy krótsze'} niż 2 × P–P. P–P nie są równe, więc to nie blok AV II°.`},
    rsa:{mk:() => ({...zat(56, 80), qt:ri(375, 395), jitter:0, rot:ri(-30, 32), extra:NM.rsa(rnd(.14, .21), rnd(3500, 5400))}),
      ok:() => true,
      d:(m, s) => { const t = ECG.build(s).V.map(v => v.t).filter(t => t >= 0 && t < 10000), rr = t.slice(1).map((x, i) => x - t[i]); return `Rytm zatokowy (jeden kształt P, stały PQ ${s.pr} ms), R–R płynnie zmieniają się od ok. ${pl(Math.min(...rr)/1000, 2)} do ${pl(Math.max(...rr)/1000, 2)} s, cyklicznie co kilka sekund, bez pobudzeń przedwczesnych: niemiarowość zatokowa oddechowa.`; }},
    sab2:{mk:() => { const r = ri(62, 90), i = ix(r, ri(1, 2)), n = i.length; return {...zat(r, r), n, qt:sorted(r, 400), jitter:.004, rot:ri(-30, 30), extra:NM.sab(i)}; },
      ok:() => true,
      d:(m, s) => `Rytm zatokowy ok. ${s.rate}/min, ${s.n === 1 ? 'nagle pauza bez P i bez QRS, równa' : 'dwie pauzy bez P i bez QRS, każda równa'} 2 × P–P (ok. ${pl(120/s.rate)} s): blok zatokowo-przedsionkowy II° typu 2.`},
    wap:{mk:() => ({rhythm:'sinus', rate:ri(62, 88), qt:ri(370, 395), rot:ri(-28, 28), extra:NM.wap()}),
      ok:() => true,
      d:() => 'P przed każdym QRS, ale co kilka uderzeń zmienia kształt (dodatni, spłaszczony, ujemny w II) i długość PQ; częstość &lt; 100/min: wędrujący rozrusznik nadkomorowy.'}
  };

  /* nowy wariant patologii k; bez szablonu (albo gdy nic nie trafi) wraca stały zapis z biblioteki */
  function losuj(k){
    const w = W[k], c = CASES.find(x => x.k === k);
    if (w) for (let i = 0; i < 200; i++){
      const s = Object.assign({gain:rnd(.85, 1.15), noise:rnd(.004, .012), wander:rnd(0, .025), amp:rnd(0, .08)}, w.mk()); s.seed = ri(1, 99999);
      const m = pomiar(s); if (w.ok(m, s)) return {spec:s, d:w.d(m, s), prob:i + 1};
    }
    return {spec:SPECS[k], d:c.d, prob:0};
  }
  return {losuj, pomiar, W};
})();
