"""Wygląd okna gry: z samego stanu robi HTML. Bez Qt i bez zasad gry, żeby dało się go obejrzeć w zwykłej przeglądarce (podglad_gry.py).

Przyciski wysyłają „gra:działanie:argumenty” przez pycmd; odbiera je okno_gry.py. Tekst z danych zawsze przechodzi przez e().
"""

from __future__ import annotations

import base64
import pathlib
import time
from html import escape as e

try:
    from . import gra, walka
    from .figurki import KONTUR, adres, png
    from .postacie import EKIPY, POSTACIE, ROLE, RZADKOSCI, STARTERY, TYPY
    from .przypadki import ILE, NA_ODDZIALE, ODDZIALY, POWIKLANIA
except ImportError:  # podglad_gry.py wczytuje ten plik bez pakietu
    import gra
    import walka
    from figurki import KONTUR, adres, png
    from postacie import EKIPY, POSTACIE, ROLE, RZADKOSCI, STARTERY, TYPY
    from przypadki import ILE, NA_ODDZIALE, ODDZIALY, POWIKLANIA

TYTUL = "Nocny dyżur"
STRONY = (("dyzur", "Dyżur"), ("automat", "Automat"), ("druzyna", "Drużyna"), ("postacie", "Postacie"), ("oddzialy", "Oddziały"), ("sprzet", "Sprzęt"), ("odznaki", "Odznaki"), ("jak", "Jak grać"), ("ustawienia", "Ustawienia"))
TLO_RZ = ("#bfe6df", "#dccbf5", "#ffe08a")

IKONY = {k: v.strip("\n").split("\n") for k, v in {
"odlamki": """
.....k.....
....kck....
...kcwck...
..kcwwcdk..
.kcwwccddk.
kcwwcccdddk
.kcccccddk.
..kcccddk..
...kccdk...
....kdk....
.....k.....""",
"skrypty": """
.kkkkkkkk..
.kwwwwwkwk.
.kwwwwwkkkk
.kwkkkwwwwk
.kwwwwwwwwk
.kwkkkkkkwk
.kwwwwwwwwk
.kwkkkkkkwk
.kwwwwwwwwk
.kwkkkkwwwk
.kkkkkkkkkk""",
"energia": """
......kkk..
.....kzzk..
....kzzk...
...kzzk....
..kzzzkkk..
.kzzzzzzk..
..kkkzzk...
....kzk....
...kzk.....
...kk......""",
"a": """
.kk.....kk.
kbbk...kbbk
kbk.....kbk
kbk.....kbk
kbbk...kbbk
.kbbkkkbbk.
..kbbbbbk..
...kkbkk...
....kbk.kkk
....kbbkwwk
.....kkkkk.""",
"b": """
...kkkkk...
.kkwckcwkk.
kwwwckcwwwk
kwwwwkwwwwk
kwkwwkwwkwk
kwkwwkwwkwk
kkkwwkwwkkk
..kwwkwrk..
..kwwkwwk..
..kwwkwwk..
..kkkkkkk..""",
"c": """
....kkk....
...kk.kk...
...kk.kk...
.kkkkkkkkk.
.kcccccccck
.kwkkkwwwwk
.kwkpkwkkwk
.kwkkkwwwwk
.kwbbbwkkwk
.kwwwwwwwwk
.kkkkkkkkkk""",
"ksiezyc": """
..kkkk...
.kwwkk...
kwwk.....
kwwk.....
kwwk.....
kwwwk..kk
.kwwwkkwk
..kwwwwk.
...kkkk..""",
"moneta": """
...kkkkk...
..kzzzzzk..
.kzwzzzzok.
.kwzkkkzok.
.kzzkzzzok.
.kzzkkkzok.
.kzzzzkzok.
.kzzkkkzok.
.kzzzzzook.
..kooooook.
...kkkkkk..""",
"gwiazdka": """
....k....
...kzk...
kkkkzkkkk
kzzzzzzzk
.kzzzzzk.
..kzzzk..
.kzzkzzk.
.kzk.kzk.
.kk...kk.""",
"medal": """
.krk...kbk.
.krrk.kbbk.
..krrkbbk..
...krwbk...
...kkkkk...
..kzzzzzk..
.kzwzzzzok.
.kzzzzzzok.
.kzzzzzook.
..kooooook.
...kkkkkk..""",
"zeton": """
...kkkkk...
..krrrrrk..
.krrrwrrqk.
.krrrwrrqk.
krrwwwwwrqk
krrrwwwrrqk
krrwwrwwrqk
.krwrrrwqk.
.krrrrrqqk.
..kqqqqqk..
...kkkkk...""",
"monety": """
...kkkkkk..
..kzzwzzok.
..kkkkkkkk.
.kzzwzzzok.
.kkkkkkkkk.
kzzwzzzzok.
kkkkkkkkkk.
.kzzwzzzzok
.kkkkkkkkkk
.kzzwzzzzok
..kkkkkkkk.""",
"notatnik": """
.kkkkkkkk..
kkbbbbbbbk.
.kbwwwwwbk.
kkbwkkkwbk.
.kbwwwwwbk.
kkbbbbbbbk.
.kbbbbbbbk.
kkbbbbbbbk.
.kbbbbbbbk.
.kkkkkkkkk.
..kwwwwwwk.""",
"mapy": """
kkk.kkk.kkk
kcckwwwkcck
kcckwwwkcck
kcrkwwwkcck
kcckrwwkcck
kcckwrwkcck
kcckwwrkrck
kcckwwwkcrk
kcckwwwkcck
kkk.kkk.kkk""",
"klodka": """
..kkkkk..
.kk...kk.
.k.....k.
kkkkkkkkk
kzzzzzzok
kzzzkzzok
kzzzkzzok
kzzzzzook
kkkkkkkkk""",
}.items()}  # fmt: skip
PROBOWKA = ["..kkkkk..","..kwwwk..","...kwk...","...kwk...","...kxk...","..kxwxk..","..kxxxk..",".kxwxxxk.",".kxxxxxk.",".kkkkkkk."]
KOLOR_TYPU = {"U": "#58c8f0", "S": "#ff9a3c", "C": "#b07aff"}  # preparaty
PALETA = {"k": KONTUR, "z": "#ffc42e", "o": "#e0902a", "w": "#ffffff", "r": "#ff6f61", "b": "#3566c8", "p": "#f48fb1", "q": "#d43a8a", "c": "#58c8f0", "d": "#2b86b8"}
_ikony: dict = {}


