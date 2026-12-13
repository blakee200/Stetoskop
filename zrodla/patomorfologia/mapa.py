# Mapa pojęć: narząd -> komórka/tkanka pochodzenia -> guzy
# kind: L łagodny, G graniczny / niepewny, Z złośliwy, P przedrakowy / in situ
import html as H

from mapa_data import ORG

KIND = {'L': ('łagodny', 'kl'), 'G': ('graniczny / niepewny', 'kg'), 'Z': ('złośliwy', 'kz'), 'P': ('przedrakowy / in situ', 'kp')}


def item(e, it):
    n, k, d, mk, frm = it
    lab, cls = KIND[k]
    body = f'<p>{e(d)}</p>' + (f'<p class="mm">Marker: {e(mk)}</p>' if mk else '') + (f'<p class="mf">↑ z: {e(frm)}</p>' if frm else '')
    return f'<li class="mi {cls}"><details><summary><span class="dot"></span><span class="nm">{e(n)}</span></summary><div class="mb"><span class="k {cls}">{lab}</span>{body}</div></details></li>'


def build():
    e = H.escape
    out = ['<section class="note" id="mapa-start"><h1>Mapa guzów</h1><p>Każdy narząd to piramida w 3 krokach: narząd → komórka, z której guzy wychodzą → mniejsza grupa (np. surowicze, śluzowe) → poszczególne guzy, ułożone od łagodnych do złośliwych. Kliknij guz, żeby zobaczyć opis, marker i z czego powstaje.</p>'
           '<div class="legend">' + ''.join(f'<span class="k {c}">{t}</span>' for t, c in KIND.values()) + '</div>'
           '<div class="mfilter"><input id="mq" type="search" placeholder="Filtruj guzy, np. BRCA, AFP, estrogeny" aria-label="Filtruj mapę"><button type="button" id="mopen">Rozwiń wszystkie</button><span id="mqc"></span></div></section>']
    for oid, name, intro, branches, factors in ORG:
        out.append(f'<section class="note morg" id="{oid}"><h1>{e(name)}</h1><p>{e(intro)}</p>')
        out.append(f'<div class="pyr"><div class="pin"><div class="proot">{e(name)}</div><div class="prow" style="--n:{len(branches)}">')
        for bname, bdesc, subs in branches:
            out.append(f'<div class="pcol"><div class="pbr"><b>{e(bname)}</b>' + (f'<small>{e(bdesc)}</small>' if bdesc else '') + '</div><ul class="pitems">')
            for sname, sdesc, items in subs:
                out.append(f'<li class="psg"><div class="psh"><b>{e(sname)}</b>' + (f' <small>{e(sdesc)}</small>' if sdesc else '') + '</div><ul class="pitems">' + ''.join(item(e, it) for it in items) + '</ul></li>')
            out.append('</ul></div>')
        out.append('</div></div></div>')
        out.append('<div class="mfac"><b>Czynniki wywołujące</b><ul>' + ''.join(f'<li><span>{e(f)}</span><i>→</i><span>{e(t)}</span></li>' for f, t in factors) + '</ul></div></section>')
    return ''.join(out)
