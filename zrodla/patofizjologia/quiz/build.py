#!/usr/bin/env python3
"""Składa patofizjologia/kolokwium-1/data.json (quiz) z dane_a.py, dane_b.py, dane_c.py (wygenerowane z pula.html + nowy plik z Dysku).
Edytuj pytania TU, nie w data.json. Uruchom w tym katalogu:  python3 build.py
quiz.html (kopia quizu patomorfologii, klucze stk:patofizjologia:k1:q_*) edytuje się bezpośrednio."""
import os, sys, json, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import dane_a, dane_b, dane_c
OUT = os.path.join(HERE, '..', '..', '..', 'patofizjologia', 'kolokwium-1', 'data.json')
SEKCJE = ['Wrodzone wady metabolizmu aminokwasów', 'Dna moczanowa i kwas moczowy', 'Węglowodany, insulina i cukrzyca',
          'OGTT, rozpoznanie i powikłania cukrzycy', 'Lipidy i dyslipidemie', 'Otyłość i zespół metaboliczny', 'Wysiłek fizyczny',
          'Nadciśnienie tętnicze', 'Miażdżyca, choroba wieńcowa i ryzyko sercowo-naczyniowe', 'Niewydolność serca i wady serca',
          'Zapalenie i odporność (poza slajdami K1)']
G = json.load(open(os.path.join(HERE, 'pula_g.json'), encoding='utf-8'))
wszystkie = dane_a.A + dane_b.B + dane_c.C1 + dane_c.C2
widziane = set(); qs = []
for q in sorted(wszystkie, key=lambda x: (x['s'], x['nr'] or 0)):
    assert len(q['o']) == len(q['w']) >= 2 and q['c'], q['q']
    klucz = re.sub(r'\W+', ' ', q['q'].lower()) + '|' + '|'.join(sorted(re.sub(r'\W+', ' ', o.lower()) for o in q['o']))
    assert klucz not in widziane, ('duplikat', q['q'])
    widziane.add(klucz)
    g = q['g'] or G.get(str(q['nr']), '')
    qs.append(dict(id=len(qs), s=q['s'], p=0, q=q['q'], o=q['o'], c=q['c'], u=bool(q['u']), f=False, e=q['e'], n='',
                   on=[''] * len(q['o']), x=[], w=q['w'], g=g, ps=bool(q['ps'])))
data = dict(sections=SEKCJE, qs=qs, blocks={})
json.dump(data, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('OK', len(qs), 'pytań,', sum(1 for q in qs if q['u']), 'niepewnych,', sum(1 for q in qs if q['ps']), 'poza slajdami;',
      [sum(1 for q in qs if q['s'] == i) for i in range(len(SEKCJE))])
