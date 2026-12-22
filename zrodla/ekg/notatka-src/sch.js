
/* --- schematy upraszczające (rysowane w SVG) --- */
const SX = .2, SY = 70; // px na ms, px na mV
function ga(t, c, wl, wr, a){ const w = t < c ? wl : wr, d = (t - c) / w; return a * Math.exp(-d*d/2); }
const QM = {
  n:    {w:80,  g:[[10,5,5,-.08],[38,9,9,1.1],[62,8,8,-.25]]},
  v1:   {w:80,  g:[[18,7,7,.25],[50,10,10,-1.0]]},
  v6:   {w:80,  g:[[10,5,5,-.12],[38,9,9,1.1],[62,8,8,-.2]]},
  rsr:  {w:125, g:[[15,6,6,.3],[45,8,8,-.45],[92,12,12,.85]]},
  srs6: {w:125, g:[[10,5,5,-.08],[35,9,9,.9],[85,16,16,-.35]]},
  qs:   {w:140, g:[[20,7,7,.08],[62,24,24,-1.2]]},
  lb6:  {w:140, g:[[45,17,15,.95],[100,16,18,1.0]]},
  delta:{w:115, g:[[30,22,6,.38],[65,9,9,.95],[90,8,8,-.2]]},
  wide: {w:160, g:[[70,32,32,1.25]]},
  widen:{w:160, g:[[70,32,32,-1.1]]},
  tallR:{w:90,  g:[[10,5,5,-.1],[42,10,10,2.3],[68,8,8,-.25]]},
  deepS:{w:90,  g:[[18,7,7,.2],[52,12,12,-2.3]]},
  rvh1: {w:85,  g:[[15,5,5,-.1],[42,10,10,1.1],[68,8,8,-.3]]},
  Q:    {w:90,  g:[[22,11,11,-.75],[55,9,9,.55],[75,7,7,-.1]]},
  sm:   {w:80,  g:[[38,9,9,.45],[60,8,8,-.12]]},
  lafbII:{w:90, g:[[12,5,5,.2],[42,9,9,-.6]]},
  none: {w:0, g:[]}
};
function trace(S){
  const dur = S.dur, pts = [];
  const T = Object.assign({a:.32, wl:55, wr:38, d:170}, S.t || {});
  const P = Object.assign({a:.14, w:17, two:false}, S.p || {});
  for (let t = 0; t <= dur; t += 2){
    let y = 0;
    (S.ps || []).forEach(tp0 => { const tp = typeof tp0 === 'number' ? tp0 : tp0.t, pa = typeof tp0 === 'number' || tp0.a == null ? P.a : tp0.a;
      if (P.two){ y += ga(t, tp+35, 14, 14, pa) + ga(t, tp+85, 14, 14, pa*1.05); }
      else y += ga(t, tp+45, P.w, P.w, pa);
      if (S.pqd) y += -S.pqd * (1/(1+Math.exp(-(t-tp-75)/6))) * (1/(1+Math.exp((t-tp-150)/6)));
    });
    (S.qs || []).forEach(q => {
      const m = QM[q.k || S.k || 'n'], J = q.t + m.w;
      m.g.forEach(([c, wl, wr, a]) => y += ga(t, q.t + c, wl, wr, a));
      const st = q.st || S.st;
      if (st){
        const on = 1/(1+Math.exp(-(t-J+4)/5));
        if (st.k === 'up'){ y += st.a * on * (1/(1+Math.exp((t-J-(st.len||200))/22))); }
        if (st.k === 'conc'){ y += st.a * on * Math.min(1, Math.max(0,(t-J+30)/150)) * (1/(1+Math.exp((t-J-200)/22))); }
        if (st.k === 'down'){ y -= st.a * on * (1/(1+Math.exp((t-J-(st.len||120))/14))); }
        if (st.k === 'scoop'){ y -= st.a * on * Math.sin(Math.min(Math.PI, Math.max(0, (t-J)/(st.len||200)*Math.PI))); }
      }
      const tt = Object.assign({}, T, q.tw || {});
      if (m.w) y += ga(t, J + tt.d, tt.wl, tt.wr, tt.a);
      if (S.u) y += ga(t, J + tt.d + S.u.d, 30, 30, S.u.a);
    });
    if (S.f){ y += .06*Math.sin(t/23) + .04*Math.sin(t/13+1) + .03*Math.sin(t/7.3+2); }
    if (S.F){ const ph = ((t + 40) % S.F) / S.F; y += ph < .75 ? .22 - ph/.75*.44 : -.22 + (ph-.75)/.25*.44; }
    if (S.vf){ y += .5*Math.sin(t/38) * (.6+.4*Math.sin(t/300)) + .2*Math.sin(t/17+1); }
    if (S.tdp){ y += Math.sin(t/32) * (.25 + 1.0*Math.abs(Math.sin(t/900))); }
    pts.push([t, y]);
  }
  return pts;
}
function ecgSVG(S){
  const pts = S.pts || trace(S), W = S.dur * SX;
  let lo = Math.min(...pts.map(p => p[1])), hi = Math.max(...pts.map(p => p[1]));
  lo = Math.min(lo, S.lo ?? -.6); hi = Math.max(hi, S.hi ?? 1.2);
  const rows = Math.max(0, ...(S.br || []).map(b => b[4] || 0)); const top = (S.br || S.lab) ? 34 + rows*24 : 10, bot = (S.lab2 ? 26 : 10);
  const H = (hi - lo) * SY + top + bot, y0 = top + hi * SY;
  const Y = v => (y0 - v * SY).toFixed(1), X = t => (t * SX).toFixed(1);
  let g = '';
  for (let x = 0; x <= W + .1; x += 8) g += `<line x1="${x}" y1="0" x2="${x}" y2="${H}" class="${Math.round(x/8)%5 ? 'gs' : 'gl'}"/>`;
  for (let k = Math.floor(y0/8); k >= -Math.ceil((H-y0)/8); k--){ const y = y0 - k*8; if (y < 0 || y > H) continue; g += `<line x1="0" y1="${y}" x2="${W}" y2="${y}" class="${k%5 ? 'gs' : 'gl'}"/>`; }
  let d = 'M' + pts.map(p => X(p[0]) + ' ' + Y(p[1])).join('L');
  let extra = '';
  (S.sp || []).forEach(t => extra += `<line x1="${X(t)}" x2="${X(t)}" y1="${Y(-.15)}" y2="${Y(1.15)}" class="spk"/>`);
  (S.br || []).forEach(b => { const x1 = +X(b[0]), x2 = +X(b[1]), y = 20 + (b[4] || 0)*24; extra += `<path d="M${x1} ${y+6}V${y}H${x2}V${y+6}" class="brk ${b[3]||''}"/><text x="${(x1+x2)/2}" y="${y-5}" class="bt ${b[3]||''}">${b[2]}</text>`; });
  (S.lab || []).forEach(l => extra += `<text x="${X(l[0])}" y="${l[2] != null ? Y(l[2]) : 22}" class="bt ${l[3]||''}">${l[1]}</text>`);
  (S.lab2 || []).forEach(l => extra += `<text x="${X(l[0])}" y="${H-8}" class="bt ${l[2]||''}">${l[1]}</text>`);
  (S.hl || []).forEach(h => extra += `<rect x="${X(h[0])}" y="0" width="${(h[1]-h[0])*SX}" height="${H}" class="hl ${h[2]||''}"/>`);
  return `<svg class="sch-ecg" style="max-width:${(W*S.mx || W*2.4).toFixed(0)}px" viewBox="0 0 ${W.toFixed(0)} ${H.toFixed(0)}" role="img" aria-label="${(S.aria||'Schemat zapisu EKG')}">${g}${extra}<path d="${d}" class="trc"/></svg>`;
}
function beatSpec(o){ return Object.assign({dur:720, ps:[40], qs:[{t:200}]}, o); }
function panels(list){
  let lo = Infinity, hi = -Infinity;
  list.forEach(p => { const sp = beatSpec(p.s), ys = trace(sp).map(q => q[1]); lo = Math.min(lo, ...ys, sp.lo ?? -.6); hi = Math.max(hi, ...ys, sp.hi ?? 1.2); });
  list.forEach(p => { p.s = Object.assign({}, p.s, {lo, hi, mx: 9}); if (!p.s.br) p.s.br = []; });
  return `<div class="pgrid">${list.map(p => `<div class="pcell${p.bad ? ' bad' : ''}${p.ok ? ' ok' : ''}"><div class="pt">${p.n}</div>${ecgSVG(beatSpec(p.s))}<div class="pd">${p.d || ''}</div></div>`).join('')}</div>`; }
