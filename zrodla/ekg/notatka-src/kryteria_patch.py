# Wstawia zakładkę „Kryteria z prezentacji” (#kryteria) do gotowej notatki.
# Użycie: python3 kryteria_patch.py we.html wy.html  (kryteria.html obok skryptu)
import sys, os
D = os.path.dirname(os.path.abspath(__file__))
h = open(sys.argv[1], encoding='utf-8').read()
def rep(old, new):
    global h
    assert h.count(old) == 1, (old[:60], h.count(old))
    h = h.replace(old, new)
css = """
.kr-src{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:13.5px;background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:10px 14px;margin:12px 0 18px}
.kr-src small{flex-basis:100%;color:var(--muted)}
ol.kr li, ul.kr li{margin:4px 0}
ol.kr i, ul.kr i, p i, .kr-s i{color:var(--muted);font-size:12.5px;font-style:normal;white-space:nowrap}
.kr-s{margin-top:-6px}
"""
rep('</style>', css + '</style>')
rep('<a href="#sciaga">Ściąga: normy i kryteria</a>',
    '<a href="#kryteria">Kryteria z prezentacji<small>tylko to, co na slajdach, ze źródłem</small></a>\n  <a href="#sciaga">Ściąga: normy i kryteria</a>')
rep('<!-- ================= ŚCIĄGA ================= -->',
    open(os.path.join(D, 'kryteria.html'), encoding='utf-8').read() + '<!-- ================= ŚCIĄGA ================= -->')
open(sys.argv[2], 'w', encoding='utf-8').write(h)
print(len(h))
