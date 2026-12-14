import xml.etree.ElementTree as ET, html, re, shutil, os, unicodedata

# Ścieżki względne: zrodla/patomorfologia/build.py -> wynik w /patomorfologia/kolokwium-2/ (strona Vercel)
BASE = os.path.dirname(os.path.abspath(__file__))
XML = os.path.join(BASE, 'docs-xml')
OUT = os.path.normpath(os.path.join(BASE, '..', '..', 'patomorfologia', 'kolokwium-2'))
# Obrazy są już w /patomorfologia/kolokwium-2/img/<id>.jpg; assets.txt mapuje id bloku z Docs -> plik.
IMG = {}
for l in open(f'{BASE}/assets.txt'):
    b, h = l.split()
    IMG[b] = 'img/' + b + '.jpg'

NOTES = [
    ('n06', '06', 'Układ płciowy żeński', 'a936b7ce-384d', '14034f70-9b5c-4fcc-81d6-8ade92158633'),
    ('n07', '07', 'Pierś', '009c5686-67c9', '8d3c0ebd-dfdb-441e-bee8-495ca41fb99d'),
    ('n08', '08', 'Układ płciowy męski', '2d487c01-45c6', '4fe468fe-538d-43a4-80df-5cff86f8ee36'),
    ('n09', '09', 'Skóra', 'cc1d76c2-18e5', '03444442-f4dc-4be4-a7ef-d451d4a8d9e6'),
    ('n10', '10', 'Tarczyca i nadnercza', '4c1e130b-51fe', 'e908a397-be8b-40df-b306-56f75402b91f'),
]
PROJ2SEC = {n[4]: n[0] for n in NOTES}
UNKNOWN = set()


def slug(s, prefix):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return prefix + '-' + re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:60]


def inline(el):
    out = []
    if el.text:
        out.append(html.escape(el.text))
    for ch in el:
        t = ch.tag
        inner = inline(ch)
        if t == 'bold':
            out.append(f'<strong>{inner}</strong>')
        elif t == 'italic':
            out.append(f'<em>{inner}</em>')
        elif t == 'link':
            out.append(f'<a href="{html.escape(ch.get("href"))}" target="_blank" rel="noopener">{inner}</a>')
        elif t == 'text':
            out.append(inner)
        else:
            UNKNOWN.add('inline:' + t)
            out.append(inner)
        if ch.tail:
            out.append(html.escape(ch.tail))
    return ''.join(out)


def para_inline(p):
    parts = []
    for ch in p:
        t = ch.tag
        if t == 'text':
            parts.append(inline(ch))
        elif t == 'date':
            parts.append(f'<time>{ch.get("value")}</time>')
        elif t == 'mention':
            if ch.get('user'):
                parts.append(f'<span class="who">{html.escape(ch.get("name", ""))}</span>')
            else:
                ref = ch.get('ref', '')
                if ref.startswith('project/'):
                    sec = PROJ2SEC.get(ref.split('/', 1)[1])
                    parts.append(f'<a href="#{sec}">{html.escape(ch.get("title", ""))}</a>')
                else:
                    parts.append(f'<a href="#pula">{html.escape(ch.get("label", "Pula pytań"))}</a>')
        elif t == 'media':
            pass
        else:
            UNKNOWN.add('para:' + t)
    return ''.join(parts)


