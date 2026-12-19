"""Poprawki puli patofizjologia K1 (patofizjologia/kolokwium-1/pula.html) po weryfikacji ze slajdami (2026-12-19).
Idempotentne: podmienia treść pytania (h4) i/lub blok odpowiedzi (.ans) pytań o danym numerze.
Uruchom: python3 pula_popraw.py"""
import re, os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'patofizjologia', 'kolokwium-1', 'pula.html')
t = open(F, encoding='utf-8').read()

def esc(s): return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

# nr: (nowe pytanie albo None, odpowiedź, uzasadnienie, uwaga albo None)
P = {
14: ("Które połączenie substancji czynnej biologicznie ze skutkiem jej działania jest nieprawdziwe? "
     "a) WKT – hamowanie wychwytu glukozy w mięśniach; b) PAI-1 – działanie prozakrzepowe; "
     "c) WKT – stymulowanie beta-oksydacji w mięśniach; d) TNF-α – działanie diabetogenne i lipidogenne; e) leptyna – działanie diabetogenne.",
     "⚠ klucza nie da się potwierdzić ze slajdów (a, b, c, e są zgodne ze slajdami; d tylko częściowo)",
     "Wg slajdów: WKT hamują wychwyt glukozy (cykl Randla) i nasilają ich utlenianie w mięśniach; PAI-1 działa prozakrzepowo; "
     "TNF-α wywołuje insulinooporność i nasila lipolizę (a hamuje lipogenezę); leptyna u osób otyłych (hiperleptynemia, leptynooporność) zaburza autofosforylację INS-R i IRS-1, czyli działa diabetogennie. "
     "Poprzednia wersja puli typowała „leptyna – diabetogenne” jako fałsz – to jest sprzeczne ze slajdami.",
     "Klucz zakładu nie był w pliku; jedyną parą rozbieżną ze slajdami jest „TNF-α – lipidogenne” (slajd: ↑ lipoliza, ↓ lipogeneza), ale nie jest to pewne."),
21: ("Typ androidalny (brzuszny) tkanki tłuszczowej u mężczyzn charakteryzuje jeden z poniższych wskaźników WHR (opcje w pliku niepełne: < 0,85, < 0,8 …).",
     "WHR > 0,9 u mężczyzn (u kobiet > 0,85)",
     "Slajd: otyłość brzuszna wg WHR – kobiety > 0,85, mężczyźni > 0,9; wg WHtR > 0,5; obwód talii: K ≥ 88 cm, M ≥ 102 cm. Opcje „< 0,85”, „< 0,8” opisują brak otyłości brzusznej.",
     "POPRAWKA: wcześniej w puli stało „> 1,0” – to jest niezgodne ze slajdem (> 0,9)."),
24: (None,
     "e) wszystkie (1, 2, 3, 4)",
     "Slajdy: neuropatia czuciowo-ruchowa – parestezje, niedowłady mięśni; neuropatia autonomiczna przewodu pokarmowego – biegunki i zaparcia; "
     "w neuropatii układu wegetatywnego także osłabienie zmysłu smaku (1, 2, 3 i 4 są prawdziwe).",
     "POPRAWKA: wcześniej w puli stało „a) 1, 2, 3” z adnotacją, że slajdy nie wymieniają zaburzeń smaku – wymieniają je (schemat odległych powikłań i neuropatia autonomiczna)."),
29: (None,
     "3, 4",
     "Slajd – czynniki ryzyka GDM: wiek > 35 lat, PCOS, nadciśnienie, nadwaga/otyłość, rodzinny wywiad T2DM, poród dziecka > 4000 g, zgony wewnątrzmaciczne, urodzenie noworodka z wadą, GDM w poprzedniej ciąży, wielorództwo. "
     "Pierwsza ciąża i wcześniactwo nie są na liście; próg masy dziecka to > 4000 g, nie 3,5 kg.",
     None),
31: (None,
     "B według klucza z puli, ale pytanie jest wieloznaczne (⚠ do weryfikacji)",
     "Slajd (definicja 2022): zespół metaboliczny = otyłość brzuszna + 2 z 3: zaburzenia glukozy, cholesterol nie-HDL (dyslipidemia aterogenna), ciśnienie tętnicze. "
     "Z opcji A–E tylko E (dyslipidemia aterogenna) jest składową; hiperurykemia, stłuszczenie wątroby, OBS i niewydolność serca z zachowaną EF nie są kryteriami – pytanie nie ma więc jednoznacznego klucza ze slajdów.",
     None),
35: (None,
     "b) 1, 3",
     "Slajd: przyczyną jest m.in. miażdżyca tętnic nerkowych (1 – prawda); typowa jest hipokaliemia, a nie hiperkaliemia (2 – fałsz); "
     "dysplazja włóknisto-mięśniowa – wskazówką jest dysplazja w innym obszarze naczyniowym (3 – prawda); NT jest ciężkie i oporne, a po ACE-I/ARB może dojść do pogorszenia czynności nerek (4 – fałsz).",
     None),
40: (None,
     "C – wskazuje na pilną potrzebę zmniejszenia zastoju narządowego",
     "Slajd (leczenie NS): „diuretyki – zmniejszenie zastoju narządowego – pilne! Czas to narządy”; zastój narządowy to najpoważniejszy problem diagnostyczny i pierwszoplanowy cel terapii.",
     None),
42: (None,
     "e) wszystkie (1, 2, 3, 4)",
     "Slajdy: obciążenie następcze, włóknienie i blizna pozawałowa pogarszają kurczliwość; rozciąganie miocytów zmienia ekspresję genów (tzw. płodowy fenotyp: postacie płodowe miozyny, zmiana powinowactwa troponiny do wapnia) – duże kardiomiocyty kurczą się wolniej.",
     None),
64: (None,
     "a) 1, 2, 3",
     "Slajdy (wady serca): zespół Eisenmengera jako powikłanie ubytków przegród (ASD, VSD) – odwrócenie przecieku na prawo-lewy, sinica centralna, zły rokowniczo; nie jest powikłaniem stenozy aortalnej.",
     None),
65: (None,
     "a) 1, 2, 3",
     "Slajdy: stenoza aortalna jest najczęstszą wadą zastawkową; wady powodują turbulentny przepływ i szmery oraz zaburzenia rytmu i niewydolność serca; "
     "najczęstszą wadą wrodzoną jest ubytek przegrody międzykomorowej (VSD), a nie przetrwały przewód tętniczy (4 – fałsz).",
     None),
}
# oznaczenia pochodzenia: nr pytań spoza zakresu slajdów (zapalenie, odporność) – temat K2 wg programu 26/27
POZA = set(range(43, 64))
n = 0
for nr, (q, ans, why, note) in P.items():
    m = re.search(r'(<div class="q hide" id="q%d"[^>]*>.*?<h4>)(.*?)(</h4>.*?<div class="ans">)(.*?)(<span class="meta">.*?</span></div></div>)' % nr, t, re.S)
    assert m, nr
    h4 = esc(q) if q else m.group(2)
    body = '<b>Odpowiedź:</b> %s<br><b>Uzasadnienie:</b> %s<br>' % (esc(ans), esc(why))
    body += '<b>✔ Zweryfikowano ze slajdami (19.12.2026).</b>' if '⚠' not in ans else ''
    if note: body += '<br><span class="meta">%s</span>' % esc(note)
    body += '<br>'
    t = t[:m.start()] + m.group(1) + h4 + m.group(3) + body + m.group(5) + t[m.end():]
    n += 1
# baner
BAN = '<p class="wer" style="background:#fff4d6;border:1px solid #e0a800;border-radius:8px;padding:8px 12px;color:#3a2c00"><b>Weryfikacja 19.12.2026:</b> klucze pytań 1–42 sprawdzono ze slajdami seminariów i ćwiczeń (Zakład Patologii Ogólnej PUM, 2026); poprawiono pytania 21 i 24 oraz doprecyzowano 14, 29, 31, 35, 40, 42, 64, 65. Pytania 43–63 dotyczą zapalenia i nadwrażliwości (zakres kolokwium 2 wg programu 26/27) – nie ma ich w slajdach K1, klucze orientacyjne.</p>'
t = re.sub(r'<p class="wer".*?</p>', '', t, flags=re.S)
i = t.find('<h2>Pytania wg tematów</h2>')
t = t[:i] + BAN + t[i:]
open(F, 'w', encoding='utf-8').write(t)
print('poprawiono', n)
