#!/usr/bin/env python3
"""Składa dermatologia/egzamin/index.html (notatki) z fragmentów rozdzialy/*.html i kopiuje zdjęcia.
Uruchom w tym katalogu:  python3 build.py   (wymaga Pillow; zdjęcia czyta z /tmp/derm/img/<wykład>/ – patrz README, sekcja Dermatologia)."""
import os, re, glob, json, html, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'wspolne'))
import czytelnosc   # styl notatek v2: porcje, podpunkty (sprawdza, że treść się nie zmieniła)
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', 'dermatologia', 'egzamin')
IMGSRC = os.environ.get('DERM_IMG', '/tmp/derm/img')
NOWACSS = open(os.path.join(HERE, '..', 'patomorfologia', 'nowa', 'nowa.css'), encoding='utf-8').read()
os.makedirs(os.path.join(OUT, 'img'), exist_ok=True)
_meta = {}
def copy_img(lec, idx):
    dst = os.path.join(OUT, 'img', f'{lec}-{idx}.jpg')
    if os.path.exists(dst): return
    if lec not in _meta:
        _meta[lec] = {m['idx']: m for m in json.load(open(os.path.join(IMGSRC, lec, 'meta.json')))}
    m = _meta[lec][int(idx)]
    im = Image.open(os.path.join(IMGSRC, lec, m['file'])).convert('RGB')
    im.thumbnail((900, 900))
    im.save(dst, 'JPEG', quality=78, optimize=True)
def fig(m):
    lec, idx, cap = m.group(1), m.group(2), m.group(3)
    copy_img(lec, idx)
    return f'<figure><img loading="lazy" src="img/{lec}-{idx}.jpg" alt="{html.escape(re.sub("<[^>]+>","",cap),quote=True)}"><figcaption>{cap}</figcaption></figure>'
chapters = []
for f in sorted(glob.glob(os.path.join(HERE, 'rozdzialy', '*.html'))):
    t = open(f, encoding='utf-8').read()
    t = re.sub(r'^<!--.*?-->\n', '', t, count=1, flags=re.S)
    t = re.sub(r'\[\[fig ([a-z_0-9]+)-(\d+)\|(.*?)\]\]', fig, t)
    t = re.sub(r'\[\[miniquiz (.*?)\]\]', lambda m: f'<div class="mq" data-s="{html.escape(m.group(1),quote=True)}"></div>', t)
    t = czytelnosc.przetworz(t)
    cid = re.search(r'<!-- id: (\w+)', open(f, encoding='utf-8').read()).group(1)
    h2 = re.search(r'<h2>(.*?)</h2>', t).group(1)
    num = re.search(r'<span>(Rozdział \d+)</span>', t).group(1)
    steps = re.findall(r'<section class="step" id="([^"]+)">.*?<h3>(.*?)</h3>', t, flags=re.S)
    chapters.append((cid, num, h2, steps, t))
toc = ''.join(f'<div class="tc"><a class="tch" href="#c-{c[0]}">{c[1]}. {re.sub(r"^Rozdział \d+. ","",c[2])}</a>' + ''.join(f'<a href="#{i}">{re.sub("<[^>]+>","",n)}</a>' for i, n in c[3]) + '</div>' for c in chapters)
body = ''.join(f'<section class="chap" id="c-{c[0]}">{c[4]}</section>' for c in chapters)
TPL = open(os.path.join(HERE, 'szablon_notatek.html'), encoding='utf-8').read()
page = TPL.replace('{{NOWACSS}}', NOWACSS).replace('{{TOC}}', toc).replace('{{BODY}}', body)
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(page)
print('OK', len(chapters), 'rozdziałów,', len(os.listdir(os.path.join(OUT, 'img'))), 'zdjęć,', len(page)//1024, 'KB')
