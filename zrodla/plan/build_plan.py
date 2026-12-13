"""Harmonogram PUM (PDF z Excela) -> /kalendarz/plan.json

Użycie:  python3 build_plan.py Lekarski_III_07.12.pdf
Każdy wiersz PDF to zajęcia cotygodniowe: dzień tygodnia, godziny, zakres dat (od–do),
przedmiot i grupa w jednej z kolumn W (cały rok) / S (seminarium) / Ćw (ćwiczenia).
Kolumna „Wyjątki” to wolny tekst – nie jest interpretowana, tylko pokazywana przy zajęciach.
"""
import json, os, re, sys
import pdfplumber

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(BASE, '..', '..', 'kalendarz', 'plan.json'))
DNI = ['poniedziałek', 'wtorek', 'środa', 'czwartek', 'piątek', 'sobota', 'niedziela']
clean = lambda s: re.sub(r'\s+', ' ', (s or '').replace('\n', ' ')).strip()


def legend(pdf):
    """Legenda na końcu PDF: „liczba  skrót  -  pełna nazwa  adres”.
    Czytana po znakach z pozycją x, bo długie nazwy w PDF nachodzą na kolumnę adresu."""
    out = {}
    for page in pdf.pages[-2:]:
        words = page.extract_words(keep_blank_chars=False)
        addr = [w for w in words if re.match(r'^(ul|al|pl)\.', w['text'])]
        dash = [w for w in words if w['text'] in ('-', '–')]
        if not addr or not dash:
            continue
        xs = [round(w['x0']) for w in addr]
        ax = max(set(xs), key=xs.count) - 1  # najczęstsza pozycja kolumny adresu
        lines = {}
        for c in page.chars:
            lines.setdefault(round(c['top']), []).append(c)
        rows = []
        for top in sorted(lines):
            cs = lines[top]  # kolejność z PDF: komórka po komórce (nazwa może nachodzić na adres)
            segs, cur = [], []
            for c in cs:
                if cur and (c['x0'] < cur[-1]['x0'] - 1 or c['x0'] - cur[-1]['x1'] > 8):
                    segs.append(cur); cur = []
                cur.append(c)
            if cur: segs.append(cur)
            join = lambda cc: clean(''.join((' ' if i and c['x0'] - cc[i - 1]['x1'] > 1.2 else '') + c['text'] for i, c in enumerate(cc)))
            left = ' '.join(join(g) for g in segs if g[0]['x0'] < ax)
            right = ' '.join(join(g) for g in segs if g[0]['x0'] >= ax)
            m = re.match(r'^\s*\d*\s*(\S.*?)\s+[-–]\s+', left + ' ')
            rows.append((m, left, right))
        last = None
        for m, left, right in rows:
            if m and len(m.group(1)) <= 25 and not m.group(1).lower().startswith('kolor'):
                key = m.group(1).strip()
                nazwa = re.sub(r'^\s*\d*\s*' + re.escape(key) + r'\s*[-–]\s*', '', left).strip()
                out[key] = {'nazwa': nazwa, 'adres': right}
                last = key
            elif last and right and not out[last]['adres']:
                out[last]['adres'] = right
    return out


def main(path):
    pdf = pdfplumber.open(path)
    rows, skipped = [], []
    for page in pdf.pages:
        for tb in page.extract_tables():
            for r in tb:
                if len(r) != 14 or clean(r[0]) not in DNI:
                    if r and clean(r[0]) and clean(r[0]) not in ('Dzień tygodnia',) and len(r) == 14:
                        skipped.append(r)
                    continue
                dz, gh, gm, kh, km, od, do, wyj, nazwa, w, s, cw, miejsce, sala = [clean(x) for x in r]
                if not re.match(r'\d{4}-\d\d-\d\d$', od) or not re.match(r'\d{4}-\d\d-\d\d$', do):
                    skipped.append(r); continue
                typ, gr = ('W', w) if w else ('S', s) if s else ('Ćw', cw)
                rows.append({'d': DNI.index(dz), 'od': f'{int(gh):02d}:{int(gm):02d}', 'do': f'{int(kh):02d}:{int(km):02d}',
                             'dOd': od, 'dDo': do, 'p': nazwa, 't': typ, 'g': gr, 'm': miejsce, 's': sala, 'x': wyj})
    head = pdf.pages[0].extract_text() or ''
    miejsca = legend(pdf)
    sem = re.search(r'Harmonogram zajęć - (.+)', head)
    out = {'zrodlo': os.path.basename(path), 'opis': clean(sem.group(1)) if sem else '',
           'kierunek': 'Lekarski', 'rok': 3,
           'utworzono': str((pdf.metadata or {}).get('CreationDate', '')),
           'url': os.environ.get('PLAN_URL', ''), 'miejsca': miejsca, 'zajecia': rows}
    brak = sorted({r['m'] for r in rows} - set(miejsca))
    if brak: print('miejsca bez opisu w legendzie:', brak)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(len(rows), 'zajęć ->', OUT, '| pominięte wiersze:', len(skipped))
    for r in skipped[:10]: print('  pominięty:', r)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, 'Lekarski_III_07.12.pdf'))
