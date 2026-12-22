# Pamięciówka „prosta”: hasła wyciągnięte z treści trybu prostego (simple.py): definicje, „widzisz → to jest”,
# łańcuchy przyczyna → skutek i tabele. Wspólne źródło dla notatki i Anki. Wymaga beautifulsoup4.
import re
from bs4 import BeautifulSoup
from simple import S
NAME = {'start': 'Jak czytać zapis', 'fizjologia': 'Elektrofizjologia', 'podstawy': 'Krzywa i odprowadzenia',
        'analiza': 'Analiza krok po kroku', 'elektrolity': 'Zaburzenia jonowe', 'bloki': 'Bloki AV, stymulacja, ICD',
        'zawal': 'Niedokrwienie i zawał', 'arytmie': 'Arytmie', 'niemiarowosci': 'Niemiarowości', 'przewodzenie': 'BBB, LVH, RVH', 'sciaga': 'Ściąga'}
def tx(e):
    t = re.sub(r'\s+', ' ', e.get_text(' ', strip=True))
    for a, b in ((' ,', ','), (' .', '.'), ('( ', '('), (' )', ')'), (' :', ':'), (' ;', ';')): t = t.replace(a, b)
    return t.strip()
def build():
    out, seen = [], set()
    def add(k, typ, q, a):
        if q in seen: return
        seen.add(q); out.append((k, typ, q, a))
    for k, h in S.items():
        s = BeautifulSoup(h, 'html.parser')
        for dl in s.select('dl.defs'):
            for dt, dd in zip(dl.find_all('dt'), dl.find_all('dd')): add(k, 'def', f"{tx(dt)} – co to jest?", tx(dd))
        for it in s.select('.ifthen'):
            for a, b in zip(it.select('.iw'), it.select('.ir')): add(k, 'rzut', f"Widzisz: {tx(a)} → to jest?", tx(b))
        for ch in s.select('.chain'):
            st = [tx(li) for li in ch.find_all('li')]
            add(k, 'lancuch', f"{tx(ch.select_one('.chh'))}: {st[0]} → co dalej?", ' → '.join(st[1:]))
        for tb in s.select('table'):
            rows = tb.find_all('tr'); hd = [tx(c) for c in rows[0].find_all(['th', 'td'])]
            for r in rows[1:]:
                c = [tx(x) for x in r.find_all(['td', 'th'])]
                if len(c) >= 2: add(k, 'tab', f"{c[0]} – {' / '.join(hd[1:])}?", ' | '.join(f"{h}: {v}" for h, v in zip(hd[1:], c[1:])))
    return out
P = build()
