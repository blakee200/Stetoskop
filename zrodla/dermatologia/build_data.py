#!/usr/bin/env python3
"""Buduje dermatologia/egzamin/data.json z pula_raw.json (wynik parse_pula.py).
Pytania bez klucza w źródle pomijamy, poza kilkoma, których odpowiedź da się jednoznacznie wywnioskować (OVR).
Treść, wyjaśnienia i poprawione klucze nakłada popraw_pule.py z plików pula/*.txt (tam się edytuje pulę)."""
import json, os
from popraw_pule import zastosuj
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', 'dermatologia', 'egzamin', 'data.json')
raw = json.load(open(os.path.join(HERE, 'pula_raw.json'), encoding='utf-8'))
# indeks w pula_raw -> litera klucza (uzupełniony przeze mnie; oznaczane tagiem „klucz uzupełniony”)
OVR = {19: 'A', 201: 'E', 417: 'C', 462: 'A', 469: 'A'}
sections = []
qs = []
for i, r in enumerate(raw):
    ans = r.get('ans')
    f = False
    if not ans:
        if i not in OVR: continue
        ans = [OVR[i]]; f = True
    opts = list(r['o']); idx = 'ABCDE'.index(ans[0])
    keep = [k for k, o in enumerate(opts) if o.strip() or k == idx]
    if i == 201: keep = [0, 1, 2, 4]
    if idx not in keep: continue
    if r['s'] not in sections: sections.append(r['s'])
    qs.append({'id': len(qs), 's': sections.index(r['s']), 'p': r['p'], 'q': r['q'].strip(),
               'o': [opts[k].strip() for k in keep], 'c': [keep.index(idx)], 'u': False, 'f': f,
               'e': '', 'n': '', 'on': [''] * len(keep), 'x': []})
qs, dup = zastosuj(qs)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump({'sections': sections, 'qs': qs, 'dup': dup, 'blocks': {}}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(qs), 'pytań,', len(sections), 'działów')
