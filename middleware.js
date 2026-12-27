/* Slajdy z prezentacji (/slajdy/pliki/…) tylko dla zalogowanych: to materiały prowadzących, a strona jest publiczna.
   Token konta przychodzi w ciasteczku stk_slajdy (ustawia je slajdy/slajdy.js) i jest sprawdzany w Supabase (app_me);
   dobry wynik pamiętamy 10 minut, żeby nie pytać bazy o każdy obraz. Reszta strony tędy nie przechodzi (matcher). */
export const config = { matcher: '/slajdy/pliki/:path*' };

const APP_ME = 'https://xwbkflfzknqruccfvozm.supabase.co/rest/v1/rpc/app_me';
const KEY = 'sb_publishable_qWmWbt5qHpUQDul3pSaUhQ_EvM8_RKf'; // klucz publiczny, ten sam co w shared/konto.js
const WAZNE = 10 * 60 * 1000;
const sesje = new Map(); // token -> do kiedy uznajemy go za sprawdzony

const odmowa = (status, tekst) => new Response(tekst, { status, headers: { 'Content-Type': 'text/plain; charset=utf-8', 'Cache-Control': 'no-store' } });

function token(request) {
  const m = /(?:^|;\s*)stk_slajdy=([^;]+)/.exec(request.headers.get('cookie') || '');
  try { return m ? decodeURIComponent(m[1]) : ''; } catch (e) { return ''; }
}

export default async function middleware(request) {
  const t = token(request);
  if (!/^[\w-]{16,200}$/.test(t)) return odmowa(401, 'Zaloguj się, żeby zobaczyć slajdy.');
  if (!(sesje.get(t) > Date.now())) {
    let r, dane;
    try {
      r = await fetch(APP_ME, { method: 'POST', headers: { apikey: KEY, 'Content-Type': 'application/json' }, body: JSON.stringify({ p_token: t }) });
      dane = await r.json();
    } catch (e) { return odmowa(503, 'Nie udało się sprawdzić sesji.'); }
    if (!r.ok || !dane || !dane.username) {
      const wygasla = /Sesja/.test((dane && dane.message) || '');
      return odmowa(wygasla ? 401 : 503, wygasla ? 'Sesja wygasła.' : 'Nie udało się sprawdzić sesji.');
    }
    if (sesje.size > 1000) sesje.clear();
    sesje.set(t, Date.now() + WAZNE);
  }
  return new Response(null, { headers: { 'x-middleware-next': '1' } }); // to samo co next() z @vercel/functions
}
