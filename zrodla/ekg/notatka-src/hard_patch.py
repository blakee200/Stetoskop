import re
h = open('orig.html', encoding='utf-8').read()
def rep(old, new, cnt=1):
    global h
    assert h.count(old) == cnt, (old[:60], h.count(old))
    h = h.replace(old, new)
# (QRS rbbb_lpfb jest już w orig.html: dodany razem z rozdziałem o blokach odnóg)
# --- modulacja amplitudy
rep("      s *= gn;\n", "      s *= gn;\n      if (ev.spec.amp) s *= 1 + ev.spec.amp*Math.sin(t/1350 + 1.3);\n")
# --- skala czasu w trace i render12
rep("  function trace(ev, lead, x0, y0, t0, t1){\n    const dt = 4,", "  function trace(ev, lead, x0, y0, t0, t1, k){\n    k = k || 40; const dt = 4,")
rep("const x = x0 + (i*dt)/40, y", "const x = x0 + (i*dt)/k, y")
rep("const x = x0 + (s - t0)/40; const h", "const x = x0 + (s - t0)/k; const h")
rep("const id = ++gid, ev = build(spec), W = 262, rowH = 30, top = 18;", "const id = ++gid, ev = build(spec), W = 262, rowH = 30, top = 18, mm = opts.mm || 25, k = 1000/mm, seg = 62.5*k;")
rep('<svg class="ecg" viewBox="0 0 ${W} ${H}" data-id="${id}" role="img" aria-label="${opts.label || \'EKG 12-odprowadzeniowe\'}">', '<svg class="ecg" viewBox="0 0 ${W} ${H}" data-id="${id}" data-k="${k}" role="img" aria-label="${opts.label || \'EKG 12-odprowadzeniowe\'}">')
rep("const x0 = 10 + ci*62.5, t0 = ci*2500, t1 = t0 + 2500 - 4;\n        s += trace(ev, lead, x0, y, t0, t1);", "const x0 = 10 + ci*62.5, t0 = ci*seg, t1 = t0 + seg - 4;\n        s += trace(ev, lead, x0, y, t0, t1, k);")
rep("trace(ev, opts.rhythmLead || 'II', 10, yr, 0, 10000 - 4)", "trace(ev, opts.rhythmLead || 'II', 10, yr, 0, 250*k - 4, k)")
rep("25 mm/s · 10 mm/mV</text></svg>`;\n    return s;\n  }\n  function renderStrip", "${mm} mm/s · 10 mm/mV</text></svg>`;\n    return s;\n  }\n  function renderStrip")
rep("ms = Math.abs(b.x - a.x)*40, mv", "ms = Math.abs(b.x - a.x)*(+svg.dataset.k || 40), mv")
rep("ECG.render12(spec, {rhythmLead: o.rl || 'II'})", "ECG.render12(spec, {rhythmLead: o.rl || 'II', mm: o.mm})")
# --- nav + sekcja
rep('  <a href="#sciaga">Ściąga: normy i kryteria</a>\n  <a href="#pamieciowka">',
    '  <a href="#trudne">Zaliczenie: tryb trudny<small>10 EKG jak na zaliczeniu: współistniejące zmiany, 25/50 mm/s</small></a>\n  <a href="#sciaga">Ściąga: normy i kryteria</a>\n  <a href="#pamieciowka">')
sec = '''<!-- ================= ZALICZENIE: TRYB TRUDNY ================= -->
<section class="view" data-view="trudne" hidden>
  <div class="eyebrow">Symulator</div>
  <h2>Zaliczenie: tryb trudny</h2>
  <p class="lead">Dodatkowy zestaw obok zwykłego symulatora. 10 zapisów w stylu prawdziwego zaliczenia: <b>współistniejące zmiany</b> (np. AF + blok, RBBB + LPFB + ekstrasystolia, przebyty zawał + inne zaburzenie), przypadki łatwe do pomylenia (AFL 2:1 czy blok AV II°, LBBB czy stymulacja), zakłócenia, nietypowa oś oraz różne prędkości papieru (<b>25 i 50 mm/s</b>: sprawdź napis w rogu zapisu). Do każdego zapisu 5 opcji, poprawna jest 1 lub 2; punkt dostajesz tylko za pełną, trafną odpowiedź. Zapisy generują się za każdym razem inaczej (częstość, miejsce ekstrasystoli, szum).</p>
  <div class="card">
    <div class="row" style="align-items:center">
      <div class="seg" id="hd-mode" style="margin:0"><button data-m="learn" class="on">Tryb nauki: wynik po każdym EKG</button><button data-m="exam">Tryb egzaminu: wynik na końcu</button></div>
      <button class="primary" id="hd-new">Losuj nowe 10 EKG</button>
    </div>
  </div>
  <div id="hard"></div>
</section>

<!-- ================= ŚCIĄGA ================= -->'''
rep("<!-- ================= ŚCIĄGA ================= -->", sec)
# --- JS
hard = open('hard.js', encoding='utf-8').read()
rep("\n/* --- schematy upraszczające (rysowane w SVG) --- */", "\n" + hard + "\n/* --- schematy upraszczające (rysowane w SVG) --- */")
rep("zaliczenie: initExam})", "zaliczenie: initExam, trudne: initHard})")
rep("const d = el.closest('.draw'); openFS(el, d && d._qp);", "const d = el.closest('.draw, .hardq'); openFS(el, d && d._qp);")
open('new.html', 'w', encoding='utf-8').write(h)
print(len(h))
