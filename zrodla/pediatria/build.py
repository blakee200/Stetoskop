#!/usr/bin/env python3
"""Składa pediatria/csm-1/index.html (notatka CSM 1) z rozdzialy/*.html oraz plik fiszek Anki.
Uruchom w tym katalogu:  python3 build.py
Wejście: rozdzialy/*.html (makro [[pytania abcde|sample|bls]] w rozdziale 4), pytania.py, fiszki.py.
Wyjście: ../../pediatria/csm-1/index.html, ../../pediatria/csm-1/fiszki-anki.txt (+ kopia w /mnt/project-files/fiszki/, jeśli istnieje)."""
import os, re, glob, html, sys, zlib, random, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'wspolne')); sys.path.insert(0, HERE)
import czytelnosc
import pytania as P, fiszki as F
OUT = os.path.join(HERE, '..', '..', 'pediatria', 'csm-1')
NOWACSS = open(os.path.join(HERE, '..', 'patomorfologia', 'nowa', 'nowa.css'), encoding='utf-8').read()
os.makedirs(OUT, exist_ok=True)

def ar_pytanie(q, a, bledne, wyj):
    opcje = [(a, 1)] + [(b, 0) for b in bledne]
    random.Random(zlib.crc32(q.encode('utf-8'))).shuffle(opcje)
    btn = ''.join(f'<button type="button" class="o" data-ok="{ok}"><b>{"ABCDE"[i]}</b><span>{html.escape(t)}</span></button>' for i, (t, ok) in enumerate(opcje))
    return (f'<div class="arq"><p class="arp">{html.escape(q)}</p><div class="aro">{btn}</div>'
            f'<div class="are" hidden><b>Poprawna: {html.escape(a)}.</b> {html.escape(wyj)}</div></div>')
def ar_blok(pyt, tytul, podpis):
    return (f'<div class="ar"><div class="arh"><b>{html.escape(tytul)}</b><small>{html.escape(podpis)}</small></div>'
            + ''.join(ar_pytanie(*p) for p in pyt) + '</div>')
ZESTAWY = {'abcde': (P.ABCDE, 'Ocena ABCDE'), 'sample': (P.SAMPLE, 'Wywiad SAMPLE'), 'bls': (P.BLS, 'BLS u dziecka')}

chapters = []
for f in sorted(glob.glob(os.path.join(HERE, 'rozdzialy', '*.html'))):
    raw = open(f, encoding='utf-8').read()
    cid = re.search(r'<!-- id: (\w+)', raw).group(1)
    t = re.sub(r'^<!--.*?-->\n', '', raw, count=1, flags=re.S)
    if cid == 'pytania':
        t = re.sub(r'\[\[pytania (\w+)\]\]', lambda m: ar_blok(ZESTAWY[m.group(1)][0], ZESTAWY[m.group(1)][1], f'{len(ZESTAWY[m.group(1)][0])} pytań, jednokrotny wybór'), t)
    else:
        t = czytelnosc.przetworz(t)
    h2 = re.search(r'<h2>(.*?)</h2>', t).group(1)
    num = re.search(r'<span>(Rozdział \d+)</span>', t).group(1)
    steps = re.findall(r'<section class="step" id="([^"]+)">.*?<h3>(.*?)</h3>', t, flags=re.S)
    chapters.append((cid, num, h2, steps, t))
toc = ''.join(f'<div class="tc"><a class="tch" href="#c-{c[0]}">{c[1]}. {c[2]}</a>' + ''.join(f'<a href="#{i}">{re.sub("<[^>]+>","",n)}</a>' for i, n in c[3]) + '</div>' for c in chapters)
body = ''.join(f'<section class="chap" id="c-{c[0]}">{c[4]}</section>' for c in chapters)
TPL = open(os.path.join(HERE, 'szablon_notatek.html'), encoding='utf-8').read()
page = TPL.replace('{{NOWACSS}}', NOWACSS).replace('{{TOC}}', toc).replace('{{BODY}}', body)
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(page)

# ---- fiszki Anki (.txt: tabulator, HTML, talia w kolumnie 3, znaczniki w kolumnie 4)
DECK = 'III Rok::Claude::Stetoskop::Pediatria::CSM1'
lines = ['#separator:tab', '#html:true', '#deck column:3', '#tags column:4']
for p, t, z in F.KARTY:
    for s in (p, t): assert '\t' not in s and '\n' not in s
    lines.append('\t'.join([html.escape(p, quote=False), html.escape(t, quote=False), DECK, f'Pediatria::CSM1::{z}']))
txt = '\n'.join(lines) + '\n'
open(os.path.join(OUT, 'fiszki-anki.txt'), 'w', encoding='utf-8').write(txt)
if os.path.isdir('/mnt/project-files/'):
    os.makedirs('/mnt/project-files/fiszki', exist_ok=True)
    open('/mnt/project-files/fiszki/pediatria-csm1-anki.txt', 'w', encoding='utf-8').write(txt)

# ---- quiz (quiz.html + data.json): styl wspólny z quizami patomorfologii i dermatologii.
# Szablon = quiz dermatologii (zsynchronizowany ze wzorcem patomorfologii); ta sama pula 48 pytań co w notatce.
import json
SEKCJE = [(P.ABCDE, 'Ocena ABCDE'), (P.SAMPLE, 'Wywiad SAMPLE'), (P.BLS, 'BLS u dziecka')]
qs = []
for si, (pyt, _) in enumerate(SEKCJE):
    for q, a, bledne, wyj in pyt:
        opcje = [a] + list(bledne)
        qs.append({'id': len(qs), 's': si, 'p': 0, 'q': q, 'o': opcje, 'c': [0], 'u': False, 'f': False, 'e': wyj, 'n': '', 'on': [''] * len(opcje), 'x': []})
json.dump({'sections': [s[1] for s in SEKCJE], 'qs': qs, 'blocks': {}}, open(os.path.join(OUT, 'data.json'), 'w', encoding='utf-8'), ensure_ascii=False)
QT = open(os.path.join(HERE, '..', '..', 'dermatologia', 'egzamin', 'quiz.html'), encoding='utf-8').read()
for a, b in [('content="dermatologia"', 'content="pediatria"'), ('Pula dermatologia – quiz', 'Pediatria – CSM 1 – quiz'),
             ('Interaktywny quiz z puli pytań z dermatologii (semiotyka, choroby skóry, nowotwory, kiła, HIV, STD, kolagenozy).', 'Interaktywny quiz z pediatrii, CSM 1 (ocena ABCDE, wywiad SAMPLE, BLS u dziecka).'),
             ('<h1>Dermatologia – pula pytań</h1>', '<h1>Pediatria – CSM 1: pytania</h1>'),
             ('stk:dermatologia:q_', 'stk:pediatria:csm1:q_'),
             ('<span>str. ${q.p}</span>', '${q.p?`<span>str. ${q.p}</span>`:\'\'}'),
             ('Wybierasz działy', 'Wybierasz zestawy')]:
    if a in QT: QT = QT.replace(a, b)
    else: print('UWAGA: brak w szablonie:', a[:40])
open(os.path.join(OUT, 'quiz.html'), 'w', encoding='utf-8').write(QT)
npyt = sum(len(v[0]) for v in ZESTAWY.values())
print('OK', len(chapters), 'rozdziałów,', npyt, 'pytań,', len(F.KARTY), 'fiszek,', len(page)//1024, 'KB')