# tło tylko na body: kolory nocne są na body.nightMode, więc html z własnym tłem świeciłby na żółto pod długą listą
CSS = """
:root{--sl:#2a2140;--tlo:#ffd873;--pan:#fff6e6;--te:#26807c;--ko:#ff6f61;--tx:#2a2140;--sl2:#5a4c78;--pus:#d8cbb8;--szk:#dff5f0;--sc:#9fdcd6;--po:#e09a6a;--po2:#f2b98a;--wyb:#2a2140;--wybt:#fff}
.nightMode{--sl:#0f0a1f;--tlo:#2b2346;--pan:#41356a;--te:#1f6d6a;--tx:#fff3dc;--sl2:#cfc3ec;--pus:#63558f;--szk:#35586a;--sc:#2f4f78;--po:#7a4f58;--po2:#97656a;--wyb:#ffd873;--wybt:#2a2140}
*{box-sizing:border-box}
html{background:none!important}body{margin:0!important;min-height:100vh;background:var(--tlo)!important}
body{font:21px/1.2 'Jersey 15',sans-serif!important;color:var(--tx)!important;-webkit-font-smoothing:none;user-select:none;overflow-x:hidden}
#app{padding:18px 26px 26px}
h1,h2,h3,p{margin:0;font-weight:400;line-height:1}h1{font-size:40px}h2{font-size:28px;margin-bottom:14px}
.px{image-rendering:pixelated;display:block}
.r{box-shadow:0 -4px 0 var(--sl),0 4px 0 var(--sl),-4px 0 0 var(--sl),4px 0 0 var(--sl);background:var(--pan);margin:4px}
.nightMode .nag .px{filter:drop-shadow(2px 0 0 var(--pus)) drop-shadow(-2px 0 0 var(--pus)) drop-shadow(0 2px 0 var(--pus)) drop-shadow(0 -2px 0 var(--pus))}
.w{display:flex;align-items:center;gap:10px}.mb{justify-content:space-between}.k{display:flex;flex-direction:column;gap:14px}.ja{color:var(--sl2)}
button,select{font:inherit;color:inherit;border:0;cursor:pointer;border-radius:0}
.g{box-shadow:0 -4px 0 var(--sl),0 4px 0 var(--sl),-4px 0 0 var(--sl),4px 0 0 var(--sl);margin:4px;background:var(--ko);color:#2a2140;padding:9px 16px;font-size:22px;line-height:1}
.g:hover{filter:brightness(1.08)}.g:active{transform:translateY(3px)}.g[disabled]{background:var(--pus);color:var(--sl2);cursor:default;filter:none;transform:none}
.g.c{background:var(--te);color:#fff}.g.m{padding:7px 11px;font-size:20px}
button:focus,select:focus{outline:none}.kb :focus-visible{outline:3px solid #58c8f0;outline-offset:5px}
.nag{display:flex;align-items:center;gap:22px;flex-wrap:wrap}.nag h1{flex:1}
nav{display:flex;gap:4px;margin:14px 0 20px;flex-wrap:wrap}
nav button{background:none;color:var(--tx);padding:7px 11px;font-size:23px;line-height:1}nav button.t{background:var(--wyb);color:var(--wybt)}nav button:hover:not(.t){background:var(--pan)}
.dwa{display:grid;grid-template-columns:400px minmax(0,1fr);gap:30px}
.pas{display:grid;gap:2px;height:12px}.pas i{background:var(--pus)}.pas i.p{background:var(--ko)}.pas.c i.p{background:#35a8a2}
.scena{position:relative;overflow:hidden;background:linear-gradient(var(--sc) 0 180px,var(--po2) 180px 188px,var(--po) 188px)}
.okno{position:absolute;left:24px;top:74px;width:120px;height:70px;margin:0;background:radial-gradient(circle at 88px 22px,#fff3b0 0 9px,transparent 10px),radial-gradient(circle at 20px 16px,#fff 0 1.5px,transparent 2px),radial-gradient(circle at 42px 32px,#fff 0 1.5px,transparent 2px),linear-gradient(#27336b 0 52px,#1b2550 52px)}
.okno:after{content:"";position:absolute;left:58px;top:0;width:4px;height:70px;background:var(--sl)}
.cien{position:absolute;height:12px;background:rgba(42,33,64,.28)}
.dymek{position:absolute;right:16px;top:12px;width:232px;margin:0;padding:7px 12px 9px;font-size:20px;line-height:1.1}
.ink{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}
.ink .szk{height:122px;background:var(--szk);display:flex;align-items:flex-end;justify-content:center;position:relative;margin-bottom:0}
.ink .szk:before{content:"";position:absolute;left:10px;top:10px;width:8px;height:36px;background:#fff;opacity:.75;box-shadow:12px -8px 0 -2px #fff}
.ink .pod{margin-top:4px;background:var(--te);color:#fff;padding:6px 10px 7px;line-height:1.1;display:flex;justify-content:space-between;font-size:20px;min-height:36px}
.kaf{display:grid;grid-template-columns:repeat(auto-fill,minmax(86px,1fr));gap:8px}
.kaf button{padding:5px 0 0;display:flex;flex-direction:column;align-items:center;position:relative;color:#2a2140;min-width:0}
.kaf .pz{background:var(--sl);color:#fff;align-self:stretch;text-align:center;font-size:18px;line-height:1;padding:3px 0 4px;margin-top:4px}
.kaf .t{box-shadow:0 -4px 0 var(--ko),0 4px 0 var(--ko),-4px 0 0 var(--ko),4px 0 0 var(--ko)}.kaf .t .pz{background:var(--ko);color:#2a2140}.zl{background-image:repeating-linear-gradient(45deg,rgba(255,255,255,.55) 0 6px,transparent 6px 14px)!important}
.zad{display:grid;grid-template-columns:20px minmax(0,1fr) auto;gap:8px 10px;align-items:center;padding:14px 16px;font-size:21px;line-height:1.1}
.pole{width:14px;height:14px;margin:3px;box-shadow:0 -3px 0 var(--sl),0 3px 0 var(--sl),-3px 0 0 var(--sl),3px 0 0 var(--sl)}.pole.p{background:#35a8a2}
.typ{padding:2px 8px 3px;color:#2a2140;font-size:19px;line-height:1}.typ.U{background:#8fdcf5}.typ.S{background:#ffbd80}.typ.C{background:#d3b5ff}
.kol{display:flex;flex-direction:column;gap:2px}.kol button{background:none;color:var(--tx);text-align:left;padding:5px 10px 6px;display:flex;justify-content:space-between;gap:8px;line-height:1.05}.kol button.t{background:var(--wyb);color:var(--wybt)}.kol span+span{white-space:nowrap}.kol button:hover:not(.t){background:var(--pan)}
.trzy{display:grid;grid-template-columns:212px minmax(0,1fr) 262px;gap:20px;height:calc(100vh - 176px);min-height:470px}.sc{overflow-y:auto;padding:0 6px 6px 0}
.gw{display:flex;gap:3px}.gw .n{opacity:.25;filter:grayscale(1)}
.skl{display:grid;grid-template-columns:repeat(auto-fill,minmax(205px,1fr));gap:16px}.skl .r{padding:14px;display:flex;flex-direction:column;align-items:center;gap:10px;text-align:center}.skl .r .g{align-self:stretch;margin-top:auto}
select{background:var(--pan);padding:7px 10px;box-shadow:0 -3px 0 var(--sl),0 3px 0 var(--sl),-3px 0 0 var(--sl),3px 0 0 var(--sl);margin:3px;max-width:100%}
.od{display:grid;grid-template-columns:repeat(auto-fill,minmax(268px,1fr));gap:12px}.od .r{padding:10px 14px;display:flex;gap:14px;align-items:center;line-height:1.1}.od .brak{background:none;box-shadow:0 -4px 0 var(--pus),0 4px 0 var(--pus),-4px 0 0 var(--pus),4px 0 0 var(--pus)}.od .brak .px{filter:grayscale(1);opacity:.4}
.log{font-size:20px;line-height:1.15;display:grid;grid-template-columns:auto minmax(0,1fr);gap:7px 14px;padding:12px 16px}
label{display:flex;gap:12px;align-items:center;cursor:pointer}input[type=checkbox]{width:20px;height:20px;accent-color:#26807c}
::-webkit-scrollbar{width:14px}::-webkit-scrollbar-thumb{background:var(--sl2)}::-webkit-scrollbar-track{background:var(--pan)}
.skl3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}.dwr{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:30px;align-items:start}
.czl{display:flex;flex-direction:column}.czl .tlo{display:flex;justify-content:center;align-items:flex-end;height:134px;padding-top:12px}.czl .tlo>*{margin-bottom:10px}.czl .tr{display:flex;flex-direction:column;gap:9px;padding:13px 15px 15px;flex:1;align-items:flex-start}.czl .g{margin-top:auto}
.prem{display:grid;grid-template-columns:auto auto 1fr;gap:9px 14px;padding:14px 16px;line-height:1.15}.prem .ile{color:var(--tx);text-align:right}
.wiez{display:flex;align-items:center;gap:12px;padding:8px 12px}
.wyp{padding:13px 15px 15px;display:flex;flex-direction:column;gap:11px;align-items:stretch;line-height:1.1}.wyp .g{margin-top:auto}.wyp.pusta{align-items:center;justify-content:center;text-align:center;min-height:120px}.wyp.t{box-shadow:0 -4px 0 var(--ko),0 4px 0 var(--ko),-4px 0 0 var(--ko),4px 0 0 var(--ko)}
.nagr{display:grid;grid-template-columns:auto 1fr;gap:6px 14px;align-items:center}.kaf.sz{grid-template-columns:repeat(auto-fill,minmax(88px,1fr))}
.ikz{display:flex;justify-content:center;width:20px}
.jaki{columns:2;column-gap:22px}.jak{padding:16px 20px 18px;line-height:1.25}.jaki .jak{break-inside:avoid;margin:4px 4px 22px;display:inline-block;width:calc(100% - 8px)}.jak p{line-height:1.25;margin-bottom:9px}.jak p:last-child{margin-bottom:0}.jak ol{margin:0 0 10px;padding-left:26px}.jak li{margin-bottom:5px}
.tab{display:grid;gap:6px 16px;margin:0 0 10px;align-items:baseline}.tab:last-child{margin-bottom:0}.tab>span:nth-child(even){color:var(--sl2)}
.aut{align-items:center;text-align:center}.aut .los{margin-top:auto;flex-wrap:wrap;justify-content:center;gap:4px}.aut .g{margin-top:4px}
.stan{display:grid;grid-template-columns:auto 1fr;gap:16px 40px;padding:14px 18px;align-items:center}.gwar{display:grid;grid-template-columns:auto 1fr 28px;gap:7px 14px;align-items:center;line-height:1.1}.gwar>span:nth-child(3n){text-align:right}
.kapsuly{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:12px}.kap{padding:0;display:flex;flex-direction:column;min-height:208px;color:var(--tx);line-height:1.1;position:relative}
.kap .zam{flex:1;display:flex;align-items:center;justify-content:center}.kap .k2,.kap .wn,.kap .op{display:none}.kap.ul .k1{display:none}.kap.ul .k2{display:block}
.kap.ot{cursor:default}.kap.ot .zam{display:none}.kap.ot .wn{display:flex;justify-content:center;padding:12px 0 8px}.kap.ot .op{display:flex;flex-direction:column;gap:5px;align-items:center;padding:9px 8px 11px;text-align:center}.kap .nz{font-size:22px}
.kap .now{background:var(--ko);color:#2a2140;padding:2px 9px 3px}.kap.ot[data-rz="1"]{box-shadow:0 -4px 0 #a877e8,0 4px 0 #a877e8,-4px 0 0 #a877e8,4px 0 0 #a877e8}.kap.ot[data-rz="2"]{box-shadow:0 -4px 0 #ffb800,0 4px 0 #ffb800,-4px 0 0 #ffb800,4px 0 0 #ffb800,0 0 0 9px rgba(255,255,255,.55)}
.wyniki:not(.gotowe)~*{display:none!important}.wyniki .przy,.wyniki .kon{display:none}.wyniki.gotowe .przy,.wyniki.gotowe .kon{display:block}.wyniki.gotowe [data-wsz]{display:none}.przy{margin-top:12px;line-height:1.25}
@keyframes spad{from{transform:translateY(-46px);opacity:0}}@keyframes drg{25%{transform:translateX(-5px) rotate(-8deg)}75%{transform:translateX(5px) rotate(8deg)}}@keyframes wysk{from{transform:scale(.4)}60%{transform:scale(1.15)}}
@media (prefers-reduced-motion:no-preference){.swieze .kap .zam{animation:spad .32s steps(5) backwards;animation-delay:calc(var(--i)*70ms)}.kap:not(.ot):hover .zam img{animation:drg .3s steps(3) infinite}.kap.ul .k2{animation:wysk .35s steps(6)}.kap.swk .wn img{animation:wysk .35s steps(6)}}
@media (max-width:760px){.stan{grid-template-columns:1fr}.skl3,.dwr{grid-template-columns:1fr}.jaki{columns:1}}
@media (max-width:900px){.dwa{grid-template-columns:1fr}.trzy{grid-template-columns:190px minmax(0,1fr);height:auto}.trzy>:last-child{grid-column:1/-1}}
.scena{height:252px}.stany{position:absolute;left:12px;right:12px;top:10px;display:flex;justify-content:flex-end;gap:10px}.st{width:158px;padding:6px 10px 9px;font-size:20px;line-height:1.1;margin:0}.st .pas{margin-top:5px}
.czl1{position:absolute;animation:odd 1.6s steps(2) infinite}.wrg{position:absolute;right:16px;bottom:22px;animation:odd 1.3s steps(2) infinite}.podpis{padding:10px 14px 12px;display:flex;justify-content:space-between;align-items:center;gap:12px;line-height:1.15;margin-top:8px}
.karta{padding:14px 16px 16px;display:flex;flex-direction:column;gap:12px;align-items:stretch}.karta p{line-height:1.25}.karta>.g{align-self:flex-start}.kw{line-height:1.2}
.wiersz{display:flex;align-items:center;gap:12px;padding:9px 12px;line-height:1.15}.wiersz>.op{flex:1}
.typ.R{background:var(--pus);color:var(--tx)}nav b{display:inline-block;width:9px;height:9px;background:var(--ko);margin-left:7px;vertical-align:middle}
.g .cena{display:inline-flex;gap:12px;margin-left:12px;vertical-align:middle}.los .g{display:inline-flex;align-items:center;gap:7px}
.tn{padding:3px;box-shadow:0 -3px 0 var(--sl),0 3px 0 var(--sl),-3px 0 0 var(--sl),3px 0 0 var(--sl);margin:3px;line-height:1;display:flex;align-items:center;justify-content:center}.tn.pust{background:var(--pus);min-width:54px;min-height:54px;font-size:26px;color:var(--sl2)}.tn.pust img{opacity:.3}.tn.t{box-shadow:0 -4px 0 var(--ko),0 4px 0 var(--ko),-4px 0 0 var(--ko),4px 0 0 var(--ko)}.tny{gap:8px;flex-wrap:wrap;justify-content:center;align-items:flex-end}.aut .tny{min-height:76px;align-items:center}
.skl4{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}.czl.t{box-shadow:0 -4px 0 var(--ko),0 4px 0 var(--ko),-4px 0 0 var(--ko),4px 0 0 var(--ko)}
.eki{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:12px}.ek{padding:10px 14px 12px;display:flex;flex-direction:column;gap:8px}.ek .tny{justify-content:flex-start;gap:2px}.ek.ma{box-shadow:0 -4px 0 #35a8a2,0 4px 0 #35a8a2,-4px 0 0 #35a8a2,4px 0 0 #35a8a2}
.dwp{display:grid;grid-template-columns:minmax(0,1fr) 300px;gap:20px;height:calc(100vh - 214px);min-height:470px}.dwp>*{min-height:0}h3{font-size:23px;margin:0 4px 8px}.kaf+h3{margin-top:18px}
.znak{position:absolute;right:3px;top:3px;background:var(--ko);width:17px;height:19px;font-size:19px;line-height:1;text-align:center}.nosi{position:absolute;right:0;top:0}
.mapa{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:12px}.odd{padding:11px 14px 13px;display:flex;flex-direction:column;gap:9px}.odd.zam{opacity:.6}.odd.tu{box-shadow:0 -4px 0 var(--ko),0 4px 0 var(--ko),-4px 0 0 var(--ko),4px 0 0 var(--ko)}
.pola{display:flex;gap:4px;margin-top:7px;align-items:center}.pola i{width:14px;height:14px;background:var(--pus)}.pola i.sz{width:20px;height:20px}.pola i.p{background:#35a8a2}.pola i.a{background:var(--ko)}
.kapsuly.jedna{grid-template-columns:minmax(180px,230px)}
@media (max-width:900px){.skl4{grid-template-columns:repeat(2,minmax(0,1fr))}}@media (max-width:760px){.dwp{grid-template-columns:1fr;height:auto}}
@keyframes odd{50%{transform:translateY(-5px)}}
@media (prefers-reduced-motion:reduce){.czl1,.wrg{animation:none}}
"""

