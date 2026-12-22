import re, sys, os
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
from simple import S
h = open(os.path.join(D, 'orig.html')).read()
css = open(os.path.join(D, 'simple.css')).read()
h = h.replace('</style>', css + '</style>', 1)
sw = '<label class="sw"><input type="checkbox" class="simpleT"><span class="trk" aria-hidden="true"></span><span><b>Tryb prosty</b><small>tylko podstawy, po ludzku</small></span></label>'
h = h.replace('<b>EKG od A do Z</b></div>', '<b>EKG od A do Z</b></div>\n  ' + sw, 1)
h = h.replace('<select id="mnav" aria-label="Rozdział"></select></div>',
              '<select id="mnav" aria-label="Rozdział"></select>' + sw.replace('<b>Tryb prosty</b>', '<b>Prosto</b>') + '</div>', 1)
for v, html in S.items():
    m = re.search(r'<section class="view" data-view="%s"[^>]*>' % v, h)
    assert m, v
    hm = re.compile(r'</h[12]>').search(h, m.end())
    h = h[:hm.end()] + '\n<div class="simple-only">' + html + '</div>\n' + h[hm.end():]
js = open(os.path.join(D, 'sch.js')).read() + open(os.path.join(D, 'simple.js')).read()
h = h.replace('/* --- nawigacja --- */', js + '\n/* --- nawigacja --- */', 1)
h = h.replace("  $$('.quiz', sec).forEach(renderQuiz);", "  $$('.quiz', sec).forEach(renderQuiz);\n  drawSchematics(sec);", 1)
out = sys.argv[1]
h = h if h.lstrip().lower().startswith('<meta charset') else '<meta charset="utf-8">\n' + h
open(out, 'w').write(h)
print(len(h))
# --- słowniczek skrótów (dopisane) ---
h = open(out).read()
h = h.replace('<a href="#sciaga">Ściąga: normy i kryteria</a>', '<a href="#sciaga">Ściąga: normy i kryteria</a>\n  <a href="#skroty">Skróty<small>słowniczek: co znaczy AV, LAD, QTc…</small></a>', 1)
g = open(os.path.join(D, 'gloss.html')).read()
i = h.index('<footer class="view">'); h = h[:i] + g + h[i:]
h = h.replace('/* --- nawigacja --- */', open(os.path.join(D, 'gloss.js')).read() + open(os.path.join(D, 'anim.js')).read() + '\n/* --- nawigacja --- */', 1)
h = h.replace("  drawSchematics(sec);", "  drawSchematics(sec);\n  if (v === 'skroty') initGloss(); else setTimeout(() => annotateAbbr(sec));", 1)
open(out, 'w').write(h)
print('gloss', len(h))
# --- pamięciówka: definicje i normy (dane w pam.py, wstawka w pam_build.py) ---
from pam_build import add_pam
h, n = add_pam(open(out).read())
open(out, 'w').write(h)
print('pam', n, len(h))
