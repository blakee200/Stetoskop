"""Wpina poprawki puli patomorfologii (kolokwium 2) do data.json.

Pliki b*.py w tym katalogu definiują słownik P: id pytania -> poprawki:
  q  – poprawiona treść pytania (tylko literówki / rozjechany tekst),
  o  – {indeks: poprawiona treść opcji},
  e  – wyjaśnienie ogólne (podsumowanie),
  w  – lista wyjaśnień każdej opcji (ta sama długość co o),
  x  – klucze tabel „Szerzej” (blocks),
  c  – klucz (tylko gdy użytkownik sam go poprawił w trybie admina).
Klucza odpowiedzi poza tym nie zmieniamy.  Uruchom: python3 apply.py
"""
import glob, importlib.util, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', '..', '..', 'patomorfologia', 'kolokwium-2', 'data.json')

d = json.load(open(DATA, encoding='utf-8'))
qs = d['qs']
err = 0
n = 0
for f in sorted(glob.glob(os.path.join(HERE, 'b*.py'))):
    spec = importlib.util.spec_from_file_location(os.path.basename(f)[:-3], f)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    for i, p in m.P.items():
        q = qs[i]
        assert q['id'] == i
        if 'q' in p: q['q'] = p['q']
        for k, v in p.get('o', {}).items(): q['o'][k] = v
        if 'c' in p: q['c'] = p['c']
        if 'e' in p: q['e'] = p['e']
        if 'x' in p:
            bad = [k for k in p['x'] if k not in d['blocks']]
            if bad: print(f'{f}: #{i} nieznana tabela {bad}'); err += 1
            q['x'] = p['x']
        if 'w' in p:
            if len(p['w']) != len(q['o']):
                print(f'{f}: #{i} w={len(p["w"])} o={len(q["o"])}'); err += 1
            q['w'] = p['w']
        n += 1
if err: sys.exit(1)
json.dump(d, open(DATA, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('poprawiono', n, 'pytań; z wyjaśnieniem każdej opcji:', sum(1 for q in qs if q.get('w')), '/', len(qs))
