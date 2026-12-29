/* Stetoskop – wspólne konto i zapis postępu (hub, kalendarz, oceny, przedmioty).
   Klucze localStorage:
     pato-token, pato-user, pato-guest     konto (nazwy z pierwszej wersji, wspólne dla całej domeny)
     patq_*, pato-mode                     patomorfologia (quiz, tryb notatek) – bez zmian
     stk:<obszar>:<nazwa>                  nowe dane, np. stk:hub:kalendarz, stk:hub:oceny
   Wszystko powyżej (poza kontem) jest zapisywane na koncie jednym jsonb przez RPC app_save/app_load.
   UWAGA: każda strona, która zapisuje na konto, musi synchronizować te same klucze (patrz SYNCED
   w zrodla/patomorfologia/template.html), inaczej nadpisze dane innych stron. */
(function () {
  'use strict';
  const SB = 'https://xwbkflfzknqruccfvozm.supabase.co/rest/v1/rpc/';
  const KEY = 'sb_publishable_qWmWbt5qHpUQDul3pSaUhQ_EvM8_RKf';
  const PFX = 'stk:';
  /* Klucze konta są te same co w starszej wersji strony, żeby nikogo nie wylogować. */
  const ACC = { token: 'pato-token', user: 'pato-user', guest: 'pato-guest' };

  const LS = {
    get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set(k, v) { try { localStorage.setItem(k, v); } catch (e) {} },
    del(k) { try { localStorage.removeItem(k); } catch (e) {} },
    keys() { try { return Object.keys(localStorage); } catch (e) { return []; } }
  };
  /* synchronizowane z kontem: stare klucze patomorfologii + wszystko nowe pod „stk:” */
  const synced = k => k.startsWith(PFX) || k.startsWith('patq_') || k === 'pato-mode';

  /* Klucze scalane wpis po wpisie: {id: {…, z: czas zmiany}}, wygrywa nowszy wpis (planer, shared/planer.js).
     Reszta kluczy jest podmieniana w całości, więc tu trafiają dane zmieniane na zmianę z telefonu i komputera. */
  const LACZONE = ['stk:plan:zadania'];
  /* Klucze, które na konto wysyła ktoś inny (dodatek do Anki, zrodla/anki/): strona je pobiera i czyta, ale nigdy nie zapisuje,
     więc stara karta nie cofnie nowszego stanu. */
  const ODCZYT = ['anki:stan'];
  function odbierz(d) { let nowe = false; for (const k of ODCZYT) { const v = d[k]; if (typeof v !== 'string') LS.del(k); else if (v !== LS.get(k)) { LS.set(k, v); nowe = true; } } return nowe; }
  let zmienione = false; // klucz z LACZONE zmieniony na tej stronie i jeszcze niezapisany na koncie
  function scal(zdalne, lokalne) {
    let r = {}, l = {};
    try { r = JSON.parse(zdalne || '{}') || {}; } catch (e) {}
    try { l = JSON.parse(lokalne || '{}') || {}; } catch (e) {}
    let nowe = false;
    for (const id in l) if (!r[id] || (l[id].z || 0) > (r[id].z || 0)) { r[id] = l[id]; nowe = true; }
    return { tekst: JSON.stringify(r), nowe }; // nowe = lokalnie jest coś, czego konto nie ma
  }

  async function rpc(fn, body) {
    const r = await fetch(SB + fn, { method: 'POST', headers: { 'apikey': KEY, 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
    const j = await r.json().catch(() => null);
    if (!r.ok) throw new Error((j && (j.message || j.hint)) || 'Błąd serwera (' + r.status + ')');
    return j;
  }
  const isSessionError = e => /Sesja/.test(e && e.message || '');
  const niceError = e => (e && e.message === 'Failed to fetch') ? 'Brak połączenia z serwerem.' : (e && e.message || 'Błąd');

  function snapshot() { const d = {}; for (const k of LS.keys()) if (synced(k)) d[k] = LS.get(k); return d; }
  /* true, gdy po scaleniu lokalnie zostało coś, czego nie ma na koncie (np. odhaczone bez internetu) */
  function apply(d) {
    d = { ...d }; let nowe = false;
    for (const k of LACZONE) { const l = LS.get(k); if (l) { const s = scal(d[k], l); d[k] = s.tekst; nowe = nowe || s.nowe; } }
    for (const k of LS.keys()) if (synced(k)) LS.del(k);
    for (const k in d) if (synced(k)) LS.set(k, d[k]);
    odbierz(d);
    repaint();
    return nowe;
  }
  function clearData() { for (const k of LS.keys()) if (synced(k)) LS.del(k); odbierz({}); repaint(); }
  /* motyw, rozmiar tekstu i paleta z konta (shared/motyw.js) */
  function repaint() { const m = window.StkMotyw; if (m) { m.paint(); m.paintLook(); } document.dispatchEvent(new CustomEvent('stk-wyglad')); }

  const listeners = [];
  const emit = ev => { for (const f of listeners) { try { f(ev); } catch (e) {} } };

  let token = LS.get(ACC.token), user = LS.get(ACC.user), timer = null, dirty = false;

  /* Przed zapisem dociąga z konta klucze, których ta karta nie ma (np. zapisane w innej karcie albo
     przez admina), żeby zapis całego jsonb ich nie skasował. */
  async function merged() {
    const local = snapshot(); let added = false;
    try {
      const d = await rpc('app_load', { p_token: token }); const r = d && d.data || {};
      for (const k in r) if (synced(k) && !(k in local)) { local[k] = r[k]; LS.set(k, r[k]); added = true; }
      if (odbierz(r)) added = true;
      for (const k of LACZONE) if (r[k]) {
        const teraz = LS.get(k), s = scal(r[k], teraz); // teraz, a nie local: w trakcie pobierania można było coś odhaczyć
        local[k] = s.tekst; if (s.tekst !== teraz) { LS.set(k, s.tekst); added = true; }
      }
    } catch (e) { if (isSessionError(e)) throw e; }
    return { data: local, added };
  }
  async function save() {
    if (!token) return;
    clearTimeout(timer); dirty = false;
    const bylo = zmienione; zmienione = false;
    emit({ type: 'sync', state: 'saving' });
    try {
      const r = await merged();
      await rpc('app_save', { p_token: token, p_data: r.data });
      emit({ type: 'sync', state: 'ok', synced: r.added });
    }
    catch (e) { zmienione = zmienione || bylo; emit({ type: 'sync', state: 'err' }); if (isSessionError(e)) logout(true); }
  }
  function scheduleSave() {
    if (!token) return;
    dirty = true; clearTimeout(timer);
    emit({ type: 'sync', state: 'pending' });
    timer = setTimeout(save, 1500);
  }
  /* pobierz postęp z konta; true, jeśli coś podmieniono lokalnie */
  async function pull() {
    if (!token) return false;
    try {
      const d = await rpc('app_load', { p_token: token });
      const remote = d && d.data || {};
      const had = Object.keys(remote).length > 0;
      const nowe = had && apply(remote);
      emit({ type: 'sync', state: 'ok', synced: true });
      if (nowe) { zmienione = true; scheduleSave(); }
      return had;
    } catch (e) {
      if (isSessionError(e)) { logout(true); } else emit({ type: 'sync', state: 'offline' });
      throw e;
    }
  }
  async function login(username, password, isNew) {
    const r = await rpc(isNew ? 'app_register' : 'app_login', { p_username: username.trim().toLowerCase(), p_password: password });
    token = r.token; user = r.username;
    LS.set(ACC.token, token); LS.set(ACC.user, user); LS.del(ACC.guest);
    if (isNew) { await rpc('app_save', { p_token: token, p_data: snapshot() }).catch(() => {}); }
    else {
      const d = await rpc('app_load', { p_token: token });
      const remote = d && d.data || {};
      if (Object.keys(remote).length) { if (apply(remote)) { zmienione = true; scheduleSave(); } }
      else await rpc('app_save', { p_token: token, p_data: snapshot() }).catch(() => {});
    }
    emit({ type: 'auth', loggedIn: true });
    emit({ type: 'sync', state: 'ok', synced: true });
    return user;
  }
  async function logout(expired) {
    if (token && !expired) { clearTimeout(timer); await save(); rpc('app_logout', { p_token: token }).catch(() => {}); }
    clearTimeout(timer); dirty = false;
    token = null; user = null; LS.del(ACC.token); LS.del(ACC.user); clearData();
    emit({ type: 'auth', loggedIn: false, expired: !!expired });
  }

  /* quiz w iframe (ta sama domena) prosi o zapis po każdej odpowiedzi */
  window.addEventListener('message', e => {
    if (e.origin !== location.origin || !e.data) return;
    if (e.data.t === 'stk-save' || e.data.t === 'pato-save') scheduleSave();
  });
  /* zamknięcie karty: dośpij zaległy zapis */
  window.addEventListener('pagehide', () => {
    if (!token || !dirty) return;
    clearTimeout(timer); dirty = false;
    const dane = snapshot(); if (!zmienione) for (const k of LACZONE) delete dane[k]; // bez scalania, więc nie nadpisuj zmian z innego urządzenia
    try { fetch(SB + 'app_save', { method: 'POST', keepalive: true, headers: { 'apikey': KEY, 'Content-Type': 'application/json' }, body: JSON.stringify({ p_token: token, p_data: dane }) }); } catch (e) {}
  });

  const subjectFromPath = () => (location.pathname.split('/').filter(Boolean)[0] || '');

  window.Stetoskop = {
    get token() { return token; },
    get user() { return user; },
    get dirty() { return dirty; },
    get guest() { return !!LS.get(ACC.guest); },
    setGuest() { LS.set(ACC.guest, '1'); },
    subject: subjectFromPath(),
    key: (subject, name) => PFX + subject + ':' + name,
    get(subject, name) { return LS.get(PFX + subject + ':' + name); },
    set(subject, name, value) { const k = PFX + subject + ':' + name; LS.set(k, value); if (LACZONE.includes(k)) zmienione = true; scheduleSave(); },
    odczyt: k => ODCZYT.includes(k) ? LS.get(k) : null,
    getJSON(subject, name, def) { try { const v = LS.get(PFX + subject + ':' + name); return v ? JSON.parse(v) : def; } catch (e) { return def; } },
    login, logout, pull, save, scheduleSave, snapshot,
    on(f) { listeners.push(f); },
    niceError, isSessionError
  };
})();
