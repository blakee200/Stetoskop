/* Stetoskop – plan zajęć: daty, rozwijanie grup z harmonogramu i filtrowanie „moich” zajęć.
   Używany przez kalendarz i stronę główną. Wymaga konto.js (grupy są w stk:plan:grupy, zapis na koncie). */
(function () {
'use strict';
const DNI = ['poniedziałek', 'wtorek', 'środa', 'czwartek', 'piątek', 'sobota', 'niedziela'];
const MIES = ['stycznia', 'lutego', 'marca', 'kwietnia', 'maja', 'czerwca', 'lipca', 'sierpnia', 'września', 'października', 'listopada', 'grudnia'];
const ROM = { i: 1, v: 5, x: 10, l: 50 };

/* ---------- daty (lokalnie, bez UTC) ---------- */
function ymd(d) { return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); }
function parse(s) { const [y, m, d] = s.split('-').map(Number); return new Date(y, m - 1, d); }
function addDays(d, n) { const x = new Date(d); x.setDate(x.getDate() + n); return x; }
function monday(d) { const x = new Date(d.getFullYear(), d.getMonth(), d.getDate()); return addDays(x, -((x.getDay() + 6) % 7)); }
function daysUntil(s) { const t = new Date(); const a = new Date(t.getFullYear(), t.getMonth(), t.getDate()); return Math.round((parse(s) - a) / 864e5); }
const fmt = d => d.getDate() + ' ' + MIES[d.getMonth()];

/* ---------- przerwy i dni wolne ----------
   Zarządzenie Rektora PUM nr 54/2026 (organizacja roku 2026/2027), § 2, 4 i 5. Harmonogram podaje tylko zakresy
   dat zajęć i nie pomija przerw, więc te dni odejmujemy przy rozwijaniu wierszy. Daty włącznie („do” to ostatni wolny dzień).
   Co roku dopisz nowe wpisy z zarządzenia na kolejny rok akademicki. */
const WOLNE_ZRODLO = { nazwa: 'zarządzenie Rektora PUM nr 54/2026', url: 'https://www.pum.edu.pl/uploads/members/boz_har/26-54_Zarz%C4%85dzenie_w_sprawie_podzia%C5%82u_roku_akademickiego_2026-2027.pdf' };
const WOLNE = [
  { od: '2026-10-01', do: '2026-10-01', n: 'Dzień rektorski' },
  { od: '2026-11-02', do: '2026-11-02', n: 'Dzień rektorski' },
  { od: '2026-12-23', do: '2027-01-07', n: 'Przerwa świąteczna' },
  { od: '2027-01-08', do: '2027-01-08', n: 'Dzień rektorski' },
  { od: '2027-02-15', do: '2027-02-21', n: 'Przerwa semestralna' },
  { od: '2027-03-26', do: '2027-03-30', n: 'Przerwa świąteczna' },
  { od: '2027-05-04', do: '2027-05-04', n: 'Dzień rektorski' },
  { od: '2027-05-21', do: '2027-05-21', n: 'Dzień rektorski (Juwenalia)' },
  { od: '2027-05-28', do: '2027-05-28', n: 'Dzień rektorski' },
  { od: '2027-06-28', do: '2027-09-30', n: 'Praktyki i wakacje' },
];
const wolne = ds => WOLNE.find(w => w.od <= ds && ds <= w.do) || null;
const zakres = w => w.od === w.do ? fmt(parse(w.od)) : fmt(parse(w.od)) + ' – ' + fmt(parse(w.do));

/* ---------- grupy: „kl7-kl12”, „fk1,2,3”, „III.,V.”, „XVIII.-XIX.” -> zbiór tokenów ---------- */
function roman(s) { let n = 0; for (let i = 0; i < s.length; i++) { const v = ROM[s[i]], w = ROM[s[i + 1]] || 0; n += v < w ? -v : v; } return n; }
function tok(s, pfx) {
  s = s.trim().toLowerCase(); if (!s) return null;
  let m = s.match(/^([ivxl]+)(\.?)$/);
  if (m && (m[2] || pfx === 'r')) return { p: 'r', n: roman(m[1]) };
  m = s.match(/^([a-z]*)(\d+)$/); if (!m) return null;
  return { p: m[1] || pfx || '', n: +m[2] };
}
function tokens(spec) {
  const out = new Set(); let pfx = null;
  for (const part of String(spec).split(',')) {
    const [a, b] = part.split('-');
    const ta = tok(a, pfx); if (!ta) continue; pfx = ta.p;
    const tb = b !== undefined ? tok(b, ta.p) : ta; if (!tb) continue;
    for (let n = ta.n; n <= tb.n; n++) out.add(ta.p + n);
  }
  return out;
}
const label = t => t[0] === 'r' && /^r\d+$/.test(t) ? toRoman(+t.slice(1)) + '.' : t.replace(/^([a-z]+)/, m => m === 's' || m === 'm' ? m.toUpperCase() : m);
function toRoman(n) { const v = [[10, 'X'], [9, 'IX'], [5, 'V'], [4, 'IV'], [1, 'I']]; let s = ''; for (const [a, r] of v) while (n >= a) { s += r; n -= a; } return s; }
const isFk = g => /^fk/i.test(g.trim());


function mine(z, my, fak) {
  if (z.t === 'W') return true;
  if (isFk(z.g)) { const f = fak[z.p]; if (!f) return false; const ft = tokens(f); for (const t of tokens(z.g)) if (ft.has(t)) return true; return false; }
  for (const t of tokens(z.g)) if (my.has(t)) return true;
  return false;
}

function occurrences(z, from, to) { // daty zajęć z wiersza w zakresie [from, to], bez dni wolnych
  const out = []; let d = parse(z.dOd); const end = parse(z.dDo);
  while (d <= end) { if (d >= from && d <= to && !wolne(ymd(d))) out.push(ymd(d)); d = addDays(d, 7); }
  return out;
}
function place(k) { if (!PLAN || !PLAN.miejsca || !k) return null; if (PLAN.miejsca[k]) return PLAN.miejsca[k]; const l = k.toLowerCase(); for (const x in PLAN.miejsca) if (x.toLowerCase() === l) return PLAN.miejsca[x]; return null; }
function place(plan, k) {
  if (!plan || !plan.miejsca || !k) return null;
  if (plan.miejsca[k]) return plan.miejsca[k];
  const l = k.toLowerCase(); for (const x in plan.miejsca) if (x.toLowerCase() === l) return plan.miejsca[x];
  return null;
}
function grupy() { return window.Stetoskop.getJSON('plan', 'grupy', { grupy: [], fak: {} }); }
function myTokens() { const s = new Set(); for (const g of grupy().grupy || []) for (const t of tokens(g)) s.add(t); return s; }
/* moje zajęcia w zakresie dat: [{...wiersz, data, kind}] posortowane */
function myClasses(plan, from, to) {
  const out = []; if (!plan) return out;
  const my = myTokens(), fak = grupy().fak || {};
  for (const z of plan.zajecia) if (mine(z, my, fak)) for (const d of occurrences(z, from, to)) out.push({ ...z, data: d, kind: isFk(z.g) ? 'F' : z.t });
  return out.sort((a, b) => (a.data + a.od).localeCompare(b.data + b.od));
}
let cache = null;
function load() { return cache || (cache = fetch('/kalendarz/plan.json').then(r => { if (!r.ok) throw new Error(r.status); return r.json(); })); }
window.StkPlan = { DNI, MIES, ymd, parse, addDays, monday, daysUntil, fmt, WOLNE, WOLNE_ZRODLO, wolne, zakres, tokens, label, toRoman, isFk, mine, occurrences, place, grupy, myTokens, myClasses, load };
})();
