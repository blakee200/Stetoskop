"""Przekształcenia czytelności notatek (styl „v2”, patrz shared/notatki.css i README → „Styl notatek v2”).
Działa na gotowym HTML rozdziału (po rozwinięciu makr [[fig …]] / [[miniquiz …]]) i NIC nie zmienia merytorycznie:
  1. owija każdą porcję (<p class="q"> lub <h4> + to, co po niej do następnej porcji lub przejścia) w <div class="blok" data-k="…">,
  2. dzieli długie punkty list „etykieta: a; b; c” na punkt z podpunktami,
  3. dzieli długie akapity na krótkie punkty (po etykietach „<strong>X:</strong>” albo po zdaniach).
Funkcja slowa() daje ciąg słów bez interpunkcji i znaczników – build.py porównuje ją przed i po przekształceniu (treść musi się zgadzać)."""
import re

DLUGI_LI = 170      # znaków tekstu: powyżej – szukamy podpunktów
DLUGI_P = 230       # znaków tekstu: powyżej – dzielimy akapit
SKROTY = {'np', 'ok', 'tzw', 'wg', 'tj', 'ang', 'łac', 'ryc', 'tys', 'mln', 'mg', 'ml', 'dr', 'prof', 'św', 'im', 'nr', 'ul', 'pt',
          'zob', 'por', 'tab', 'wyk', 'itd', 'itp', 'min', 'max', 'tyg', 'mies', 'godz', 'hab', 'lek', 'szt', 'ca', 'cd', 'cdn', 'oraz.'}
TXT = lambda s: re.sub(r'<[^>]+>', '', s)


def slowa(html):
    t = re.sub(r'<[^>]+>', ' ', html)
    t = re.sub(r'&lt;', '<', t); t = re.sub(r'&gt;', '>', t); t = re.sub(r'&amp;', '&', t)
    return re.findall(r'[\w%/+\-–×→<>=]+', t.lower())


def _tnij_gora(s, sep):
    """Dzieli s po sep na poziomie 0 (poza nawiasami i znacznikami)."""
    out, d, tag, cur, i = [], 0, False, '', 0
    while i < len(s):
        c = s[i]
        if c == '<': tag = True
        elif c == '>': tag = False
        elif not tag:
            if c in '([': d += 1
            elif c in ')]': d = max(0, d - 1)
        if not tag and d == 0 and s.startswith(sep, i) and not re.search(r'&#?\w+$', cur):
            out.append(cur); cur = ''; i += len(sep); continue
        cur += c; i += 1
    out.append(cur)
    return out


def _lead(s):
    """Etykieta na początku punktu: '<strong>X:</strong> …', '<strong>X</strong>: …' albo 'tekst: …' (do 70 znaków)."""
    m = re.match(r'^(<strong>[^<]{1,70}:</strong>|<strong>[^<]{1,70}</strong>:)\s*(.*)$', s, flags=re.S)
    if m: return m.group(1), m.group(2)
    m = re.match(r'^([^<:;]{2,70}:)\s+(.*)$', s, flags=re.S)
    if m: return m.group(1), m.group(2)
    return '', s


def _li(m):
    inner = m.group(1)
    if '<ul' in inner or '<ol' in inner or len(TXT(inner)) < DLUGI_LI: return m.group(0)
    lead, rest = _lead(inner.strip())
    czesci = [c.strip() for c in _tnij_gora(rest, '; ') if c.strip()]
    if len(czesci) < 2: return m.group(0)
    czesci = [re.sub(r'[;,]$', '', c) if i < len(czesci) - 1 else c for i, c in enumerate(czesci)]
    if not lead:   # tylko równorzędne fakty: zwykłe punkty obok siebie
        return ''.join(f'<li>{c}</li>' for c in czesci)
    return '<li>' + (lead + ' ' if lead else '') + '<ul class="podp">' + ''.join(f'<li>{c}</li>' for c in czesci) + '</ul></li>'