function seq(ps, qs, extra){ return Object.assign({ps, qs: qs.map(t => typeof t === 'number' ? {t} : t)}, extra); }

function phx(cols, rows, sc){
  sc = sc || {};
  const cells = rows.map(r => `<div class="rn">${r[0]}</div>` + r[1].map(s => ecgSVG(beatSpec(Object.assign({lo:sc.lo, hi:sc.hi, mx:9}, s)))).join('')).join('');
  return `<div class="bbbt phx" style="--n:${cols.length}"><div></div>${cols.map(c => `<div class="pt">${c}</div>`).join('')}${cells}</div>`;
}

const SCH = {
  /* ---------- podstawy ---------- */
  przewodzenie: () => `<svg viewBox="0 0 470 300" class="sch-d" role="img" aria-label="Układ przewodzący serca">
    <g transform="translate(60,0)">
    <path d="M118 42C78 40 62 92 82 132C62 182 122 268 188 286C262 270 304 192 284 132C304 92 284 40 236 46C214 30 146 30 118 42Z" class="hrt"/>
    <path d="M70 132C130 120 240 120 296 132" class="dv"/><path d="M188 140L190 284" class="dv"/>
    <path d="M128 72C148 96 166 116 182 132" class="im"/>
    <path d="M186 144L188 170" class="cs"/>
    <path d="M188 170C176 200 152 228 136 258" class="cs"/><path d="M188 170C204 196 236 218 252 250" class="cs"/>
    <path d="M136 258l-14 8M136 258l-4 16M252 250l14 8M252 250l6 16M226 222l20 -4M154 226l-20 -2" class="pk"/>
    <circle cx="122" cy="66" r="9" class="nd"/><circle cx="186" cy="136" r="8" class="nd"/>
    <path d="M112 62H40M196 136H300M192 160H300M150 236H40M244 228H300" class="ldr"/>
    </g>
    <text data-a="s" x="4" y="58" class="lb">węzeł SA</text><text data-a="s" x="4" y="76" class="sm">start, 60–100/min</text>
    <text data-a="s" x="364" y="132" class="lb">węzeł AV</text><text data-a="s" x="364" y="150" class="sm">„bramka” (PQ)</text>
    <text data-a="s" x="364" y="166" class="sm">pęczek Hisa</text>
    <text data-a="s" x="4" y="232" class="lb">prawa</text><text data-a="s" x="4" y="250" class="lb">odnoga</text>
    <text data-a="s" x="364" y="224" class="lb">lewa</text><text data-a="s" x="364" y="242" class="lb">odnoga</text>
    <text data-a="s" x="4" y="120" class="ar">przedsionki ↑</text><text data-a="s" x="4" y="150" class="ar">komory ↓</text>
    <text x="235" y="296" class="sm">zapas: łącze AV 40–60/min, komory 20–40/min</text>
  </svg>`,
  cykl: () => ecgSVG({dur:1000, ps:[60], qs:[{t:220}], lo:-.4, hi:1.25,
    br:[[60,220,'PQ'],[300,410,'ST'],[220,700,'QT','b2',1]], mx:3,
    lab2:[[105,'P'],[258,'QRS'],[540,'T']], aria:'Jeden cykl EKG z opisem'}) +
    `<div class="legend3"><span><b>P</b> = przedsionki się kurczą</span><span><b>QRS</b> = komory się kurczą</span><span><b>T</b> = komory się „resetują”</span></div>`,
  kratki: () => `<svg viewBox="0 0 360 190" class="sch-d" role="img" aria-label="Kratki na papierze EKG">
    <g transform="translate(40,30)">
    ${Array.from({length:11}, (_, i) => `<line x1="0" y1="${i*10}" x2="200" y2="${i*10}" class="${i%5?'gs':'gl'}"/>`).join('')}
    ${Array.from({length:21}, (_, i) => `<line x1="${i*10}" y1="0" x2="${i*10}" y2="100" class="${i%5?'gs':'gl'}"/>`).join('')}
    <rect x="0" y="50" width="10" height="10" class="hlb"/><rect x="50" y="0" width="50" height="50" class="hlr"/>
    <path d="M0 112V118H10V112" class="brk"/><text x="5" y="134" class="bt">0,04 s</text>
    <path d="M50 -4V-10H100V-4" class="brk"/><text x="75" y="-14" class="bt">0,2 s</text>
    <path d="M206 0H212V50H206" class="brk"/><text x="218" y="22" class="lb" data-a="s">0,5 mV</text>
    </g>
    <text x="255" y="105" class="sm" data-a="s">mała kratka = 0,04 s</text><text x="255" y="123" class="sm" data-a="s">duża kratka = 0,2 s</text><text x="255" y="141" class="sm" data-a="s">5 dużych = 1 s</text><text x="255" y="159" class="sm" data-a="s">10 mm = 1 mV</text>
  </svg>`,
  kierunek: () => `<svg viewBox="0 0 420 170" class="sch-d" role="img" aria-label="Kierunek fali a wychylenie">
    ${[['w stronę elektrody', 'M20 70H100', 'M150 110H160L170 40L180 110H190', 'w górę'], ['od elektrody', 'M100 70H20', 'M150 50H160L170 120L180 50H190', 'w dół'], ['bokiem (prostopadle)', 'M60 110V30', 'M150 80H160L166 50L174 110L180 80H190', 'pół na pół']].map((r, i) => `<g transform="translate(${i*140},0)">
      <circle cx="115" cy="70" r="8" class="el"/><text x="115" y="74" class="elt">+</text>
      <path d="${r[1]}" class="arw" marker-end="url(#ah)"/>
      <path d="${r[2]}" transform="translate(-130,40) scale(1)" class="trc2"/>
      <text x="60" y="15" class="lb">${r[0]}</text><text x="60" y="165" class="sm">→ ${r[3]}</text></g>`).join('')}
    <defs><marker id="ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" class="ahd"/></marker></defs>
  </svg>`,
  sciany: () => {
    const W = {dolna:['II','III','aVF'], boczna:['I','aVL','V5','V6'], przegroda:['V1','V2'], przednia:['V3','V4']};
    const lay = [['I','aVR','V1','V4'],['II','aVL','V2','V5'],['III','aVF','V3','V6']];
    const wall = l => Object.keys(W).find(k => W[k].includes(l)) || 'avr';
    return `<svg viewBox="0 0 400 230" class="sch-d" role="img" aria-label="Które odprowadzenia widzą którą ścianę">
      ${lay.map((r, i) => r.map((l, j) => `<g transform="translate(${j*98+6},${i*52+6})"><rect width="90" height="44" rx="8" class="w-${wall(l)}"/><text x="45" y="28" class="wl">${l}</text></g>`).join('')).join('')}
      <g transform="translate(6,170)" class="lgd">
        <rect width="14" height="14" rx="3" class="w-dolna"/><text x="20" y="12">dolna → RCA</text>
        <rect x="110" width="14" height="14" rx="3" class="w-boczna"/><text x="130" y="12">boczna → Cx</text>
        <rect x="230" width="14" height="14" rx="3" class="w-przegroda"/><text x="250" y="12">przegroda → LAD</text>
        <rect y="26" width="14" height="14" rx="3" class="w-przednia"/><text x="20" y="38">przednia → LAD</text>
        <rect x="110" y="26" width="14" height="14" rx="3" class="w-avr"/><text x="130" y="38">aVR – „od tyłu”, wszystko w dół</text>
      </g></svg>`; },
  /* ---------- analiza ---------- */
  czestosc: () => { const S = {dur:1500, ps:[0], qs:[{t:162}], lo:-.4, hi:1.3, t:{a:.25}};
    const vals = ['300','150','100','75','60','50'];
    S.lab = vals.map((v, i) => [(i+2)*200, v, 1.45, 'big']).concat([[200, 'R', 1.45, 'acc']]);
    return ecgSVG(S).replace('</svg>', vals.map((v, i) => `<line x1="${(i+2)*200*SX}" x2="${(i+2)*200*SX}" y1="30" y2="200" class="rl"/>`).join('') + '</svg>') +
      `<p class="pcap">R stoi na grubej linii → następny R wypada na kolejnych grubych liniach: <b>300 – 150 – 100 – 75 – 60 – 50</b>. Tam, gdzie wypadnie, to jest częstość.</p>`; },
  os: () => `<svg viewBox="0 0 420 260" class="sch-d" role="img" aria-label="Oś serca na dwóch odprowadzeniach">
    <g transform="translate(130,130)">
      <path d="M0 0L100 0A100 100 0 0 1 0 100Z" class="q-ok"/><path d="M0 0L0 100A100 100 0 0 1 -100 0Z" class="q-r"/>
      <path d="M0 0L-100 0A100 100 0 0 1 0 -100Z" class="q-x"/><path d="M0 0L0 -100A100 100 0 0 1 100 0Z" class="q-l"/>
      <path d="M0 0L100 0A100 100 0 0 0 86.6 -50Z" class="q-ok2"/>
      <line x1="-112" y1="0" x2="112" y2="0" class="ax"/><line x1="0" y1="-112" x2="0" y2="112" class="ax"/>
      <text x="118" y="4" class="sm" data-a="s">I (0°)</text><text x="0" y="126" class="sm">aVF (+90°)</text>
      <text x="48" y="45" class="qt">NORMA</text><text x="-50" y="45" class="qt">PRAWO</text><text x="50" y="-40" class="qt">LEWO</text><text x="-50" y="-40" class="qt">SKRAJNA</text>
      
    </g>
    <g transform="translate(262,30)" class="otab">
      <text x="0" y="0" class="lb" data-a="s">I</text><text x="44" y="0" class="lb" data-a="s">aVF</text><text x="92" y="0" class="lb" data-a="s">oś</text>
      ${[['↑','↑','norma'],['↑','↓','lewo*'],['↓','↑','prawo'],['↓','↓','skrajna']].map((r, i) => `<text x="2" y="${36+i*38}" class="arr">${r[0]}</text><text x="50" y="${36+i*38}" class="arr">${r[1]}</text><text x="92" y="${33+i*38}" class="sm" data-a="s">${r[2]}</text>`).join('')}
      <text x="0" y="192" class="sm2" data-a="s">* jeśli II też ↓</text>
      <text x="0" y="210" class="sm2" data-a="s">↑ = QRS głównie w górę</text>
    </g></svg>`,
  pqrs: () => panels([
    {n:'PQ prawidłowy', ok:1, s:{dur:600, br:[[40,200,'3–5 kratek']]}, d:'0,12–0,20 s'},
    {n:'PQ długi', s:{dur:600, ps:[20], qs:[{t:300}], br:[[20,300,'> 1 duża']]}, d:'blok AV I°'},
    {n:'PQ krótki + delta', s:{dur:600, ps:[60], qs:[{t:150, k:'delta'}], br:[[60,150,'krótki']], lab:[[150,'delta',-.5,'acc']]}, d:'WPW'},
    {n:'QRS wąski', ok:1, s:{dur:600, br:[[200,280,'< 3 kratki']]}, d:'normalna droga'},
    {n:'QRS szeroki', s:{dur:600, qs:[{t:200, k:'wide'}], t:{a:-.35}, br:[[200,360,'≥ 3 kratki']]}, d:'„polna droga”'}]),
  pzal: () => panels([
    {n:'P prawidłowy', ok:1, s:{dur:420, ps:[20], qs:[{t:200, k:'sm'}], hi:.6, lo:-.2}, d:'mała górka'},
    {n:'P mitrale', s:{dur:420, ps:[10], p:{two:true, a:.15}, qs:[{t:210, k:'sm'}], hi:.6, lo:-.2}, d:'„M” – lewy przedsionek'},
    {n:'P pulmonale', s:{dur:420, ps:[20], p:{a:.32, w:13}, qs:[{t:200, k:'sm'}], hi:.6, lo:-.2}, d:'wysoki – prawy przedsionek'}]),
  qfala: () => panels([
    {n:'Prawidłowe', ok:1, s:{}, d:'małe q albo brak'},
    {n:'Patologiczne Q', s:{qs:[{t:200, k:'Q'}], t:{a:-.3, wl:40, wr:40}, lab:[[222,'Q',-1.05,'acc']], lo:-1.1}, d:'głęboki, szeroki = blizna'}]),
  st: () => panels([
    {n:'Prawidłowy ST', ok:1, s:{}, d:'na linii'},
    {n:'Wypukłe uniesienie', s:{st:{k:'up', a:.45}, t:{a:.55}}, d:'STEMI („nagrobek”)'},
    {n:'Wklęsłe + PQ ↓', s:{st:{k:'conc', a:.3}, pqd:.06, t:{a:.42}}, d:'zapalenie osierdzia'},
    {n:'Obniżenie poziome', s:{st:{k:'down', a:.22, len:150}, t:{a:.18}}, d:'niedokrwienie'},
    {n:'Niecka', s:{st:{k:'scoop', a:.22, len:220}, t:{a:.1}}, d:'digoksyna'}]),
  tzal: () => panels([
    {n:'T prawidłowy', ok:1, s:{}, d:'łagodny, niesymetryczny'},
    {n:'T szpiczasty', s:{t:{a:.95, wl:24, wr:22, d:150}}, d:'hiperkaliemia'},
    {n:'T ujemny symetryczny', s:{t:{a:-.42, wl:38, wr:38}}, d:'niedokrwienie'},
    {n:'T płaski + U', s:{t:{a:.06}, u:{a:.16, d:150}}, d:'hipokaliemia'}]),
  qt: () => ecgSVG({dur:1800, ps:[40, 940], qs:[{t:200},{t:1100}], t:{d:260, a:.3}, br:[[200,640,'QT'],[238,1138,'RR','',1],[238,688,'½ RR','b2',2]], lo:-.4, hi:1.25}) +
    `<p class="pcap">Prosty test: <b>T musi się skończyć przed połową drogi do następnego QRS</b>. Tu kończy się prawie na połowie → QT na granicy / długi.</p>`,
  /* ---------- jony ---------- */
  jony: () => panels([
    {n:'Norma', ok:1, s:{}, d:''},
    {n:'↑ K⁺', s:{t:{a:1.0, wl:24, wr:22, d:150}}, d:'T „namiot”'},
    {n:'↑↑ K⁺', s:{p:{a:.03}, qs:[{t:220, k:'wide'}], t:{a:.8, wl:45, wr:40, d:170}}, d:'brak P, szeroki QRS'},
    {n:'↓ K⁺', s:{t:{a:.06}, u:{a:.17, d:150}, st:{k:'down', a:.07, len:120}, lab:[[540,'U',.38,'acc']]}, d:'płaskie T, fala U'},
    {n:'↑ Ca²⁺', s:{t:{d:85, a:.32, wl:40}}, d:'krótki QT (brak ST)'},
    {n:'↓ Ca²⁺', s:{dur:820, t:{d:320, a:.3}}, d:'długi ST, T normalny'}]),
  kschody: () => `<div class="stairs">${[['5,5–6,5','T szpiczaste'],['6,5–7,5','znika P, PQ długi'],['7–8','szeroki QRS'],['> 8','sinusoida → VF']].map((s, i) => `<div style="--i:${i}"><b>${s[0]}</b><span>${s[1]}</span></div>`).join('')}</div><p class="pcap">Hiperkaliemia idzie „po schodach”: im więcej potasu, tym gorzej (mmol/l).</p>`,
  /* ---------- bloki ---------- */
  bloki: () => [
    ['Blok AV I°', 'PQ zawsze długi, ale każdy P ma QRS', seq([20,820,1620], [320,1120,1920], {dur:2400, br:[[20,320,'długi'],[820,1120,'długi'],[1620,1920,'długi']]})],
    ['Mobitz I (Wenckebach)', 'PQ coraz dłuższy… aż jeden P zostaje sam', seq([20,720,1420,2120,2820], [220,1000,1780,3020], {dur:3500, br:[[20,220,'0,20'],[720,1000,'0,28'],[1420,1780,'0,36','acc']], lab2:[[2165,'P bez QRS','acc']]})],
    ['Mobitz II', 'PQ stały, nagle P bez QRS', seq([20,720,1420,2120,2820], [200,900,1600,3000], {dur:3500, br:[[20,200,'0,18'],[720,900,'0,18'],[1420,1600,'0,18']], lab2:[[2165,'nagle brak QRS','acc']]})],
    ['Blok AV III° (całkowity)', 'P swoje, QRS swoje – „rozwód”', seq([20,640,1260,1880,2500,3120], [{t:400, k:'wide'},{t:1900, k:'wide'}], {dur:3500, t:{a:-.4, d:200}, lab2:[[65,'P'],[685,'P'],[1305,'P'],[1925,'P'],[2545,'P'],[3165,'P']]})]
  ].map(b => `<div class="blk"><div class="pt">${b[0]}</div>${ecgSVG(b[2])}<div class="pd">${b[1]}</div></div>`).join(''),
  stym: () => panels([
    {n:'Stymulacja komory', s:{dur:700, ps:[], qs:[{t:200, k:'wide'}], t:{a:-.4, d:200}, sp:[195]}, d:'iglica → szeroki QRS'},
    {n:'Stymulacja przedsionka', s:{dur:700, ps:[40], sp:[35]}, d:'iglica → P → wąski QRS'},
    {n:'Brak przechwycenia', bad:1, s:{dur:1300, ps:[], qs:[{t:100, k:'wide'}], t:{a:-.4, d:200}, sp:[95, 800], lab:[[880,'brak QRS',.6,'acc']]}, d:'iglica i nic'}]),
  /* ---------- zawał ---------- */
  ewolucja: () => panels([
    {n:'1. minuty', s:{t:{a:.85, wl:45, wr:40, d:160}}, d:'wysokie, szerokie T'},
    {n:'2. godziny', s:{st:{k:'up', a:.5}, t:{a:.6}}, d:'uniesienie ST'},
    {n:'3. godziny–dni', s:{qs:[{t:200, k:'Q'}], st:{k:'up', a:.3}, t:{a:.35}}, d:'pojawia się Q'},
    {n:'4. dni–tygodnie', s:{qs:[{t:200, k:'Q'}], t:{a:-.38, wl:40, wr:40}}, d:'Q + ujemne T'}]),
  lustro: () => panels([
    {n:'II, III, aVF', s:{st:{k:'up', a:.45}, t:{a:.55}}, d:'uniesienie = zawał tu'},
    {n:'I, aVL', s:{st:{k:'down', a:.25, len:160}, t:{a:-.15}}, d:'„lustro” po drugiej stronie'}]),
  /* ---------- arytmie ---------- */
  drzewo: () => `<svg viewBox="0 0 440 270" class="sch-d tree" role="img" aria-label="Schemat rozpoznawania częstoskurczów">
    <rect x="150" y="6" width="140" height="34" rx="8" class="n0"/><text x="220" y="28" class="lb">Szybko (&gt; 100)</text>
    <path d="M190 40L105 74M250 40L335 74" class="ln"/>
    <rect x="40" y="74" width="130" height="34" rx="8" class="n1"/><text x="105" y="96" class="lb">QRS wąski</text>
    <rect x="270" y="74" width="130" height="34" rx="8" class="n2"/><text x="335" y="96" class="lb">QRS szeroki</text>
    <path d="M80 108L52 146M130 108L158 146M310 108L282 146M360 108L388 146" class="ln"/>
    <text x="52" y="136" class="sm">miarowy</text><text x="160" y="136" class="sm">niemiarowy</text><text x="280" y="136" class="sm">miarowy</text><text x="392" y="136" class="sm">niemiarowy</text>
    <rect x="2" y="146" width="100" height="74" rx="8" class="r1"/><text x="52" y="168" class="sm">zatokowa</text><text x="52" y="188" class="sm">AVNRT/AVRT</text><text x="52" y="208" class="sm">trzepotanie 2:1</text>
    <rect x="110" y="146" width="100" height="74" rx="8" class="r1"/><text x="160" y="176" class="big2">AF</text><text x="160" y="200" class="sm">(najczęściej)</text>
    <rect x="232" y="146" width="100" height="74" rx="8" class="r2"/><text x="282" y="176" class="big2">VT</text><text x="282" y="200" class="sm">do odwołania</text>
    <rect x="340" y="146" width="96" height="74" rx="8" class="r2"/><text x="388" y="168" class="sm">AF + blok odnogi</text><text x="388" y="188" class="sm">AF + WPW</text><text x="388" y="208" class="sm">torsade</text>
    <text x="220" y="256" class="sm">Dwa pytania: wąski czy szeroki? miarowy czy nie?</text></svg>`,
  afafl: () => [
    ['Migotanie (AF)', 'brak P, linia „drży”, QRS zupełnie nieregularne', {dur:3000, ps:[], qs:[150,520,1110,1380,1950,2280,2750].map(t => ({t})), f:1, t:{a:.22}, lo:-.4}],
    ['Trzepotanie (AFL)', 'równa „piła” ok. 300/min, tu co 4. fala → QRS', {dur:3000, ps:[], qs:[180,980,1780,2580].map(t => ({t})), F:200, t:{a:.12}, lo:-.4}],
    ['Częstoskurcz nadkomorowy (AVNRT)', 'szybko, równo, wąsko, P nie widać', {dur:3000, ps:[], qs:Array.from({length:10}, (_, i) => ({t:60+i*300})), t:{a:.25, d:130, wl:40, wr:30}, lo:-.4}],
    ['Częstoskurcz komorowy (VT)', 'szybko, równo, szeroko', {dur:3000, ps:[], qs:Array.from({length:8}, (_, i) => ({t:40+i*360, k:'wide'})), t:{a:-.45, d:170, wl:50, wr:50}, lo:-.8}],
    ['Torsade de pointes', '„skręcona wstążka”, tło: długi QT', {dur:3000, ps:[], qs:[], tdp:1, lo:-1.3, hi:1.3}],
    ['Migotanie komór (VF)', 'chaos bez QRS → defibrylacja', {dur:3000, ps:[], qs:[], vf:1, lo:-.8, hi:.8}]
  ].map(b => `<div class="blk"><div class="pt">${b[0]}</div>${ecgSVG(b[2])}<div class="pd">${b[1]}</div></div>`).join(''),
  wpw: () => `${panels([
    {n:'Normalnie', ok:1, s:{dur:640, ps:[40], br:[[40,200,'PQ']]}, d:'impuls czeka w węźle AV'},
    {n:'WPW', s:{dur:640, ps:[60], qs:[{t:150, k:'delta'}], br:[[60,150,'krótki']], lab:[[150,'delta',-.5,'acc']]}, d:'„skrót” omija bramkę → start wcześniej i pochyło'}])}`,
  /* ---------- ekstrasystolie ---------- */
  ves: () => [
    ['Pobudzenie przedwczesne komorowe (VES/PVC)', 'za wcześnie, szerokie, dziwne, bez P; po nim pauza wyrównawcza (2 × RR)', {dur:3800, ps:[40,840,2440,3240], qs:[{t:200},{t:1000},{t:1550, k:'wide', tw:{a:-.4, d:170, wl:50, wr:50}},{t:2600},{t:3400}], br:[[1000,1550,'za wcześnie','acc'],[1000,2600,'2 × RR','',1]], lo:-.8}],
    ['Pobudzenie przedwczesne nadkomorowe (SVES/PAC)', 'za wcześnie, ale QRS wąskie, przed nim P′; pauza krótsza niż 2 × RR', {dur:3800, ps:[40,840,1390,2190,2990], qs:[{t:200},{t:1000},{t:1550},{t:2350},{t:3150}], br:[[1000,1550,'za wcześnie','acc'],[1000,2350,'< 2 × RR','',1]], lab2:[[1435,'P′','acc']], lo:-.4}],
    ['Bigeminia komorowa', 'co drugie uderzenie jest przedwczesne, komorowe', {dur:4000, ps:[40,1640,3240], qs:[{t:200},{t:750, k:'wide', tw:{a:-.4, d:170, wl:50, wr:50}},{t:1800},{t:2350, k:'wide', tw:{a:-.4, d:170, wl:50, wr:50}},{t:3400}], lo:-.8}]
  ].map(b => `<div class="blk"><div class="pt">${b[0]}</div>${ecgSVG(b[2])}<div class="pd">${b[1]}</div></div>`).join(''),
  /* ---------- BBB, przerosty ---------- */
  bbb: () => `<div class="bbbt"><div></div><div class="pt">V1</div><div class="pt">V6</div>
    <div class="rn">Norma</div>${ecgSVG(beatSpec({dur:680, k:'v1', t:{a:.12}, hi:1.3, lo:-1.3}))}${ecgSVG(beatSpec({dur:680, k:'v6', hi:1.3, lo:-1.3}))}
    <div class="rn">RBBB</div>${ecgSVG(beatSpec({dur:680, k:'rsr', t:{a:-.25, wl:40, wr:40}, hi:1.3, lo:-1.3, lab:[[225,'r',.5],[292,'R′',1.05,'acc']]}))}${ecgSVG(beatSpec({dur:680, k:'srs6', hi:1.3, lo:-1.3, lab:[[290,'szeroki S',-.55,'acc']]}))}
    <div class="rn">LBBB</div>${ecgSVG(beatSpec({dur:680, k:'qs', t:{a:.35}, st:{k:'up', a:.15}, hi:1.3, lo:-1.3}))}${ecgSVG(beatSpec({dur:680, k:'lb6', t:{a:-.35, wl:40, wr:40}, st:{k:'down', a:.1}, hi:1.3, lo:-1.3, lab:[[265,'„wielbłąd”',1.18,'acc']]}))}
    </div><div class="key2"><b>Sztuczka „kierunkowskaz”:</b> szeroki QRS → patrz na V1. <b>V1 w górę</b> (jak dźwignia w górę = w prawo) → <b>RBBB</b>. <b>V1 w dół</b> → <b>LBBB</b>.</div>`,
  /* ---------- bloki odnóg: schematy do nauki (2026-12-08) ---------- */
  wiazki: () => {
    const C = [57, 172, 287, 402], box = (x, y, w, h, c) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="8" class="${c}"/>`;
    const res = [['RBBB','QRS ≥ 120 ms','V1 ↑ rSR′','V6: szeroki S','r2'],['LBBB','QRS ≥ 120 ms','V1 ↓ QS/rS','V6: szeroki R','r2'],['LAFB','QRS wąski','oś w lewo','−45° do −90°','r1'],['LPFB','QRS wąski','oś w prawo','+90° do +180°','r1']];
    return `<svg viewBox="0 0 460 330" class="sch-d tree" role="img" aria-label="Pęczek Hisa, odnogi i wiązki: co daje blok w którym miejscu">
    ${box(170,6,120,30,'n0')}<text x="230" y="26" class="lb">pęczek Hisa</text>
    <path d="M205 36L57 62M255 36L287 62" class="ln"/>
    ${box(5,62,105,30,'n0')}<text x="57" y="82" class="lb">prawa odnoga</text>
    ${box(120,62,335,30,'n0')}<text x="287" y="82" class="lb">lewa odnoga</text>
    <path d="M57 92V174M172 92V118M287 92V118M402 92V118" class="ln"/>
    <text x="172" y="138" class="sm">blok pnia</text>${box(235,118,105,30,'n0')}<text x="287" y="137" class="sm">wiązka przednia</text>${box(350,118,105,30,'n0')}<text x="402" y="137" class="sm">wiązka tylna</text>
    <path d="M172 146V174M287 148V174M402 148V174" class="ln"/>
    ${res.map((r, i) => box(C[i]-52, 174, 105, 96, r[4]) + `<text x="${C[i]}" y="200" class="big2">${r[0]}</text><text x="${C[i]}" y="222" class="sm">${r[1]}</text><text x="${C[i]}" y="242" class="sm">${r[2]}</text><text x="${C[i]}" y="261" class="sm">${r[3]}</text>`).join('')}
    <text x="230" y="296" class="sm">czerwone: QRS szeroki · zielone: QRS wąski, zmienia się tylko oś</text>
    <text x="230" y="318" class="sm">RBBB + LAFB lub RBBB + LPFB = blok dwuwiązkowy</text></svg>`;
  },
  bbbalg: () => `<div class="flow">
    <div class="fs"><div class="fq"><span>1</span>Rytm i to, co przed QRS: jest P? iglica? krótki PQ?</div><div class="fa">
      <div class="fo bad">iglica tuż przed szerokim QRS → <b>stymulacja</b>, nie blok odnogi</div>
      <div class="fo bad">PQ &lt; 0,12 s + pochyły start QRS (delta) → <b>WPW</b></div>
      <div class="fo bad">szybko (&gt; 100/min), P niezależne od QRS → <b>myśl o VT</b></div>
      <div class="fo ok">P przed QRS, PQ zwykły (albo AF/AFL) → idź dalej</div></div></div>
    <div class="fs"><div class="fq"><span>2</span>Szerokość QRS (najszerszy w 12 odprowadzeniach)</div><div class="fa">
      <div class="fo">&lt; 110 ms (&lt; 3 małe kratki) → bloku odnogi <b>nie ma</b>; przejdź do kroku 4 (oś)</div>
      <div class="fo">110–119 ms → <b>niepełny blok</b> (ten sam kształt, krótszy) albo nieswoiste zaburzenie</div>
      <div class="fo ok">≥ 120 ms (≥ 3 małe kratki) → krok 3</div></div></div>
    <div class="fs"><div class="fq"><span>3</span>V1: w którą stronę idzie <u>koniec</u> QRS? Potwierdź w V6 i I</div><div class="fa">
      <div class="fo r">V1 w górę: rsR′/rSR′ („M”, „uszy królika”) + szeroki S w I i V6 → <b>RBBB</b></div>
      <div class="fo l">V1 w dół: QS/rS + szeroki, „ścięty” R w I, aVL, V6 bez q → <b>LBBB</b></div>
      <div class="fo">ani to, ani to → <b>nieswoiste zaburzenie przewodzenia śródkomorowego (IVCD)</b></div></div></div>
    <div class="fs"><div class="fq"><span>4</span>Oś: I i aVF (gdy aVF w dół, sprawdź II)</div><div class="fa">
      <div class="fo">I ↑, II ↓, aVF ↓ (oś ≤ −45°) → <b>LAFB</b></div>
      <div class="fo">I ↓, aVF ↑ (oś ≥ +90°), bez przerostu PK → <b>LPFB</b></div>
      <div class="fo ok">RBBB + LAFB albo RBBB + LPFB → <b>blok dwuwiązkowy</b></div></div></div>
    <div class="fs"><div class="fq"><span>5</span>PQ i ST-T</div><div class="fa">
      <div class="fo">blok dwuwiązkowy + PQ &gt; 0,20 s → <b>„blok trójwiązkowy”</b></div>
      <div class="fo">ST-T przy bloku idzie <b>przeciwnie</b> do końcówki QRS (to norma bloku). ST w tę samą stronę → myśl o niedokrwieniu</div></div></div>
  </div>`,
  rbbbfazy: () => phx(['V1', 'V6'], [
    ['Norma', [{dur:560, k:'v1', t:{a:.12}, hl:[[200,230,'p1'],[230,280,'p2']]}, {dur:560, k:'v6', hl:[[200,230,'p1'],[230,280,'p2']]}]],
    ['RBBB', [{dur:560, k:'rsr', t:{a:-.25, wl:40, wr:40}, hl:[[200,230,'p1'],[230,270,'p2'],[270,330,'p3']]}, {dur:560, k:'srs6', hl:[[200,230,'p1'],[230,270,'p2'],[270,330,'p3']]}]]
  ], {lo:-1.1, hi:1.25}) + `<ol class="phleg"><li class="p1"><b>0–30 ms, przegroda</b> pobudza się normalnie, od lewej do prawej → małe <b>r w V1</b>, małe <b>q w V6</b>.</li>
    <li class="p2"><b>30–70 ms, lewa komora</b> przez zdrową lewą odnogę, normalnie → <b>S w V1</b>, <b>R w V6</b>. Dlatego początek QRS i oś się nie zmieniają.</li>
    <li class="p3"><b>70–140 ms, prawa komora</b> na końcu, wolno, przez mięsień (bez „autostrady”) → prąd w prawo i do przodu: <b>R′ w V1</b>, szeroki <b>S w V6 i I</b>. Ten „doklejony koniec” poszerza QRS.</li></ol>`,
  lbbbfazy: () => phx(['V1', 'V6'], [
    ['Norma', [{dur:600, k:'v1', t:{a:.12}, hl:[[200,230,'p1'],[230,280,'p2']]}, {dur:600, k:'v6', hl:[[200,230,'p1'],[230,280,'p2']], br:[[200,238,'VAT']]}]],
    ['LBBB', [{dur:600, k:'qs', t:{a:.35}, st:{k:'up', a:.15}, hl:[[200,240,'p1'],[240,340,'p3']]}, {dur:600, k:'lb6', t:{a:-.35, wl:40, wr:40}, st:{k:'down', a:.1}, hl:[[200,240,'p1'],[240,340,'p3']], br:[[200,300,'VAT &gt; 60 ms','acc']]}]]
  ], {lo:-1.3, hi:1.3}) + `<ol class="phleg"><li class="p1"><b>Faza 1, przegroda „na odwrót”</b>: impuls schodzi tylko prawą odnogą, więc przegroda pobudza się od prawej do lewej → <b>znika q w I, aVL, V6</b> i małe r w V1.</li>
    <li class="p3"><b>Faza 2, lewa komora wolno przez mięsień</b> (długo, bo jest duża) → długi prąd w lewo i do tyłu: <b>QS/rS w V1</b>, szeroki, zazębiony lub „ścięty” <b>R w V6</b>, szczyt R późno (<b>VAT &gt; 60 ms</b>).</li>
    <li><b>Potem ST-T na odwrót</b>: repolaryzacja też idzie złą drogą, więc ST i T są <b>przeciwne do QRS</b> (V1: ST ↑, T ↑; V6: ST ↓, T ↓). To zmiany <b>wtórne</b>, nie zawał.</li></ol>`,
  hemi: () => phx(['I', 'II', 'aVF'], [
    ['Norma', [{dur:420, ps:[], qs:[{t:60}], k:'n'}, {dur:420, ps:[], qs:[{t:60}], k:'n'}, {dur:420, ps:[], qs:[{t:60, k:'sm'}]}]],
    ['LAFB', [{dur:420, ps:[], qs:[{t:60}], k:'v6', lab:[[70,'q',-.35]]}, {dur:420, ps:[], qs:[{t:60, k:'lafbII'}], t:{a:.15}, lab:[[102,'S',-.85,'acc']]}, {dur:420, ps:[], qs:[{t:60, k:'lafbII'}], t:{a:.15}, lab:[[102,'S',-.85,'acc']]}]],
    ['LPFB', [{dur:420, ps:[], qs:[{t:60, k:'lafbII'}], t:{a:.15}, lab:[[102,'S',-.85,'acc']]}, {dur:420, ps:[], qs:[{t:60}], k:'v6', lab:[[70,'q',-.35]]}, {dur:420, ps:[], qs:[{t:60}], k:'v6', lab:[[70,'q',-.35]]}]]
  ], {lo:-1, hi:1.25}) + `<div class="key2"><b>Szybko:</b> QRS wąski + <b>I ↑, II ↓</b> = LAFB (oś ucieka w górę). QRS wąski + <b>I ↓, aVF ↑</b> = LPFB (oś w prawo; najpierw wyklucz przerost PK, zawał boczny, szczupłą budowę, zator płucny). QRS zostaje wąski, bo lewa komora dalej ma „autostradę” (druga wiązka).</div>`,
  szeroki: () => panels([
    {n:'Blok odnogi', ok:1, s:{dur:700, qs:[{t:200, k:'rsr'}], t:{a:-.25, wl:40, wr:40}, br:[[40,200,'PQ zwykły']]}, d:'P przed QRS, typowy kształt RBBB/LBBB'},
    {n:'Stymulacja', s:{dur:700, ps:[], qs:[{t:200, k:'wide'}], t:{a:-.4, d:200}, sp:[195], lab:[[195,'iglica',1.3,'acc']]}, d:'iglica przed QRS; z PK wygląda jak LBBB'},
    {n:'WPW', s:{dur:700, ps:[60], qs:[{t:150, k:'delta'}], br:[[60,150,'krótki PQ']], lab:[[150,'delta',-.5,'acc']]}, d:'PQ &lt; 0,12 s, pochyły start QRS'},
    {n:'VT', bad:1, s:{dur:1100, ps:[330, 960], qs:[{t:60, k:'wide'},{t:420, k:'wide'},{t:780, k:'wide'}], t:{a:-.45, d:170, wl:50, wr:50}, lab:[[375,'P',.35,'acc'],[1005,'P',.35,'acc']]}, d:'szybko, bardzo szeroko, P niezależne'},
    {n:'Hiperkaliemia', bad:1, s:{dur:700, ps:[], qs:[{t:200, k:'wide'}], t:{a:.95, wl:30, wr:26, d:190}}, d:'bez P, szeroki QRS, T jak namiot'}]),
  przerost: () => panels([
    {n:'V1 w LVH', s:{k:'deepS', hi:.5, lo:-2.4, br:[[200,300,'głęboki S']]}, d:'S bardzo głęboki'},
    {n:'V5 w LVH', s:{k:'tallR', st:{k:'down', a:.12}, t:{a:-.3, wl:45, wr:35}, hi:2.4, lo:-.5, br:[[200,300,'wysoki R']]}, d:'+ „strain” (ujemne T)'},
    {n:'V1 w RVH', s:{k:'rvh1', t:{a:-.25, wl:40, wr:40}, hi:1.2, lo:-.5}, d:'R w V1 dominuje'}]) +
    `<p class="pcap"><b>LVH:</b> S w V1 + R w V5/V6 &gt; 35 mm (7 dużych kratek). Większy mięsień → większy prąd → wyższe załamki.</p>`,
  /* ---------- niemiarowości (2026-12-08) ---------- */
  rralgo: () => `<div class="flow">
    <div class="fs"><div class="fq"><span>1</span>Czy są załamki P?</div><div class="fa">
      <div class="fo bad">brak P, linia „drży” (fale f), każdy R–R inny → <b>migotanie przedsionków</b></div>
      <div class="fo bad">„piła” ok. 300/min, R–R skaczą o całe cykle → <b>trzepotanie ze zmiennym przewodzeniem</b></div>
      <div class="fo ok">P są → krok 2</div></div></div>
    <div class="fs"><div class="fq"><span>2</span>Czy któreś pobudzenie przychodzi <u>za wcześnie</u>?</div><div class="fa">
      <div class="fo r">wąski QRS, przed nim inny P′, pauza niepełna → <b>SVES</b></div>
      <div class="fo l">szeroki, „dziwny” QRS bez P, pauza pełna → <b>VES</b></div>
      <div class="fo">przedwczesny P′ w T i pauza bez QRS → <b>zablokowany SVES</b></div>
      <div class="fo ok">tak → <b>niemiarowość ekstrasystoliczna</b>; nie → krok 3</div></div></div>
    <div class="fs"><div class="fq"><span>3</span>Czy coś <u>wypada</u>? Zmierz P–P cyrklem</div><div class="fa">
      <div class="fo">P–P równe, P bez QRS → <b>blok AV II°</b> (PQ narasta: Mobitz I; stały: Mobitz II)</div>
      <div class="fo">pauza bez P = 2 × PP → <b>blok SA II°</b></div>
      <div class="fo">pauza bez P, nie wielokrotność PP → <b>zatrzymanie zatokowe</b></div>
      <div class="fo ok">nic nie wypada → krok 4</div></div></div>
    <div class="fs"><div class="fq"><span>4</span>R–R zmieniają się <u>płynnie</u>?</div><div class="fa">
      <div class="fo ok">jeden kształt P, stały PQ, rytm „faluje” z oddechem → <b>niemiarowość zatokowa oddechowa</b></div>
      <div class="fo">≥ 3 kształty P, zmienny PQ → <b>wędrujący rozrusznik</b> (≥ 100/min: MAT)</div></div></div>
  </div>`,
  pauza: () => { const V = t => ({t, k:'wide', tw:{a:-.4, d:170, wl:50, wr:50}});
    return [
    ['VES → pauza pełna (wyrównawcza)', 'zatokowe P przychodzi „o czasie”, chowa się w T po VES i nie przewodzi; następne P już przewodzi',
      {dur:3700, ps:[40,840,1640,2440,3240], qs:[{t:200},{t:1000},V(1430),{t:2600},{t:3400}], br:[[200,1000,'RR'],[1000,1430,'sprzężenie','acc'],[1430,2600,'pauza','b2'],[1000,2600,'= 2 × RR → pełna','',1]], lab2:[[1685,'P ukryte','acc']], lo:-.8}],
    ['SVES → pauza niepełna', 'P′ resetuje węzeł SA, więc cały dalszy rytm przesuwa się wcześniej',
      {dur:3500, ps:[40,840,{t:1280, a:.08},2180,2980], qs:[{t:200},{t:1000},{t:1440},{t:2340},{t:3140}], br:[[200,1000,'RR'],[1000,1440,'sprzężenie','acc'],[1440,2340,'pauza','b2'],[1000,2340,'< 2 × RR → niepełna','',1]], lab2:[[1325,'P′','acc']], lo:-.4}],
    ['VES wtrącone (przy wolnym rytmie)', 'VES „wciśnięte” między dwa zwykłe pobudzenia, bez pauzy; następny PQ bywa nieco dłuższy',
      {dur:3000, ps:[40,1240,2440], qs:[{t:200},V(780),{t:1440},{t:2600}], br:[[200,1440,'≈ RR, bez pauzy'],[1440,2600,'RR']], lo:-.8}]
  ].map(b => `<div class="blk"><div class="pt">${b[0]}</div>${ecgSVG(b[2])}<div class="pd">${b[1]}</div></div>`).join(''); },
  drabina: () => {
    const X = t => 70 + t*.125, ty = {SA:[12,34], A:[34,74], AV:[74,124], V:[124,164]};
    const tiers = () => Object.entries(ty).map(([k, [a, b]]) => `<line x1="62" x2="560" y1="${b}" y2="${b}" class="tier"/><text x="30" y="${(a+b)/2+5}" class="tl">${k}</text>`).join('') + `<line x1="62" x2="560" y1="12" y2="12" class="tier"/>`;
    const beat = (t, c, o) => { o = o || {}; const x = X(t); let s = '';
      if (!o.noSA) s += `<circle cx="${x}" cy="23" r="4" class="s${c}d"/>`;
      s += `<path d="M${x} 34L${x+5} 74" class="${c}"/>`;
      if (o.blockAV){ s += `<path d="M${x+5} 74L${x+12} 98" class="${c}"/><path d="M${x+6} 100h12" class="bar"/>`; return s; }
      return s + `<path d="M${x+5} 74L${x+22} 124L${x+25} 164" class="${c}"/>`; };
    const panel = (title, body, foot) => `<svg viewBox="0 -12 580 226" class="sch-d lad" role="img" aria-label="${title}"><text x="290" y="2" class="lt" text-anchor="middle">${title}</text>${tiers()}${body}<text x="290" y="206" class="sm" text-anchor="middle">${foot}</text></svg>`;
    const brk = (t1, t2, txt, c) => { const a = X(t1)+25, b = X(t2)+25; return `<path d="M${a} 170v8H${b}v-8" class="bk ${c||''}"/><text x="${(a+b)/2}" y="192" class="bt2 ${c||''}" text-anchor="middle">${txt}</text>`; };
    const v1 = [0, 800, 2400, 3200].map(t => beat(t, 'n')).join('') + beat(1600, 'n', {blockAV:1})
      + `<path d="M${X(1330)} 164L${X(1330)+4} 124L${X(1330)+14} 104" class="e"/><path d="M${X(1330)+8} 102h12" class="bar e2"/><circle cx="${X(1330)}" cy="164" r="4" class="sed"/>`
      + `<text x="${X(1330)-6}" y="150" class="sm2" text-anchor="end">VES</text><text x="${X(1600)+22}" y="96" class="sm2">P nie przechodzi</text>` + brk(800, 2400, 'sprzężenie + pauza = 2 × RR (pełna)', 'b2');
    const tP = 1250, nx = 2150;
    const v2 = [0, 800].map(t => beat(t, 'n')).join('') + [nx, nx + 800].map(t => beat(t, 'n')).join('')
      + `<circle cx="${X(tP)}" cy="54" r="4" class="sed"/><path d="M${X(tP)} 54L${X(tP)+3} 34L${X(tP)+6} 23" class="e"/><path d="M${X(tP)} 54L${X(tP)+3} 74L${X(tP)+20} 124L${X(tP)+23} 164" class="e"/>`
      + `<text x="${X(tP)+10}" y="20" class="sm2 ac">reset SA</text>`
      + [1600, 2400].map(t => `<circle cx="${X(t)}" cy="23" r="4" class="sgd"/>`).join('') + `<text x="${X(1600)+8}" y="48" class="sm2">tu byłoby P bez resetu</text>`
      + `<text x="${X(tP)-6}" y="64" class="sm2 ac" text-anchor="end">P′</text>` + brk(800, nx, '&lt; 2 × RR (niepełna)', 'b2');
    return `<div class="lad2">${panel('VES: węzeł SA „nie wie” o dodatkowym pobudzeniu', v1, 'Rytm SA nie zmienia się; jedno P trafia na refrakcję i przepada.')}${panel('SVES: P′ wchodzi do węzła SA i go zeruje', v2, 'Szare kółka: gdzie wypadłyby P bez resetu. Rytm przesunął się wcześniej.')}</div>`;
  },
  wzorce: () => { const V = t => ({t, k:'wide', tw:{a:-.4, d:170, wl:50, wr:50}});
    const lb = (qs) => qs.map(q => [q.t + 40, q.k ? 'V' : 'N', q.k ? 'acc' : '']);
    return [
      ['Bigeminia', 'N–V–N–V: co drugie pobudzenie przedwczesne', [40,840,1640,2440,3240], [{t:200},V(680),{t:1800},V(2280),{t:3400}], 3800],
      ['Trigeminia', 'N–N–V: co trzecie pobudzenie przedwczesne', [40,840,1640,2440,3240], [{t:200},{t:1000},V(1450),{t:2600},{t:3400},V(3850)], 4400],
      ['Para (dublet)', 'dwa pobudzenia przedwczesne z rzędu', [40,840,1640,2440,3240], [{t:200},{t:1000},V(1420),V(1800),{t:2600},{t:3400}], 3800],
      ['Salwa (nsVT)', '≥ 3 z rzędu, ≥ 100/min, &lt; 30 s', [40,840,1640,2440,3240], [{t:200},{t:1000},V(1400),V(1780),V(2160),V(2540),{t:3400}], 3800]
    ].map(b => `<div class="blk"><div class="pt">${b[0]}</div>${ecgSVG({dur:b[4], ps:b[2], qs:b[3], lab2:lb(b[3]), lo:-.8})}<div class="pd">${b[1]}</div></div>`).join(''); },
  oddech: () => { const iv = [920, 800, 700, 660, 720, 840, 960], ps = [40]; iv.forEach(d => ps.push(ps[ps.length-1] + d));
    const q = ps.map(p => p + 160), f = ms => (ms/1000).toFixed(2).replace('.', ',');
    return ecgSVG({dur:q[7] + 380, ps, qs:q.map(t => ({t})), hl:[[q[0], q[4], 'p1'], [q[4], q[7], 'p2']],
      br:[[q[0], q[4], 'wdech: R–R coraz krótsze', 'acc', 0], [q[4], q[7], 'wydech: R–R coraz dłuższe', 'b2', 0]].concat(iv.map((d, i) => [q[i], q[i+1], f(d), '', 1])),
      lab2:[[2900, 'ten sam P, ten sam PQ (0,16 s) w każdym pobudzeniu']], lo:-.4, aria:'Niemiarowość zatokowa oddechowa'}); },
  oddmech: () => { const x0 = 70, x1 = 570, per = 250, th = x => 2*Math.PI*(x - x0)/per - Math.PI/2;
    let br = '', hl = '', beats = '';
    for (let x = x0; x <= x1; x += 2) br += (x === x0 ? 'M' : 'L') + x + ' ' + (62 - 30*Math.sin(th(x))).toFixed(1);
    for (let k = 0; k < 2; k++){ const a = x0 + k*per; hl += `<rect x="${a}" y="18" width="${per/2}" height="176" class="hlr2"/>`; }
    let x = x0 + 6; while (x < x1){ beats += `<path d="M${x-6} 160h3l3 -26l3 34l3 -8h3" class="trc2"/>`; x += 36*(1 - .34*Math.cos(th(x))); }
    return `<svg viewBox="0 0 600 214" class="sch-d" role="img" aria-label="Oddech a rytm serca">${hl}
      <text x="8" y="66" class="sm" style="text-anchor:start">płuca</text><path d="${br}" class="arw"/>
      <text x="8" y="160" class="sm" style="text-anchor:start">serce</text><path d="M${x0} 162H${x1}" class="dv"/>${beats}
      <text x="${x0 + per/4}" y="14" class="sm ac" text-anchor="middle">wdech</text><text x="${x0 + per*3/4}" y="14" class="sm" text-anchor="middle">wydech</text>
      <text x="${x0 + per*5/4}" y="14" class="sm ac" text-anchor="middle">wdech</text><text x="${x0 + per*7/4}" y="14" class="sm" text-anchor="middle">wydech</text>
      <text x="300" y="112" class="sm" text-anchor="middle">wdech: nerw błędny ↓ (+ powrót żylny ↑) → węzeł SA szybciej → uderzenia gęściej</text>
      <text x="300" y="206" class="sm" text-anchor="middle">wydech: nerw błędny ↑ → węzeł SA wolniej → uderzenia rzadziej</text></svg>`; },
  porown: () => { const V = t => ({t, k:'wide', tw:{a:-.4, d:170, wl:50, wr:50}});
    const iv = [960, 840, 740, 800, 960, 1080], rp = [40]; iv.forEach(d => rp.push(rp[rp.length-1] + d));
    return [
    ['Niemiarowość ekstrasystoliczna', 'coś przychodzi <b>za wcześnie</b>; poza tym P i równe R–R', {dur:3700, ps:[40,840,1640,2440,3240], qs:[{t:200},{t:1000},V(1430),{t:2600},{t:3400}], br:[[1000,1430,'za wcześnie','acc'],[1430,2600,'pauza','b2']], lo:-.8}],
    ['Niemiarowość zatokowa oddechowa', 'R–R zmieniają się <b>płynnie</b>, P i PQ takie same', {dur:5600, ps:rp, qs:rp.map(p => ({t:p + 160})), br:iv.map((d, i) => [rp[i] + 160, rp[i+1] + 160, (d/1000).toFixed(2).replace('.', ',')]), lo:-.4}],
    ['Migotanie przedsionków', '<b>brak P</b>, fale f, każdy R–R inny', {dur:3700, ps:[], qs:[150,520,1110,1380,1950,2280,2750,3300].map(t => ({t})), f:1, t:{a:.22}, lo:-.4}],
    ['Blok SA II°', 'pauza bez P i bez QRS = <b>2 × P–P</b>', {dur:3700, ps:[40,840,2440,3240], qs:[{t:200},{t:1000},{t:2600},{t:3400}], br:[[40,840,'PP'],[840,2440,'2 × PP','acc']], lab2:[[1685,'brak P i QRS','acc']], lo:-.4}],
    ['Zatrzymanie zatokowe', 'pauza bez P, <b>nie</b> jest wielokrotnością P–P', {dur:3700, ps:[40,840,2990], qs:[{t:200},{t:1000},{t:3150}], br:[[40,840,'PP'],[840,2990,'≠ 2 × PP','acc']], lo:-.4}],
    ['Blok AV II° Mobitz I', '<b>P–P równe</b>, PQ narasta, P bez QRS', {dur:3500, ps:[20,720,1420,2120,2820], qs:[{t:220},{t:1000},{t:1780},{t:3020}], br:[[20,220,'0,20'],[720,1000,'0,28'],[1420,1780,'0,36','acc']], lab2:[[2165,'P bez QRS','acc']], lo:-.4}],
    ['Zablokowany SVES', 'przedwczesny <b>P′ w T</b>, pauza &lt; 2 × P–P', {dur:3500, ps:[40,840,{t:1240, a:.1},2140,2940], qs:[{t:200},{t:1000},{t:2300},{t:3100}], br:[[840,2140,'&lt; 2 × PP','b2']], lab2:[[1285,'P′ w T','acc']], lo:-.4}],
    ['Wędrujący rozrusznik', '<b>≥ 3 kształty P</b>, zmienny PQ', {dur:3800, ps:[{t:40},{t:870, a:.05},{t:1730, a:-.14},{t:2620, a:.05},{t:3460}], qs:[{t:205},{t:1010},{t:1848},{t:2760},{t:3625}], lab2:[[85,'P1'],[915,'P2'],[1775,'P3','acc'],[2665,'P2'],[3505,'P1']], lo:-.4}]
    ].map(b => `<div class="blk"><div class="pt">${b[0]}</div>${ecgSVG(b[2])}<div class="pd">${b[1]}</div></div>`).join(''); }
};
function drawSchematics(root){
  $$('[data-sch]', root).forEach(el => { if (el.dataset.done) return; const f = SCH[el.dataset.sch]; if (!f) return; el.dataset.done = 1; el.insertAdjacentHTML('afterbegin', f()); });
}
