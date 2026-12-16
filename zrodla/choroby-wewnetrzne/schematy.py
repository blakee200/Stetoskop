#!/usr/bin/env python3
"""Generuje svg/schemat-*.svg (czytelne schematy do poradnika badania fizykalnego). Uruchom: python3 schematy.py
Kolory biorą się ze zmiennych CSS strony (patrz szablon_notatek.html, klasy .sch …), więc działają w trybie jasnym i ciemnym."""
import os
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'svg')
def save(name, w, h, body, label):
    open(os.path.join(OUT, f'schemat-{name}.svg'), 'w', encoding='utf-8').write(
        f'<svg class="sch" viewBox="0 0 {w} {h}" role="img" aria-label="{label}">{body}</svg>')
def T(x, y, s, cls='lb', anchor='start'):
    return f'<text class="{cls}" x="{x}" y="{y}" text-anchor="{anchor}">{s}</text>'
def pin(x, y, t, r=11):
    return f'<circle class="pin" cx="{x}" cy="{y}" r="{r}"/><text class="pit" x="{x}" y="{y+5}" text-anchor="middle">{t}</text>'
def lead(x1, y1, x2, y2): return f'<line class="ld" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>'
def mirror(d):
    """odbicie ścieżki względem osi x=0 (komendy M/L/C/Z, liczby bezwzględne)"""
    import re
    out = []; toks = re.findall(r'[A-Za-z]|-?\d+\.?\d*', d); i = 0
    while i < len(toks):
        if toks[i].isalpha(): out.append(toks[i]); i += 1
        else: out += [f'{-float(toks[i]):g}', toks[i + 1]]; i += 2
    return ' '.join(out)
CHEST = 'M-14 -50 L-14 -24 C-50 -20 -88 -8 -102 18 C-110 50 -98 100 -88 140 C-82 180 -78 215 -76 262 L76 262 C78 215 82 180 88 140 C98 100 110 50 102 18 C88 -8 50 -20 14 -24 L14 -50'
def chest(ribs=True):
    s = f'<path class="body" d="{CHEST}"/>'
    s += '<path class="bone" d="M-10 -16 C-40 -22 -70 -16 -94 8"/><path class="bone" d="M10 -16 C40 -22 70 -16 94 8"/>'
    s += '<path class="stern" d="M-12 -14H12L10 26H-10Z"/><path class="stern" d="M-9 29H9L7 114L0 126L-7 114Z"/>'
    if ribs:
        for y in (27, 47, 67, 87, 107, 127):
            d = f'M-9 {y} C-40 {y-8} -70 {y+2} -90 {y+32}'
            s += f'<path class="rib" d="{d}"/><path class="rib" d="{mirror(d)}"/>'
    return s

# 1. punkty osłuchiwania serca
b = '<clipPath id="cp-serce"><rect x="0" y="40" width="430" height="360"/></clipPath><g clip-path="url(#cp-serce)"><g transform="translate(215 92) scale(1.6)">' + chest()
b += '<path class="heart" d="M-18 28C-26 58-20 92 12 106C40 114 58 98 50 74C44 52 30 32 6 26Z"/>'
for y, r in ((37, 'II'), (57, 'III'), (77, 'IV'), (97, 'V')): b += T(-46, y + 4, r, 'sm', 'middle').replace('class="sm"', 'class="sm" style="font-size:9px"')
pts = {'A': (-24, 37), 'P': (25, 36), 'E': (26, 58), 'T': (19, 80), 'M': (54, 99)}
for k, (x, y) in pts.items(): b += pin(x, y, k, 8.5).replace('font-weight', 'font-weight').replace('class="pit"', 'class="pit" style="font-size:9px"')
b += '<line class="mid" x1="56" y1="-10" x2="56" y2="230" style="stroke-width:1"/></g></g>'
b += T(70, 36, 'prawa pacjenta', 'sm') + T(360, 36, 'lewa pacjenta', 'sm', 'end')
leg = [('A', 'aortalny', 'II przestrzeń, prawy brzeg mostka'), ('P', 'płucny', 'II przestrzeń, lewy brzeg mostka'), ('E', 'punkt Erba', 'III przestrzeń, lewy brzeg mostka'),
       ('T', 'trójdzielny', 'IV przestrzeń, lewy brzeg mostka'), ('M', 'mitralny (koniuszek)', 'V przestrzeń, linia środkowo-obojczykowa')]