class R:
    def __init__(self, prefix):
        self.prefix = prefix
        self.toc = []  # (level, id, text)
        self.used = set()

    def block(self, el, top=False):
        t = el.tag
        if t == 'paragraph':
            medias = [c for c in el if c.tag == 'media']
            if medias:
                return ''.join(
                    f'<figure><img loading="lazy" src="{IMG[m.get("blob").split("/",1)[1]]}" alt="{html.escape(m.get("alt",""))}"></figure>'
                    for m in medias) + (f'<p>{para_inline(el)}</p>' if para_inline(el).strip() else '')
            body = para_inline(el)
            lvl = el.get('heading')
            if lvl:
                lvl = int(lvl)
                plain = re.sub('<[^>]+>', '', body)
                hid = slug(html.unescape(plain), self.prefix)
                while hid in self.used:
                    hid += '-x'
                self.used.add(hid)
                if lvl in (2, 3):
                    self.toc.append((lvl, hid, html.unescape(plain)))
                if lvl == 1:
                    return f'<h1 id="{hid}">{body}</h1>'
                return f'<h{lvl} id="{hid}">{body}</h{lvl}>'
            if not body.strip():
                return ''
            return f'<p>{body}</p>'
        if t == 'media':
            return f'<figure><img loading="lazy" src="{IMG[el.get("blob").split("/",1)[1]]}" alt="{html.escape(el.get("alt",""))}"></figure>'
        if t == 'list':
            tag = 'ol' if el.get('kind') == 'ordered' else 'ul'
            return f'<{tag}>' + ''.join(self.block(c) for c in el) + f'</{tag}>'
        if t == 'listItem':
            kids = list(el)
            # single paragraph -> render inline to keep lists compact
            if len(kids) == 1 and kids[0].tag == 'paragraph' and not kids[0].get('heading'):
                return f'<li>{para_inline(kids[0])}</li>'
            inner = []
            for i, c in enumerate(kids):
                if i == 0 and c.tag == 'paragraph':
                    inner.append(para_inline(c))
                else:
                    inner.append(self.block(c))
            return '<li>' + ''.join(inner) + '</li>'
        if t == 'blockquote':
            return '<blockquote>' + ''.join(self.block(c) for c in el) + '</blockquote>'
        if t == 'table':
            rows = list(el)
            out = ['<div class="tw"><table>']
            head_done = False
            for i, r in enumerate(rows):
                cells = list(r)
                is_head = all(c.get('header') == 'true' for c in cells)
                if is_head and i == 0:
                    out.append('<thead><tr>' + ''.join(f'<th>{self.cell(c)}</th>' for c in cells) + '</tr></thead><tbody>')
                    head_done = True
                else:
                    if i == 0:
                        out.append('<tbody>')
                        head_done = True
                    out.append('<tr>' + ''.join(
                        (f'<th>{self.cell(c)}</th>' if c.get('header') == 'true' else f'<td>{self.cell(c)}</td>') for c in cells) + '</tr>')
            out.append('</tbody></table></div>')
            return ''.join(out)
        UNKNOWN.add('block:' + t)
        return ''

    def cell(self, c):
        kids = list(c)
        if len(kids) == 1 and kids[0].tag == 'paragraph':
            return para_inline(kids[0])
        return ''.join(self.block(k) for k in kids)


def render(node, prefix, skip_byline=True):
    root = ET.parse(f'{XML}/{node}.xml').getroot()
    r = R(prefix)
    kids = list(root)
    parts = []
    for i, k in enumerate(kids):
        if skip_byline and k.tag == 'paragraph' and any(c.tag == 'date' for c in k):
            continue
        parts.append(r.block(k, top=True))
    return ''.join(parts), r.toc


sections = []
nav = []
for sid, nr, name, node, proj in NOTES:
    body, toc = render(node, sid)
    sections.append(f'<section class="note" id="{sid}" data-title="{nr} {html.escape(name)}">{body}</section>')
    nav.append((sid, nr, name, toc))

pula_body, pula_toc = render('ad342ede-0b31', 'pula')

hub = '''<section class="note" id="spis" data-title="Spis notatek">
<h1>Patomorfologia – Kolokwium 2 – hub</h1>
<p>Jedno miejsce na wszystkie notatki do kolokwium 2 i pulę pytań z poprzednich kolokwiów, przypisanych do notatek.</p>
<h2 id="spis-notatki">Notatki</h2>
<div class="tw"><table><thead><tr><th>Nr</th><th>Notatka</th><th>Link</th><th>Fiszki Anki (temat w talii)</th></tr></thead><tbody>
<tr><td>06</td><td>Układ płciowy żeński</td><td><a href="#n06">Patologia układu płciowego żeńskiego – notatka</a></td><td>1. (układ żeński)</td></tr>
<tr><td>07</td><td>Pierś</td><td><a href="#n07">Patologia piersi – notatka</a></td><td>2. Pierś</td></tr>
<tr><td>08</td><td>Układ płciowy męski</td><td><a href="#n08">Patologia układu płciowego męskiego – notatka</a></td><td>3. Układ płciowy męski</td></tr>
<tr><td>09</td><td>Skóra</td><td><a href="#n09">Patologia skóry – notatka</a></td><td>4. Skóra</td></tr>
<tr><td>10</td><td>Tarczyca i nadnercza</td><td><a href="#n10">Patologia tarczycy i nadnerczy – notatka</a></td><td>jeszcze brak</td></tr>
</tbody></table></div>
<p>Talia Anki: III Rok::Claude::Patomorfologia::Kolokwium 2::Notatka</p>
<h2 id="spis-pula">Pula pytań z kolokwiów</h2>
<p>Pytania z poprzednich kolokwiów są w zakładce <a href="#pula">Pula pytań</a>. Każde pytanie ma przypisaną notatkę (06 / 07 / 08), temat, odpowiedź, źródło i status opanowania.</p>
</section>'''


