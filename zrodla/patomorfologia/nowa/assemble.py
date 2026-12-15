"""Składa nowe notatki (styl „Nowa wersja – pełne”) z fragmentów w jeden HTML: out_nowa.html + nav_nowa.html."""
import re, html, pathlib, sys
D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D / '..' / '..' / 'wspolne'))
import czytelnosc   # styl notatek v2 (porcje, podpunkty); sprawdza, że treść się nie zmieniła

NOTES = [
 dict(id='nw06', title='06 Układ płciowy żeński', h1='Patologia układu płciowego żeńskiego',
  intro='Notatka obejmuje wszystkie 8 zagadnień i oba tematy seminarium. Treści ze slajdów (cz. I – trzon macicy, cz. II – szyjka macicy) są przepisane z zachowaniem wartości ze slajdów. Sekcje spoza slajdów to tematy, których w prezentacjach nie ma, przygotowane na podstawie źródeł podanych na końcu.',
  story='Narząd po narządzie, od dołu do góry: szyjka (napędza ją wirus HPV) → trzon (napędzają go estrogeny) → choroby trofoblastu → jajnik → jajowód i srom.',
  files=['n06_c1.html','n06_c2.html','n06_c3.html','n06_c4.html','n06_c5.html'],
  src_intro='Treści spoza slajdów oparto na podręcznikowej wiedzy z patomorfologii (klasyfikacja WHO 2020) oraz na poniższych artykułach:',
  src=['Endometrial carcinoma – histologic types and IHC (PMC3913386)','Type I vs type II endometrial carcinoma – ER/p53 (PMC6109667)','Endometrial precancers, WHO 2020, PTEN/PAX2 (PMC9035046)','Atypical hyperplasia/EIN criteria (PMC10968747)','Hydatidiform moles – p57 and genotyping (Mod Pathol 2021)','Gestational trophoblastic disease review (PMC9978730)','Choriocarcinoma – PathologyOutlines','Ovarian carcinoma histotypes and IHC panel (PMC8774015)','WHO 2020 ovarian tumours update (PMC8476317)','ESMO Essentials – gynaecological tumours (2024)',"Ectopic endometrium: the pathologist's perspective (PMC8540175)",'Pathology and pathogenesis of adenomyosis (PMC7987203)','Ectopic pregnancy – PathologyOutlines','Histopathology of tubal ectopic pregnancy (PubMed 2767874)','Pathways of VIN and vulvar SCC (PubMed 23190170)','Vulvar SCC – p53 and p16 IHC (PMC11609485)']),
 dict(id='nw07', title='07 Pierś', h1='Patologia piersi',
  intro='Notatka obejmuje zagadnienia: 1. Rak piersi, 2. Guz liściasty piersi oraz seminarium Zmiany niezłośliwe piersi. Treści ze slajdów są przepisane w całości, z wartościami bez zmian. Prezentacja nie obejmuje raka piersi, dlatego ten temat i dodatki spoza slajdów opracowano zwięźle na podstawie źródeł podanych na końcu.',
  story='Wszystko opiera się na dwóch warstwach komórek: budowa → zmiany niezłośliwe ułożone wg ryzyka raka → guzy podścieliska → rak piersi (in situ → inwazyjny → podtypy → rokowanie).',
  files=['n07.html'],
  src_intro='Treści ze slajdów pochodzą z prezentacji „Patologia sutka”. Treści spoza slajdów oparto na podręcznikowej wiedzy z patomorfologii (klasyfikacja WHO guzów piersi, 5. edycja) oraz na poniższych artykułach:',
  src=['St. Gallen 2013 – surogaty podtypów molekularnych (PMC4127612)','Luminal A vs B – progi Ki-67 i PR (PMC4095689)','Surogaty podtypów wg St. Gallen i WHO 2019 (PMC7490665)','Kryteria WHO guza liściastego (PMC11887631)','Ocena stopnia guza liściastego (PMC5027876)','Guz liściasty – wiek i rozkład stopni (PMC 35414723)','LCIS i E-kadheryna (PMC7401835)','Rak zrazikowy inwazyjny – przegląd (PMC4310190)','DCIS vs LCIS – E-kadheryna i p120 (PMC4069889)']),
]
try:
    import notes_more
    NOTES += notes_more.NOTES
except ImportError:
    pass

def strip(t):
    return re.sub(r'<[^>]+>', '', t).strip()

def build():
    body, nav = [], []
    for n in NOTES:
        frag = czytelnosc.przetworz(''.join((D / f).read_text() for f in n['files']))
        chaps = re.findall(r'<div class="chap" id="([^"]+)">\s*<div class="chead"><span>([^<]*)</span><h2>(.*?)</h2>', frag, flags=re.S)
        cmap = ''.join(f'<a href="#{cid}"><b>{html.escape(lab)}</b>{strip(h).replace("","").strip()}</a>' for cid, lab, h in chaps)
        src = ''.join(f'<li>{html.escape(s)}</li>' for s in n['src'])
        body.append(f'''<section class="nnote" id="{n['id']}" data-title="{html.escape(n['title'])}">
<header class="nhead"><small>{html.escape(n['title'])}</small><h1>{n['h1']}</h1><p>{n['story']}</p></header>
<div class="ninfo">{n['intro']}</div>
<nav class="cmap" aria-label="Mapa notatki">{cmap}</nav>
{frag}
<div class="chap nsrc" id="{n['id']}-src"><div class="chead"><span>Źródła</span><h2>Źródła</h2></div><p>{html.escape(n['src_intro'])}</p><ul>{src}</ul></div>
</section>''')
        sub = ''.join(f'<a class="l2" href="#{cid}">{html.escape(lab)}: {strip(h).replace("","").strip()}</a>' for cid, lab, h in chaps)
        num, rest = n['title'].split(' ', 1)
        nav.append(f'<details><summary><a href="#{n["id"]}"><b>{num}</b> {html.escape(rest)}</a></summary><div class="sub">{sub}<a class="l2" href="#{n["id"]}-src">Źródła</a></div></details>')
    return '\n'.join(body), '<a class="top" href="#nw-start">O nowej wersji</a>'+''.join(nav)

if __name__ == '__main__':
    b, n = build()
    (D / 'out_nowa.html').write_text(b); (D / 'nav_nowa.html').write_text(n)
    print(len(b), len(n))
