#!/usr/bin/env python3
"""Składa choroby-wewnetrzne/badanie-fizykalne/index.html z rozdzialy/*.html, svg/*.svg i audio (dzwieki.py).
Uruchom w tym katalogu:  python3 dzwieki.py  (raz, generuje nagrania i wykresy fal)  oraz  python3 build.py
Makra w rozdziałach:  [[svg nazwa|podpis]]  (svg/nazwa.svg wstawiany inline)   [[audio id|podpis]]  (audio/id.mp3 + svg/fala-id.svg)"""
import os, re, glob, html, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'wspolne'))
import czytelnosc
OUT = os.path.join(HERE, '..', '..', 'choroby-wewnetrzne', 'badanie-fizykalne')
NOWACSS = open(os.path.join(HERE, '..', 'patomorfologia', 'nowa', 'nowa.css'), encoding='utf-8').read()
rd = lambda n: open(os.path.join(HERE, 'svg', n + '.svg'), encoding='utf-8').read()
def svg(m):
    return f'<figure class="fsch">{rd(m.group(1))}<figcaption>{m.group(2)}</figcaption></figure>'
def audio(m):
    i, cap = m.group(1), m.group(2)
    assert os.path.exists(os.path.join(OUT, 'audio', i + '.mp3')), i
    return (f'<figure class="snd"><div class="snh">🔊 Posłuchaj <small>(nagranie syntetyczne)</small></div>'
            f'<audio controls preload="none" src="audio/{i}.mp3"></audio>{rd("fala-" + i)}<figcaption>{cap}</figcaption></figure>')
chapters = []
for f in sorted(glob.glob(os.path.join(HERE, 'rozdzialy', '*.html'))):
    raw = open(f, encoding='utf-8').read()
    t = re.sub(r'^<!--.*?-->\n', '', raw, count=1, flags=re.S)
    t = re.sub(r'\[\[svg ([\w-]+)\|(.*?)\]\]', svg, t)
    t = re.sub(r'\[\[audio ([\w-]+)\|(.*?)\]\]', audio, t)
    t = czytelnosc.przetworz(t)
    cid = re.search(r'<!-- id: (\w+)', raw).group(1)
    h2 = re.search(r'<h2>(.*?)</h2>', t).group(1)
    num = re.search(r'<span>(Rozdział \d+)</span>', t).group(1)
    steps = re.findall(r'<section class="step" id="([^"]+)">.*?<h3>(.*?)</h3>', t, flags=re.S)
    chapters.append((cid, num, h2, steps, t))
toc = ''.join(f'<div class="tc"><a class="tch" href="#c-{c[0]}">{c[1]}. {re.sub(r"^Rozdział \d+. ","",c[2])}</a>' + ''.join(f'<a href="#{i}">{re.sub("<[^>]+>","",n)}</a>' for i, n in c[3]) + '</div>' for c in chapters)
body = ''.join(f'<section class="chap" id="c-{c[0]}">{c[4]}</section>' for c in chapters)
TPL = open(os.path.join(HERE, 'szablon_notatek.html'), encoding='utf-8').read()
page = TPL.replace('{{NOWACSS}}', NOWACSS).replace('{{TOC}}', toc).replace('{{BODY}}', body)
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(page)
print('OK', len(chapters), 'rozdziałów,', len(page) // 1024, 'KB')