def navhtml():
    o = ['<a class="top" href="#spis">Spis notatek</a>']
    for sid, nr, name, toc in nav:
        sub = ''.join(f'<a class="l{l}" href="#{i}">{html.escape(t)}</a>' for l, i, t in toc if l == 2)
        o.append(f'<details><summary><a href="#{sid}"><b>{nr}</b> {html.escape(name)}</a></summary><div class="sub">{sub}</div></details>')
    sub = ''.join(f'<a class="l{l}" href="#{i}">{html.escape(t)}</a>' for l, i, t in pula_toc if l == 2)
    o.append(f'<details><summary><a href="#pula">Pula pytań</a></summary><div class="sub">{sub}</div></details>')
    return ''.join(o)


import re as _re
lite = open(f'{BASE}/lite.html').read()
lnav=[]; lp=[]
for sec in _re.finditer(r'<section class="note" id="([^"]+)">\s*<h1>(.*?)</h1>(.*?)</section>', lite, _re.S):
    sid,title,body=sec.groups()
    subs=''.join(f'<a class="l2" href="#{i}">{_re.sub("<[^>]+>","",t).strip()}</a>' for i,t in _re.findall(r'<h2 id="([^"]+)">(.*?)</h2>',body))
    short=title.split(' ',1)
    lp.append(f'<a href="#{sid}">{title if len(title)<22 else title[:20]+"…"}</a>')
    lnav.append(f'<details><summary><a href="#{sid}">{title}</a></summary><div class="sub">{subs}</div></details>' if subs else f'<a class="top" href="#{sid}">{title}</a>')
import sys as _s; _s.path.insert(0,BASE); import mapa as _m
mapa=_m.build()
mnav=''.join(f'<a class="top" href="#{o[0]}">{o[1]}</a>' for o in _m.ORG)
mp=''.join(f'<a href="#{o[0]}">{o[1].split(" –")[0]}</a>' for o in _m.ORG)
tpl = open(f'{BASE}/template.html').read().replace('{{MAPA}}', mapa).replace('{{MAPANAV}}', '<a class="top" href="#mapa-start">Legenda i filtr</a>'+mnav).replace('{{MAPAPILLS}}', mp).replace('{{LITE}}', lite).replace('{{LITENAV}}', ''.join(lnav)).replace('{{LITEPILLS}}', ''.join(lp))
page = (tpl.replace('{{NAV}}', navhtml())
           .replace('{{CONTENT}}', hub + ''.join(sections) + f'<section class="note" id="pula" data-title="Pula pytań">{pula_body}</section>'))
page = page.replace('[uzupełnienie]', '<span class="uz">[uzupełnienie]</span>')
import sys as _s; _s.path.insert(0,os.path.join(BASE,'nowa')); import assemble as _nw
_nwb,_nwn=_nw.build()
_nws='<div class="nstart" id="nw-start"><b>Nowa wersja notatek.</b> Ta sama treść co w trybie „Pełne” (wartości ze slajdów bez zmian), inaczej ułożona: każda notatka to rozdziały, a rozdział to kroki, które wynikają jeden z drugiego. Między krokami i rozdziałami są wyraźne <b>przejścia</b>. W krokach: pytania (CO / DLACZEGO / JAK), ramki <b>Logika</b>, <b>Zapamiętaj</b> i <b>Pułapka</b>. Treści z „Dopisane z puli pytań” są wplecione w miejsca, do których należą. Pula pytań jest w trybie Quiz.</div>'
page = page.replace('{{NOWACSS}}', open(os.path.join(BASE,'nowa','nowa.css')).read()).replace('{{NOWANAV}}', _nwn).replace('{{NOWA}}', _nws+_nwb)
# Wersja na Vercel: tytuł, favicon i powrót do strony przedmiotu (lista kolokwiów) i huba Stetoskop.
# stk-subject: pod tą nazwą leżą poprawki admina w app_content (shared/tresc.js) – kolokwium 2 zostaje
# przy „patomorfologia”, żeby poprawki zrobione przed podziałem na kolokwia dalej działały.
page = page.replace('<title>Patomorfologia – Kolokwium 2</title>', '<title>Patomorfologia – Kolokwium 2 – Stetoskop</title>\n<link rel="icon" href="/favicon.svg" type="image/svg+xml">\n<meta name="stk-subject" content="patomorfologia">', 1)
_pill = 'display:inline-block;color:#dfe6eb;text-decoration:none;font-size:15px;margin:0 6px 8px 0;border:1px solid rgba(255,255,255,.25);border-radius:999px;padding:3px 12px'
page = page.replace('<div class="in">\n<h1>Patomorfologia – Kolokwium 2</h1>', f'<div class="in">\n<a href="/patomorfologia/" style="{_pill}">← Patomorfologia: wszystkie kolokwia</a><a href="/" style="{_pill}">Stetoskop</a>\n<h1>Patomorfologia – Kolokwium 2</h1>', 1)
open(os.path.join(OUT, 'index.html'), 'w').write(page)
print('unknown', UNKNOWN, 'size', len(page))
