#!/usr/bin/env python3
"""Składa patofizjologia/kolokwium-1/prezentacje/index.html („Notatka z prezentacji”) z rozdzialy/*.html i pytania.py.
Treść = wyłącznie slajdy z Dysku (Studia/Patofizjologia/Prezki) (bez zmian i dopisków). Uruchom w tym katalogu:  python3 build.py"""
import os, re, glob, sys, html, zlib, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'wspolne')); sys.path.insert(0, HERE)
import czytelnosc, pytania
OUT = os.path.join(HERE, '..', '..', '..', 'patofizjologia', 'kolokwium-1', 'prezentacje')
NOWACSS = open(os.path.join(HERE, '..', '..', 'patomorfologia', 'nowa', 'nowa.css'), encoding='utf-8').read()
os.makedirs(OUT, exist_ok=True)

def pytanie(q, a, bledne, wyj):
    opcje = [(a, 1)] + [(b, 0) for b in bledne]
    random.Random(zlib.crc32(q.encode('utf-8'))).shuffle(opcje)
    btn = ''.join(f'<button type="button" class="o" data-ok="{ok}"><b>{"ABCDE"[i]}</b><span>{html.escape(t)}</span></button>' for i, (t, ok) in enumerate(opcje))
    return (f'<div class="arq"><p class="arp">{html.escape(q)}</p><div class="aro">{btn}</div>'
            f'<div class="are" hidden><b>Poprawna: {html.escape(a)}.</b> {html.escape(wyj)}</div></div>')

chapters = []
for f in sorted(glob.glob(os.path.join(HERE, 'rozdzialy', '*.html'))):
    raw = open(f, encoding='utf-8').read()
    cid = re.search(r'<!-- id: (\w+)', raw).group(1)
    t = re.sub(r'^<!--.*?-->\n', '', raw, count=1, flags=re.S)
    t = czytelnosc.przetworz(t)
    pyt = pytania.PYTANIA[cid]
    assert 10 <= len(pyt) <= 15, (cid, len(pyt))
    for q in pyt: assert len(q[2]) == 4, q[0]
    blok = (f'<div class="ar" id="{cid}-pytania"><div class="arh"><b>Pytania kontrolne</b><small>{len(pyt)} pytań jednokrotnego wyboru w stylu puli, na podstawie slajdów tego tematu</small></div>'
            + ''.join(pytanie(*p) for p in pyt) + '</div>')
    t = t + blok
    h2 = re.search(r'<h2>(.*?)</h2>', t).group(1)
    num = re.search(r'<span>(Temat \d+)</span>', t).group(1)
    steps = re.findall(r'<section class="step" id="([^"]+)">.*?<h3>(.*?)</h3>', t, flags=re.S)
    steps.append((cid + '-pytania', 'Pytania kontrolne'))
    chapters.append((cid, num, h2, steps, t))
toc = ''.join(f'<div class="tc"><a class="tch" href="#c-{c[0]}">{c[1]}. {c[2]}</a>' + ''.join(f'<a href="#{i}">{re.sub("<[^>]+>","",n)}</a>' for i, n in c[3]) + '</div>' for c in chapters)
body = ''.join(f'<section class="chap" id="c-{c[0]}">{c[4]}</section>' for c in chapters)
page = open(os.path.join(HERE, 'szablon.html'), encoding='utf-8').read().replace('{{NOWACSS}}', NOWACSS).replace('{{TOC}}', toc).replace('{{BODY}}', body)
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(page)
print('OK', len(chapters), 'tematów,', sum(len(pytania.PYTANIA[c[0]]) for c in chapters), 'pytań,', len(page)//1024, 'KB')
