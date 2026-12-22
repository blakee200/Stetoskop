# Wstawia rozdział „Pamięciówka” (dane: pam.py) do zbudowanej notatki. Wywoływane z build.py.
import html as _html
from pam import G
from pam_simple import P as PS, NAME as PSN
import collections


def add_pam(h):
    e = lambda s: _html.escape(s, quote=False)
    n = sum(len(x) for _, x in G)
    p = ['\n<!-- ================= PAMIĘCIÓWKA ================= -->',
         '<section class="view pam" data-view="pamieciowka" hidden>',
         '  <div class="eyebrow">Powtórka</div>',
         '  <h2>Pamięciówka: definicje i normy</h2>',
         '  <p class="lead">Same liczby i definicje z całej notatki (%d haseł), bez wyjaśnień. '
         'Te same hasła są w Anki w podtalii „08 Pamięciówka”. Niżej druga część: <a href="#pamieciowka" onclick="event.preventDefault();document.getElementById(\'pam-prosta\').scrollIntoView()">tryb prosty</a>.</p>' % n,
         '  <label class="pam-sw"><input type="checkbox" id="pam-hide"> '
         '<span>Zakryj odpowiedzi (dotknij hasła, żeby odsłonić)</span></label>']
    for i, (g, items) in enumerate(G, 1):
        p.append('  <h3>%d. %s</h3>\n  <dl class="defs">' % (i, e(g)))
        p += ['    <dt>%s</dt><dd>%s</dd>' % (e(a), e(b)) for a, b in items]
        p.append('  </dl>')
    # --- część 2: „Tryb prosty” (to samo co w trybie prostym, w formie haseł) ---
    byk = collections.OrderedDict()
    for k, typ, q, a in PS: byk.setdefault(k, []).append((q, a))
    p.append('  <h2 id="pam-prosta" style="margin-top:44px">Pamięciówka: tryb prosty</h2>')
    p.append('  <p class="lead">%d haseł z trybu prostego: definicje po ludzku, „widzisz → to jest” i łańcuchy przyczyna → skutek. Te same karty są w Anki w podtalii „08 Pamięciówka → EKG proste”.</p>' % len(PS))
    for k, items in byk.items():
        p.append('  <h3>%s</h3>\n  <dl class="defs stk">' % e(PSN[k]))
        p += ['    <dt>%s</dt><dd>%s</dd>' % (e(a), e(b)) for a, b in items]
        p.append('  </dl>')
    p.append('</section>\n')
    i = h.index('<!-- ================= SKRÓTY')
    h = h[:i] + '\n'.join(p) + h[i:]
    a = '<a href="#sciaga">Ściąga: normy i kryteria</a>'
    assert a in h
    h = h.replace(a, a + '\n  <a href="#pamieciowka">Pamięciówka<small>wszystkie definicje i normy</small></a>', 1)
    h = h.replace('</style>', '''.pam-sw{display:inline-flex;align-items:center;gap:8px;margin:6px 0 4px;padding:6px 12px;border:1px solid var(--line);border-radius:99px;background:var(--surface);cursor:pointer;font-size:14.5px}
.pam h3{margin-top:26px}
.pam dl.stk{grid-template-columns:minmax(0,1fr)}.pam dl.stk dt{border-bottom:0;padding-bottom:2px}.pam dl.stk dd{border-left:0;color:var(--fg)}
body.pam-hidden .pam dd{cursor:pointer;color:transparent;background:var(--bg);user-select:none}
body.pam-hidden .pam dd:not(.show) *{visibility:hidden}
body.pam-hidden .pam dd:not(.show)::before{content:"pokaż";color:var(--muted);font-size:13px}
body.pam-hidden .pam dd.show{color:inherit;background:transparent}
</style>''', 1)
    js = '''/* --- pamięciówka --- */
(() => { const c = $('#pam-hide'); if (!c) return;
  const set = on => { document.body.classList.toggle('pam-hidden', on); $$('.pam dd.show').forEach(d => d.classList.toggle('show', false)); store.set('ekg-pam-hide', on ? '1' : '0'); };
  c.checked = store.get('ekg-pam-hide') === '1'; set(c.checked);
  c.onchange = () => set(c.checked);
  $$('.pam dd').forEach(d => d.onclick = () => { if (document.body.classList.contains('pam-hidden')) d.classList.toggle('show'); });
  $$('.pam dt').forEach(t => t.onclick = () => { const d = t.nextElementSibling; if (d && document.body.classList.contains('pam-hidden')) d.classList.toggle('show'); });
})();
/* --- nawigacja --- */'''
    assert '/* --- nawigacja --- */' in h
    h = h.replace('/* --- nawigacja --- */', js, 1)
    return h, n
