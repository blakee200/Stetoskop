#!/usr/bin/env python3
"""Buduje ekg/notatka/index.html ze źródeł w notatka-src/ (kopia repo blakee200/EKG) w szacie Stetoskopu.

    python3 build.py

Kroki: orig.html -> notatka-src/build.py -> hard_patch.py -> kryteria_patch.py (jak w repo EKG),
potem szkielet strony Stetoskopu, stetoskop.css, stetoskop.js i prawdziwe zapisy z przyklady.py.
Każda podmiana sprawdza, że trafia dokładnie w jedno miejsce, więc zmiana źródeł nie przejdzie po cichu.
"""
import html, pathlib, re, shutil, subprocess, sys, tempfile
from przyklady import BAZY, GRUPY, PUBLIKACJE

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT.parent.parent / 'ekg' / 'notatka'


def raz(h, a, b, ile=1):
    assert h.count(a) == ile, f'{h.count(a)}x zamiast {ile}x: {a[:90]!r}'
    return h.replace(a, b)


def notatka():
    with tempfile.TemporaryDirectory() as tmp:
        w = pathlib.Path(tmp) / 'src'
        shutil.copytree(ROOT / 'notatka-src', w, ignore=shutil.ignore_patterns('__pycache__'))
        run = lambda *a: subprocess.run([sys.executable, *a], cwd=w, check=True, stdout=subprocess.DEVNULL)
        run('build.py', 'krok1.html')
        shutil.copy(w / 'krok1.html', w / 'orig.html')  # hard_patch.py czyta orig.html
        run('hard_patch.py')
        run('kryteria_patch.py', 'new.html', 'gotowe.html')
        return (w / 'gotowe.html').read_text(encoding='utf-8')


def zrodlo(ref):
    if ref in PUBLIKACJE:
        _, kto, doi, (lic, lurl), kadr = PUBLIKACJE[ref]
        return f'<a href="https://doi.org/{doi}" target="_blank" rel="noopener">{kto}</a>, <a href="{lurl}" target="_blank" rel="noopener">{lic}</a>' + (', przycięto' if kadr else '')
    if '/' in ref: baza, nr = ref.split('@')[0].split('/')
    elif ref[0] == 'p': baza, nr = 'ptbxl', ref[1:]
    else: baza, nr = 'chapman', ref
    n, url, lic, lurl, _ = BAZY[baza]
    return f'<a href="{url}" target="_blank" rel="noopener">{n.split(" (")[0]}</a>, zapis {nr}, <a href="{lurl}" target="_blank" rel="noopener">{lic}</a>'


def grupa(gid, tytul, zapisy):
    s = [f'<div class="real keepsimple" id="rz-{gid}">\n<h4>Prawdziwe zapisy: {tytul}</h4>\n<p>EKG pacjentów. Najpierw spróbuj znaleźć zmianę bez czytania podpisu.</p>']
    for i, (ref, uklad, opis) in enumerate(zapisy):
        plik = re.sub(r'\W+', '-', ref)
        if uklad == 'img':
            p = OUT / 'przyklady' / f'{plik}.webp'
            from PIL import Image
            w, h = Image.open(p).size
            alt = html.escape(re.sub('<[^>]+>', '', html.unescape(opis)))
            s.append(f'<div class="fig"><a class="im" href="przyklady/{plik}.webp" target="_blank" rel="noopener"><img src="przyklady/{plik}.webp" width="{w}" height="{h}" loading="lazy" alt="{alt}"></a><div class="rt">{opis}</div><div class="cap"><span>{zrodlo(ref)}</span></div></div>')
        else:
            assert (OUT / 'przyklady' / f'{plik}.json').exists(), plik
            s.append(f'<div class="fig" id="{gid}{i}" data-real="przyklady/{plik}.json"><div class="rs scroll"></div><div class="rt">{opis}</div><div class="cap"><span>{zrodlo(ref)}</span><span class="capr"><span class="ms">Cyrkiel: kliknij dwa punkty</span><button class="fsbtn" type="button" hidden aria-label="Pokaż EKG na pełnym ekranie">⛶ Pełny ekran</button></span></div></div>')
    return '\n'.join(s) + '\n</div>\n\n'


