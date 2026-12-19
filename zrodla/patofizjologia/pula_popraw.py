"""Poprawki puli patofizjologia K1 (patofizjologia/kolokwium-1/pula.html) po weryfikacji ze slajdami (2026-12-19).
Dane: pula/d1.py, pula/d2.py (D – pytania 1–42 z wyjaśnieniem każdej opcji; DK2 – 43–65). Idempotentne.
Uruchom: python3 pula_popraw.py"""
import re, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'pula'))
import d1, d2
F = os.path.join(HERE, '..', '..', 'patofizjologia', 'kolokwium-1', 'pula.html')
t = open(F, encoding='utf-8').read()
def esc(s): return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
D = {}; D.update(d1.D); D.update(d2.D)
n = 0
def apply(nr, q, ans, lines, note, verified):
    global t, n
    m = re.search(r'(<div class="q hide" id="q%d"[^>]*>.*?<h4>)(.*?)(</h4>.*?<div class="ans">)(.*?)(<span class="meta">Gdzie:.*?</span></div></div>)' % nr, t, re.S)
    assert m, nr
    h4 = esc(q) if q else m.group(2)
    body = '<b>Odpowiedź:</b> %s<br><b>Wyjaśnienie każdej opcji:</b><ul style="margin:.3em 0 .5em 1.1em;padding:0">%s</ul>' % (esc(ans), ''.join('<li>%s</li>' % esc(x) for x in lines))
    body += '<b>✔ Zweryfikowano ze slajdami (19.12.2026).</b><br>' if verified else '<span class="meta">⚠ Poza slajdami K1 – klucz i wyjaśnienie orientacyjne.</span><br>'
    if note: body += '<span class="meta">%s</span><br>' % esc(note)
    t = t[:m.start()] + m.group(1) + h4 + m.group(3) + body + m.group(5) + t[m.end():]
    n += 1
for nr, (q, ans, lines, note) in D.items():
    apply(nr, q, ans, lines, note, '⚠' not in ans and 'poza slajdami' not in (note or '').lower() and 'Poza slajdami' not in (note or ''))
for nr, (ans, lines) in d2.DK2.items():
    apply(nr, None, ans, lines, None, False)
BAN = '<p class="wer" style="background:#fff4d6;border:1px solid #e0a800;border-radius:8px;padding:8px 12px;color:#3a2c00"><b>Weryfikacja 19.12.2026:</b> pytania 1–42 sprawdzono ze slajdami seminariów i ćwiczeń (Zakład Patologii Ogólnej PUM, 2026), przy każdym jest wyjaśnienie wszystkich opcji; poprawiono klucze 21 i 24. Pytania 43–65 dotyczą zapalenia, nadwrażliwości i wad serca poza slajdami K1 (zapalenia i odporność to zakres kolokwium 2 wg programu 26/27) – klucze orientacyjne.</p>'
t = re.sub(r'<p class="wer".*?</p>', '', t, flags=re.S)
i = t.find('<h2>Pytania wg tematów</h2>')
t = t[:i] + BAN + t[i:]
open(F, 'w', encoding='utf-8').write(t)
print('zaktualizowano', n)
