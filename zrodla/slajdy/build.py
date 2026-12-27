#!/usr/bin/env python3
"""Składa dane przeglądarki slajdów: slajdy/dane.js + obrazy slajdy/pliki/<klucz>/<NNN>.webp.

    SLAJDY_PDF=/katalog/z/pdf python3 build.py            brakujące obrazy + dane.js
    SLAJDY_PDF=/katalog/z/pdf python3 build.py pf-ogtt    renderuje od nowa podane prezentacje

PDF-y (nazwane <klucz>.pdf, patrz tematy.py) nie są w repo. Prezentacje, których obrazy już są,
nie wymagają PDF-a. Potrzebne: pdftoppm, pdfinfo (poppler) i Pillow."""
import io, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from tematy import PLIKI, TEMATY

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', 'slajdy')
PDF = os.environ.get('SLAJDY_PDF', '/tmp/pdf')
SZER, JAKOSC = 1280, 62


def stron(pdf):
    return int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', pdf], capture_output=True, text=True, check=True).stdout)[1])


def render(zad):
    from PIL import Image
    pdf, nr, cel = zad
    ppm = subprocess.run(['pdftoppm', '-f', str(nr), '-l', str(nr), '-scale-to-x', str(SZER), '-scale-to-y', '-1', pdf],
                         capture_output=True, check=True).stdout
    Image.open(io.BytesIO(ppm)).convert('RGB').save(cel, 'WEBP', quality=JAKOSC, method=4)


def obrazy(klucz):
    d = os.path.join(OUT, 'pliki', klucz)
    return sorted(f for f in os.listdir(d) if f.endswith('.webp')) if os.path.isdir(d) else []


def main():
    od_nowa, zadania = set(sys.argv[1:]), []
    assert od_nowa <= set(PLIKI), od_nowa - set(PLIKI)
    for k in PLIKI:
        if obrazy(k) and k not in od_nowa:
            continue
        pdf = os.path.join(PDF, k + '.pdf')
        if not os.path.exists(pdf):
            sys.exit(f'Brak {pdf} (na Dysku: „{PLIKI[k][1]}”)')
        d = os.path.join(OUT, 'pliki', k)
        os.makedirs(d, exist_ok=True)
        for f in obrazy(k):
            os.remove(os.path.join(d, f))
        zadania += [(pdf, i, os.path.join(d, f'{i:03d}.webp')) for i in range(1, stron(pdf) + 1)]
    with ThreadPoolExecutor(os.cpu_count()) as ex:
        list(ex.map(render, zadania))

    n = {k: len(obrazy(k)) for k in PLIKI}
    uzyte, dane = {k: set() for k in PLIKI}, []
    for pid, p in TEMATY.items():
        tematy = []
        for t in p['tematy']:
            pr = []
            for k, a, b in t['prezentacje']:
                a, b = a or 1, b or n[k]
                assert 1 <= a <= b <= n[k], (t['id'], k, a, b, n[k])
                uzyte[k] |= set(range(a, b + 1))
                pr.append({'k': k, 'n': PLIKI[k][0], 'od': a, 'do': b})
            tematy.append({'id': t['id'], 't': t['tytul'], 'dz': t['dzial'], 'nt': t['notatka'], 'pr': pr})
        assert len({t['id'] for t in tematy}) == len(tematy)
        dane.append({'id': pid, 'nazwa': p['nazwa'], 'zakres': p['zakres'], 'tematy': tematy})
    for k in PLIKI:  # każdy slajd musi być w jakimś temacie
        assert uzyte[k] == set(range(1, n[k] + 1)), (k, 'slajdy bez tematu:', sorted(set(range(1, n[k] + 1)) - uzyte[k]))
    with open(os.path.join(OUT, 'dane.js'), 'w', encoding='utf-8') as f:
        f.write('/* WYGENEROWANE przez zrodla/slajdy/build.py – nie edytuj ręcznie. */\nwindow.STK_SLAJDY = '
                + json.dumps(dane, ensure_ascii=False, separators=(',', ':')) + ';\n')
    for p in dane:
        print(p['nazwa'], len(p['tematy']), 'tematów,', sum(x['do'] - x['od'] + 1 for t in p['tematy'] for x in t['pr']), 'slajdów')


if __name__ == '__main__':
    main()