for i, (k, n, d) in enumerate(leg):
    y = 420 + i * 40; b += pin(34, y - 5, k, 12) + T(58, y, n, 'lb') + T(58, y + 18, d, 'sm')
save('punkty-serce', 430, 640, b, 'Punkty osłuchiwania serca A, P, E, T i M na klatce piersiowej')

# 2. płuca – kolejność osłuchiwania (przód i tył)
LR = 'M-8 -12C-36 -16-62-2-72 36C-80 86-78 134-62 166C-50 184-20 182-8 168C-4 120-4 60-8 -12Z'
LL = 'M8 -12C36 -16 62 -2 72 36C80 86 78 134 62 166C50 184 22 182 14 166C18 146 30 128 12 100C6 70 6 30 8 -12Z'
def pluca(tyl):
    s = '<path class="body" d="M-16 -44L-16 -24C-56 -20-96 -4-104 30C-110 80-98 150-90 190C-86 226-84 250-82 262L82 262C84 250 86 226 90 190C98 150 110 80 104 30C96 -4 56 -20 16 -24L16 -44"/>'
    s += f'<path class="lung" d="{LR}"/><path class="lung" d="{LL}"/>'
    s += '<path class="fis" d="M-72 60C-50 70-30 90-12 120M-70 100C-50 98-30 96-8 96"/><path class="fis" d="M72 60C50 70 30 90 14 128"/>'
    if tyl: s += '<line class="mid" x1="0" y1="-40" x2="0" y2="262"/><path class="bone" d="M-92 6C-80 40-76 70-64 96M92 6C80 40 76 70 64 96"/>'
    ys = [8, 56, 104, 148]; xs = [(-40, 40), (-48, 48), (-50, 50), (-44, 44)]
    n = 1
    for y, (xl, xr) in zip(ys, xs):
        s += pin(xl, y, n) + pin(xr, y + 0, n + 1); n += 2
    return s
b = '<g transform="translate(120 66)">' + pluca(False) + '</g><g transform="translate(340 66)">' + pluca(True) + '</g>'
b += T(120, 20, 'PRZÓD', 'lb', 'middle') + T(340, 20, 'TYŁ', 'lb', 'middle')
b += T(230, 346, 'porównuj parę po lewej i prawej: 1–2, 3–4, 5–6, 7–8', 'sm', 'middle')
b += T(230, 366, 'z tyłu nie pomijaj podstaw płuc (zbiera się tam płyn)', 'sm', 'middle')
save('pluca-osluchiwanie', 460, 380, b, 'Kolejność osłuchiwania płuc z przodu i z tyłu')

# 3. regiony brzucha
b = '<g transform="translate(200 20)">'
b += '<path class="body" d="M-150 0H150C156 80 150 180 138 280C120 292 60 300 0 304C-60 300-120 292-138 280C-150 180-156 80-150 0Z"/>'
b += '<path class="liver" d="M-140 14C-100 10-30 14 18 30C10 60-40 84-110 86C-130 70-138 40-140 14Z"/><ellipse class="stom" cx="86" cy="56" rx="40" ry="30"/>'
b += '<g class="grid"><line x1="-50" y1="0" x2="-50" y2="296"/><line x1="50" y1="0" x2="50" y2="296"/><line x1="-152" y1="100" x2="152" y2="100"/><line x1="-150" y1="196" x2="150" y2="196"/></g>'
cells = [(-100, 40, 'podżebrze', 'prawe'), (0, 45, 'nadbrzusze', ''), (100, 40, 'podżebrze', 'lewe'),
         (-100, 150, 'okolica', 'boczna prawa'), (0, 150, 'okolica', 'pępkowa'), (100, 150, 'okolica', 'boczna lewa'),
         (-100, 246, 'dół', 'biodrowy prawy'), (0, 246, 'podbrzusze', ''), (100, 246, 'dół', 'biodrowy lewy')]
for x, y, a, c in cells:
    b += T(x, y + (0 if c else 5), a, 'lb', 'middle') + (T(x, y + 18, c, 'lb', 'middle') if c else '')