def naglowek(sek):
    """Etykieta, tytuł i wstęp rozdziału w jednej karcie. Wstęp trybu pełnego znika w trybie prostym (ma tam własny)."""
    m = re.match(r'(<section [^>]*>)\s*(<div class="eyebrow">.*?</div>)\s*<(h[12])>(.*?)</\3>\n', sek, re.S)
    assert m, sek[:200]
    reszta, wstep = sek[m.end():], ''
    prosty = reszta.lstrip().startswith('<div class="simple-only">')
    # wstęp trybu pełnego ma w źródle wcięcie, wstęp trybu prostego (w .simple-only) nie
    l = re.search(r'^  <p class="lead">.*?</p>\n', reszta, re.M | re.S) if prosty else re.match(r'\s*<p class="lead">.*?</p>\n', reszta, re.S)
    if l and '\n  <h3' not in reszta[:l.start()]:
        wstep, reszta = l.group(0).strip(), reszta[:l.start()] + reszta[l.end():]
    if 'data-view="start"' in m.group(1): return f'{m.group(1)}\n{reszta}'     # tytuł i wstęp startu są w .hero (szablon.html)
    if prosty: wstep = wstep.replace('class="lead"', 'class="lead full-only"')
    return f'{m.group(1)}\n<header class="chead keepsimple">{m.group(2)}<h2>{m.group(4)}</h2>{wstep}</header>\n{reszta}'