JS = """
document.addEventListener('keydown',e=>{if(e.key==='Tab')document.body.classList.add('kb')});
function gra(x){pycmd('gra:'+x)}
document.addEventListener('click',function(z){var b=z.target.closest('[data-a]');if(b&&!b.disabled)gra(b.dataset.a)});
document.addEventListener('change',function(z){var b=z.target;if(b.dataset.z)gra(b.dataset.z+':'+(b.type=='checkbox'?(b.checked?1:0):b.value))});
function otworz(b){if(b.classList.contains('ot'))return;if(b.dataset.rz!=b.dataset.kol&&!b.classList.contains('ul')){b.classList.add('ul');return}
b.classList.remove('ul');b.classList.add('ot','swk');gra('kaps:'+b.dataset.kap);if(!document.querySelector('.kap:not(.ot)'))document.querySelector('.wyniki').classList.add('gotowe')}
document.addEventListener('click',function(z){var b=z.target.closest('[data-kap]');if(b)otworz(b);
if(z.target.closest('[data-wsz]'))document.querySelectorAll('.kap:not(.ot)').forEach(function(x){x.classList.add('ul');otworz(x)})});
function swieze(){document.querySelector('.wyniki').classList.add('swieze')}
function pokaz(h,gora){var s={};document.querySelectorAll('[data-sc]').forEach(function(x){s[x.dataset.sc]=x.scrollTop});
var f=document.activeElement&&document.activeElement.dataset?document.activeElement.dataset.a:null,y=window.scrollY;
document.getElementById('app').innerHTML=h;
document.querySelectorAll('[data-sc]').forEach(function(x){if(s[x.dataset.sc])x.scrollTop=s[x.dataset.sc]});window.scrollTo(0,gora?0:y);
if(f){var n=Array.from(document.querySelectorAll('[data-a]')).find(function(x){return x.dataset.a==f});if(n)n.focus({preventScroll:true})}}
"""


def styl() -> str:
    """CSS razem z krojem pisma Jersey 15 (licencja OFL w jersey15-licencja.txt)."""
    f = base64.b64encode((pathlib.Path(__file__).parent / "jersey15.ttf").read_bytes()).decode()
    return f"@font-face{{font-family:'Jersey 15';src:url(data:font/ttf;base64,{f})}}{CSS}"


# ---------------------------------------------------------------- klocki


def ikona(n: str, w: int = 22) -> str:
    if n not in _ikony:
        wz = PROBOWKA if n in KOLOR_TYPU else IKONY[n]
        pal = {**PALETA, "x": KOLOR_TYPU[n]} if n in KOLOR_TYPU else PALETA
        sz = max(map(len, wz))  # krótsze wiersze dopełniamy
        _ikony[n] = "data:image/png;base64," + base64.b64encode(png([[pal.get(z) for z in x.ljust(sz, ".")] for x in wz])).decode()
    return f'<img class="px" src="{_ikony[n]}" style="width:{w}px" alt="">'


def obraz(adr: str, w: int, alt: str = "", klasa: str = "") -> str:
    return f'<img class="px {klasa}" src="{adr}" style="width:{w}px;height:{w}px" alt="{e(alt)}">'


def figurka(s: dict, pid: str, w: int, klasa: str = "") -> str:
    o = gra.opis(s, pid)
    return obraz(adres("postac", pid, o["forma"], o["zlota"]), w, o["nazwa"], klasa)


def pasek(jest: float, cel: float, n: int = 20, klasa: str = "") -> str:
    p = int(n * min(1, jest / cel)) if cel else n
    return f'<div class="pas {klasa}" style="grid-template-columns:repeat({n},1fr)">' + '<i class="p"></i>' * p + "<i></i>" * (n - p) + "</div>"


def guzik(akcja: str, tekst: str, klasa: str = "", wyl: bool = False) -> str:
    return f'<button class="g {klasa}" data-a="{e(akcja)}"{" disabled" if wyl else ""}>{tekst}</button>'


def typ(t: str) -> str:
    return f'<span class="typ {t}">{TYPY[t]}</span>'


def rola(r: str) -> str:
    return f'<span class="typ R">{ROLE[r]}</span>'


def gwiazdki(n: int) -> str:
    return f'<span class="gw" title="Gwiazdki za powtórzone egzemplarze: {n} z {gra.MAX_GW}">' + "".join(f'<span class="{"" if i < n else "n"}">{ikona("gwiazdka", 18)}</span>' for i in range(gra.MAX_GW)) + "</span>"


def ile(co: str, n, w: int = 22, tyt: str = "") -> str:
    """Ikona z liczbą, np. cena albo zapas."""
    ik = {"monety": "moneta", "zetony": "zeton", "notatki": "notatnik"}.get(co, co)
    return f'<span class="w" style="gap:6px" title="{tyt or gra.RZECZ.get(co, ("", "", "preparaty"))[1]}">{ikona(ik, w)}{n}</span>'


def pct(x: float) -> str:
    return f"{x:g}".replace(".", ",")


def z_ilu(jest: int, cel: int) -> str:
    return f"{jest}/{cel}"


def liczba(n: float) -> str:
    return f"{round(n):,}".replace(",", "&nbsp;")


def _kafelek(s: dict, pid: str, w: int = 64, wybrana: bool = False, akcja: str = "", pod: str = "") -> str:
    o = gra.opis(s, pid)
    kl, a = " t" if wybrana else "", akcja or "postac:" + pid
    if not o["ma"]:
        return f'<button class="r{kl}" style="background:var(--pus)" data-a="{a}" title="{e(o["nazwa"])}, {RZADKOSCI[o["r"]]}, jeszcze jej nie masz">{obraz(adres("cien", pid, "#8d7ba8"), w, "nieznana postać")}<span class="pz">{RZADKOSCI[o["r"]]}</span></button>'
    zn = '<span class="znak" title="Może awansować">!</span>' if gra.moze_awans(s, pid) else ""
    return f'<button class="r{kl}{" zl" if o["zlota"] else ""}" style="background-color:{TLO_RZ[o["r"]]}" data-a="{a}" title="{e(o["nazwa"])}, {RZADKOSCI[o["r"]]}">{zn}{figurka(s, pid, w)}<span class="pz">{pod or "poz. " + str(o["poziom"])}</span></button>'


KOLOR_RZ = (("#35b5aa", "#23857d"), ("#a877e8", "#7f52bd"), ("#ffc42e", "#e0902a"))
_rys: dict = {}


def _adres(klucz: tuple, siatka) -> str:
    if klucz not in _rys:
        _rys[klucz] = "data:image/png;base64," + base64.b64encode(png(siatka())).decode()
    return _rys[klucz]


