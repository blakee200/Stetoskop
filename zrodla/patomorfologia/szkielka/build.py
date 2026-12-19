#!/usr/bin/env python3
"""Buduje patomorfologia/kolokwium-2/szkielka.json (+ zdjęcia img/szk-*.jpg) z dane.py.
Zdjęcia: wyciągnięte z PDF-ów slajdów  `pdfimages -all -p <pdf> <prefiks>`; katalog z PNG podaj w SZK_IMG (domyślnie /tmp/w/x).
Już skopiowane zdjęcia są pomijane."""
import os, json
from PIL import Image
from dane import GRUPY, KARTY, NOTATKA
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', '..', 'patomorfologia', 'kolokwium-2')
SRC = os.environ.get('SZK_IMG', '/tmp/w/x')
APK = os.environ.get('SZK_APKG', '/tmp/w/apkg')   # rozpakowana talia .apkg (plik `media` mapuje numery na nazwy)
MEDIA = {v: k for k, v in json.load(open(os.path.join(APK, 'media'))).items()} if os.path.exists(os.path.join(APK, 'media')) else {}
cards = []
for k in KARTY:
    imgs = []
    for src, name, cap in k['img']:
        dst = os.path.join(OUT, 'img', f'szk-{name}.jpg')
        if not os.path.exists(dst):
            im = Image.open(os.path.join(APK, MEDIA[src[4:] + '.jpg']) if src.startswith('apk:') else os.path.join(SRC, src + '.png')).convert('RGB')
            if name.startswith('cin'): im = im.crop((0, 0, im.width, int(im.height * .905)))  # bez podpisu „CIN …” ze slajdu
            im.thumbnail((1000, 1000)); im.save(dst, 'JPEG', quality=82, optimize=True)
        imgs.append({'s': f'img/szk-{name}.jpg', 'c': cap})
    cards.append({'id': k['id'], 'kol': k.get('kol', 0), 'ch': k['ch'], 'd': k['d'], 'img': imgs, 'pre': k.get('pre', len(k['img'])), 'co': k['co'], 'po': k['po'], 'r': k['r'], 'sl': k['sl']})
json.dump({'groups': GRUPY, 'notes': NOTATKA, 'cards': cards}, open(os.path.join(OUT, 'szkielka.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(cards), 'fiszek')