def main():
    h = notatka()
    # --- treść: bez odwołań do prywatnej talii Anki ---
    h = raz(h, 'Z „K” widziałem tylko tekst slajdów, bez obrazków.', 'Z „K” wykorzystano tylko tekst slajdów, bez obrazków.')
    h = raz(h, ' Te same hasła są w Anki w podtalii „08 Pamięciówka”.', '')
    h = raz(h, ' Te same karty są w Anki w podtalii „08 Pamięciówka → EKG proste”.', '')
    assert 'Anki' not in h
    h = raz(h, 'Zapisy w tej notatce są <b>wygenerowane z modelu wektorowego</b>', 'Zapisy w tej notatce, poza ramkami „Prawdziwe zapisy”, są <b>wygenerowane z modelu wektorowego</b>')
    bazy = '; '.join(f'<a href="{u}" target="_blank" rel="noopener">{n}</a> ({a}, <a href="{lu}" target="_blank" rel="noopener">{l}</a>)' for n, u, l, lu, a in BAZY.values())
    h = raz(h, 'Zapisy w tej notatce są generowane z modelu (25 mm/s, 10 mm/mV).', 'Zapisy w tej notatce są generowane z modelu (25 mm/s, 10 mm/mV), poza ramkami „Prawdziwe zapisy”: to EKG pacjentów z otwartych baz ' + bazy + ' oraz z publikacji podanych pod ilustracjami. Zapisy z baz przefiltrowano i narysowano od nowa, podpisy są nasze.')

    # --- prawdziwe zapisy ---
    for gid, widok, przed, tytul, zapisy in GRUPY:
        a = h.index(f'<section class="view" data-view="{widok}"'); b = h.index('</section>', a)
        sek = h[a:b]
        k = '\n' + przed
        assert sek.count(k) == 1, (gid, sek.count(k))
        i = sek.index(k) + 1
        proza = '  <div class="prose">\n'          # nagłówek otwiera blok .prose: ramka idzie przed ten blok, nie do środka
        if sek[:i].endswith(proza): i -= len(proza)
        h = h[:a] + sek[:i] + grupa(gid, tytul, zapisy) + sek[i:] + h[b:]

    # --- styl ---
    st = h.index('<style>'); en = h.index('</style>', st)
    css = h[st + 7:en]
    i = css.index(':root{'); j = css.index('*{box-sizing'); css = css[:i] + css[j:]
    for wz in (r'^\.wrap\{.*\n', r'^nav\.side.*\n', r'^\.brand.*\n', r'^main\{.*\n', r'^  \.wrap\{.*\n', r'^  nav\.side\{.*\n', r'^  \.topbar.*\n', r'^\.topbar.*\n', r'^  body::before\{.*\n'):
        css, n = re.subn(wz, '', css, flags=re.M); assert n, wz
    nav = h[h.index('<div class="navgrp">Start</div>'):h.index('</nav>')]
    tresc = h[h.index('<main>') + 6:h.index('</main>')]
    js = h[h.index('<script>', h.index('</main>')) + 8:h.rindex('</script>')]

    # --- skrypt ---
    js = raz(js, "nav.side a", "#toc a", 2)
    stare = "const store = { get(k){ try { return localStorage.getItem(k); } catch(e){ return null; } }, set(k,v){ try { localStorage.setItem(k,v); } catch(e){} } };"
    js = raz(js, stare, """/* klucze ekg-… trafiają pod stk:ekg:…, więc synchronizują się z kontem; zapis tylko przy zmianie */
const store = { n: k => 'stk:ekg:' + k.replace(/^ekg-/, ''), get(k){ try { return localStorage.getItem(store.n(k)); } catch(e){ return null; } },
  set(k,v){ try { const s = store.get(k); if (s === String(v) || (s === null && v === '0')) return; localStorage.setItem(store.n(k), v); window.Stetoskop && Stetoskop.scheduleSave(); } catch(e){} } };""")
    # dymek skrótu: strona bywa przeskalowana (zoom na laptopach), a position:fixed liczy się w pikselach po skalowaniu
    js = raz(js, "const r = a.getBoundingClientRect(), tw = Math.min(320, innerWidth - 24);", "const Z = +getComputedStyle(document.documentElement).zoom || 1, R = a.getBoundingClientRect(), r = {left: R.left/Z, top: R.top/Z, bottom: R.bottom/Z, width: R.width/Z}, innerWidth = window.innerWidth/Z, innerHeight = window.innerHeight/Z, tw = Math.min(320, innerWidth - 24);")
    # schematy wchodzą pod kartę tytułu (na starcie, gdzie tytuł jest w .hero, pod część trybu prostego)
    js = raz(js, "const anchor = $(':scope > .lead', sec) || $(':scope > h2, :scope > h1', sec);", "const anchor = $(':scope > .chead', sec) || $(':scope > .simple-only', sec);")
    # losowanie: za każdym razem nowy wariant patologii (warianty.js) zamiast stałego zapisu
    js = raz(js, "s *= gn;", "s *= gn*(ev.spec.gain || 1);")
    js = raz(js, "function initDraw(el){", (ROOT / 'warianty.js').read_text(encoding='utf-8') + "function initDraw(el){")
    js = raz(js, "st.cur = k; st.sel = new Set();", "st.cur = k; st.w = WAR.losuj(k); st.sel = new Set();")
    js = raz(js, "mountFig($('.dfig', el), st.cur, '12'", "mountFig($('.dfig', el), st.w.spec, '12'")
    js = raz(js, "${cor.map(j => cfg.o[j]).join(joiner())}. ${c.d}", "${cor.map(j => cfg.o[j]).join(joiner())}. ${st.w.d}", 2)
    js = raz(js, "Losujesz zapis z puli tego rozdziału (czasem trafi się zapis prawidłowy).", "Za każdym razem powstaje nowy zapis: ta sama patologia ma inną częstość, oś i nasilenie zmian (czasem trafi się zapis prawidłowy).")
    # „Moje błędy”: zapisywanie wyników ćwiczeń (bledy.js) i zakładka #bledy
    js = raz(js, "const inited = new Set();", (ROOT / 'bledy.js').read_text(encoding='utf-8') + "const inited = new Set();")
    js = raz(js, "  initView(v);\n", "  initView(v);\n  if (v === 'bledy') BL.pokaz();\n")
    js = raz(js, "if (same(cfg.m[st.cur], st.sel)) st.ok++;", "if (BL.zapisz('p:' + st.cur, same(cfg.m[st.cur], st.sel))) st.ok++;")
    js = raz(js, "if (same(cor, st.sel)) st.ok++;", "if (BL.zapisz('p:' + st.cur, same(cor, st.sel))) st.ok++;")
    js = raz(js, "${dyn ? 'Losuj EKG z wybranych działów' : 'Losuj EKG z tego tematu'}", "${dyn ? 'Losuj EKG z wybranych działów' : key === 'bledy' ? 'Losuj EKG z moich błędów' : 'Losuj EKG z tego tematu'}")
    js = raz(js, "const qs = QUIZ[el.dataset.quiz] || [];", "const qs = el._qs || QUIZ[el.dataset.quiz] || [];")
    js = raz(js, "const j = +b.dataset.j, ok = j === q.a;", "const j = +b.dataset.j, ok = j === q.a;\n      if (!qe.dataset.ok){ qe.dataset.ok = 1; BL.zapisz(BL.kq(el.dataset.quiz, q), ok); }")
    js = raz(js, "ok = j === Q.a; TR.n++;", "ok = BL.zapisz('t:' + k, j === Q.a); TR.n++;")
    js = raz(js, "EX.set = shuffle(CASES.filter(c => !c.nx)).slice(0, 10);", "EX.set = BL.zestaw('s', CASES.filter(c => !c.nx), c => c.k);")
    js = raz(js, "EX.checked[i] = true;", "BL.symul(i); EX.checked[i] = true;")
    js = raz(js, "EX.checked = EX.checked.map(() => true);", "BL.koniecSymul(); EX.checked = EX.checked.map(() => true);")
    js = raz(js, "HARD.set = shuffle(HX.CASES.slice()).slice(0, 10).map(", "HARD.set = BL.zestaw('h', HX.CASES, c => c.id).map(")
    js = raz(js, "HARD.chk[i] = true;", "BL.trudny(i); HARD.chk[i] = true;", 2)
    js = raz(js, "HARD.chk = HARD.chk.map(() => true);", "BL.koniecTrudny(); HARD.chk = HARD.chk.map(() => true);", 2)
    opis = """    const hr = HX.hrOf(spec);
    const why = c.why.replace(/\\{hr\\}/g, hr).replace(/\\{atr\\}/g, spec.rate || '').replace(/\\{pr\\}/g, spec.pr || '');
"""
    js = raz(js, opis, "    const why = hardWhy(c, spec);\n")
    js = raz(js, "function hardNew(){", "const hardWhy = (c, spec) => c.why.replace(/\\{hr\\}/g, HX.hrOf(spec)).replace(/\\{atr\\}/g, spec.rate || '').replace(/\\{pr\\}/g, spec.pr || '');\nfunction hardNew(){")
    nav = raz(nav, '  <a href="#kryteria">', '  <a href="#bledy">Moje błędy<small>co najczęściej mylisz, z powtórką</small></a>\n  <a href="#kryteria">')
    tresc = raz(tresc, '<section class="view" data-view="kryteria"', """<section class="view" data-view="bledy" hidden>
  <div class="eyebrow">Ćwiczenia</div>
  <h2>Moje błędy</h2>
  <p class="lead">To, na co najczęściej odpowiadasz błędnie, od największej liczby pomyłek. W symulatorze błędem jest zapis z wynikiem poniżej 7/7.</p>
  <div id="bledy-w"></div>
</section>

<section class="view" data-view="kryteria\"""")
    # pełny ekran prawdziwego zapisu: tytułem jest podpis „co widać”, nie źródło
    js = raz(js, "const cap = ($('.cap > span', fig) || {}).textContent || 'EKG';", "const cap = ($('.rt', fig) || $('.cap > span', fig) || {}).textContent || 'EKG';")
    js += '\n' + (ROOT / 'stetoskop.js').read_text(encoding='utf-8')

    s = (ROOT / 'szablon.html').read_text(encoding='utf-8')
    # nagłówki jak w innych notatkach: tytuł rozdziału na karcie .chead, ciemny pas .hero na stronie startowej
    czesci = re.split(r'(?=<section class="view)', tresc)
    tresc = czesci[0] + ''.join(naglowek(c) for c in czesci[1:])
    # etykieta ramki („Na zaliczeniu:”) nad treścią, jak PROSTO / ZAPAMIĘTAJ
    tresc, n = re.subn(r'(<div class="(?:key|key2|warnbox|note)"[^>]*>\s*(?:<p>)?)<b>([^<]{2,40}:)</b>', r'\1<b class="et">\2</b>', tresc); assert n > 8, n
    for k, v in {'CSS': css, 'STYL': (ROOT / 'stetoskop.css').read_text(encoding='utf-8'), 'NAV': nav, 'TRESC': tresc, 'JS': js}.items():
        s = raz(s, '{{%s}}' % k, v)
    (OUT / 'index.html').write_text(s, encoding='utf-8')
    print(f'ekg/notatka/index.html: {len(s.encode()) // 1024} KB, {sum(len(g[4]) for g in GRUPY)} prawdziwych zapisów w {len(GRUPY)} grupach')


if __name__ == '__main__':
    main()