def _obrys(g: list) -> list:
    """Dokłada ciemny kontur wokół narysowanych pikseli."""
    w, h = len(g[0]), len(g)
    pelne = lambda x, y: 0 <= x < w and 0 <= y < h and g[y][x]  # noqa: E731
    return [[g[y][x] or (KONTUR if any(pelne(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) else None) for x in range(w)] for y in range(h)]


def _siatka_kapsuly(rz: int) -> list:
    """Kula 14×14: kolorowa góra mówi o rzadkości, dół jest jasny."""
    (j, c), g = KOLOR_RZ[rz], [[None] * 14 for _ in range(14)]
    for y in range(1, 13):
        for x in range(1, 13):
            if (x - 6.5) ** 2 + (y - 6.5) ** 2 <= 34:
                g[y][x] = KONTUR if y == 7 else (c if x + y > 14 else j) if y < 7 else ("#d8cbb8" if x + y > 18 else "#fff6e6")
    for x, y in ((4, 3), (5, 3), (3, 4), (3, 5)):
        g[y][x] = "#ffffff"
    return _obrys(g)


def _siatka_automatu(jasny: str, ciemny: str) -> list:
    """Automat 24×32: szklana kopuła z kapsułami, pokrętło i otwór."""
    g = [[None] * 24 for _ in range(32)]

    def prost(x0: int, y0: int, x1: int, y1: int, k: str) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                g[y][x] = k

    prost(8, 1, 15, 2, jasny)
    prost(5, 3, 18, 3, "#dff5f0")
    prost(3, 4, 20, 15, "#dff5f0")
    for n, (x, y) in enumerate(((4, 12), (8, 12), (12, 12), (16, 12), (6, 9), (10, 9), (14, 9), (17, 9), (8, 6), (13, 6))):
        j, c = KOLOR_RZ[(n * 2 + 1) % 3]
        prost(x, y, x + 2, y, j)
        prost(x, y + 1, x + 2, y + 1, c)
        prost(x, y + 2, x + 2, y + 2, "#fff6e6")
    prost(4, 5, 4, 9, "#ffffff")
    prost(2, 16, 21, 17, ciemny)
    prost(3, 18, 20, 28, jasny)
    prost(18, 18, 20, 28, ciemny)
    prost(5, 20, 9, 24, "#fff6e6")
    prost(7, 19, 7, 25, KONTUR)
    prost(12, 21, 17, 26, KONTUR)
    prost(13, 24, 16, 26, "#5a4c78")
    prost(4, 29, 6, 30, ciemny)
    prost(17, 29, 19, 30, ciemny)
    return _obrys(g)


def kapsula(rz: int, w: int, klasa: str = "") -> str:
    return f'<img class="px {klasa}" src="{_adres(("k", rz), lambda: _siatka_kapsuly(rz))}" style="width:{w}px;height:{w}px" alt="">'


# ---------------------------------------------------------------- początek


def start(_s=None, _f=None, _w=None) -> str:
    k = "".join(
        f'<div class="r" style="padding:20px;display:flex;flex-direction:column;align-items:center;gap:12px;width:230px;text-align:center">{obraz(adres("postac", p, 0, False), 160)}<h2 style="margin:0">{e(POSTACIE[p]["formy"][0])}</h2><div class="w">{typ(POSTACIE[p]["typ"])}{rola(POSTACIE[p]["rola"])}</div><p class="ja" style="line-height:1.2;flex:1">„{e(POSTACIE[p]["kw"])}”</p>{guzik("start:" + p, "Wybieram")}</div>'
        for p in STARTERY
    )
    return f"""<h1>{TYTUL}</h1><p style="max-width:720px;line-height:1.3;font-size:23px;margin:16px 0 24px">Twoje postacie mają nocny dyżur w szpitalu. Każda karta w Anki, także na telefonie, pomaga im leczyć pacjentów, a za naukę dostajesz żetony do automatu z kolejnymi postaciami. Ocena karty nie ma znaczenia, więc odpowiadaj szczerze.</p>
<h2>Kto zaczyna dyżur?</h2><div style="display:flex;gap:18px;flex-wrap:wrap">{k}</div><p class="ja" style="margin-top:22px;font-size:22px">Pozostałą dwójkę też możesz potem zdobyć.</p>"""


# ---------------------------------------------------------------- dyżur


def _scena(s: dict) -> str:
    """Drużyna po lewej, choroba po prawej, nad nimi siły pacjenta i choroby."""
    w = s["walka"]
    dr = "".join(f'<span style="left:{14 + 54 * i}px;bottom:{12 + 14 * (i % 2)}px;animation-delay:{-i * 400}ms" class="czl1">{figurka(s, p, 64)}</span>' for i, p in enumerate(s["druzyna"]))
    if not w:
        return f'<div class="r scena"><div class="r okno"></div>{dr}<div class="r dymek">Następny pacjent przyjdzie przy pierwszej karcie.</div></div>'
    wr = w["wr"]
    kamp, nr = wr["c"] >= 0, wr["n"] + 1
    pow_ = ", ".join(POWIKLANIA[x][0].lower() for x in wr["pow"])
    gora = f"""<div class="stany"><div class="r st"><div class="w mb"><span>Pacjent</span><span>{max(0, round(w["st"]))}</span></div>{pasek(w["st"], 100, 14, "c")}</div>
<div class="r st"><div class="w mb"><span>Choroba</span><span>{max(1, round(100 * w["hp"] / w["max"]))}%</span></div>{pasek(w["hp"], w["max"], 14)}</div></div>"""
    return f"""<div><div class="r scena"><div class="r okno"></div>{gora}{dr}<span class="wrg">{obraz(adres("choroba", wr["rys"]), 112, wr["nazwa"])}</span></div>
<div class="r podpis"><div><span style="font-size:24px">{e(wr["nazwa"])}</span><div class="ja">{e(wr["oddzial"]) + f", przypadek {nr} z {NA_ODDZIALE}" if kamp else "obchód na oddziałach"}{", " + pow_ if pow_ else ""}</div></div>{typ(wr["typ"])}</div></div>"""


def _prognoza(s: dict, dzis: str) -> str:
    wr, p = gra.wrog(s["kamp"]), gra.prognoza(s)
    trwa = bool(s["walka"]) and s["walka"]["wr"]["c"] == s["kamp"]
    nag = f'<div class="w mb"><h2 style="margin:0">{"Ten przypadek" if trwa else "Następny w kampanii"}</h2>{guzik("strona:oddzialy", "Oddziały", "m c")}</div>'
    kto = "" if trwa else f'<div class="w">{obraz(adres("choroba", wr["rys"]), 48)}<div style="line-height:1.1;flex:1">{e(wr["nazwa"])}<div class="ja">{e(wr["oddzial"])}{", ostatni na oddziale" if wr["szef"] else ""}</div></div>{typ(wr["typ"])}</div>'
    if p["ok"]:
        return f'<div class="r karta">{nag}{kto}<p>Drużyna da radę, pacjentowi zostanie {p["st"]} ze 100 sił.</p></div>'
    co, akcja, napis = gra.rada(s, dzis)
    return f'<div class="r karta">{nag}{kto}<p>Jeszcze za trudny: zostałoby {p["hp"]}% choroby. Do tego czasu drużyna robi obchód. {e(co)}</p>{guzik(akcja, napis) if akcja else ""}</div>'


def _do_zrobienia(s: dict, f: dict, w: dict) -> str:
    dzis, k = f["dzis"], []
    if gra.darmowy(s, dzis):
        k.append(("zeton", "Darmowa kapsuła na dziś", guzik("los:staly:1", "Otwórz", "m")))
    elif s["zetony"] >= gra.DZIESIEC:
        k.append(("zeton", "Masz " + gra.ile_czego("zetony", s["zetony"]), guzik("strona:automat", "Do automatu", "m")))
    if gra.mozna_obsadzic(s, dzis):
        k.append(("mapy", "Są wolne dyżury", guzik("obsadz", "Obsadź", "m")))
    if gra.prognoza(s)["ok"] and gra.rozwin_druzyne(s, True):
        k.append(("gwiazdka", "Masz zapasy na rozwój drużyny", guzik("rozwin", "Rozwiń", "m")))
    if not k:
        return ""
    return '<div><h2>Do odebrania</h2><div class="k" style="gap:10px">' + "".join(f'<div class="r wiersz">{ikona(i, 30)}<span class="op">{t}</span>{g}</div>' for i, t, g in k) + "</div></div>"


def dyzur(s: dict, f: dict, w: dict) -> str:
    z = ""
    for zid, nazwa, ok, jest, cel in gra.zadania(s, f, f["dzis"]):
        nag = "".join(ile(c, n, 18) for c, n in gra.NAGRODY[zid].items())
        z += f'<span class="pole{" p" if ok else ""}"></span><span>{e(nazwa)}{f" <span class=ja>{jest} z {cel}</span>" if cel > 1 else ""}</span><span class="w{" ja" if ok else ""}" style="gap:12px">{"gotowe" if ok else nag}</span>'
    witaj = ""
    if s["nowosci"]:
        witaj = f"""<div class="r karta" style="margin-bottom:22px"><h2 style="margin:0">Gra zaczyna się od nowa</h2><p>Jajek, spotkań i biletów już nie ma. Teraz drużyna leczy pacjentów na kolejnych oddziałach, a nowe postacie wypadają z automatu.</p><p>{"<br>".join(e(x) for x in s["nowosci"])}</p><div class="w">{guzik("strona:jak", "Jak grać", "c")}{guzik("witaj", "Zaczynam")}</div></div>"""
    lid = POSTACIE[s["druzyna"][0]]
    log = "".join(f'<span class="ja">{time.strftime("%d.%m %H:%M", time.localtime(t))}</span><span>{e(x)}</span>' for t, x in reversed(s["log"][-5:])) or "<span></span><span>Jeszcze nic się nie wydarzyło.</span>"
    return f"""{witaj}<div class="dwa"><div class="k" style="gap:20px">{_scena(s)}{_prognoza(s, f["dzis"])}<p class="ja kw">{e(gra.opis(s, lid["id"])["nazwa"])}: „{e(lid["kw"])}”</p></div>
<div class="k" style="gap:24px">{_do_zrobienia(s, f, w)}<div><h2>Zadania na dziś</h2><div class="r zad">{z}</div></div>
<div><h2>Ostatnie zdarzenia</h2><div class="r log">{log}</div></div></div></div>"""


# ---------------------------------------------------------------- automat


def _wynik(s: dict, i: int, k: dict, otwarta: bool) -> str:
    if k["co"] == "sprzet":
        x = k["x"]
        rys, nazwa, pod = f'<span style="display:flex;align-items:center;height:84px">{ikona(x["m"], 66)}</span>', gra.nazwa_sprzetu(x), f'<span class="ja">{gra.PREMIE[gra.MIEJSCA_SPRZETU[x["m"]][1]]} +{pct(gra.glowna(x))}%</span>'
        opis = ("zwykły sprzęt", "dobry sprzęt", "najlepszy sprzęt")[k["r"]]
    else:
        p = POSTACIE[k["id"]]
        rys, nazwa, opis = obraz(adres("postac", k["id"], 0, False), 84, p["formy"][0]), p["formy"][0], RZADKOSCI[p["r"]]
        pod = f'<span class="now">nowa!</span><span class="ja kw">„{e(p["kw"])}”</span>' if k["nowa"] else f'<span class="ja">{"kolejna gwiazdka" if k["gw"] else "powtórka"}, {gra.ile_czego("odlamki", k["odl"])}</span>'
    return f"""<button class="r kap{" ot" if otwarta else ""}" style="--i:{i}" data-kap="{i}" data-rz="{k["r"]}" data-kol="{k["kolor"]}" aria-label="Kapsuła {i + 1}">
<span class="zam">{kapsula(k["kolor"], 84, "k1")}{kapsula(k["r"], 84, "k2") if k["kolor"] != k["r"] else ""}</span>
<span class="wn" style="background-color:{TLO_RZ[k["r"]]}">{rys}</span><span class="op"><span class="nz">{e(nazwa)}</span><span>{opis}</span>{pod}</span></button>"""


def _kapsuly(s: dict, w: dict) -> str:
    if not w.get("kaps"):
        return ""
    ot = w.get("ot") or set()
    wszystkie = len(ot) >= len(w["kaps"])
    przy = f'<p class="przy">Przy okazji: {e("; ".join(w["przy"]))}</p>' if w.get("przy") else ""
    return f"""<div class="wyniki{" gotowe" if wszystkie else ""}"><div class="w mb" style="margin-bottom:12px;flex-wrap:wrap"><h2 style="margin:0">{"Twoja kapsuła" if len(w["kaps"]) == 1 else "Twoje kapsuły"}</h2><div class="w"><button class="g m c" data-wsz="1">Otwórz wszystkie</button>{guzik("kaps_koniec", "Gotowe", "m kon")}</div></div>
<div class="kapsuly{" jedna" if len(w["kaps"]) == 1 else ""}">{"".join(_wynik(s, i, k, i in ot) for i, k in enumerate(w["kaps"]))}</div>{przy}</div>"""


def automat(s: dict, f: dict, w: dict) -> str:
    dzis, g = f["dzis"], s["gacha"]
    _, leg, e1, e2 = gra.automat_tygodnia(s, dzis)
    buzia = lambda i, x: f'<button class="tn" data-a="postac:{i}" title="{e(POSTACIE[i]["formy"][0])}, {RZADKOSCI[POSTACIE[i]["r"]]}{", już ją masz" if i in s["postacie"] else ""}" style="background:{TLO_RZ[POSTACIE[i]["r"]]}">{obraz(adres("postac", i, 0, False), x, POSTACIE[i]["formy"][0])}</button>'  # noqa: E731
    zycz = [*[i for i in g["zycz"] if POSTACIE[i]["r"] == 2], *[i for i in g["zycz"] if POSTACIE[i]["r"] == 1]]
    wolne = sum(gra.ZYCZENIA.values()) - len(zycz)
    dane = {
        "tydzien": (("#35a8a2", "#1f7476"), f"Do niedzieli częściej wypada {e(POSTACIE[leg]['formy'][0])}", buzia(leg, 64) + buzia(e1, 48) + buzia(e2, 48), ""),
        "staly": (("#ff6f61", "#c9473f"), "Częściej wypadają postacie z Twojej listy życzeń", "".join(buzia(i, 48) for i in zycz) + f'<button class="tn pust" data-a="strona:postacie" title="Dopisz kogoś w zakładce Postacie">+</button>' * wolne, ""),
        "sprzet": (("#a877e8", "#7f52bd"), "Stetoskopy, fartuchy i identyfikatory dla drużyny", ikona("a", 44) + ikona("b", 44) + ikona("c", 44), ""),
    }
    k = ""
    for a, nazwa in gra.AUTOMATY.items():
        (j, c), opis, dod, _ = dane[a]
        rys = f'<img class="px" src="{_adres(("a", j), lambda j=j, c=c: _siatka_automatu(j, c))}" style="width:120px;height:160px" alt="">'
        if a == "sprzet" and not gra.otwarte(s, "sprzet"):
            k += f'<div class="r wyp aut" style="opacity:.75">{rys}<span style="font-size:24px">{nazwa}</span><span class="ja">Otworzy się na poziomie {gra.OTWARCIA["sprzet"]}.</span></div>'
            continue
        prz = ""
        for n in (1, 10):
            co, cena = gra.cena_losu(s, a, n, dzis)
            prz += f'<button class="g m{"" if n == 1 else " c"}" data-a="los:{a}:{n}"{" disabled" if s[co] < cena else ""}>{"Za darmo" if not cena else f"{n} za {cena}"}{ikona("zeton" if co == "zetony" else "moneta", 20) if cena else ""}</button>'
        k += f'<div class="r wyp aut">{rys}<span style="font-size:24px">{nazwa}</span><span class="ja" style="min-height:44px">{opis}</span><div class="w tny">{dod}</div><div class="w los">{prz}</div></div>'
    pelna = "na pewno" if g["gw"] else "w połowie przypadków"
    stan = f"""<div class="r stan"><div class="w">{ikona("zeton", 44)}<div style="line-height:1.15"><span style="font-size:25px">{gra.ile_czego("zetony", s["zetony"])}</span><div class="ja">następny za {max(1, gra.PKT_ZETON - s["akt"]["zet"])} energii</div></div></div>
<div class="gwar"><span>Epicka najpóźniej za</span>{pasek(g["pe"], gra.GWARANCJA[1], 10)}<span>{gra.GWARANCJA[1] - g["pe"]}</span><span>Legendarna najpóźniej za</span>{pasek(g["pl"], gra.GWARANCJA[2], 10)}<span>{gra.GWARANCJA[2] - g["pl"]}</span></div></div>"""
    sz = gra.szansa_legendarnej(g["pl"])
    return f"""<div class="k" style="gap:26px">{_kapsuly(s, w)}{stan}<div class="skl3">{k}</div><p class="ja" style="line-height:1.3;max-width:880px">Szansa na epicką postać to {pct(gra.SZANSE[1])}%, a na legendarną teraz {f"{sz:.1f}".replace(".", ",")}%. Od {gra.MIEKKA}. kapsuły bez legendarnej rośnie ona z każdą następną. Legendarna z automatu tygodnia {pelna} będzie postacią tygodnia. Powtórka daje gwiazdkę i odłamki, za które wymienisz dowolną postać.</p></div>"""


# ---------------------------------------------------------------- drużyna


def druzyna(s: dict, f: dict, w: dict) -> str:
    miejsc, k, akt = gra.miejsca(s, gra.DRUZYNA), "", w.get("miejsce")
    for i, prog in enumerate(gra.DRUZYNA):
        if i < len(s["druzyna"]):
            pid = s["druzyna"][i]
            o = gra.opis(s, pid)
            k += f'<div class="r czl{" t" if akt == i else ""}"><button class="tlo{" zl" if o["zlota"] else ""}" style="background-color:{TLO_RZ[o["r"]]}" data-a="postac:{pid}" title="Zobacz postać">{figurka(s, pid, 96)}</button><div class="tr"><div style="font-size:23px;line-height:1.05">{e(o["nazwa"])}</div><div class="w" style="gap:6px;flex-wrap:wrap">{typ(o["typ"])}{rola(o["rola"])}</div><div>poziom {o["poziom"]}<span class="ja">, moc {gra.moc_postaci(s, pid)}</span></div><div class="ja" style="line-height:1.15">{e(o["un"])}. {e(gra.opis_um(s, pid))}</div>{guzik(f"miejsce:{i}", "Wybierasz" if akt == i else "Zmień", "m c", akt == i)}</div></div>'
        elif i < miejsc:
            k += f'<div class="r czl{" t" if akt == i else ""}"><div class="tlo" style="background:var(--pus)"></div><div class="tr"><div style="font-size:23px">Wolne miejsce</div>{guzik(f"miejsce:{i}", "Wybierz", "m")}</div></div>'
        else:
            k += f'<div class="r czl"><div class="tlo" style="background:var(--pus)">{ikona("klodka", 54)}</div><div class="tr"><div style="font-size:23px">Miejsce {i + 1}</div><div class="ja">otworzy się na poziomie {prog}</div></div></div>'
    wybor = ""
    if akt is not None and akt < miejsc:
        kto = sorted(gra.wolne(s), key=lambda i: (-gra.moc_postaci(s, i), i))
        wybor = f'<div><div class="w mb" style="margin-bottom:12px"><h2 style="margin:0">Kto na miejsce {akt + 1}?</h2>{guzik("miejsce:", "Zamknij", "m c")}</div><div class="kaf">{"".join(_kafelek(s, i, 64, False, f"druzyna:{i}:{akt}", f"moc {gra.moc_postaci(s, i)}") for i in kto) or "Nikogo wolnego."}</div></div>'
    zr, tab = gra.zrodla_premii(s["druzyna"]), ""
    for co, nazwa in gra.PREMIE.items():
        if sum(n for c, n, _ in zr if c == co):
            tab += f'<span>{nazwa}</span><span class="ile">+{sum(n for c, n, _ in zr if c == co)}%</span><span class="ja">{e(", ".join(x for c, _, x in zr if c == co))}</span>'
    ek = []
    for n, (co, a, b, kto) in EKIPY.items():
        mam = [i for i in kto if i in s["postacie"]]
        ek.append((-min(3, sum(i in s["druzyna"] for i in kto)), -min(3, len(mam)), n, co, a, b, kto))
    eki = ""
    for t, _, n, co, a, b, kto in sorted(ek):
        buzie = "".join(f'<span title="{e(POSTACIE[i]["formy"][0])}">{figurka(s, i, 32) if i in s["postacie"] else obraz(adres("cien", i, "#8d7ba8"), 32, "nieznana postać")}</span>' for i in kto)
        eki += f'<div class="r ek{" ma" if -t >= 2 else ""}"><div style="line-height:1.15"><span style="font-size:22px">{e(n)}</span><div class="ja">{gra.PREMIE[co]} +{a}%{f", we trójkę +{b}%" if len(kto) > 2 else ""}</div></div><div class="w tny">{buzie}</div></div>'
    p = gra.prognoza(s)
    wr = gra.wrog(s["kamp"])
    prog = f"da radę, pacjentowi zostanie {p['st']} sił" if p["ok"] else f"jeszcze za trudny, zostałoby {p['hp']}% choroby"
    sucho = gra.rozwin_druzyne(s, True)
    return f"""<div class="k" style="gap:26px"><div class="w mb" style="flex-wrap:wrap"><div style="line-height:1.2"><span style="font-size:27px">Moc drużyny {liczba(gra.moc(s))}</span><div class="ja">{e(wr["nazwa"])}: {prog}</div></div><div class="w" style="flex-wrap:wrap">{guzik("uloz", "Ułóż najlepszą")}{guzik("rozwin", "Rozwiń drużynę", "c", not sucho)}</div></div>
<div class="skl4">{k}</div>{wybor}<div><h2>Premie drużyny</h2>{f'<div class="r prem">{tab}</div>' if tab else '<p class="ja">Na razie żadnych. Wstaw dwie osoby z jednej ekipy albo trzy jednego typu.</p>'}</div>
<div><h2>Ekipy</h2><p class="ja" style="margin:-4px 0 12px;line-height:1.2">Działają, gdy w drużynie są co najmniej dwie osoby z ekipy.</p><div class="eki">{eki}</div></div></div>"""


# ---------------------------------------------------------------- postacie


def _sprzet_kto(s: dict, pid: str) -> str:
    sp, out = s["postacie"][pid]["sp"], ""
    for m, (nazwa, _) in gra.MIEJSCA_SPRZETU.items():
        x = s["sprzet"].get(str(sp.get(m)))
        if x:
            out += f'<button class="tn" style="background:{TLO_RZ[x["r"]]}" data-a="rzecz:{sp[m]}" title="{e(gra.nazwa_sprzetu(x))}, poziom {x["l"]}">{ikona(m, 33)}</button>'
        else:
            out += f'<button class="tn pust" data-a="strona:sprzet" title="{nazwa}: nic">{ikona(m, 33)}</button>'
    return out


def _panel(s: dict, pid: str) -> str:
    o = gra.opis(s, pid)
    formy = "".join(obraz(adres("postac", pid, i, o["zlota"]) if o["ma"] and i <= o["forma"] else adres("cien", pid, "#8d7ba8"), 48, x if i <= o["forma"] else "jeszcze nieznana forma") for i, x in enumerate(o["formy"]))
    um = f'<div style="line-height:1.2"><span style="font-size:22px">{e(o["un"])}</span>{", poziom " + str(o["ul"]) if o["ma"] else ""}<div class="ja">{e(gra.opis_um(s, pid))}</div></div>'
    tal = f'<div style="line-height:1.2"><span style="font-size:22px">Talent: {e(walka.TALENTY[o["tal"]][0])}</span><div class="ja">{e(walka.TALENTY[o["tal"]][1])}</div></div>' if o["tal"] else ""
    eki = ", ".join(n for n, v in EKIPY.items() if pid in v[3])
    d = ""
    if o["ma"]:
        w = s["postacie"][pid]
        baza = gra.prog_postaci(o["poziom"])
        szczyt = o["poziom"] >= o["maks"]
        d += f'<div class="w mb"><span>poziom {o["poziom"]} z {o["maks"]}</span><span class="ja">moc {gra.moc_postaci(s, pid)}</span></div>{pasek(o["xp"] - baza, o["nast"] - baza, 16) if o["nast"] else pasek(1, 1, 16)}'
        c = gra.cena_awansu(w)
        if szczyt and c:
            d += f'<button class="g m" data-a="awans:{pid}"{"" if gra.moze_awans(s, pid) else " disabled"}>Awans {o["a"] + 1}<span class="w cena">{ile(o["typ"], z_ilu(s["prep"][o["typ"]], c[0]), 18, "preparaty tego typu")}{ile("monety", c[1], 18)}</span></button>'
        elif not szczyt:
            d += f'<button class="g m c" data-a="notatka:{pid}"{"" if s["notatki"] else " disabled"}>Daj notatkę<span class="w cena">{ile("notatki", s["notatki"], 18)}</span></button>'
        d += um
        u = gra.cena_um(w)
        if u:
            d += f'<button class="g m c" data-a="um:{pid}"{"" if s["skrypty"] >= u[0] and s["monety"] >= u[1] else " disabled"}>Ulepsz umiejętność<span class="w cena">{ile("skrypty", z_ilu(s["skrypty"], u[0]), 18)}{ile("monety", u[1], 18)}</span></button>'
        elif w["u"] < gra.MAX_UM:
            d += '<span class="ja">Dalsze ulepszenia po awansie.</span>'
        d += tal + f'<div>{gwiazdki(o["gw"])}<div class="ja" style="margin-top:6px;line-height:1.15">{"Komplet gwiazdek" if o["gw"] >= gra.MAX_GW else "Następna: " + gra.GWIAZDKI[o["gw"]]}</div></div>'
        if gra.otwarte(s, "sprzet"):
            d += f'<div class="w" style="gap:8px">{_sprzet_kto(s, pid)}</div>'
        if pid in gra.na_dyzurze(s):
            d += '<span class="ja">Teraz na dyżurze.</span>'
        elif pid not in s["druzyna"]:
            d += guzik("strona:druzyna", "Ułóż drużynę", "m c")
    else:
        d += um + tal
    if o["r"] in gra.ZYCZENIA:
        jest = pid in s["gacha"]["zycz"]
        d += guzik("zyczenie:" + pid, "Skreśl z listy życzeń" if jest else "Na listę życzeń", "m c")
    if o["gw"] < gra.MAX_GW:
        cena = gra.WYMIANA[o["r"]]
        d += f'<button class="g m{" c" if o["ma"] else ""}" data-a="wymien:{pid}"{"" if s["odlamki"] >= cena else " disabled"}>{"Wymień na gwiazdkę" if o["ma"] else "Wymień odłamki"}<span class="w cena">{ile("odlamki", z_ilu(s["odlamki"], cena), 18)}</span></button>'
    duza = figurka(s, pid, 160) if o["ma"] else obraz(adres("cien", pid, "#8d7ba8"), 160, "nieznana postać")
    return f"""<div class="r sc" style="padding:0" data-sc="panel"><div style="background-color:{TLO_RZ[o["r"]] if o["ma"] else "var(--pus)"};display:flex;justify-content:center;padding:14px 0 10px"{' class="zl"' if o["zlota"] else ""}>{duza}</div>
<div class="k" style="padding:14px 16px 16px;gap:13px"><div><h2 style="margin:0 0 6px">{e(o["nazwa"])}</h2><span class="ja">{e(o["z"])}, {RZADKOSCI[o["r"]]}</span></div><div class="w" style="gap:6px">{typ(o["typ"])}{rola(o["rola"])}</div>{f'<p class="kw ja">„{e(o["kw"])}”</p>' if o["ma"] else ""}<div class="w" style="gap:6px">{formy}</div>{d}<div class="ja" style="line-height:1.2">Ekipy: {e(eki)}</div></div></div>"""


def postacie(s: dict, _f: dict, w: dict) -> str:
    fl = w.get("filtr") or ""
    filtry = "".join(f'<button class="g m{"" if fl == k else " c"}" data-a="filtr:{k}">{t}</button>' for k, t in (("", "Wszystkie"), *TYPY.items()))
    lista = [gra.opis(s, i) for i in POSTACIE if not fl or POSTACIE[i]["typ"] == fl]
    pid = w.get("pid") if w.get("pid") in POSTACIE else s["druzyna"][0]
    grupy = ""
    for r in (2, 1, 0):
        l = sorted((o for o in lista if o["r"] == r), key=lambda o: (not o["ma"], -o["poziom"], -o["gw"], o["nazwa"]))
        ma = sum(o["ma"] for o in l)
        grupy += f'<h3>{("Rzadkie", "Epickie", "Legendarne")[r]} <span class="ja">{ma} z {len(l)}</span></h3><div class="kaf">{"".join(_kafelek(s, o["id"], 64, o["id"] == pid) for o in l)}</div>'
    zapas = ile("odlamki", s["odlamki"]) + ile("notatki", s["notatki"]) + ile("skrypty", s["skrypty"]) + "".join(ile(t, s["prep"][t], 20, f"preparaty typu {TYPY[t]}") for t in TYPY)
    return f'<div class="w mb" style="flex-wrap:wrap;margin-bottom:14px"><div class="w" style="gap:2px;flex-wrap:wrap">{filtry}</div><div class="w" style="gap:18px;flex-wrap:wrap">{zapas}</div></div><div class="dwp"><div class="sc" data-sc="kaf-{fl}">{grupy}</div>{_panel(s, pid)}</div>'


# ---------------------------------------------------------------- oddziały


def oddzialy(s: dict, f: dict, _w: dict) -> str:
    dzis = f["dzis"]
    t = gra.konsylium(s, gra.tydzien(dzis))
    if gra.otwarte(s, "konsylium"):
        n = t["e"]
        slaby = next(a for a, b in walka.PRZEWAGA.items() if b == t["typ"])
        ilu = sum(POSTACIE[i]["typ"] == slaby for i in s["druzyna"])
        if n < len(gra.NAGRODY_KONSYLIUM):
            od, do = (gra.prog_konsylium(n - 1) if n else 0), gra.prog_konsylium(n)
            co, x = gra.NAGRODY_KONSYLIUM[n]
            post = f'<div class="w mb"><span>próg {n + 1} z {len(gra.NAGRODY_KONSYLIUM)}</span>{ile(co, x)}</div>{pasek(t["o"] - od, do - od, 24)}'
        else:
            post = "<div>Wszystkie progi zaliczone. Nowy przypadek w poniedziałek.</div>"
        kons = f'<div class="r" style="display:flex;gap:16px;padding:14px 16px;align-items:center">{obraz(adres("choroba", t["rys"]), 80, t["nazwa"])}<div class="k" style="flex:1;gap:9px"><div style="font-size:23px">{e(t["nazwa"])}</div>{post}<div class="w" style="flex-wrap:wrap">Słaby punkt: {typ(slaby)}<span class="ja">{f"w drużynie: {ilu}" if ilu else "taka osoba w drużynie trafia mocniej"}</span></div></div></div>'
    else:
        kons = f'<p class="ja">Otworzy się na poziomie {gra.OTWARCIA["konsylium"]}.</p>'
    if gra.otwarte(s, "dyzury"):
        miejsc, d = gra.miejsca(s, gra.MIEJSCA_DYZUROW), ""
        for x in s["dyz"]:
            co, n = gra.nagroda_dyzuru(x, [i for i in x["zal"] if i in POSTACIE])
            d += f'<div class="r wiersz"><div class="w" style="gap:2px">{"".join(figurka(s, i, 48) for i in x["zal"] if i in POSTACIE)}</div><div style="flex:1;line-height:1.1">{gra.DYZURY[x["id"]][0]}<div style="margin-top:7px">{pasek(x["p"], x["c"], 16, "c")}</div></div>{ile(x["typ"] if co == "prep" else co, n)}</div>'
        for o in gra.oferty(s, dzis):
            if not o["wziety"]:
                zal = gra.zaloga(s, o["typ"])
                co, n = gra.nagroda_dyzuru(o, zal)
                mozna = len(s["dyz"]) < miejsc and len(zal) == gra.ZALOGA
                d += f'<div class="r wiersz"><div style="flex:1;line-height:1.15">{gra.DYZURY[o["id"]][0]}<div class="w ja" style="gap:8px;margin-top:4px">najlepiej {typ(o["typ"])}</div></div>{ile(o["typ"] if co == "prep" else co, n)}{guzik("wyslij:" + str(o["nr"]), "Wyślij", "m c", not mozna)}</div>'
        kn = next((p for p in gra.MIEJSCA_DYZUROW if p > gra.staz(s)), None)
        gl = guzik("obsadz", "Obsadź wszystkie", "m") if gra.mozna_obsadzic(s, dzis) else ""
        dyz = f'<div class="w mb" style="margin-bottom:12px"><h2 style="margin:0">Dyżury <span class="ja">{len(s["dyz"])} z {miejsc}</span></h2>{gl}</div><div class="k" style="gap:10px">{d or "<p class=ja>Na dziś wszystkie dyżury są obsadzone.</p>"}</div>' + (f'<p class="ja" style="margin-top:10px">Kolejne miejsce na poziomie {kn}.</p>' if kn else "")
    else:
        dyz = f'<h2>Dyżury</h2><p class="ja">Otworzą się na poziomie {gra.OTWARCIA["dyzury"]}.</p>'
    runda, tu = divmod(s["kamp"], ILE)
    mapa = ""
    for n, (nazwa, pow_, lista) in enumerate(ODDZIALY):
        zr = max(0, min(NA_ODDZIALE, tu - n * NA_ODDZIALE))
        stan = "zr" if zr == NA_ODDZIALE else "tu" if n == tu // NA_ODDZIALE else "zam"
        pola = "".join(f'<i class="{"p" if i < zr else "a" if stan == "tu" and i == zr else ""}{" sz" if i == NA_ODDZIALE - 1 else ""}" title="{e(x[0])}"></i>' for i, x in enumerate(lista))
        op = "; ".join(f"{POWIKLANIA[x][0]}: {POWIKLANIA[x][1]}" for x in pow_) or "bez powikłań"
        mapa += f'<div class="r odd {stan}"><div class="w">{obraz(adres("choroba", lista[-1][2]), 48)}<div style="line-height:1.1;flex:1"><span style="font-size:22px">{e(nazwa)}</span><div class="pola">{pola}</div></div></div><div class="ja" style="line-height:1.15">{e(op)}</div></div>'
    return f"""<div class="k" style="gap:28px"><div class="dwr"><div>{dyz}</div><div><h2>Konsylium tygodnia</h2>{kons}</div></div>
<div><h2>Kampania{f", ostry dyżur {runda}" if runda else ""} <span class="ja">{tu} z {ILE}</span></h2><div class="mapa">{mapa}</div></div></div>"""


# ---------------------------------------------------------------- sprzęt


def sprzet(s: dict, _f: dict, w: dict) -> str:
    if not gra.otwarte(s, "sprzet"):
        return f'<p style="font-size:23px">Sprzęt otworzy się na poziomie {gra.OTWARCIA["sprzet"]}.</p>'
    zal = gra.zalozone(s)
    lista = sorted(s["sprzet"], key=lambda i: (i not in zal, -s["sprzet"][i]["r"], -s["sprzet"][i]["l"], int(i)))
    akt = str(w.get("rzecz") or "")
    akt = akt if akt in s["sprzet"] else (lista[0] if lista else "")
    kaf = "".join(f'<button class="r{" t" if i == akt else ""}" style="background:{TLO_RZ[x["r"]]}" data-a="rzecz:{i}" title="{e(gra.nazwa_sprzetu(x))}">{f"<span class=nosi>{figurka(s, zal[i], 32)}</span>" if i in zal else ""}<span style="padding:9px 0 5px">{ikona(x["m"], 44)}</span><span class="pz">poz. {x["l"]}</span></button>' for i, x in ((i, s["sprzet"][i]) for i in lista))
    panel = ""
    if akt:
        x = s["sprzet"][akt]
        z, k, a, b = gra.ZESTAWY[x["z"]]
        cena = gra.cena_ulepszenia(x)
        ulep = f'<button class="g m" data-a="ulepsz:{akt}"{"" if s["monety"] >= cena else " disabled"}>Ulepsz<span class="w cena">{ile("monety", cena, 18)}</span></button>' if cena else '<span class="ja">Najwyższy poziom.</span>'
        kto = "".join(f'<button class="tn{" t" if zal.get(akt) == i else ""}" style="background:{TLO_RZ[POSTACIE[i]["r"]]}" data-a="{"zdejmij" if zal.get(akt) == i else "zaloz"}:{i}:{x["m"] if zal.get(akt) == i else akt}" title="{e(gra.opis(s, i)["nazwa"])}">{figurka(s, i, 48)}</button>' for i in s["druzyna"])
        panel = f"""<div class="r sc" style="padding:0"><div style="background:{TLO_RZ[x["r"]]};display:flex;justify-content:center;padding:18px 0">{ikona(x["m"], 110)}</div><div class="k" style="padding:14px 16px 16px;gap:13px"><h2 style="margin:0">{e(gra.nazwa_sprzetu(x))}</h2>
<div style="line-height:1.3">poziom {x["l"]} z {gra.MAX_SPRZET[x["r"]]}<br>{gra.PREMIE[gra.MIEJSCA_SPRZETU[x["m"]][1]]} +{pct(gra.glowna(x))}%<br>{gra.PREMIE[x["p"][0]]} +{x["p"][1]}%</div>{ulep}<div class="ja" style="line-height:1.2">Zestaw {e(z)}: dwie części to {gra.PREMIE[k]} +{a}%, trzy +{b}%.</div><div>Kto nosi<div class="w tny" style="margin-top:8px;justify-content:flex-start">{kto}</div></div></div></div>"""
    slabe = any(i not in zal and x["r"] == 0 and x["l"] == 0 for i, x in s["sprzet"].items())
    return f"""<div class="w mb" style="flex-wrap:wrap;margin-bottom:16px"><div class="w" style="flex-wrap:wrap">{guzik("najlepszy", "Załóż drużynie najlepszy", "", not lista)}{guzik("slabe", "Rozłóż nieużywany słaby", "c", not slabe)}</div><span class="ja">{len(lista)} z {gra.MAGAZYN}</span></div>
{f'<div class="dwp"><div class="sc" data-sc="sprzet"><div class="kaf">{kaf}</div></div>{panel}</div>' if lista else '<p class="ja">Jeszcze nic tu nie ma. Sprzęt wypada na oddziałach i z automatu.</p>'}"""


# ---------------------------------------------------------------- zasady, odznaki, ustawienia


def jak(s: dict, _f: dict, _w: dict) -> str:
    """Zasady gry. Liczby biorą się ze stałych w gra.py, więc opis nie rozjedzie się z grą."""
    G = gra

    def dzial(ik: str, tytul: str, *akapity: str) -> str:
        return f'<div class="r jak"><div class="w" style="margin-bottom:10px">{ik}<h2 style="margin:0">{tytul}</h2></div>' + "".join(x if x.startswith("<") else f"<p>{x}</p>" for x in akapity) + "</div>"

    def tab(wiersze: list) -> str:
        return '<div class="tab" style="grid-template-columns:auto 1fr">' + "".join(f"<span>{x}</span>" for w in wiersze for x in w) + "</div>"

    lider = s["druzyna"][0]
    otw = [(f"poziom {n}", ", ".join((["miejsce w drużynie"] if n in G.DRUZYNA else []) + [t for k, t in (("sprzet", "sprzęt"), ("dyzury", "dyżury"), ("konsylium", "konsylium tygodnia")) if G.OTWARCIA[k] == n] + (["miejsce na dyżur"] if n in G.MIEJSCA_DYZUROW[1:] else []))) for n in sorted({*G.DRUZYNA, *G.OTWARCIA.values(), *G.MIEJSCA_DYZUROW} - {1})]
    kroki = "".join(f"<li>{x}</li>" for x in (
        "Ucz się w Anki jak zwykle, na komputerze albo na telefonie. Każda karta to kilka uderzeń Twojej drużyny.",
        "Drużyna sama leczy kolejnych pacjentów, zdobywa doświadczenie i łupy, a Ty zbierasz żetony.",
        "Żetony wrzucasz do automatu. Nowe postacie i powtórki wzmacniają drużynę na trudniejsze oddziały.",
    ))  # fmt: skip
    return f"""<div class="r jak" style="margin-bottom:22px"><h2>W skrócie</h2><ol>{kroki}</ol><p>Jeśli nie chcesz w nic wnikać, raz na jakiś czas kliknij „Ułóż najlepszą” i „Rozwiń drużynę”. Gra nie ma kar. Po przerwie niczego nie stracisz poza serią dni.</p></div><div class="jaki">""" + "".join([
        dzial(ikona("energia", 30), "Nauka i energia", f"Nowa karta daje {G.PKT_NOWA} punkty, powtórka {G.PKT_POWTORKA}, karta w nauce {G.PKT_INNA}. Punkty zamieniają się w energię, a jednostka energii to jedno uderzenie drużyny. Kto zwykle robi mniej kart, dostaje z karty więcej energii.",
              "Ocena karty nie zmienia nagrody, więc odpowiadaj szczerze. Odpowiedzi szybsze niż 0,8 sekundy się nie liczą."),
        dzial(ikona("zeton", 36), "Automat", f"Żeton wpada co {G.PKT_ZETON} energii, a kolejne za cel dnia, nowy poziom, oddziały, konsylium i serię. Dziesięć losów kosztuje {G.DZIESIEC} żetonów, a jeden dziennie w stałym automacie jest za darmo.",
              tab([(r, f"{pct(x)}%") for r, x in zip(RZADKOSCI, G.SZANSE)]),
              f"Epicka postać wypada najpóźniej w {G.GWARANCJA[1]}. kapsule z rzędu, legendarna w {G.GWARANCJA[2]}. Od {G.MIEKKA}. kapsuły szansa na legendarną szybko rośnie.",
              "Legendarna z automatu tygodnia to w połowie przypadków postać tygodnia, a po pudle następna na pewno. W stałym automacie częściej wypadają postacie z Twojej listy życzeń."),
        dzial(ikona("gwiazdka", 36), "Powtórki i odłamki", f"Druga i kolejne takie same postacie dają gwiazdki, najwyżej {G.MAX_GW}. Każda gwiazdka wzmacnia postać:", "<ol>" + "".join(f"<li>{x}</li>" for x in G.GWIAZDKI) + "</ol>",
              "Powtórki dają też odłamki. Wymienisz je w zakładce „Postacie” na kogo chcesz:", tab([(r, f"{x} odłamków") for r, x in zip(RZADKOSCI, G.WYMIANA)])),
        dzial(obraz(adres("choroba", "serce"), 40), "Leczenie", "Drużyna osłabia chorobę, a pacjent powoli traci siły. Trzeba zdążyć, zanim spadną do zera. W walce nie ma losowania, więc gra z góry wie, czy się uda, i podejmuje tylko takie przypadki.",
              "Gdy następny jest za trudny, drużyna robi obchód: leczy zwykłych pacjentów, rośnie i zbiera łupy. Okno podpowiada wtedy, co pomoże.",
              "Umysł wygrywa z Siłą, Siła z Cieniem, a Cień z Umysłem. Przewaga wzmacnia ataki o jedną czwartą."),
        dzial(figurka(s, lider, 40), "Drużyna", "Każda postać ma rolę:", tab([("Natarcie", "zadaje najwięcej obrażeń"), ("Kontrola", "osłabia chorobę albo spowalnia ją"), ("Wsparcie", "wzmacnia i przyspiesza pozostałych"), ("Opieka", "leczy i chroni pacjenta")]),
              "Dwie lub trzy osoby z jednej ekipy dają premię całej drużynie. Premia jest też za trzy osoby jednego typu, za wszystkie trzy typy i za cztery różne role.", "Legendarne postacie mają dodatkowo talent."),
        dzial(obraz(adres("postac", lider, len(POSTACIE[lider]["formy"]) - 1, False), 40), "Rozwój postaci", f"Drużyna zdobywa doświadczenie z każdym uderzeniem. Na poziomie {G.najwyzszy(0)}, {G.najwyzszy(1)}, {G.najwyzszy(2)} i {G.najwyzszy(3)} potrzebny jest awans: preparaty typu tej postaci i monety. Awans wzmacnia, odsłania nowe formy i pozwala dalej ulepszać umiejętność.",
              tab([(ikona("notatnik", 22), f"notatka daje {G.NOTATKA_XP} doświadczenia"), (ikona("skrypty", 22), "skrypty ulepszają umiejętność"), (ikona("U", 18), "preparaty są potrzebne do awansu")])),
        dzial(ikona("mapy", 36), "Oddziały", f"Kampania ma {len(ODDZIALY)} oddziałów po {NA_ODDZIALE} przypadków. Każdy oddział ma inne powikłanie, więc czasem trzeba zmienić skład. Ostatni przypadek jest najtrudniejszy i daje najwięcej. Po całej kampanii zaczyna się ostry dyżur, który nie ma końca."),
        dzial(ikona("a", 36), "Sprzęt", "Każda osoba nosi stetoskop, fartuch i identyfikator. Dwie lub trzy części jednego zestawu dają dodatkową premię. Sprzęt ulepszasz za monety, a niepotrzebny rozkładasz."),
        dzial(ikona("ksiezyc", 36), "Dyżury i konsylium", "Osoby spoza drużyny możesz wysłać parami na dyżury. Wracają same, z nagrodą i doświadczeniem.",
              "Konsylium to jeden bardzo trudny przypadek na cały tydzień. Trafia w niego każde uderzenie, a kolejne progi dają nagrody."),
        dzial(ikona("medal", 36), "Zadania i seria", "Codziennie masz rozgrzewkę, cel dnia, wszystkie powtórki i fiszki z planera. Cel to 70% Twojego zwykłego dnia, a gdy skończą się karty, zalicza się sam.",
              f"Serię podtrzymuje {G.SERIA_KART} kart dziennie. Masz jeden wolny dzień w zapasie i kolejny za każde 7 dni, najwyżej dwa."),
        dzial(ikona("klodka", 36), "Co się otworzy", "Poziom rośnie od energii. Każdy daje 40 monet i żeton, a co piąty cztery żetony.", tab(otw)),
        dzial(ikona("notatnik", 36), "Telefon i drugi komputer", f"Karty zrobione na telefonie doliczą się, gdy Anki na komputerze zsynchronizuje się z AnkiWeb. Spóźnione odpowiedzi liczą się do {G.OKNO_DNI} dni wstecz."),
    ]) + "</div>"  # fmt: skip


def odznaki(s: dict, _f: dict, _w: dict) -> str:
    k = ""
    for i, (nazwa, opis, _, nag) in sorted(gra.ODZNAKI.items(), key=lambda x: x[0] not in s["odzn"]):
        ma = i in s["odzn"]
        k += f'<div class="r{"" if ma else " brak"}">{ikona("medal", 44)}<div style="flex:1"><div style="font-size:22px">{e(nazwa)}</div><div class="ja">{e(opis)}</div></div>{"" if ma else "".join(ile(c, n, 18) for c, n in nag.items())}</div>'
    return f'<h2>Masz {len(s["odzn"])} z {len(gra.ODZNAKI)}</h2><div class="od">{k}</div>'


def ustawienia(s: dict, _f: dict, w: dict) -> str:
    def pole(n: str, t: str) -> str:
        return f'<label><input type="checkbox" data-z="{n}"{" checked" if w.get(n, True) else ""}><span>{t}</span></label>'

    return f"""<div class="k" style="gap:18px;max-width:640px;font-size:23px"><h2 style="margin:0">Gra w Anki</h2>{pole("panel", "Pokazuj dyżur na liście talii")}{pole("pasek", "Pokazuj pasek z drużyną pod kartą")}{pole("dymki", "Pokazuj podsumowanie po nauce i ważne nagrody")}
<h2 style="margin:14px 0 0">Nowa gra</h2><p style="line-height:1.25">Kasuje postacie i cały postęp w grze. Karty i postępy w Anki zostają bez zmian.</p><div>{guzik("od_nowa", "Zacznij od nowa…")}</div></div>"""


def strona(s: dict | None, f: dict | None, w: dict) -> str:
    """Całe wnętrze okna. w = {strona, pid, filtr, miejsce, rzecz, kaps, ot, przy, pasek, dymki, panel}."""
    if not s or not f:
        return start()
    n = gra.staz(s)
    akt = w.get("strona", "dyzur")
    znak = {"automat": gra.darmowy(s, f["dzis"]) or s["zetony"] >= gra.DZIESIEC, "oddzialy": gra.mozna_obsadzic(s, f["dzis"])}
    nav = "".join(f'<button class="{"t" if k == akt else ""}" data-a="strona:{k}">{t}{"<b></b>" if znak.get(k) and k != akt else ""}</button>' for k, t in STRONY if k not in gra.OTWARCIA or gra.otwarte(s, k))
    dni, od = s["seria"][0], gra.prog_gracza(n)
    st = f'<span title="Do następnego: {gra.prog_gracza(n + 1) - s["en"]} energii">poziom {n}<span style="display:block;width:96px;margin-top:5px">{pasek(s["en"] - od, gra.prog_gracza(n + 1) - od, 8, "c")}</span></span><span title="Rekord {s["seria"][2]}, wolne dni w zapasie: {s["seria"][1]}">{dni} {gra.odmiana(dni, "dzień", "dni", "dni")} z rzędu</span>{ile("zetony", s["zetony"])}{ile("monety", liczba(s["monety"]))}{ile("odlamki", s["odlamki"])}'
    return f'<div class="nag"><h1>{TYTUL}</h1><div class="w" style="gap:22px;font-size:23px;flex-wrap:wrap">{st}</div></div><nav>{nav}</nav>' + {"dyzur": dyzur, "automat": automat, "druzyna": druzyna, "postacie": postacie, "oddzialy": oddzialy, "sprzet": sprzet, "odznaki": odznaki, "jak": jak, "ustawienia": ustawienia}[akt](s, f, w)


# ---------------------------------------------------------------- panel na liście talii


CSS_PANELU = """<style>
center:has(>#stetoskop-dyzur){display:flex;flex-direction:column;align-items:center}center>#stetoskop-dyzur{order:-1;align-self:stretch;padding:0 12px 12px}
#stetoskop-gra{display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:4px 18px;align-items:center;max-width:620px;margin:18px auto 6px;padding:12px 18px 14px;text-align:left;border:1px solid var(--border,#c4c4c4);border-radius:var(--border-radius-medium,10px);background:var(--canvas-elevated,transparent);cursor:pointer}
#stetoskop-gra:hover{border-color:var(--border-strong,#888)}#stetoskop-gra img{image-rendering:pixelated;display:block}
#stetoskop-gra .sg-d{display:flex;align-items:flex-end}#stetoskop-gra .sg-d img+img{margin-left:-10px}
#stetoskop-gra p{margin:0;line-height:1.35}#stetoskop-gra .sg-s{color:var(--fg-subtle,#737373);font-size:.9em}
#stetoskop-gra .sg-p{height:5px;border-radius:3px;background:var(--border-subtle,#ddd);margin-top:7px;overflow:hidden}#stetoskop-gra .sg-p i{display:block;height:100%;background:#2fa8a8}
#stetoskop-gra button{white-space:nowrap;cursor:pointer}
@media(max-width:520px){#stetoskop-gra{grid-template-columns:auto minmax(0,1fr)}#stetoskop-gra button{grid-column:2;justify-self:start}}
</style>"""


def panel_talii(s: dict, f: dict, sesja: str = "") -> str:
    """Pasek z dyżurem na głównym ekranie Anki. Krój i kolory bierze z motywu Anki, z gry są tylko figurki."""
    dr = "".join(f'<img src="{adres("postac", i, gra.opis(s, i)["forma"], gra.opis(s, i)["zlota"])}" width="48" height="48" alt="">' for i in s["druzyna"])
    _, _, ok, jest, cel = gra.zadania(s, f, f["dzis"])[1]
    w = s["walka"]
    co = f'{e(w["wr"]["nazwa"])}, zostało {max(1, round(100 * w["hp"] / w["max"]))}% choroby' if w else "Pierwszy pacjent czeka na pierwszą kartę"
    lid = gra.opis(s, s["druzyna"][0])
    dol = e(sesja) if sesja else "Cel dnia zrobiony" if ok else f"Cel dnia: {jest} z {cel} kart" if jest else f'{e(lid["nazwa"])}: „{e(lid["kw"])}”'
    if s["nowosci"]:
        g = ("", "Zobacz nową grę")
    elif gra.darmowy(s, f["dzis"]):
        g = ("automat", "Darmowa kapsuła")
    elif s["zetony"] >= gra.DZIESIEC:
        g = ("automat", "Otwórz kapsuły")
    elif gra.mozna_obsadzic(s, f["dzis"]):
        g = ("oddzialy", "Obsadź dyżury")
    else:
        g = ("", "Dyżur")
    return f"""{CSS_PANELU}<div id="stetoskop-gra" onclick="pycmd('stetoskop_gra:')"><div class="sg-d">{dr}</div><div><p>{co}</p><p class="sg-s">{dol}</p><div class="sg-p"><i style="width:{round(100 * min(1, jest / cel)) if not ok else 100}%"></i></div></div><button onclick="event.stopPropagation();pycmd('stetoskop_gra:{g[0]}')">{g[1]}</button></div>"""