b += pin(-104, 214, 'M', 11) + pin(-72, 86, 'Mu', 11) + '</g>'
b += T(8, 352, 'M  McBurney: wyrostek robaczkowy', 'lb') + T(8, 376, 'Mu  Murphy: pęcherzyk żółciowy', 'lb')
b += T(40, 14, 'prawa pacjenta', 'sm') + T(360, 14, 'lewa pacjenta', 'sm', 'end')
save('regiony-brzucha', 400, 388, b, 'Dziewięć regionów brzucha oraz punkty McBurneya i Murphy’ego')

# 4. szmery w cyklu serca
W = 420; x1, x2, x3 = 50, 130, 400
def row(y, name, shape, extra=''):
    s = T(8, y - 30, name, 'lb') + f'<line class="w0" x1="{x1-24}" y1="{y}" x2="{x3}" y2="{y}"/>'
    s += f'<rect class="tn" x="{x1-3}" y="{y-14}" width="6" height="28" rx="2"/><rect class="tn" x="{x2-3}" y="{y-14}" width="6" height="28" rx="2"/>'
    return s + shape + extra
b = f'<rect class="zb" x="{x1}" y="0" width="{x2-x1}" height="18" rx="3"/><rect class="zr" x="{x2+6}" y="0" width="{x3-x2-6}" height="18" rx="3"/>'
b += T((x1 + x2) / 2, 13, 'skurcz', 'wh', 'middle') + T((x2 + x3) / 2, 13, 'rozkurcz', 'wh', 'middle')
b += T(x1, 46, 'S1', 'lb', 'middle') + T(x2, 46, 'S2', 'lb', 'middle')
b += row(120, 'Stenoza aortalna', f'<path class="mur" d="M{x1+8} 120C{x1+26} 90 {x1+52} 88 {x2-8} 120C{x1+52} 150 {x1+26} 148 {x1+8} 120Z"/>', T(x2 + 14, 112, 'narasta i opada', 'sm') + T(x2 + 14, 130, 'promieniuje do tętnic szyjnych', 'sm'))
b += row(220, 'Niedomykalność mitralna', f'<path class="mur" d="M{x1+8} 220L{x1+12} 202H{x2-10}L{x2-8} 220L{x2-10} 238H{x1+12}Z"/>', T(x2 + 14, 216, 'równy przez cały skurcz', 'sm') + T(x2 + 14, 234, 'promieniuje do pachy', 'sm'))
b += row(320, 'Niedomykalność aortalna', f'<path class="mur" d="M{x2+8} 304L{x2+10} 304C{x2+60} 312 {x2+130} 318 {x2+200} 320C{x2+130} 322 {x2+60} 328 {x2+10} 336Z"/>', T(x2 + 14, 366, 'cichy, dmący szum po S2', 'sm'))
b += row(430, 'Stenoza mitralna', f'<rect class="tn" x="{x2+36}" y="416" width="4" height="28"/><path class="mur" d="M{x2+50} 430C{x2+80} 414 {x2+140} 412 {x2+170} 430C{x2+140} 448 {x2+80} 446 {x2+50} 430Z"/><path class="mur" d="M{x3-44} 430C{x3-34} 420 {x3-16} 420 {x3-6} 430C{x3-16} 440 {x3-34} 440 {x3-44} 430Z"/>', T(x2 + 14, 470, 'trzask otwarcia i niski turkot', 'sm'))
save('szmery-czas', W, 486, b, 'Kiedy w cyklu serca słychać poszczególne szmery')

