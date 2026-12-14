/* Stetoskop – poprawki treści od administratora (notatki i klucz odpowiedzi w quizie).
   Poprawki leżą w Supabase (tabela app_content) i są nakładane na statyczne pliki przy
   każdym wczytaniu strony, więc widzi je każdy (konto, gość) bez przebudowy strony.
     app_content_get(p_subject)                     – publiczne: lista poprawek przedmiotu
     app_me(p_token)                                – {username, admin}
     app_content_set(p_token, subject, kind, item, data|null)  – tylko admin; null = przywróć oryginał
     app_content_history(p_token, subject)          – tylko admin: dziennik zmian
   Notatki: klucz bloku = "<id main>:<hash tagu i tekstu oryginału>:<nr powtórzenia>". Jeśli po
   przebudowie notatki tekst bloku się zmieni, poprawka po prostu przestaje się nakładać
   (panel „Poprawki” pokazuje ją wtedy jako nieaktywną).
   Quiz: klucz = id pytania; poprawka nakłada się tylko, jeśli treść pytania w data.json nadal
   jest taka sama jak w chwili poprawiania (pole src).
   Konto czytane tylko z localStorage (pato-token) – ten plik niczego tam nie zapisuje. */
(function () {
  'use strict';
  if (window.StkTresc) return;
  const SB = 'https://xwbkflfzknqruccfvozm.supabase.co/rest/v1/rpc/';
  const KEY = 'sb_publishable_qWmWbt5qHpUQDul3pSaUhQ_EvM8_RKf';
  /* Przedmiot (klucz poprawek w app_content): <meta name="stk-subject"> albo ze ścieżki:
     /<przedmiot>/kolokwium-N/… -> "<przedmiot>-kN", /<przedmiot>/… -> "<przedmiot>".
     Patomorfologia, kolokwium 2 ma meta "patomorfologia" (poprawki sprzed podziału na kolokwia). */
  const subject = (() => {
    const m = document.querySelector('meta[name="stk-subject"]');
    const seg = location.pathname.split('/').filter(Boolean);
    const k = /^kolokwium-(\d+)$/.exec(seg[1] || '');
    const s = m && m.content || (seg[0] ? seg[0] + (k ? '-k' + k[1] : '') : 'hub');
    return s.toLowerCase().replace(/[^a-z0-9_-]/g, '');
  })();
  const token = () => { try { return localStorage.getItem('pato-token'); } catch (e) { return null; } };

  async function rpc(fn, body) {
    const r = await fetch(SB + fn, { method: 'POST', headers: { 'apikey': KEY, 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
    const j = await r.json().catch(() => null);
    if (!r.ok) throw new Error((j && (j.message || j.hint)) || 'Błąd serwera (' + r.status + ')');
    return j;
  }

  let listP = null, meP = null, meTok;
  const list = () => listP || (listP = rpc('app_content_get', { p_subject: subject }).catch(() => []).then(a => Array.isArray(a) ? a : []));
  function me() {
    const t = token();
    if (t !== meTok) { meTok = t; meP = t ? rpc('app_me', { p_token: t }).catch(() => null) : Promise.resolve(null); }
    return meP;
  }
  const isAdmin = () => me().then(m => !!(m && m.admin));
  function set(kind, item, data) {
    const t = token(); if (!t) return Promise.reject(new Error('Zaloguj się.'));
    return rpc('app_content_set', { p_token: t, p_subject: subject, p_kind: kind, p_item: String(item), p_data: data == null ? null : data });
  }
  /* Tryb admina: przyciski edycji widać dopiero po jego włączeniu. Stan tylko w tej przeglądarce
     (klucz bez prefiksu „stk:”, więc nie idzie na konto); iframe quizu dostaje zmianę przez zdarzenie storage. */
  const MODE = 'stk-admin-tryb';
  const adminMode = () => { try { return localStorage.getItem(MODE) === '1'; } catch (e) { return false; } };
  const modeCbs = [];
  function setAdminMode(v) { try { if (v) localStorage.setItem(MODE, '1'); else localStorage.removeItem(MODE); } catch (e) {} for (const f of modeCbs) f(!!v); }
  function onModeChange(f) { modeCbs.push(f); }
  window.addEventListener('storage', e => { if (e.key === MODE) for (const f of modeCbs) f(adminMode()); });
  // pigułka „Tryb admina” – w #stk-admin-slot, jeśli strona go ma, inaczej pływająca w rogu
  function modeToggle() {
    css();
    const b = document.createElement('button'); b.type = 'button'; b.className = 'stk-btn stk-mode';
    const upd = () => { const on = adminMode(); b.textContent = on ? '● Tryb admina' : '○ Tryb admina'; b.setAttribute('aria-pressed', on); b.title = on ? 'Wyłącz tryb admina' : 'Włącz tryb admina (edycja treści)'; };
    b.onclick = () => setAdminMode(!adminMode()); onModeChange(upd); upd();
    return b;
  }
  const history = () => rpc('app_content_history', { p_token: token(), p_subject: subject });

  /* --- bezpieczny HTML: tylko znaczniki i atrybuty używane w notatkach --- */
  const OK_TAGS = new Set('a b strong i em u s sub sup br small mark span p div ul ol li table thead tbody tr th td h1 h2 h3 h4 h5 figure figcaption img blockquote code section details summary time'.split(' '));
  const DROP_ALL = new Set(['SCRIPT', 'STYLE', 'IFRAME', 'OBJECT', 'EMBED', 'TEMPLATE', 'svg', 'SVG', 'MATH', 'FORM', 'INPUT', 'BUTTON', 'TEXTAREA', 'SELECT', 'LINK', 'META']);
  function sanitize(html) {
    const tpl = document.createElement('template'); tpl.innerHTML = String(html == null ? '' : html);
    (function walk(node) {
      for (const el of [...node.children]) {
        const tag = el.tagName.toLowerCase();
        if (DROP_ALL.has(el.tagName)) { el.remove(); continue; }
        walk(el);
        if (!OK_TAGS.has(tag)) { el.replaceWith(...el.childNodes); continue; }
        for (const a of [...el.attributes]) {
          const n = a.name.toLowerCase(), v = a.value.trim();
          const keep = n === 'class' || n === 'id' || n === 'colspan' || n === 'rowspan' || n === 'alt' || n === 'title' || n === 'open' || n === 'datetime'
            || (n === 'href' && tag === 'a' && /^(https?:|#|mailto:)/i.test(v))
            || (n === 'src' && tag === 'img' && /^(img\/|https:)/i.test(v))
            || ((n === 'target' || n === 'rel') && tag === 'a') || (n === 'loading' && tag === 'img');
          if (!keep) el.removeAttribute(a.name);
        }
        if (tag === 'a' && el.getAttribute('target')) el.setAttribute('rel', 'noopener');
      }
    })(tpl.content);
    return tpl.innerHTML;
  }

  function hash(s) { let h = 0x811c9dc5; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193); } return (h >>> 0).toString(36) + s.length.toString(36); }
  const norm = s => (s || '').replace(/\s+/g, ' ').trim();

  /* --- wspólne style (działają w notatkach i w quizie, jasny i ciemny motyw) --- */
  function css() {
    if (document.getElementById('stk-tresc-css')) return;
    const s = document.createElement('style'); s.id = 'stk-tresc-css';
    s.textContent = `
.stk-ed-on [data-stk-k]:not([contenteditable]){cursor:text}
.stk-ed-on [data-stk-k]:not([contenteditable]):hover{outline:2px dashed light-dark(#9a6450,#cfa28e);outline-offset:2px}
[data-stk-k][contenteditable]{outline:2px solid light-dark(#3f5566,#a7b9c7);outline-offset:3px;background:light-dark(#fffdf6,#26292d);border-radius:4px}
.stk-ed-on .stk-edited{box-shadow:inset 3px 0 0 light-dark(#4f7a63,#9cc2ab)}
.stk-fab{position:fixed;right:max(12px,env(safe-area-inset-right));bottom:max(12px,env(safe-area-inset-bottom));z-index:9000;display:flex;gap:8px;flex-wrap:wrap;justify-content:end}
.stk-btn{font:600 15px/1.2 "Atkinson Hyperlegible",system-ui,sans-serif;border:1.5px solid light-dark(#e1ded8,#32353a);background:light-dark(#fff,#222428);color:light-dark(#2b2d31,#e2e2de);border-radius:10px;padding:10px 14px;min-height:44px;cursor:pointer;box-shadow:0 2px 10px rgba(0,0,0,.12)}
.stk-btn.pri{background:light-dark(#3f5566,#a7b9c7);border-color:light-dark(#3f5566,#a7b9c7);color:light-dark(#fff,#191b1e)}
.stk-fab a.stk-btn,#stk-admin-slot a.stk-btn{text-decoration:none;display:inline-flex;align-items:center;justify-content:center}
.stk-btn.stk-mode{font-size:13px;min-height:36px;padding:6px 12px;opacity:.85}
.stk-btn.stk-mode[aria-pressed=true]{opacity:1;border-color:light-dark(#9a6450,#cfa28e);color:light-dark(#9a6450,#cfa28e)}
#stk-admin-slot .stk-btn{box-shadow:none;width:100%}
.stk-btn.warn{color:light-dark(#9a6450,#cfa28e)}
.stk-btn:disabled{opacity:.5;cursor:default}
.stk-bar{position:fixed;left:50%;transform:translateX(-50%);bottom:max(12px,env(safe-area-inset-bottom));z-index:9001;display:flex;flex-wrap:wrap;gap:6px;align-items:center;justify-content:center;background:light-dark(#efede8,#1f2124);border:1px solid light-dark(#e1ded8,#32353a);border-radius:14px;padding:8px;box-shadow:0 4px 20px rgba(0,0,0,.18);width:max-content;max-width:calc(100vw - 16px)}
.stk-bar .stk-btn{box-shadow:none;padding:8px 12px}
.stk-bar .stk-msg{font:14px "Atkinson Hyperlegible",system-ui,sans-serif;color:light-dark(#686c73,#a0a5ab);padding:0 4px}
.stk-panel{position:fixed;inset:auto 8px 70px auto;z-index:9002;width:min(440px,calc(100vw - 16px));max-height:min(70vh,620px);overflow:auto;background:light-dark(#fff,#222428);color:light-dark(#2b2d31,#e2e2de);border:1px solid light-dark(#e1ded8,#32353a);border-radius:16px;padding:16px;box-shadow:0 8px 30px rgba(0,0,0,.2);font:15px/1.5 "Atkinson Hyperlegible",system-ui,sans-serif}
.stk-panel h3{font:600 18px "Source Serif 4",Georgia,serif;margin:0 0 8px}
.stk-panel .it{border-top:1px solid light-dark(#e1ded8,#32353a);padding:10px 0;display:grid;gap:6px}
.stk-panel .it small{color:light-dark(#686c73,#a0a5ab)}
.stk-panel .it .tx{overflow-wrap:anywhere}
.stk-panel .row{display:flex;gap:6px;flex-wrap:wrap}
.stk-q{display:grid;gap:10px;margin-top:16px;border-top:1px solid light-dark(#e1ded8,#32353a);padding-top:16px}
.stk-q label{display:grid;gap:4px;font-size:14px;color:light-dark(#686c73,#a0a5ab)}
.stk-q textarea{font:16px/1.45 "Atkinson Hyperlegible",system-ui,sans-serif;color:light-dark(#2b2d31,#e2e2de);background:light-dark(#f7f6f3,#191b1e);border:1.5px solid light-dark(#e1ded8,#32353a);border-radius:10px;padding:8px 10px;width:100%;resize:vertical}
.stk-q .opt{display:grid;grid-template-columns:auto minmax(0,1fr);gap:8px;align-items:start}
.stk-q .opt input{width:22px;height:22px;margin-top:8px;accent-color:light-dark(#4f7a63,#9cc2ab)}
.stk-q .row{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.stk-q .err{color:light-dark(#9a6450,#cfa28e);font-size:14px}
.stk-tag{border-radius:999px;padding:3px 10px;font-size:13px;font-weight:600;background:light-dark(#e9f0eb,#1f2a24);color:light-dark(#4f7a63,#9cc2ab)}
@media (max-width:600px){.stk-bar{left:8px;right:8px;transform:none;width:auto}.stk-panel{inset:auto 8px 64px 8px;width:auto}}`;
    document.head.appendChild(s);
  }
  const h = (tag, attrs, ...kids) => { const e = document.createElement(tag); for (const k in attrs || {}) { if (k === 'on') for (const ev in attrs.on) e.addEventListener(ev, attrs.on[ev]); else if (k in e && k !== 'list') e[k] = attrs[k]; else e.setAttribute(k, attrs[k]); } for (const c of kids) if (c != null) e.append(c); return e; };
  const when = s => { try { return new Date(s).toLocaleString('pl-PL', { dateStyle: 'short', timeStyle: 'short' }); } catch (e) { return ''; } };

  /* ================= DOK ADMINA =================
     Dla konta admina: pigułka „Tryb admina” (w #stk-admin-slot, jeśli strona go ma, inaczej w rogu),
     a po włączeniu trybu – link do panelu i narzędzia danej strony (dock.tools). Tylko w oknie głównym. */
  const dock = { fab: null, tools: null, link: null, pill: null, admin: false };
  const dockCbs = [];
  function onDock(f) { dockCbs.push(f); if (dock.admin) f(true); }
  function paintDock() { if (!dock.fab) return; const v = adminMode(); dock.tools.style.display = v ? 'contents' : 'none'; dock.link.style.display = (!v || location.pathname.startsWith('/admin')) ? 'none' : ''; }
  function buildDock() {
    css();
    dock.tools = h('div', { style: 'display:contents' });
    dock.link = h('a', { className: 'stk-btn', href: '/admin/', textContent: 'Panel admina' });
    dock.pill = modeToggle();
    dock.fab = h('div', { className: 'stk-fab' }, dock.tools);
    const slot = document.getElementById('stk-admin-slot');
    if (slot) slot.append(dock.link, dock.pill); else dock.fab.append(dock.link, dock.pill);
    document.body.appendChild(dock.fab); paintDock();
  }
  async function dockCheck() {
    const a = await isAdmin();
    if (a && !dock.fab) buildDock();
    if (!a && dock.fab) { dock.fab.remove(); dock.link.remove(); dock.pill.remove(); dock.fab = null; }
    if (a !== dock.admin) { dock.admin = a; for (const f of dockCbs) f(a); }
  }
  onModeChange(paintDock);

  /* anonimowy licznik odwiedzin (dzień, ścieżka, losowy identyfikator przeglądarki) */
  function hit() {
    if (!/^https?:$/.test(location.protocol) || /^(localhost|127\.)/.test(location.hostname)) return;
    let vid = null;
    try { vid = localStorage.getItem('stk-vid'); if (!vid) { vid = (crypto.randomUUID ? crypto.randomUUID() : String(Math.random())).replace(/[^a-z0-9]/g, '').slice(0, 24); localStorage.setItem('stk-vid', vid); } } catch (e) {}
    rpc('app_hit', { p_path: location.pathname, p_vid: vid }).catch(() => {});
  }
  if (window.parent === window) {
    const go = () => { dockCheck(); let last = token(); setInterval(() => { const t = token(); if (t !== last) { last = t; dockCheck(); } }, 2000); };
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go); else go();
    hit();
  }

  /* ================= NOTATKI ================= */
  const CAND = 'p,li,td,th,h1,h2,h3,h4,h5,figcaption,summary,dt,dd,blockquote,div,small';
  function initNotes(mainIds) {
    const mains = mainIds.map(id => document.getElementById(id)).filter(Boolean);
    if (!mains.length) return;
    const keyOf = new Map(), byKey = new Map(); let indexed = false;
    function index() {
      if (indexed) return; indexed = true;
      for (const m of mains) {
        const seen = {};
        for (const el of m.querySelectorAll(CAND)) {
          const t = norm(el.textContent); if (!t) continue;
          if (el.matches('div') && el.querySelector(CAND)) {
            // div tylko wtedy, gdy ma własny tekst (np. łańcuch pigułek, ramka bez akapitów)
            if (![...el.childNodes].some(n => n.nodeType === 3 && n.nodeValue.trim()) && !el.querySelector(':scope > span, :scope > b, :scope > i, :scope > strong')) continue;
          }
          const base = m.id + ':' + hash(el.tagName + '|' + t);
          const n = seen[base] = (seen[base] || 0) + 1;
          const k = base + ':' + n;
          keyOf.set(el, k); byKey.set(k, el);
        }
      }
    }
    const orig = new Map();   // klucz -> oryginalny HTML (żeby dało się cofnąć bez przeładowania)
    let edits = [];
    function applyOne(e) {
      const el = byKey.get(e.item); if (!el || !e.data || typeof e.data.h !== 'string') return false;
      if (!orig.has(e.item)) orig.set(e.item, el.innerHTML);
      el.innerHTML = sanitize(e.data.h); el.classList.add('stk-edited'); return true;
    }
    list().then(a => {
      edits = a.filter(e => e.kind === 'note');
      if (edits.length) { index(); for (const e of edits) e.applied = applyOne(e); }
    });

    /* --- tryb edycji (tylko admin) --- */
    let on = false, cur = null, bar, panel, edBtn;
    // przyciski notatek siedzą w doku admina (widoczne tylko przy włączonym trybie admina)
    let mine = null;
    onDock(a => {
      if (a && !mine) {
        mine = [h('button', { className: 'stk-btn', type: 'button', textContent: 'Poprawki', on: { click: togglePanel } }),
          edBtn = h('button', { className: 'stk-btn pri', type: 'button', textContent: '✎ Edytuj notatki', on: { click: toggle } })];
        dock.tools.append(...mine);
      } else if (!a && mine) { if (on) toggle(); if (panel) togglePanel(); mine.forEach(x => x.remove()); mine = null; }
    });
    onModeChange(v => { if (!v) { if (on) toggle(); if (panel) togglePanel(); } });
    function toggle() {
      on = !on; index(); stop(false);
      document.body.classList.toggle('stk-ed-on', on);
      for (const [el, k] of keyOf) { if (on) el.setAttribute('data-stk-k', k); else el.removeAttribute('data-stk-k'); }
      edBtn.textContent = on ? '✓ Zakończ edycję' : '✎ Edytuj notatki';
      if (on) toast('Kliknij akapit, punkt listy lub komórkę tabeli, żeby go poprawić.');
    }
    function toast(msg) { showBar([h('span', { className: 'stk-msg', textContent: msg })]); setTimeout(() => { if (!cur) hideBar(); }, 3500); }
    function showBar(kids) { hideBar(); bar = h('div', { className: 'stk-bar', role: 'toolbar' }, ...kids); document.body.appendChild(bar); if (dock.fab) dock.fab.hidden = true; }
    function hideBar() { if (bar) bar.remove(); bar = null; if (dock.fab) dock.fab.hidden = false; }
    document.addEventListener('click', e => {
      if (!on || e.target.closest('.stk-bar,.stk-fab,.stk-panel')) return;
      const el = e.target.closest('[data-stk-k]');
      if (cur && cur.contains(e.target)) { if (e.target.closest('a')) e.preventDefault(); return; }
      if (!el) return;
      e.preventDefault(); e.stopPropagation();
      if (cur) stop(true).then(ok => { if (ok) start(el); }); else start(el);
    }, true);
    function start(el) {
      cur = el; cur._before = el.innerHTML;
      el.contentEditable = 'true'; el.focus();
      const k = keyOf.get(el), has = edits.some(x => x.item === k);
      const msg = h('span', { className: 'stk-msg', textContent: 'Edycja bloku' });
      const cmd = (c, v) => h('button', { className: 'stk-btn', type: 'button', on: { mousedown: e => e.preventDefault(), click: () => document.execCommand(c, false, v) } });
      const b = cmd('bold'); b.innerHTML = '<b>B</b>'; b.title = 'Pogrubienie';
      const i = cmd('italic'); i.innerHTML = '<i>I</i>'; i.title = 'Kursywa';
      const uz = h('button', { className: 'stk-btn', type: 'button', textContent: '+[uzupełnienie]', title: 'Wstaw znacznik treści spoza slajdów', on: { mousedown: e => e.preventDefault(), click: () => document.execCommand('insertHTML', false, '<span class="uz">[uzupełnienie]</span>&nbsp;') } });
      showBar([msg, b, i, uz,
        h('button', { className: 'stk-btn pri', type: 'button', textContent: 'Zapisz', on: { click: () => stop(true) } }),
        h('button', { className: 'stk-btn', type: 'button', textContent: 'Anuluj', on: { click: () => stop(false) } }),
        has ? h('button', { className: 'stk-btn warn', type: 'button', textContent: 'Przywróć oryginał', on: { click: () => revert(k) } }) : null]);
      el._msg = msg;
    }
    async function stop(save) {
      if (!cur) return true;
      const el = cur, k = keyOf.get(el);
      if (save && el.innerHTML !== el._before) {
        const clean = sanitize(el.innerHTML);
        el._msg.textContent = 'Zapisywanie…';
        try {
          const prev = orig.has(k) ? orig.get(k) : el._before;
          await set('note', k, { h: clean, t: norm(byKeyText(prev)) .slice(0, 300) });
          if (!orig.has(k)) orig.set(k, el._before);
          el.innerHTML = clean; el.classList.add('stk-edited');
          const e = edits.find(x => x.item === k); const now = new Date().toISOString();
          if (e) { e.data = { h: clean }; e.updated_at = now; e.applied = true; } else edits.push({ kind: 'note', item: k, data: { h: clean }, updated_at: now, applied: true });
        } catch (err) { el._msg.textContent = 'Nie zapisano: ' + err.message; return false; }
      } else if (!save) el.innerHTML = el._before;
      el.removeAttribute('contenteditable'); cur = null; hideBar(); if (panel) renderPanel();
      return true;
    }
    function byKeyText(html) { const d = document.createElement('div'); d.innerHTML = html; return d.textContent; }
    async function revert(k) {
      if (!confirmDo('Przywrócić oryginalny tekst tego bloku dla wszystkich?')) return;
      try { await set('note', k, null); } catch (err) { toast('Nie udało się: ' + err.message); return; }
      const el = byKey.get(k);
      if (cur === el) { el.removeAttribute('contenteditable'); cur = null; hideBar(); }
      if (el && orig.has(k)) { el.innerHTML = orig.get(k); el.classList.remove('stk-edited'); orig.delete(k); }
      edits = edits.filter(x => x.item !== k); if (panel) renderPanel();
    }
    function togglePanel() { if (panel) { panel.remove(); panel = null; } else { panel = h('div', { className: 'stk-panel', role: 'dialog', 'aria-label': 'Poprawki w notatkach' }); document.body.appendChild(panel); renderPanel(); } }
    function renderPanel() {
      css(); panel.replaceChildren(h('h3', { textContent: 'Poprawki w notatkach (' + edits.length + ')' }),
        h('p', { className: 'small', style: 'margin:0 0 8px;font-size:14px', textContent: 'Widoczne dla wszystkich. Zielony pasek przy bloku = poprawiony.' }));
      if (!edits.length) panel.append(h('p', { textContent: 'Brak poprawek.' }));
      for (const e of [...edits].sort((a, b) => String(b.updated_at).localeCompare(String(a.updated_at)))) {
        const el = byKey.get(e.item), txt = byKeyText(sanitize(e.data && e.data.h)).slice(0, 160);
        panel.append(h('div', { className: 'it' },
          h('small', { textContent: when(e.updated_at) + (e.applied === false || !el ? ' · nieaktywna (blok zmienił się po przebudowie)' : '') }),
          h('div', { className: 'tx', textContent: txt }),
          h('div', { className: 'row' },
            el ? h('button', { className: 'stk-btn', type: 'button', textContent: 'Pokaż', on: { click: () => show(el) } }) : null,
            h('button', { className: 'stk-btn warn', type: 'button', textContent: 'Przywróć oryginał', on: { click: () => revert(e.item) } }))));
      }
      panel.append(h('div', { className: 'row', style: 'margin-top:10px' }, h('button', { className: 'stk-btn', type: 'button', textContent: 'Zamknij', on: { click: togglePanel } })));
    }
    function show(el) {
      // przełącz tryb notatek, jeśli blok jest w ukrytym widoku
      const m = el.closest('main'), wrap = m && m.closest('[id^="v-"]');
      if (wrap && wrap.hidden) { const b = document.querySelector('.mode button[data-m="' + wrap.id.slice(2) + '"]'); if (b) b.click(); }
      for (let d = el.closest('details'); d; d = d.parentElement && d.parentElement.closest('details')) d.open = true;
      el.scrollIntoView({ block: 'center' });
    }
  }
  function confirmDo(msg) { try { return window.confirm(msg); } catch (e) { return true; } }

  /* ================= QUIZ ================= */
  // Nakłada poprawki na dane quizu (D.qs[id]); zwraca liczbę nałożonych.
  function applyQuiz(D, edits) {
    let n = 0;
    for (const e of edits) {
      if (e.kind !== 'quiz') continue;
      const q = D.qs[+e.item], d = e.data || {};
      if (!q || !q._orig && q.q !== d.src) { if (q) q._stale = e; continue; }
      if (!q._orig) q._orig = { q: q.q, o: q.o.slice(), c: q.c.slice(), e: q.e, u: q.u };
      const o = q._orig;
      q.q = typeof d.q === 'string' ? d.q : o.q;
      q.o = Array.isArray(d.o) && d.o.length === o.o.length ? d.o.map(String) : o.o.slice();
      q.c = Array.isArray(d.c) && d.c.length ? d.c.map(Number).filter(i => i >= 0 && i < q.o.length) : o.c.slice();
      q.e = typeof d.e === 'string' ? d.e : o.e;
      if ('u' in d) q.u = d.u ? 1 : 0;
      q._ed = { at: e.updated_at };
      n++;
    }
    return n;
  }
  function restoreQuiz(q) { if (!q._orig) return; Object.assign(q, { q: q._orig.q, o: q._orig.o.slice(), c: q._orig.c.slice(), e: q._orig.e, u: q._orig.u }); delete q._orig; delete q._ed; }
  // Formularz edycji pytania (dla admina). onDone() – odświeżenie widoku.
  function quizForm(q, id, onDone) {
    css();
    const box = h('div', { className: 'stk-q' });
    const qt = h('textarea', { rows: 3, value: q.q });
    const opts = q.o.map((o, i) => ({ cb: h('input', { type: 'checkbox', checked: q.c.includes(i), title: 'Poprawna' }), ta: h('textarea', { rows: 2, value: o }) }));
    const ex = h('textarea', { rows: 4, value: q.e || '' });
    const un = h('input', { type: 'checkbox', checked: !!q.u });
    const err = h('div', { className: 'err', role: 'alert' });
    const save = h('button', { className: 'stk-btn pri', type: 'button', textContent: 'Zapisz dla wszystkich' });
    save.onclick = async () => {
      const c = opts.map((x, i) => x.cb.checked ? i : -1).filter(i => i >= 0);
      if (!c.length) { err.textContent = 'Zaznacz co najmniej jedną poprawną odpowiedź.'; return; }
      if (!qt.value.trim() || opts.some(x => !x.ta.value.trim())) { err.textContent = 'Treść pytania i odpowiedzi nie może być pusta.'; return; }
      const src = q._orig ? q._orig.q : q.q;
      const data = { src, q: qt.value.trim(), o: opts.map(x => x.ta.value.trim()), c, e: ex.value.trim(), u: un.checked ? 1 : 0 };
      save.disabled = true; err.textContent = 'Zapisywanie…';
      try { await set('quiz', id, data); applyQuiz({ qs: { [id]: q } }, [{ kind: 'quiz', item: id, data, updated_at: new Date().toISOString() }]); onDone(); }
      catch (e) { err.textContent = 'Nie zapisano: ' + e.message; save.disabled = false; }
    };
    const rev = q._ed ? h('button', { className: 'stk-btn warn', type: 'button', textContent: 'Przywróć oryginał', on: { click: async () => {
      if (!confirmDo('Przywrócić oryginalne pytanie i klucz dla wszystkich?')) return;
      try { await set('quiz', id, null); restoreQuiz(q); onDone(); } catch (e) { err.textContent = 'Nie udało się: ' + e.message; }
    } } }) : null;
    box.append(h('b', { textContent: 'Edycja pytania (admin)' }),
      h('label', {}, 'Treść pytania', qt),
      h('div', { style: 'font-size:14px' }, 'Odpowiedzi – zaznacz poprawne:'),
      ...opts.map((x, i) => h('label', { className: 'opt' }, x.cb, x.ta)),
      h('label', {}, 'Wyjaśnienie', ex),
      h('label', { className: 'opt', style: 'align-items:center' }, un, h('span', { textContent: 'oznacz jako „niepewne w źródle”' })),
      err,
      h('div', { className: 'row' }, save, h('button', { className: 'stk-btn', type: 'button', textContent: 'Anuluj', on: { click: onDone } }), rev));
    return box;
  }

  window.StkTresc = { rpc, token, dock, onDock, adminMode, setAdminMode, onModeChange, modeToggle, subject, list, me, isAdmin, set, history, sanitize, initNotes, applyQuiz, restoreQuiz, quizForm, css };
})();
