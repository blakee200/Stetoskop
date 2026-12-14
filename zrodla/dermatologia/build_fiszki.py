#!/usr/bin/env python3
"""Buduje dermatologia/egzamin/fiszki.json z fiszki_dane.py i kopiuje brakujące zdjęcia (jak build.py)."""
import os, json
from PIL import Image
from fiszki_dane import D, IMG
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', 'dermatologia', 'egzamin')
SRC = os.environ.get('DERM_IMG', '/tmp/derm/img')
cards = []
for lec, idx, k in IMG:
    dst = os.path.join(OUT, 'img', f'{lec}-{idx}.jpg')
    if not os.path.exists(dst):
        m = {x['idx']: x for x in json.load(open(os.path.join(SRC, lec, 'meta.json')))}[idx]
        im = Image.open(os.path.join(SRC, lec, m['file'])).convert('RGB'); im.thumbnail((900, 900)); im.save(dst, 'JPEG', quality=78, optimize=True)
    x = D[k]
    cards.append({'id': f'{lec}-{idx}', 'img': f'img/{lec}-{idx}.jpg', 'k': k, 'd': x['n'], 'c': x['c'], 'r': x['r'], 'ch': x['ch']})
ch = {'semiotyka': 'Semiotyka i inne', 'luszczyca': 'Łuszczyca i rogowacenia', 'bakteryjne': 'Choroby bakteryjne', 'kila': 'Kiła', 'wirusowe': 'Choroby wirusowe', 'grzybice': 'Grzybice', 'alergiczne': 'Choroby alergiczne', 'nowotwory': 'Nowotwory skóry'}
json.dump({'groups': ch, 'cards': cards}, open(os.path.join(OUT, 'fiszki.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(cards), 'fiszek,', len(D), 'chorób')