# 5. opukiwanie
b = '<g transform="translate(200 70)">' + chest(False)
b += '<path class="body" d="M-76 262C-72 300-70 330-66 350L66 350C70 330 72 300 76 262"/>'
b += '<path class="z-j" d="M-10 -10C-38 -14-62 0-70 36C-76 82-72 120-58 142C-44 152-24 146-12 136C-6 90-8 40-10 -10Z"/><path class="z-j" d="M10 -10C38 -14 62 0 70 36C76 82 72 110 62 130C50 130 36 120 14 124C8 80 8 40 10 -10Z"/>'
b += '<path class="z-s" d="M-12 40C-24 70-14 112 14 124C36 130 52 110 44 84C38 62 24 44 8 38Z"/>'
b += '<path class="z-s" d="M-66 148C-40 140-16 144-8 150L-8 214C-30 232-64 226-80 206Z"/>'
b += '<ellipse class="z-b" cx="46" cy="170" rx="32" ry="30"/><path class="z-b2" d="M-6 232C-30 246-60 246-70 262L70 262C60 246 30 240 8 232Z"/>'
b += T(-36, 70, 'jawny', 'lb', 'middle') + T(40, 56, 'jawny', 'lb', 'middle')
b += T(-34, 192, 'wątroba', 'lb', 'middle') + T(-34, 210, 'stłumiony', 'sm', 'middle')
b += T(46, 174, 'żołądek', 'lb', 'middle') + T(46, 192, 'bębenkowy', 'sm', 'middle')
b += T(8, 96, 'serce', 'sm', 'middle') + T(0, 248, 'jelita', 'sm', 'middle') + '</g>'
b += '<rect class="sw z-j" x="20" y="430" width="22" height="16"/>' + T(48, 443, 'jawny – powietrze w płucach') + '<rect class="sw z-s" x="20" y="454" width="22" height="16"/>' + T(48, 467, 'stłumiony / głuchy – lita tkanka lub płyn')
b += '<rect class="sw z-b" x="20" y="478" width="22" height="16"/>' + T(48, 491, 'bębenkowy – powietrze w żołądku i jelitach')
save('opukiwanie', 420, 506, b, 'Dźwięki opukowe nad klatką piersiową i brzuchem')

# 6. miejsca badania tętna
b = ''
body = ('M200 66C176 70 150 78 140 100C136 130 130 150 118 200L96 264L110 270L136 214L144 150C146 220 150 270 152 310L146 470L172 474L186 336L200 326L214 336L228 474L254 470L248 310C250 270 254 220 256 150L264 214L290 270L304 264L282 200C270 150 264 130 260 100C250 78 224 70 200 66Z')
b += f'<circle class="body" cx="200" cy="38" r="26"/><path class="body" d="{body}"/>'
P = [(188, 74, 'szyjna', 'R', (310, 54)), (136, 150, 'ramienna', 'L', (8, 128)), (100, 262, 'promieniowa', 'L', (8, 290)),
     (176, 300, 'udowa', 'R', (310, 296)), (172, 396, 'podkolanowa', 'R', (310, 398)),
     (178, 458, 'piszczelowa tylna', 'R', (310, 450)), (162, 484, 'grzbietowa stopy', 'R', (310, 490))]
for i, (x, y, name, side, (lx, ly)) in enumerate(P, 1):
    b += lead(x, y, lx - (6 if side == 'L' else -6), ly - 5) + pin(x, y, i, 10)
    b += T(lx, ly, f'{i}. {name}', 'lb', 'start')
b += T(8, 516, 'Tętnic szyjnych nigdy nie uciskaj obustronnie.', 'sm')
save('tetno', 490, 530, b, 'Miejsca badania tętna')

# 7. żyły szyjne
b = '<line class="bed" x1="20" y1="262" x2="400" y2="262"/>'
b += '<line class="mid" x1="96" y1="140" x2="404" y2="140"/><line class="mid" x1="148" y1="104" x2="404" y2="104"/>'
b += '<g transform="translate(-50 0)"><path class="body" d="M44 232L150 128C164 114 190 114 204 128L214 138C198 152 190 166 176 180L84 266Z" style="fill:var(--side)"/>'
b += '<circle class="body" cx="246" cy="90" r="30"/><path class="body" d="M206 126L226 112L238 124L218 138Z"/></g>'
b += '<circle class="pin" cx="96" cy="140" r="9"/><circle class="pin" cx="148" cy="104" r="9"/>'
b += '<path class="dim" d="M336 108V136M330 116L336 106 342 116M330 128L336 138 342 128"/>'
b += T(396, 88, 'szczyt pulsacji', 'lb', 'end') + T(396, 68, 'żyły szyjnej', 'lb', 'end') + T(396, 164, 'kąt mostka (Ludwiga)', 'lb', 'end') + T(326, 128, '3–4 cm', 'lbb', 'end')
b += T(20, 296, 'pacjent półleży pod kątem ok. 45°, głowa lekko w bok', 'lb') + T(20, 318, 'pulsacja wyżej niż 3–4 cm nad kątem mostka = podwyższone ciśnienie żylne', 'sm')
save('zyly-szyjne', 420, 330, b, 'Ocena ciśnienia żylnego: kąt mostka i szczyt pulsacji żyły szyjnej')
print('ok')