def _zdania(s):
    out, start = [], 0
    for m in re.finditer(r'[.!?]\s+(?=[A-ZĄĆĘŁŃÓŚŹŻ„"(]|<(?:strong|em|b)>[A-ZĄĆĘŁŃÓŚŹŻ„"(0-9])', s):
        pre = TXT(s[start:m.start() + 1])
        tok = pre.split()[-1].rstrip('.!?').lower() if pre.split() else ''
        if tok in SKROTY or '.' in tok or len(tok) == 1 or re.fullmatch(r'\d+', tok) and False:
            continue
        # nawias niedomknięty = środek zdania
        if pre.count('(') > pre.count(')'): continue
        out.append(s[start:m.end()].strip()); start = m.end()
    out.append(s[start:].strip())
    return [x for x in out if x]


def _p(m):
    attrs, inner = m.group(1) or '', m.group(2)
    if 'class=' in attrs or len(TXT(inner)) < DLUGI_P: return m.group(0)
    inner = inner.strip()
    # 1) akapit złożony z etykiet „<strong>Etykieta:</strong> …”
    cz = re.split(r'(?=<strong>[^<]{1,40}:</strong>)', inner)
    cz = [c.strip() for c in cz if c.strip()]
    if len(cz) >= 3 or (len(cz) == 2 and cz[0].startswith('<strong>')):
        if not cz[0].startswith('<strong>'):
            return f'<p>{cz[0]}</p><ul class="zd">' + ''.join(f'<li>{c}</li>' for c in cz[1:]) + '</ul>'
        return '<ul class="zd">' + ''.join(f'<li>{c}</li>' for c in cz) + '</ul>'
    # 2) zdania: pierwsze jako akapit wprowadzający, reszta jako punkty
    z = _zdania(inner)
    if len(z) >= 4:
        return f'<p>{z[0]}</p><ul class="zd">' + ''.join(f'<li>{x}</li>' for x in z[1:]) + '</ul>'
    if len(z) == 3:
        return '<ul class="zd">' + ''.join(f'<li>{x}</li>' for x in z) + '</ul>'
    return m.group(0)


def dziel_dlugie(html):
    """Nie rusza nagłówków rozdziałów (div.chead) ani tabel."""
    czesci = re.split(r'(<div class="chead">.*?</div>|<table.*?</table>|<details.*?</details>)', html, flags=re.S)
    for i in range(0, len(czesci), 2):
        c = czesci[i]
        c = re.sub(r'<li>(.*?)</li>', _li, c, flags=re.S)
        c = re.sub(r'[,;]\s*</li>', '</li>', c)   # końcowe przecinki z wypunktowań ze slajdów
        c = re.sub(r'<p( [^>]*)?>(.*?)</p>', _p, c, flags=re.S)
        czesci[i] = c
    return ''.join(czesci)


def owin_porcje(html):
    def krok(m):
        sec = m.group(0)
        i = sec.find('</small></div></div>')
        if i < 0: return sec
        i += len('</small></div></div>')
        glowa, reszta = sec[:i], sec[i:]
        kon = reszta.rfind('</section>')
        cialo, ogon = reszta[:kon], reszta[kon:]
        t = cialo.find('<div class="trans"')
        if t >= 0: cialo, ogon = cialo[:t], cialo[t:] + ogon
        kawalki = re.split(r'(?=<p class="q"|<h4>)', cialo)
        wyj = []
        for k in kawalki:
            mk = re.match(r'<p class="q" data-k="([^"]*)"', k)
            if mk: wyj.append(f'<div class="blok" data-k="{mk.group(1)}">{k.rstrip()}</div>\n')
            elif k.startswith('<h4>'): wyj.append(f'<div class="blok" data-k="H4">{k.rstrip()}</div>\n')
            elif k.strip():   # treść przed pierwszą porcją: krótki wstęp zostaje luzem, dłuższa treść dostaje kartę bez etykiety
                krotki = len(TXT(k)) < 200 and not re.search(r'<(ul|ol|table|figure|div)', k)
                wyj.append(k if krotki else f'<div class="blok" data-k="WSTEP">{k.strip()}</div>\n')
        return glowa + ''.join(wyj) + ogon
    return re.sub(r'<section class="step".*?</section>', krok, html, flags=re.S)


def przetworz(html):
    przed = slowa(html)
    wynik = owin_porcje(dziel_dlugie(html))
    po = slowa(wynik)
    assert przed == po, 'czytelnosc.py zmieniła treść (ciąg słów różni się)'
    return wynik
