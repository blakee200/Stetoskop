"""Wygląd okna gry: z samego stanu robi HTML. Bez Qt i bez zasad gry, żeby dało się go obejrzeć w zwykłej przeglądarce (podglad_gry.py).

Przyciski wysyłają „gra:działanie:argumenty” przez pycmd; odbiera je okno_gry.py. Tekst z danych zawsze przechodzi przez e().
"""

from __future__ import annotations

import base64
import json
import math
import pathlib
import time
from html import escape as e

try:
    from . import animacje, gra, walka
    from .demony import ODMIANY, obrysuj
    from .demony import siatka_demona as demon_siatka
    from .figurki import KONTUR, adres, png
    from .krainy import ILE, KLATWY, KRAINY, SCENY, W_KRAINIE, fragment
    from .postacie import EKIPY, POSTACIE, ROLE, RZADKOSCI, STARTERY, TYPY, ZYWIOLY
except ImportError:  # podglad_gry.py wczytuje ten plik bez pakietu
    import animacje
    import gra
    import walka
    from demony import ODMIANY, obrysuj
    from demony import siatka_demona as demon_siatka
    from figurki import KONTUR, adres, png
    from krainy import ILE, KLATWY, KRAINY, SCENY, W_KRAINIE, fragment
    from postacie import EKIPY, POSTACIE, ROLE, RZADKOSCI, STARTERY, TYPY, ZYWIOLY

TYTUL = "Ostatni Płomień"
STRONY = (("dyzur", "Wyprawa"), ("automat", "Przyzwania"), ("druzyna", "Drużyna"), ("postacie", "Postacie"), ("oddzialy", "Mapa"), ("kronika", "Kronika"), ("sprzet", "Sprzęt"), ("odznaki", "Odznaki"), ("jak", "Jak grać"), ("ustawienia", "Ustawienia"))
TLO_RZ = ("#bfe6df", "#dccbf5", "#ffe08a")

IKONY = {k: v.strip("\n").split("\n") for k, v in {
"odlamki": """
......k....
.....kck...
....kcwdk..
....kcwdk..
.k..kcwdk..
kck.kcddk..
kcdk.kdk.k.
kcdk.kk.kck
kcdk...kcwd
.kk....kcdk
........kk.""",
"skrypty": """
.kkkkkkkkk.
ksssssssssk
kssscsssiik
ksscccssiik
kscscscsiik
kssscsssiik
ksssccssiik
kssscscsiik
kssscsssiik
kiiiiiiiiik
.kkkkkkkkk.""",
"energia": """
.....k.....
....kqk....
....kqqk...
...kqoqk.k.
.k.kqoqkkqk
kqkqoooqqqk
kqqoozooqqk
kqoozzzooqk
kqoozwzooqk
.kqozwzoqk.
..kkkkkkk..""",
"a": """
........kkk
.......kwwk
......kwwck
.....kwwck.
....kwwck..
.kkkwwck...
kzzkwck....
.kzzkk.....
.kokzzk....
kokkkzk....
kk...kk....""",
"b": """
.kk.....kk.
kwwk...kwwk
kwccwkwccdk
kcccczccddk
.kcczzzcdk.
.kccczccdk.
.kccccccdk.
..kcccddk..
..kbbbbbk..
.kccdkccdk.
.kkkkkkkkk.""",
"c": """
..kkkkkkk..
.kzk...kzk.
kzk.....kzk
kzk.....kzk
.kzk...kzk.
..kzkkkzk..
...kkkkk...
..krwrrqk..
..krrrrqk..
...kqqqk...
....kkk....""",
"zlecenia": """
kkkkkkkkkkk
kozzzzzzzok
.kzkkkkkzk.
.kzzzzzzzk.
.kzkkkkzzk.
.kzzzzzzzk.
.kzkkkkkzk.
.kzzzzrrzk.
.kzzzzrrzk.
kozzzzzzzok
kkkkkkkkkkk""",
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
.....k.....
....kwk....
...kwpqk...
..kwpprqk..
.kwppprrqk.
kwpppprrrqk
.kpppprrqk.
..kppprqk..
...kpprk...
....kpk....
.....k.....""",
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
kkkkkkkkkk.
kozzzzzzzok
.kkkkkkkkk.
..kwwwwwk..
..kwkkkwk..
..kwwwwwk..
..kwkkwwk..
..kwwwwwk..
.kkkkkkkkk.
kozzzzzzzok
.kkkkkkkkkk""",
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
KOLOR_TYPU = {"U": "#58c8f0", "S": "#ff9a3c", "C": "#b07aff"}  # esencje
PALETA = {"k": KONTUR, "z": "#ffc42e", "o": "#e0902a", "w": "#ffffff", "r": "#ff6f61", "b": "#3566c8", "p": "#f48fb1", "q": "#d43a8a", "c": "#58c8f0", "d": "#2b86b8", "s": "#a9a3c9", "i": "#736c98"}
_ikony: dict = {}


# tło tylko na body: kolory nocne są na body.nightMode, więc html z własnym tłem świeciłby na żółto pod długą listą
CSS = """
:root{--sl:#1c1a3c;--tlo:#b9bfe8;--pan:#f3f2ff;--te:#3348ac;--ko:#ff8a3c;--tx:#1c1a3c;--sl2:#4a4a80;--pus:#c9c8e2;--szk:#dff5f0;--sc:#9fdcd6;--po:#e09a6a;--po2:#f2b98a;--wyb:#2a2140;--wybt:#fff}
.nightMode{--sl:#05040f;--tlo:#15122b;--pan:#292450;--te:#3c52c4;--ko:#ff8a3c;--tx:#f4f0ff;--sl2:#b9b4e4;--pus:#4a447c;--szk:#35586a;--sc:#2f4f78;--po:#7a4f58;--po2:#97656a;--wyb:#ffc86a;--wybt:#1c1a3c}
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
nav{display:flex;gap:2px;margin:14px 0 20px;flex-wrap:wrap}
nav button{background:none;color:var(--tx);padding:7px 8px;font-size:22px;line-height:1}nav button.t{background:var(--wyb);color:var(--wybt)}nav button:hover:not(.t){background:var(--pan)}
.dwa{display:grid;grid-template-columns:minmax(0,1.32fr) minmax(0,1fr);gap:30px}
.pas{display:grid;gap:2px;height:12px}.pas i{background:var(--pus)}.pas i.p{background:#e0344c}.pas.c i.p{background:#4a72e8}.pas.f i.p{background:#ff9a2e}
.scena{position:relative;overflow:hidden;background:#1c1a3c center bottom/auto 100%;image-rendering:pixelated}
.cien{position:absolute;height:12px;background:rgba(42,33,64,.28)}
.dymek{position:absolute;right:16px;top:12px;width:232px;margin:0;padding:7px 12px 9px;font-size:20px;line-height:1.1}
.kaf{display:grid;grid-template-columns:repeat(auto-fill,minmax(86px,1fr));gap:8px}
.kaf button{padding:5px 0 0;display:flex;flex-direction:column;align-items:center;position:relative;color:#2a2140;min-width:0}
.kaf .pz{background:var(--sl);color:#fff;align-self:stretch;text-align:center;font-size:18px;line-height:1;padding:3px 0 4px;margin-top:4px}
.kaf .t{box-shadow:0 -4px 0 var(--ko),0 4px 0 var(--ko),-4px 0 0 var(--ko),4px 0 0 var(--ko)}.kaf .t .pz{background:var(--ko);color:#2a2140}.zl{background-image:repeating-linear-gradient(45deg,rgba(255,255,255,.55) 0 6px,transparent 6px 14px)!important}
.zad{display:grid;grid-template-columns:20px minmax(0,1fr) auto;gap:8px 10px;align-items:center;padding:14px 16px;font-size:21px;line-height:1.1}
.pole{width:14px;height:14px;margin:3px;box-shadow:0 -3px 0 var(--sl),0 3px 0 var(--sl),-3px 0 0 var(--sl),3px 0 0 var(--sl)}.pole.p{background:#4a72e8}
.typ{padding:2px 8px 3px;color:#2a2140;font-size:19px;line-height:1}.typ.U{background:#8fdcf5}.typ.S{background:#ffbd80}.typ.C{background:#d3b5ff}
.kol{display:flex;flex-direction:column;gap:2px}.kol button{background:none;color:var(--tx);text-align:left;padding:5px 10px 6px;display:flex;justify-content:space-between;gap:8px;line-height:1.05}.kol button.t{background:var(--wyb);color:var(--wybt)}.kol span+span{white-space:nowrap}.kol button:hover:not(.t){background:var(--pan)}
.trzy{display:grid;grid-template-columns:212px minmax(0,1fr) 262px;gap:20px;height:calc(100vh - 176px);min-height:470px}.sc{overflow-y:auto;padding:0 6px 6px 0}
.gw{display:flex;gap:3px}.gw .n{opacity:.25;filter:grayscale(1)}
.skl{display:grid;grid-template-columns:repeat(auto-fill,minmax(205px,1fr));gap:16px}.skl .r{padding:14px;display:flex;flex-direction:column;align-items:center;gap:10px;text-align:center}.skl .r .g{align-self:stretch;margin-top:auto}
select{background:var(--pan);padding:7px 10px;box-shadow:0 -3px 0 var(--sl),0 3px 0 var(--sl),-3px 0 0 var(--sl),3px 0 0 var(--sl);margin:3px;max-width:100%}
.od{display:grid;grid-template-columns:repeat(auto-fill,minmax(268px,1fr));gap:12px}.od .r{padding:10px 14px;display:flex;gap:14px;align-items:center;line-height:1.1}.od .brak{background:none;box-shadow:0 -4px 0 var(--pus),0 4px 0 var(--pus),-4px 0 0 var(--pus),4px 0 0 var(--pus)}.od .brak .px{filter:grayscale(1);opacity:.4}
.log{font-size:20px;line-height:1.15;display:grid;grid-template-columns:auto minmax(0,1fr);gap:7px 14px;padding:12px 16px}
label{display:flex;gap:12px;align-items:center;cursor:pointer}input[type=checkbox]{width:20px;height:20px;accent-color:#3348ac}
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
.scena{height:300px}.scena canvas{position:absolute;inset:0;width:100%;height:100%;image-rendering:pixelated}.atk{position:absolute;left:0;right:0;bottom:5px;text-align:center;font-size:22px;line-height:1;text-shadow:2px 0 #120c1e,-2px 0 #120c1e,0 2px #120c1e,0 -2px #120c1e}.stany{position:absolute;left:12px;right:12px;top:10px;display:flex;justify-content:flex-end;gap:10px}.st{width:158px;padding:6px 10px 9px;font-size:20px;line-height:1.1;margin:0}.st .pas{margin-top:5px}
.czl1{position:absolute;animation:odd 1.6s steps(2) infinite}.wrg{position:absolute;right:16px;bottom:26px;animation:odd 1.3s steps(2) infinite}.podpis{padding:10px 14px 12px;display:flex;justify-content:space-between;align-items:center;gap:12px;line-height:1.15;margin-top:8px}
.karta{padding:14px 16px 16px;display:flex;flex-direction:column;gap:12px;align-items:stretch}.karta p{line-height:1.25}.karta .g{align-self:flex-start}.kw{line-height:1.2}
.wiersz{display:flex;align-items:center;gap:12px;padding:9px 12px;line-height:1.15}.wiersz>.op{flex:1}
.typ.R{background:var(--pus);color:var(--tx)}nav b{display:inline-block;width:9px;height:9px;background:var(--ko);margin-left:7px;vertical-align:middle}
.g .cena{display:inline-flex;gap:12px;margin-left:12px;vertical-align:middle}.los .g{display:inline-flex;align-items:center;gap:7px}
.tn{padding:3px;box-shadow:0 -3px 0 var(--sl),0 3px 0 var(--sl),-3px 0 0 var(--sl),3px 0 0 var(--sl);margin:3px;line-height:1;display:flex;align-items:center;justify-content:center}.tn.pust{background:var(--pus);min-width:54px;min-height:54px;font-size:26px;color:var(--sl2)}.tn.pust img{opacity:.3}.tn.t{box-shadow:0 -4px 0 var(--ko),0 4px 0 var(--ko),-4px 0 0 var(--ko),4px 0 0 var(--ko)}.tny{gap:8px;flex-wrap:wrap;justify-content:center;align-items:flex-end}.aut .tny{min-height:76px;align-items:center}
.skl4{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}.czl.t{box-shadow:0 -4px 0 var(--ko),0 4px 0 var(--ko),-4px 0 0 var(--ko),4px 0 0 var(--ko)}
.eki{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:12px}.ek{padding:10px 14px 12px;display:flex;flex-direction:column;gap:8px}.ek .tny{justify-content:flex-start;gap:2px}.ek.ma{box-shadow:0 -4px 0 #4a72e8,0 4px 0 #4a72e8,-4px 0 0 #4a72e8,4px 0 0 #4a72e8}
.dwp{display:grid;grid-template-columns:minmax(0,1fr) 300px;gap:20px;height:calc(100vh - 214px);min-height:470px}.dwp>*{min-height:0}h3{font-size:23px;margin:0 4px 8px}.kaf+h3{margin-top:18px}
.znak{position:absolute;right:3px;top:3px;background:var(--ko);width:17px;height:19px;font-size:19px;line-height:1;text-align:center}.nosi{position:absolute;right:0;top:0}
.mapa{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:12px}.odd{padding:11px 14px 13px;display:flex;flex-direction:column;gap:9px}.odd.zam{opacity:.6}.odd.tu{box-shadow:0 -4px 0 var(--ko),0 4px 0 var(--ko),-4px 0 0 var(--ko),4px 0 0 var(--ko)}
.pola{display:flex;gap:4px;margin-top:7px;align-items:center}.pola i{width:14px;height:14px;background:var(--pus)}.pola i.sz{width:20px;height:20px}.pola i.p{background:#4a72e8}.pola i.a{background:var(--ko)}
.kapsuly.jedna{grid-template-columns:minmax(180px,230px)}
@media (max-width:900px){.skl4{grid-template-columns:repeat(2,minmax(0,1fr))}}@media (max-width:760px){.dwp{grid-template-columns:1fr;height:auto}}
@keyframes odd{50%{transform:translateY(-5px)}}
.isk{position:absolute;animation:odd 1.1s steps(3) infinite}.dial{background:linear-gradient(#3a52c8,#141c66);color:#fff;box-shadow:0 -4px 0 #eef0ff,0 4px 0 #eef0ff,-4px 0 0 #eef0ff,4px 0 0 #eef0ff,0 -8px 0 var(--sl),0 8px 0 var(--sl),-8px 0 0 var(--sl),8px 0 0 var(--sl);margin:8px}
.fab{max-width:960px;margin:0 auto}.fab .scena{height:min(432px,calc(100vh - 330px));min-height:250px;cursor:pointer}.fab .dial{margin-top:22px;padding:16px 20px 14px;min-height:164px;display:flex;gap:18px;cursor:pointer;font-size:25px;line-height:1.25}
.fab .kwe{display:none;gap:18px;flex:1}.fab .kwe.t{display:flex}.fab .kwe>div{flex:1}.fab .kto{color:#ffd37a;display:block;margin-bottom:6px;line-height:1}.fab .dalej{align-self:flex-end;animation:odd .8s steps(2) infinite}.fab .nap{color:#dfe4ff}
.fab .mow{filter:none}.fab .stoi{position:absolute;animation:odd 1.6s steps(2) infinite}.fab .drg{animation:drg .3s steps(3) 2}
.noc1{background:linear-gradient(#3a52c8,#141c66);color:#fff}.noc1 .ja{color:#ccd4ff}
.rozd{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:14px}.rozd .r{display:flex;flex-direction:column}.rozd .ob{height:112px;background:center 88%/cover;image-rendering:pixelated;display:flex;align-items:flex-end;justify-content:flex-end;padding:0 10px 8px}.rozd .zam .ob{filter:grayscale(1) brightness(.5)}
.rozd .tu{box-shadow:0 -4px 0 var(--ko),0 4px 0 var(--ko),-4px 0 0 var(--ko),4px 0 0 var(--ko)}.rozd .op{padding:12px 14px 14px;display:flex;flex-direction:column;gap:9px;flex:1;line-height:1.15}.rozd .tron{grid-column:1/-1}.rozd .tron .ob{height:166px}
.zy{padding:2px 8px 3px;font-size:19px;line-height:1;color:#1c1430}.zy.ogien{background:#ff9a5c}.zy.mroz{background:#a8e6ff}.zy.grom{background:#ffe96b}.zy.wicher{background:#a0ecc4}.zy.blask{background:#fff3c0}.zy.mrok{background:#6a3ca8;color:#fff}
.sciez{display:flex;flex-direction:column;gap:7px}.sciez .kr{display:grid;grid-template-columns:34px 1fr;gap:10px;line-height:1.12;color:var(--sl2)}.sciez .nr{width:30px;height:26px;background:var(--pus);text-align:center;line-height:25px;color:var(--tx)}.sciez .ma .nr{background:#4a72e8;color:#fff}.sciez .ma{color:var(--tx)}.sciez .ter{color:var(--tx)}.sciez .ter .nr{background:var(--ko);color:#2a2140}
.formy{display:flex;justify-content:space-between;align-items:flex-end}.formy button{background:none;padding:3px 3px 5px}.formy button:hover{background:var(--tlo)}
.pokaz{max-width:900px;margin:0 auto}.pokaz .scena{height:min(390px,calc(100vh - 380px));min-height:240px}.trzyp{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:18px 0}.trzyp button{text-align:left;padding:10px 14px 12px;line-height:1.15;color:var(--tx)}.trzyp .t{box-shadow:0 -4px 0 var(--ko),0 4px 0 var(--ko),-4px 0 0 var(--ko),4px 0 0 var(--ko)}
.ewo{max-width:900px;margin:0 auto}.ewo .sala{height:330px;background:radial-gradient(circle at 50% 62%,var(--bl) 0,#2a1f52 34%,#120c26 72%);position:relative;overflow:hidden}.ewo .po,.ewo .pr{position:absolute;left:50%;bottom:34px;margin-left:-128px}.ewo .pr{opacity:0}
.ewo .blask{position:absolute;inset:0;background:#fff;opacity:0}.ewo .wid{position:absolute;bottom:34px;left:12%;opacity:.55}.licz{display:grid;grid-template-columns:auto auto auto 1fr;gap:8px 13px;align-items:baseline;align-content:start;padding:14px 18px;line-height:1.1}.licz b{white-space:nowrap;font-weight:400;font-size:25px;color:#2c8a4c}.nightMode .licz b{color:#8ff08a}
@media (prefers-reduced-motion:no-preference){.ewo.rusz .pr{animation:ewp 2.3s steps(23) both}.ewo.rusz .po{animation:ewn 2.3s steps(23) both}.ewo.rusz .blask{animation:ewb 2.3s steps(23) both}.ewo.rusz .wid,.ewo.rusz .licz,.ewo.rusz .nowe{animation:ewk .4s 2.2s steps(4) both}}
@keyframes ewp{0%{opacity:1;filter:none}30%{opacity:1;filter:brightness(1.6)}38%{filter:brightness(9) saturate(0)}46%{filter:brightness(1.6)}54%{filter:brightness(9) saturate(0)}60%{filter:brightness(1.6);opacity:1}68%{filter:brightness(9) saturate(0);opacity:1}72%,100%{opacity:0;filter:brightness(9)}}
@keyframes ewn{0%,70%{opacity:0;filter:brightness(9) saturate(0);transform:scale(1)}73%{opacity:1;filter:brightness(9) saturate(0);transform:scale(1.18)}86%{filter:brightness(2.4);transform:scale(1.05)}100%{opacity:1;filter:none;transform:scale(1)}}
@keyframes ewb{0%,66%{opacity:0}73%{opacity:.95}100%{opacity:0}}@keyframes ewk{from{opacity:0;transform:translateY(12px)}}
.reak{display:grid;grid-template-columns:auto auto minmax(0,1fr);gap:9px 16px;padding:14px 16px;line-height:1.15;align-items:center}
@media (prefers-reduced-motion:reduce){.czl1,.wrg,.isk,.fab .stoi,.fab .dalej{animation:none}}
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
var fabStan=null;
function fab(d){var f=document.querySelector('.fab');if(!f){fabStan=null;return}
if(!fabStan||fabStan.nr!=f.dataset.fab)fabStan={nr:f.dataset.fab,i:0};
var k=f.querySelectorAll('.kwe');if(d){if(fabStan.pisze){clearInterval(fabStan.pisze);fabStan.pisze=null;fabTekst(k[fabStan.i],1e9);return}
if(fabStan.i+1>=k.length){gra('scena_koniec:'+f.dataset.fab);return}fabStan.i++}
var b=k[fabStan.i];k.forEach(function(x){x.classList.toggle('t',x==b)});
f.querySelectorAll('[data-stoi]').forEach(function(x){var mowi=x.dataset.stoi==b.dataset.kto;x.style.filter=mowi||!b.dataset.kto?'':'brightness(.6)';x.classList.toggle('drg',mowi&&!!d)});
clearInterval(fabStan.pisze);fabStan.pisze=null;
if(d&&!matchMedia('(prefers-reduced-motion:reduce)').matches){var n=0;fabTekst(b,0);fabStan.pisze=setInterval(function(){n+=2;if(fabTekst(b,n)){clearInterval(fabStan.pisze);fabStan.pisze=null}},28)}else fabTekst(b,1e9)}
function fabTekst(b,n){var x=b.querySelector('.tek'),c=x.dataset.c||(x.dataset.c=x.textContent);x.textContent=c.slice(0,n);var r=document.createElement('span');r.style.visibility='hidden';r.textContent=c.slice(n);x.appendChild(r);return n>=c.length}
document.addEventListener('click',function(z){if(z.target.closest('.fab')&&!z.target.closest('[data-a]'))fab(1)});
document.addEventListener('keydown',function(z){if(document.querySelector('.fab')&&(z.key==' '||z.key=='Enter'||z.key=='ArrowRight')&&!(document.activeElement&&document.activeElement.dataset.a)){z.preventDefault();fab(1)}});
function swieze(){document.querySelector('.wyniki').classList.add('swieze')}
function pokaz(h,gora){var s={};document.querySelectorAll('[data-sc]').forEach(function(x){s[x.dataset.sc]=x.scrollTop});
var f=document.activeElement&&document.activeElement.dataset?document.activeElement.dataset.a:null,y=window.scrollY;
document.getElementById('app').innerHTML=h;
document.querySelectorAll('[data-sc]').forEach(function(x){if(s[x.dataset.sc])x.scrollTop=s[x.dataset.sc]});window.scrollTo(0,gora?0:y);
if(f){var n=Array.from(document.querySelectorAll('[data-a]')).find(function(x){return x.dataset.a==f});if(n)n.focus({preventScroll:true})}fab(0);bitwy()}
function rusz(){var x=document.querySelector('.ewo');if(x)x.classList.add('rusz')}
""" + animacje.JS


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
    """Bohater w swojej obecnej formie. Mały obrazek to portret, bo cała sylwetka byłaby nieczytelna."""
    o = gra.opis(s, pid)
    return obraz(adres("postac" if w >= 64 else "portret", pid, o["forma"], o["zlota"]), w, o["nazwa"], klasa)


def nieznana(pid: str, w: int, forma: int = 0) -> str:
    return obraz(adres("cien", pid, "#8d7ba8", forma) if w >= 64 else adres("cien_portretu", pid, "#8d7ba8"), w, "nieznana postać")


def pasek(jest: float, cel: float, n: int = 20, klasa: str = "") -> str:
    p = int(n * min(1, jest / cel)) if cel else n
    return f'<div class="pas {klasa}" style="grid-template-columns:repeat({n},1fr)">' + '<i class="p"></i>' * p + "<i></i>" * (n - p) + "</div>"


def guzik(akcja: str, tekst: str, klasa: str = "", wyl: bool = False) -> str:
    return f'<button class="g {klasa}" data-a="{e(akcja)}"{" disabled" if wyl else ""}>{tekst}</button>'


def typ(t: str) -> str:
    return f'<span class="typ {t}">{TYPY[t]}</span>'


def rola(r: str) -> str:
    return f'<span class="typ R">{ROLE[r]}</span>'


def zywiol(k: str) -> str:
    return f'<span class="zy {k}">{ZYWIOLY[k]}</span>'


def gwiazdki(n: int) -> str:
    return f'<span class="gw" title="Gwiazdki za powtórzone egzemplarze: {n} z {gra.MAX_GW}">' + "".join(f'<span class="{"" if i < n else "n"}">{ikona("gwiazdka", 18)}</span>' for i in range(gra.MAX_GW)) + "</span>"


def ile(co: str, n, w: int = 22, tyt: str = "") -> str:
    """Ikona z liczbą, np. cena albo zapas."""
    ik = {"monety": "moneta", "zetony": "zeton", "notatki": "notatnik"}.get(co, co)
    return f'<span class="w" style="gap:6px" title="{tyt or gra.RZECZ.get(co, ("", "", "esencje"))[1]}">{ikona(ik, w)}{n}</span>'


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
        return f'<button class="r{kl}" style="background:var(--pus)" data-a="{a}" title="{e(o["nazwa"])}, {RZADKOSCI[o["r"]]}, jeszcze jej nie masz">{nieznana(pid, w)}<span class="pz">{RZADKOSCI[o["r"]]}</span></button>'
    zn = '<span class="znak" title="Może awansować">!</span>' if gra.moze_awans(s, pid) else ""
    return f'<button class="r{kl}{" zl" if o["zlota"] else ""}" style="background-color:{TLO_RZ[o["r"]]}" data-a="{a}" title="{e(o["nazwa"])}, {RZADKOSCI[o["r"]]}">{zn}{figurka(s, pid, w)}<span class="pz">{pod or "poz. " + str(o["poziom"])}</span></button>'


KOLOR_RZ = (("#35b5aa", "#23857d"), ("#a877e8", "#7f52bd"), ("#ffc42e", "#e0902a"))
_rys: dict = {}


def _adres(klucz: tuple, siatka) -> str:
    if klucz not in _rys:
        _rys[klucz] = "data:image/png;base64," + base64.b64encode(png(siatka())).decode()
    return _rys[klucz]


def _siatka_krysztalu(rz: int) -> list:
    """Kryształ 14×14, a jego barwa mówi o rzadkości."""
    (j, c), g = KOLOR_RZ[rz], []
    for y in range(12):
        s = min(y + 1, 4, (13 - y) // 2)
        g.append([None if not 6 - s <= x < 6 + s else "#ffffff" if x == 7 - s and 2 <= y <= 6 else ("#fff6e6" if y < 3 else j) if x < 7 else c for x in range(12)])
    return obrysuj(g)


def _siatka_skrzyni(rz: int) -> list:
    """Skrzynia z kuźni; okucia w barwie rzadkości."""
    (j, c), g = KOLOR_RZ[rz], []
    for y in range(11):
        g.append([None if y == 0 and x in (0, 11) else KONTUR if y == 5 and x not in (5, 6) else (j if y < 5 else c) if x in (0, 1, 10, 11) or 5 <= x <= 6 and 4 <= y <= 7 else ("#b07a48" if y < 5 else "#8a5a34") if y % 3 else "#7e4e30" for x in range(12)])
    return obrysuj([[None] * 12, *g])


def _siatka_bramy(jasny: str, ciemny: str) -> list:
    """Kamienna brama 24×32 z wirem gwiazd w środku."""
    g = [[None] * 22 for _ in range(30)]
    for y in range(28):
        for x in range(22):
            dx, dy = x - 10.5, min(0, y - 11)
            q = (dx * dx + dy * dy) ** 0.5
            if q > 10.6:
                continue
            if q > 7.2:
                g[y][x] = "#6e6894" if (x + 2 * (y // 4)) % 5 and y % 4 else "#4a4570"
                if q > 9.6 and x < 11:
                    g[y][x] = "#9892bc"
            else:  # wir: pasma skręcają wokół środka
                r = (dx * dx + (y - 14) ** 2 * 0.5) ** 0.5
                k = math.sin(1.5 * r - 2 * math.atan2(y - 14, dx))
                g[y][x] = "#ffffff" if r < 1.3 else jasny if k > 0.1 else ciemny if k > -0.75 else "#241c4c"
    for x in range(22):
        g[28][x] = "#9892bc"
        g[29][x] = "#6e6894"
    for x, y in ((10, 1), (11, 1), (10, 2), (11, 2)):
        g[y][x] = "#ffd84a"
    return obrysuj(g)


def _siatka_kuzni(jasny: str, ciemny: str) -> list:
    """Kowadło przed paleniskiem, 24×32."""
    g = [[None] * 22 for _ in range(30)]

    def prost(x0: int, y0: int, x1: int, y1: int, k: str) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                g[y][x] = k

    prost(7, 0, 14, 7, "#4a4570")
    prost(3, 7, 18, 25, "#6e6894")
    prost(1, 10, 20, 25, "#6e6894")
    for y in range(8, 25, 4):
        prost(1 if y > 9 else 3, y, 20 if y > 9 else 18, y, "#4a4570")
    prost(5, 12, 16, 25, "#2a1a2c")
    prost(6, 11, 15, 11, "#2a1a2c")
    for x, h in zip(range(6, 16), (3, 6, 5, 9, 11, 8, 10, 6, 7, 3)):
        prost(x, 22 - h, x, 22, "#e0502c")
        prost(x, 22 - h // 2, x, 22, "#ffb02e")
    prost(3, 20, 18, 22, jasny)
    prost(0, 20, 3, 21, jasny)
    prost(6, 23, 15, 23, ciemny)
    prost(8, 24, 13, 26, ciemny)
    prost(5, 27, 16, 29, ciemny)
    prost(4, 20, 17, 20, "#ffffff")
    return obrysuj(g)


def zamkniete(co: str, rz: int, w: int, klasa: str = "") -> str:
    """Kryształ przed rozbiciem albo zamknięta skrzynia."""
    siatka = _siatka_skrzyni if co == "sprzet" else _siatka_krysztalu
    return f'<img class="px {klasa}" src="{_adres((co, rz), lambda: siatka(rz))}" style="width:{w}px;height:{w}px" alt="">'


# ---------------------------------------------------------------- początek


def start(w: dict | None = None) -> str:
    k = "".join(
        f'<div class="r" style="padding:20px;display:flex;flex-direction:column;align-items:center;gap:12px;width:230px;text-align:center">{obraz(adres("postac", p, 0, False), 160)}<h2 style="margin:0">{e(POSTACIE[p]["formy"][0])}</h2><div class="w">{zywiol(POSTACIE[p]["zy"])}{rola(POSTACIE[p]["rola"])}</div><p style="line-height:1.2">{e(POSTACIE[p]["z"])}</p><p class="ja" style="line-height:1.2;flex:1">„{e(POSTACIE[p]["kw"])}”</p>{guzik("start:" + p, "Wybieram")}</div>'
        for p in STARTERY
    )
    stara = '<p class="r" style="padding:12px 16px;max-width:720px;line-height:1.25;margin-bottom:22px">To nowa gra z własną drużyną, więc wszyscy zaczynają w niej od zera. Twoich kart, powtórek i planu to nie zmienia.</p>' if (w or {}).get("stara") else ""
    return f"""<h1>{TYTUL}</h1><p style="max-width:720px;line-height:1.3;font-size:23px;margin:16px 0 24px">Diabeł zgasił Wielki Płomień, który pamiętał wszystko, i świat zaczął zapominać. Została jedna iskra i Twoja drużyna. Każda karta w Anki, także na telefonie, to cios w jego demony, a każda skończona talia to krok w głąb historii. Za naukę dostajesz kryształy, którymi przyzwiesz kolejnych bohaterów. Ocena karty nie ma znaczenia, więc odpowiadaj szczerze.</p>{stara}
<h2>Kto wyrusza pierwszy?</h2><div style="display:flex;gap:18px;flex-wrap:wrap">{k}</div><p class="ja" style="margin-top:22px;font-size:22px">Pozostałą dwójkę też możesz potem zdobyć.</p>"""


# ---------------------------------------------------------------- wyprawa


def rys_wroga(rys: str, faza: int) -> str:
    """Rysunek bossa w kolejnej formie. Odmiana wpisana na stałe (np. „noc”) zostaje."""
    return f"{rys}.{faza + 1}" if faza and "." not in rys and str(faza + 1) in ODMIANY else rys


def _tlo(o: int) -> str:
    return f"background-image:url({adres('tlo', o)})"


def _cios(z: dict) -> int:
    """Liczba nad trafionym demonem: obrażenia umiejętności, a przy wspierającej zwykłego ataku."""
    return round(z["a"] * (walka.sila_umiejetnosci(z) if z["um"] in ("cios", "seria", "dobicie", "skok") else 3 * z["u"]))


def _bitwa(d: list, rys: str, jeden: bool = False) -> str:
    """Płótno z animowaną walką; rysuje je animacje.py. d to bohaterowie z gra.zespol."""
    b = len(demon_siatka(rys))
    dane = {
        "dr": [{"i": adres("postac", z["id"], z["f"], z["aw"] >= len(gra.AWANSE)), "zy": z["zy"], "um": z["um"], "f": z["f"], "n": POSTACIE[z["id"]]["at"][z["f"]], "d": _cios(z)} for z in d],
        "wr": {"i": adres("demon", rys), "b": 48 if b >= 48 else 32},
        "re": {f"{a} {b_}": n for a, b_, n, _ in walka.reakcje(d)}, "be": {z["zy"]: adres("bestia", z["zy"]) for z in d if z["um"] == "przyzwij"},
    }  # fmt: skip
    if jeden:
        dane["jeden"] = 1
    return f'<canvas data-bitwa="{e(json.dumps(dane, ensure_ascii=False))}" role="img" aria-label="Walka drużyny z demonem"></canvas><span class="atk" aria-hidden="true"></span>'


def _scena(s: dict) -> str:
    """Walka drużyny z demonem, a nad nią płomień drużyny i życie demona."""
    w, o = s["walka"], min(s["kamp"] % ILE // W_KRAINIE, len(KRAINY) - 1)
    if not w:
        dr = "".join(f'<span style="left:{14 + 78 * i}px;bottom:{18 + 14 * (i % 2)}px;animation-delay:{-i * 400}ms" class="czl1">{figurka(s, p, 96)}</span>' for i, p in enumerate(s["druzyna"]))
        return f'<div class="r scena" style="{_tlo(o)}">{dr}<span class="isk" style="left:{max(110, 60 * len(s["druzyna"]))}px;bottom:140px">{obraz(adres("demon", "iskra"), 48, "Iskra")}</span><div class="r dymek">Wyruszycie przy pierwszej karcie.</div></div>'
    wr = w["wr"]
    szef, faza = wr["c"] >= 0, w.get("faza", 0)
    formy = wr.get("formy") or []
    klatwy = ", ".join(KLATWY[x][0].lower() for x in wr["pow"])
    gora = f"""<div class="stany"><div class="r st"><div class="w mb"><span>Płomień</span><span>{max(0, round(w["st"]))}</span></div>{pasek(w["st"], 100, 14, "f")}</div>
<div class="r st"><div class="w mb"><span>{"Boss" if szef else "Demon"}</span><span>{max(1, round(100 * w["hp"] / w["max"]))}%</span></div>{pasek(w["hp"], w["max"], 14)}</div></div>"""
    return f"""<div><div class="r scena" style="{_tlo(wr["o"])}">{_bitwa(gra.zespol(s)[0], rys_wroga(wr["rys"], faza))}{gora}</div>
<div class="r podpis"><div><span style="font-size:24px">{e(formy[faza - 1] if faza and formy else wr["nazwa"])}</span><div class="ja">{(f"boss, forma {faza + 1} z {len(formy) + 1}" if formy else "boss") if szef else "demon z tej krainy"}{", " + klatwy if klatwy else ""}</div></div>{typ(wr["typ"])}</div></div>"""


PORTRETY = {"Iskra": "iskra", "Nihael": "diabel"}


def _nowa_scena(s: dict) -> str:
    """Zaproszenie do najstarszej nieobejrzanej sceny."""
    nr = s["scena"]
    if nr >= gra.sceny(s):
        return ""
    x = SCENY[nr]
    gdzie = "Prolog" if not nr else "Epilog" if x["o"] is None else f"Rozdział {x['o'] + 1}, {KRAINY[x['o']][0]}"
    wiecej = gra.sceny(s) - nr - 1
    dop = f", a potem jeszcze {wiecej}" if wiecej else ""
    return f'<div class="dial" style="margin-bottom:30px;padding:14px 18px;display:flex;gap:16px;align-items:center;flex-wrap:wrap">{obraz(adres("demon", "iskra"), 54, "Iskra")}<div style="flex:1;min-width:200px;line-height:1.2"><span style="font-size:26px">{e(x["tytul"])}</span><div style="color:#ccd4ff">{e(gdzie)}{dop}</div></div>{guzik(f"scena:{nr}", "Zobacz scenę")}</div>'


def scena(s: dict, nr: int) -> str:
    """Scena fabuły: tło krainy, drużyna i boss, a na dole okno dialogowe. Kwestie przewija JS (`fab`)."""
    x = SCENY[nr]
    o = x["o"]
    t = (11 if x["po"] else 10) if o is None else 11 if o == len(KRAINY) - 1 and x["po"] else o
    rys = {**PORTRETY}
    if o is not None:
        rys[KRAINY[o][2][-1][0].split(",")[0].split()[-1]] = KRAINY[o][2][-1][2]
    if t == 11:  # Nihael odzyskał pamięć, a z nią twarz
        rys["Nihael"] = "nihael"
    dr = "".join(f'<span class="stoi" style="left:{20 + 76 * i}px;bottom:{18 + 16 * (i % 2)}px;animation-delay:{-i * 400}ms">{figurka(s, p, 128)}</span>' for i, p in enumerate(s["druzyna"]))
    dr += f'<span class="isk" data-stoi="Iskra" style="left:{max(130, 58 * len(s["druzyna"]))}px;bottom:170px">{obraz(adres("demon", "iskra"), 54, "Iskra")}</span>'
    kto = next((k for k, _ in x["kwestie"] if k and k != "Iskra"), "")
    if kto:
        duzy = rys[kto] != "nihael"
        dr += f'<span class="stoi" data-stoi="{e(kto)}" style="right:{24 if duzy else 90}px;bottom:20px">{obraz(adres("demon", rys[kto]), 240 if duzy else 128, kto)}</span>'
    kw = ""
    for i, (k, tekst) in enumerate(x["kwestie"]):
        buzia = obraz(adres("demon", rys[k]), 78, k) if k else ""
        kw += f'<div class="kwe{" t" if not i else ""}" data-kto="{e(k)}">{buzia}<div>{f"<span class=kto>{e(k)}</span>" if k else ""}<span class="tek{"" if k else " nap"}">{e(tekst)}</span></div></div>'
    nag = TYTUL if o is None else f"Rozdział {o + 1}"
    return f"""<div class="fab" data-fab="{nr}"><div class="w mb" style="margin:0 4px 16px;flex-wrap:wrap"><div style="line-height:1.1"><span class="ja" style="font-size:23px">{nag}</span><h1>{e(x["tytul"])}</h1></div>{guzik(f"scena_koniec:{nr}", "Pomiń", "m c")}</div>
<div class="r scena" style="{_tlo(t)}">{dr}</div><div class="dial" aria-live="polite">{kw}<span class="dalej" aria-hidden="true">▼</span></div></div>"""


def _pola(s: dict, n: int) -> str:
    """Kroki przez krainę n jako kwadraty; ostatni, większy, to boss."""
    tu = s["kamp"] % ILE - n * W_KRAINIE
    return '<div class="pola">' + "".join(f'<i class="{"p" if i < tu else "a" if i == tu else ""}{" sz" if i == W_KRAINIE - 1 else ""}"></i>' for i in range(W_KRAINIE)) + "</div>"


def _droga(s: dict) -> str:
    """Ostatni fragment historii, ten, przy którym stoi drużyna."""
    kto, x = fragment(s["kamp"])
    return f"{gra.kto_mowi(s, kto)}: „{x}”" if x and kto else x


def _szlak(s: dict, dzis: str) -> str:
    """Gdzie jest drużyna, co się właśnie wydarzyło i co ją czeka na końcu krainy."""
    wr, p, n = gra.boss(s), gra.prognoza(s), s["kamp"] % ILE // W_KRAINIE
    runda, przed = s["kamp"] // ILE, gra.przed_bossem(s)
    dzisiaj = len(s["cz"].get(dzis, []))
    ile_dzis = f" Dzisiaj macie za sobą {dzisiaj} {gra.odmiana(dzisiaj, 'krok', 'kroki', 'kroków')}." if dzisiaj else ""
    nag = f'<div class="w mb"><h2 style="margin:0">{e(KRAINY[n][0])}{f", Otchłań {runda}" if runda else ""}</h2>{guzik("strona:oddzialy", "Mapa", "m c")}</div>{_pola(s, n)}'
    his = f'<p class="kw">{e(_droga(s))}</p>' if _droga(s) else ""
    dalej = f'<p class="ja">Każda skończona talia na dziś to krok dalej.{ile_dzis}</p>'
    boss = f'<div class="w">{obraz(adres("demon", wr["rys"]), 96, wr["nazwa"])}<div class="k" style="gap:6px;flex:1;line-height:1.15"><span style="font-size:23px">{e(wr["nazwa"])}</span>'
    if p["ok"]:
        boss += f"<span class=ja>{'Stoi przed wami. Następna walka jest z nim' if przed else 'Czeka na końcu krainy'}. Dacie radę, zostanie {p['st']} ze 100 płomienia.</span>"
    else:
        co, akcja, napis = gra.rada(s, dzis)
        boss += f"<span class=ja>Jeszcze za silny: zostałoby mu {p['hp']}% życia. {e(co)}</span>{guzik(akcja, napis, 'm') if akcja else ''}"
        if przed:
            dalej = '<p class="ja">Każda skończona talia osłabia go o jedną piątą.</p>'
    return f'<div class="r karta">{nag}{his}{dalej}{boss}</div></div></div>'


def _do_zrobienia(s: dict, f: dict, w: dict) -> str:
    dzis, k = f["dzis"], []
    if gra.darmowy(s, dzis):
        k.append(("zeton", "Darmowe przyzwanie na dziś", guzik("los:staly:1", "Przyzwij", "m")))
    elif s["zetony"] >= gra.DZIESIEC:
        k.append(("zeton", "Masz " + gra.ile_czego("zetony", s["zetony"]), guzik("strona:automat", "Do bram", "m")))
    if gra.mozna_obsadzic(s, dzis):
        k.append(("zlecenia", "Gildia ma zlecenia", guzik("obsadz", "Wyślij", "m")))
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
    lid = POSTACIE[s["druzyna"][0]]
    log = "".join(f'<span class="ja">{time.strftime("%d.%m %H:%M", time.localtime(t))}</span><span>{e(x)}</span>' for t, x in reversed(s["log"][-5:])) or "<span></span><span>Jeszcze nic się nie wydarzyło.</span>"
    return f"""{_nowa_scena(s)}<div class="dwa"><div class="k" style="gap:20px">{_scena(s)}{_szlak(s, f["dzis"])}<p class="ja kw">{e(gra.opis(s, lid["id"])["nazwa"])}: „{e(lid["kw"])}”</p></div>
<div class="k" style="gap:24px">{_do_zrobienia(s, f, w)}<div><h2>Zadania na dziś</h2><div class="r zad">{z}</div></div>
<div><h2>Ostatnie zdarzenia</h2><div class="r log">{log}</div></div></div></div>"""


# ---------------------------------------------------------------- przyzwania


def _wynik(s: dict, i: int, k: dict, otwarta: bool) -> str:
    if k["co"] == "sprzet":
        x = k["x"]
        rys, nazwa, pod = f'<span style="display:flex;align-items:center;height:84px">{ikona(x["m"], 66)}</span>', gra.nazwa_sprzetu(x), f'<span class="ja">{gra.PREMIE[gra.MIEJSCA_SPRZETU[x["m"]][1]]} +{pct(gra.glowna(x))}%</span>'
        opis = ("zwykły sprzęt", "dobry sprzęt", "najlepszy sprzęt")[k["r"]]
    else:
        p = POSTACIE[k["id"]]
        rys, nazwa, opis = obraz(adres("postac", k["id"], 0, False), 96, p["formy"][0]), p["formy"][0], RZADKOSCI[p["r"]]
        pod = f'<span class="now">nowa!</span><span class="ja kw">„{e(p["kw"])}”</span>' if k["nowa"] else f'<span class="ja">{"kolejna gwiazdka" if k["gw"] else "powtórka"}, {gra.ile_czego("odlamki", k["odl"])}</span>'
    return f"""<button class="r kap{" ot" if otwarta else ""}" style="--i:{i}" data-kap="{i}" data-rz="{k["r"]}" data-kol="{k["kolor"]}" aria-label="{"Skrzynia" if k["co"] == "sprzet" else "Kryształ"} {i + 1}">
<span class="zam">{zamkniete(k["co"], k["kolor"], 84, "k1")}{zamkniete(k["co"], k["r"], 84, "k2") if k["kolor"] != k["r"] else ""}</span>
<span class="wn" style="background-color:{TLO_RZ[k["r"]]}">{rys}</span><span class="op"><span class="nz">{e(nazwa)}</span><span>{opis}</span>{pod}</span></button>"""


def _kapsuly(s: dict, w: dict) -> str:
    if not w.get("kaps"):
        return ""
    ot = w.get("ot") or set()
    wszystkie = len(ot) >= len(w["kaps"])
    przy = f'<p class="przy">Przy okazji: {e("; ".join(w["przy"]))}</p>' if w.get("przy") else ""
    return f"""<div class="wyniki{" gotowe" if wszystkie else ""}"><div class="w mb" style="margin-bottom:12px;flex-wrap:wrap"><h2 style="margin:0">{"Ktoś odpowiedział na wezwanie" if w["kaps"][0]["co"] == "postac" else "Prosto z kuźni"}</h2><div class="w"><button class="g m c" data-wsz="1">{"Rozbij wszystkie" if w["kaps"][0]["co"] == "postac" else "Otwórz wszystkie"}</button>{guzik("kaps_koniec", "Gotowe", "m kon")}</div></div>
<div class="kapsuly{" jedna" if len(w["kaps"]) == 1 else ""}">{"".join(_wynik(s, i, k, i in ot) for i, k in enumerate(w["kaps"]))}</div>{przy}</div>"""


def automat(s: dict, f: dict, w: dict) -> str:
    dzis, g = f["dzis"], s["gacha"]
    _, leg, e1, e2 = gra.brama_tygodnia(s, dzis)
    buzia = lambda i, x: f'<button class="tn" data-a="postac:{i}" title="{e(POSTACIE[i]["formy"][0])}, {RZADKOSCI[POSTACIE[i]["r"]]}{", już ją masz" if i in s["postacie"] else ""}" style="background:{TLO_RZ[POSTACIE[i]["r"]]}">{obraz(adres("postac" if x >= 64 else "portret", i, 0, False), x, POSTACIE[i]["formy"][0])}</button>'  # noqa: E731
    zycz = [*[i for i in g["zycz"] if POSTACIE[i]["r"] == 2], *[i for i in g["zycz"] if POSTACIE[i]["r"] == 1]]
    wolne = sum(gra.ZYCZENIA.values()) - len(zycz)
    dane = {
        "tydzien": (("#6ab8ff", "#3a58c8"), f"Do niedzieli częściej wypada {e(POSTACIE[leg]['formy'][0])}", buzia(leg, 96) + buzia(e1, 48) + buzia(e2, 48), ""),
        "staly": (("#ffb04a", "#d84a3c"), "Częściej wypadają postacie z Twojej listy życzeń", "".join(buzia(i, 48) for i in zycz) + f'<button class="tn pust" data-a="strona:postacie" title="Dopisz kogoś w zakładce Postacie">+</button>' * wolne, ""),
        "sprzet": (("#8d8aa8", "#565278"), "Ostrza, zbroje i amulety dla drużyny", ikona("a", 44) + ikona("b", 44) + ikona("c", 44), ""),
    }
    k = ""
    for a, nazwa in gra.BRAMY.items():
        (j, c), opis, dod, _ = dane[a]
        rys = f'<img class="px" src="{_adres(("a", j), lambda a=a, j=j, c=c: (_siatka_kuzni if a == "sprzet" else _siatka_bramy)(j, c))}" style="width:120px;height:160px" alt="">'
        if a == "sprzet" and not gra.otwarte(s, "sprzet"):
            k += f'<div class="r wyp aut" style="opacity:.75">{rys}<span style="font-size:24px">{nazwa}</span><span class="ja">Otworzy się na poziomie {gra.OTWARCIA["sprzet"]}.</span></div>'
            continue
        prz = ""
        for n in (1, 10):
            co, cena = gra.cena_losu(s, a, n, dzis)
            prz += f'<button class="g m{"" if n == 1 else " c"}" data-a="los:{a}:{n}"{" disabled" if s[co] < cena else ""}>{"Za darmo" if not cena else f"{n} za {cena}"}{ikona("zeton" if co == "zetony" else "moneta", 20) if cena else ""}</button>'
        k += f'<div class="r wyp aut">{rys}<span style="font-size:24px">{nazwa}</span><span class="ja" style="min-height:44px">{opis}</span><div class="w tny">{dod}</div><div class="w los">{prz}</div></div>'
    pelna = "na pewno" if g["gw"] else "w połowie prób"
    stan = f"""<div class="r stan"><div class="w">{ikona("zeton", 44)}<div style="line-height:1.15"><span style="font-size:25px">{gra.ile_czego("zetony", s["zetony"])}</span><div class="ja">następny za {max(1, gra.PKT_ZETON - s["akt"]["zet"])} energii</div></div></div>
<div class="gwar"><span>Epicka najpóźniej za</span>{pasek(g["pe"], gra.GWARANCJA[1], 10)}<span>{gra.GWARANCJA[1] - g["pe"]}</span><span>Legendarna najpóźniej za</span>{pasek(g["pl"], gra.GWARANCJA[2], 10)}<span>{gra.GWARANCJA[2] - g["pl"]}</span></div></div>"""
    sz = gra.szansa_legendarnej(g["pl"])
    return f"""<div class="k" style="gap:26px">{_kapsuly(s, w)}{stan}<div class="skl3">{k}</div><p class="ja" style="line-height:1.3;max-width:880px">Szansa na epicką postać to {pct(gra.SZANSE[1])}%, a na legendarną teraz {f"{sz:.1f}".replace(".", ",")}%. Od {gra.MIEKKA}. próby bez legendarnej rośnie ona z każdą następną. Legendarna z Bramy Tygodnia {pelna} będzie postacią tygodnia. Powtórka daje gwiazdkę i odłamki, za które wymienisz dowolną postać.</p></div>"""


# ---------------------------------------------------------------- drużyna


def druzyna(s: dict, f: dict, w: dict) -> str:
    miejsc, k, akt = gra.miejsca(s, gra.DRUZYNA), "", w.get("miejsce")
    for i, prog in enumerate(gra.DRUZYNA):
        if i < len(s["druzyna"]):
            pid = s["druzyna"][i]
            o = gra.opis(s, pid)
            k += f'<div class="r czl{" t" if akt == i else ""}"><button class="tlo{" zl" if o["zlota"] else ""}" style="background-color:{TLO_RZ[o["r"]]}" data-a="postac:{pid}" title="Zobacz postać">{figurka(s, pid, 96)}</button><div class="tr"><div style="font-size:23px;line-height:1.05">{e(o["nazwa"])}</div><div class="w" style="gap:6px;flex-wrap:wrap">{zywiol(o["zy"])}{typ(o["typ"])}{rola(o["rola"])}</div><div>poziom {o["poziom"]}<span class="ja">, moc {gra.moc_postaci(s, pid)}</span></div><div class="ja" style="line-height:1.15">{e(o["atak"])}. {e(gra.opis_um(s, pid))}</div>{guzik(f"miejsce:{i}", "Wybierasz" if akt == i else "Zmień", "m c", akt == i)}</div></div>'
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
        buzie = "".join(f'<span title="{e(POSTACIE[i]["formy"][0])}">{figurka(s, i, 48) if i in s["postacie"] else nieznana(i, 48)}</span>' for i in kto)
        eki += f'<div class="r ek{" ma" if -t >= 2 else ""}"><div style="line-height:1.15"><span style="font-size:22px">{e(n)}</span><div class="ja">{gra.PREMIE[co]} +{a}%{f", we trójkę +{b}%" if len(kto) > 2 else ""}</div></div><div class="w tny">{buzie}</div></div>'
    p = gra.prognoza(s)
    wr = gra.boss(s)
    prog = f"drużyna da radę, zostanie {p['st']} płomienia" if p["ok"] else f"jeszcze za silny, zostałoby mu {p['hp']}% życia"
    sucho = gra.rozwin_druzyne(s, True)
    re_ = "".join(f'<span class="w" style="gap:6px">{zywiol(a)}{zywiol(b)}</span><span style="font-size:22px">{n}</span><span class="ja">{walka.EFEKTY[sk][1].format(x=gra.liczba(walka.EFEKTY[sk][0]))}</span>' for a, b, n, sk in walka.reakcje(gra.zespol(s)[0]))
    re_ = f'<div class="r reak">{re_}</div>' if re_ else '<p class="ja">Wstaw dwie osoby o różnych żywiołach, a ich ataki zaczną się łączyć.</p>'
    return f"""<div class="k" style="gap:26px"><div class="w mb" style="flex-wrap:wrap"><div style="line-height:1.2"><span style="font-size:27px">Moc drużyny {liczba(gra.moc(s))}</span><div class="ja">{e(wr["nazwa"])}: {prog}</div></div><div class="w" style="flex-wrap:wrap">{guzik("uloz", "Ułóż najlepszą")}{guzik("rozwin", "Rozwiń drużynę", "c", not sucho)}</div></div>
<div class="skl4">{k}</div>{wybor}<div><h2>Premie drużyny</h2>{f'<div class="r prem">{tab}</div>' if tab else '<p class="ja">Na razie żadnych. Wstaw dwie osoby z jednej ekipy albo trzy jednego typu.</p>'}</div>
<div><h2>Reakcje żywiołów</h2><p class="ja" style="margin:-4px 0 12px;line-height:1.2">Zachodzą, gdy po ataku jednego żywiołu trafi atak drugiego.</p>{re_}</div>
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
    formy = "".join(f'<button data-a="pokaz:{pid}:{i}" title="{e(x if o["ma"] and i <= o["forma"] else "jeszcze nieznana forma")}">{obraz(adres("postac", pid, i, o["zlota"]), 80, x) if o["ma"] and i <= o["forma"] else nieznana(pid, 80, i)}</button>' for i, x in enumerate(o["formy"]))
    um = f'<div style="line-height:1.2"><span style="font-size:22px">{e(o["atak"])}</span>{", poziom " + str(o["ul"]) if o["ma"] else ""}<div class="ja">{e(gra.opis_um(s, pid))}</div></div>'
    tal = f'<div style="line-height:1.2"><span style="font-size:22px">Talent: {e(walka.TALENTY[o["tal"]][0])}</span><div class="ja">{e(walka.TALENTY[o["tal"]][1])}</div></div>' if o["tal"] else ""
    eki = ", ".join(n for n, v in EKIPY.items() if pid in v[3])
    d = ""
    if o["ma"]:
        w = s["postacie"][pid]
        baza = gra.prog_postaci(o["poziom"])
        szczyt = o["poziom"] >= o["maks"]
        d += f'<div class="w mb"><span>poziom {o["poziom"]} z {o["maks"]}</span><span class="ja">moc {gra.moc_postaci(s, pid)}</span></div>{pasek(o["xp"] - baza, o["nast"] - baza, 16, "c") if o["nast"] else pasek(1, 1, 16, "c")}'
        c = gra.cena_awansu(w)
        if szczyt and c:
            d += f'<button class="g m" data-a="awans:{pid}"{"" if gra.moze_awans(s, pid) else " disabled"}>Awans {o["a"] + 1}<span class="w cena">{ile(o["typ"], z_ilu(s["prep"][o["typ"]], c[0]), 18, "esencje tego typu")}{ile("monety", c[1], 18)}</span></button>'
        elif not szczyt:
            d += f'<button class="g m c" data-a="notatka:{pid}"{"" if s["notatki"] else " disabled"}>Daj zwój<span class="w cena">{ile("notatki", s["notatki"], 18)}</span></button>'
        krok = ""
        for n, co in enumerate(gra.CO_DAJE_AWANS):
            co = f"{o['formy'][1 if not n else 2]}, atak „{o['at'][1 if not n else 2]}”" + (" i ślad żywiołu" if not n else ", ślad dwa razy silniejszy") if n in (0, 2) else f"„{o['prz']}”: {co}" if n == 1 else co
            krok += f'<div class="kr {"ma" if n < o["a"] else "ter" if n == o["a"] else ""}"><span class="nr">{gra.najwyzszy(n)}</span><span>{e(co)}</span></div>'
        d += um
        u = gra.cena_um(w)
        if u:
            d += f'<button class="g m c" data-a="um:{pid}"{"" if s["skrypty"] >= u[0] and s["monety"] >= u[1] else " disabled"}>Ulepsz umiejętność<span class="w cena">{ile("skrypty", z_ilu(s["skrypty"], u[0]), 18)}{ile("monety", u[1], 18)}</span></button>'
        elif w["u"] < gra.MAX_UM:
            d += '<span class="ja">Dalsze ulepszenia po awansie.</span>'
        d += f'<div><div style="margin-bottom:8px;font-size:22px">Awanse na poziomach</div><div class="sciez">{krok}</div></div>' + tal + f'<div>{gwiazdki(o["gw"])}<div class="ja" style="margin-top:6px;line-height:1.15">{"Komplet gwiazdek" if o["gw"] >= gra.MAX_GW else "Następna: " + gra.GWIAZDKI[o["gw"]]}</div></div>'
        if gra.otwarte(s, "sprzet"):
            d += f'<div class="w" style="gap:8px">{_sprzet_kto(s, pid)}</div>'
        if pid in gra.na_zleceniu(s):
            d += '<span class="ja">Teraz na zleceniu.</span>'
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
    duza = figurka(s, pid, 192) if o["ma"] else nieznana(pid, 192)
    return f"""<div class="r sc" style="padding:0" data-sc="panel"><div style="background-color:{TLO_RZ[o["r"]] if o["ma"] else "var(--pus)"};display:flex;justify-content:center;padding:14px 0 10px"{' class="zl"' if o["zlota"] else ""}>{duza}</div>
<div class="k" style="padding:14px 16px 16px;gap:13px"><div><h2 style="margin:0 0 6px">{e(o["nazwa"])}</h2><span class="ja">{e(o["z"])}, {RZADKOSCI[o["r"]]}</span></div><div class="w" style="gap:6px;flex-wrap:wrap">{zywiol(o["zy"])}{typ(o["typ"])}{rola(o["rola"])}</div><p class="kw">{e(o["hist"])}</p>{f'<p class="kw ja">„{e(o["kw"])}”</p>' if o["ma"] else ""}<div class="formy">{formy}</div>{guzik("pokaz:" + pid + ":" + str(o["forma"]), "Zobacz ataki", "m c")}{d}<div class="ja" style="line-height:1.2">Ekipy: {e(eki)}</div></div></div>"""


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
    zapas = ile("odlamki", s["odlamki"]) + ile("notatki", s["notatki"]) + ile("skrypty", s["skrypty"]) + "".join(ile(t, s["prep"][t], 20, f"esencje typu {TYPY[t]}") for t in TYPY)
    return f'<div class="w mb" style="flex-wrap:wrap;margin-bottom:14px"><div class="w" style="gap:2px;flex-wrap:wrap">{filtry}</div><div class="w" style="gap:18px;flex-wrap:wrap">{zapas}</div></div><div class="dwp"><div class="sc" data-sc="kaf-{fl}">{grupy}</div>{_panel(s, pid)}</div>'


# ---------------------------------------------------------------- pokaz ataków i ewolucja


def _sam(s: dict, pid: str, a: int) -> dict:
    """Ten bohater, jakby miał `a` awansów, jako zawodnik do pokazu."""
    w = s["postacie"].get(pid) or gra._nowa_postac(s["start"])
    return gra.zespol({**s, "postacie": {**s["postacie"], pid: {**w, "a": a}}}, [pid])[0][0]


def pokaz(s: dict, pid: str, n: int) -> str:
    """Trzy odmiany ataku jednego bohatera, także te, których jeszcze nie ma."""
    p, o, k = POSTACIE[pid], gra.opis(s, pid), ""
    for i, (forma, atak) in enumerate(zip(p["formy"], p["at"])):
        kiedy = "od początku" if not i else f"po {(0, 1, 3)[i]}. awansie"
        k += f'<button class="r{" t" if i == n else ""}" data-a="pokaz:{pid}:{i}"><span style="font-size:23px">{e(atak)}</span><div class="ja">{e(forma)}, {"już masz" if o["ma"] and i <= o["forma"] else kiedy}</div></button>'
    a = (0, 1, 3)[n]
    return f"""<div class="pokaz"><div class="w mb" style="margin:0 4px 16px;flex-wrap:wrap"><div style="line-height:1.1"><span class="ja" style="font-size:23px">{e(p["z"])}</span><h1>{e(p["formy"][n])}</h1></div>{guzik("pokaz_koniec", "Wróć", "m c")}</div>
<div class="r scena" style="{_tlo(s["kamp"] % ILE // W_KRAINIE)}">{_bitwa([_sam(s, pid, a)], "golem.szar", True)}</div><div class="trzyp">{k}</div>
<div class="r karta"><div class="w">{zywiol(p["zy"])}{typ(p["typ"])}{rola(p["rola"])}</div><p>{e(gra.opis_um(s, pid, a))}</p><p>Przebudzenie po 2. awansie: „{e(p["prz"])}”. Raz na walkę, gdy drużyna straci dużo płomienia, bohater od razu atakuje i do końca walki jest silniejszy.</p></div></div>"""


def migawka(s: dict, pid: str) -> dict:
    """To, co ewolucja zmienia i co ekran ewolucji pokazuje przed i po."""
    o, z = gra.opis(s, pid), _sam(s, pid, s["postacie"][pid]["a"])
    return {"a": o["a"], "forma": o["forma"], "nazwa": o["nazwa"], "atak": o["atak"], "zlota": o["zlota"], "l": [("atak", round(z["a"])), ("siła umiejętności", round(100 * walka.sila_umiejetnosci(z) / walka.UMIEJETNOSCI[z["um"]][1])), ("moc", gra.moc_postaci(s, pid)), ("najwyższy poziom", o["maks"])]}


def ewolucja(s: dict, pid: str, p: dict, ile_: int) -> str:
    """Uroczysty ekran po awansie: dawna postać, błysk, nowa postać i to, co dokładnie urosło. p to migawka sprzed awansu."""
    n, o = migawka(s, pid), gra.opis(s, pid)
    nowa = n["forma"] > p["forma"]
    barwa = {"ogien": "#b8481e", "mroz": "#2f78b8", "grom": "#8a6a1c", "wicher": "#2c8a62", "blask": "#b08a3a", "mrok": "#6a34b0"}[o["zy"]]
    liczby = "".join(f'<span>{k}</span><span class="ja">{liczba(x)}</span><span class="ja">teraz</span><b>{liczba(y)}{f" (+{round(100 * (y / x - 1))}%)" if k != "najwyższy poziom" and x else ""}</b>' for (k, x), (_, y) in zip(p["l"], n["l"]) if x != y)
    co = [gra.CO_DAJE_AWANS[a] for a in range(p["a"], n["a"])]
    if n["a"] >= 2 > p["a"]:
        co.append(f"Przebudzenie nazywa się „{o['prz']}”")
    zd = "".join(f"<p>{e(x[0].upper() + x[1:])}.</p>" for x in co)
    at = f'<p style="font-size:25px">Nowy atak: {e(n["atak"])}</p><p>{e(gra.opis_um(s, pid))}</p>' if nowa else ""
    przyc = (guzik(f"pokaz:{pid}:{n['forma']}", "Zobacz atak", "c") if nowa else "") + guzik("ewo_koniec", "Dalej" if ile_ > 1 else "Gotowe")
    return f"""<div class="ewo"><div style="text-align:center;margin-bottom:18px;line-height:1.15"><span class="ja" style="font-size:24px">{"Nowa forma" if nowa else f"Awans {n['a']}"}</span><h1 class="nowe">{e(n["nazwa"])}</h1></div>
<div class="r sala" style="--bl:{barwa}">{f'<span class="wid">{obraz(adres("postac", pid, p["forma"], p["zlota"]), 128, p["nazwa"])}</span>' if nowa else ""}<span class="pr">{obraz(adres("postac", pid, p["forma"], p["zlota"]), 256)}</span><span class="po">{obraz(adres("postac", pid, n["forma"], n["zlota"]), 256, n["nazwa"])}</span><span class="blask"></span></div>
<div class="dwr" style="margin-top:20px;gap:18px"><div class="r karta nowe">{at}{zd}</div><div class="r licz">{liczby}</div></div><div class="w" style="justify-content:center;margin-top:18px">{przyc}</div></div>"""


# ---------------------------------------------------------------- mapa


def oddzialy(s: dict, f: dict, _w: dict) -> str:
    dzis = f["dzis"]
    t = gra.arcydemon(s, gra.tydzien(dzis))
    if gra.otwarte(s, "konsylium"):
        n = t["e"]
        slaby = next(a for a, b in walka.PRZEWAGA.items() if b == t["typ"])
        ilu = sum(POSTACIE[i]["typ"] == slaby for i in s["druzyna"])
        if n < len(gra.NAGRODY_ARCYDEMONA):
            od, do = (gra.prog_arcydemona(n - 1) if n else 0), gra.prog_arcydemona(n)
            co, x = gra.NAGRODY_ARCYDEMONA[n]
            post = f'<div class="w mb"><span>próg {n + 1} z {len(gra.NAGRODY_ARCYDEMONA)}</span>{ile(co, x)}</div>{pasek(t["o"] - od, do - od, 24)}'
        else:
            post = "<div>Pokonany. Następny pojawi się w poniedziałek.</div>"
        kons = f'<div class="r" style="display:flex;gap:16px;padding:14px 16px;align-items:center">{obraz(adres("demon", t["rys"]), 96, t["nazwa"])}<div class="k" style="flex:1;gap:9px"><div style="font-size:23px">{e(t["nazwa"])}</div>{post}<div class="w" style="flex-wrap:wrap">Słaby punkt: {typ(slaby)}<span class="ja">{f"w drużynie: {ilu}" if ilu else "taka osoba w drużynie trafia mocniej"}</span></div></div></div>'
    else:
        kons = f'<p class="ja">Otworzy się na poziomie {gra.OTWARCIA["konsylium"]}.</p>'
    if gra.otwarte(s, "dyzury"):
        miejsc, d = gra.miejsca(s, gra.MIEJSCA_ZLECEN), ""
        for x in s["dyz"]:
            co, n = gra.nagroda_zlecenia(x, [i for i in x["zal"] if i in POSTACIE])
            d += f'<div class="r wiersz"><div class="w" style="gap:2px">{"".join(figurka(s, i, 48) for i in x["zal"] if i in POSTACIE)}</div><div style="flex:1;line-height:1.1">{gra.ZLECENIA[x["id"]][0]}<div style="margin-top:7px">{pasek(x["p"], x["c"], 16, "c")}</div></div>{ile(x["typ"] if co == "prep" else co, n)}</div>'
        for o in gra.oferty(s, dzis):
            if not o["wziety"]:
                zal = gra.zaloga(s, o["typ"])
                co, n = gra.nagroda_zlecenia(o, zal)
                mozna = len(s["dyz"]) < miejsc and len(zal) == gra.ZALOGA
                d += f'<div class="r wiersz"><div style="flex:1;line-height:1.15">{gra.ZLECENIA[o["id"]][0]}<div class="w ja" style="gap:8px;margin-top:4px">najlepiej {typ(o["typ"])}</div></div>{ile(o["typ"] if co == "prep" else co, n)}{guzik("wyslij:" + str(o["nr"]), "Wyślij", "m c", not mozna)}</div>'
        kn = next((p for p in gra.MIEJSCA_ZLECEN if p > gra.staz(s)), None)
        gl = guzik("obsadz", "Wyślij wszystkich", "m") if gra.mozna_obsadzic(s, dzis) else ""
        dyz = f'<div class="w mb" style="margin-bottom:12px"><h2 style="margin:0">Zlecenia gildii <span class="ja">{len(s["dyz"])} z {miejsc}</span></h2>{gl}</div><div class="k" style="gap:10px">{d or "<p class=ja>Na dziś nie ma więcej zleceń.</p>"}</div>' + (f'<p class="ja" style="margin-top:10px">Kolejne miejsce na poziomie {kn}.</p>' if kn else "")
    else:
        dyz = f'<h2>Zlecenia gildii</h2><p class="ja">Otworzą się na poziomie {gra.OTWARCIA["dyzury"]}.</p>'
    runda, tu = divmod(s["kamp"], ILE)
    mapa = ""
    for n, (nazwa, pow_, lista) in enumerate(KRAINY):
        zr = max(0, min(W_KRAINIE, tu - n * W_KRAINIE))
        stan = "zr" if zr == W_KRAINIE else "tu" if n == tu // W_KRAINIE else "zam"
        op = "; ".join(f"{KLATWY[x][0]}: {KLATWY[x][1]}" for x in pow_) or "bez klątwy"
        boss = lista[-1]
        znany = runda or n <= tu // W_KRAINIE
        kto = obraz(adres("demon", boss[2]) if znany else adres("cien_demona", boss[2], "#05040f"), 144 if n == len(KRAINY) - 1 else 96, boss[0] if znany else "nieznany boss")
        mapa += f'<div class="r {stan}{" tron" if n == len(KRAINY) - 1 else ""}"><div class="ob" style="{_tlo(n)}">{kto}</div><div class="op"><div><span style="font-size:23px">{n + 1}. {e(nazwa)}</span>{_pola(s, n)}</div><div class="ja">{e(op)}</div></div></div>'
    return f"""<div class="k" style="gap:28px"><div class="dwr"><div>{dyz}</div><div><h2>Arcydemon tygodnia</h2>{kons}</div></div>
<div><h2>Droga do Diabła{f", Otchłań {runda}" if runda else ""} <span class="ja">krok {tu} z {ILE}</span></h2><div class="rozd">{mapa}</div></div></div>"""


# ---------------------------------------------------------------- kronika


def kronika(s: dict, _f: dict, _w: dict) -> str:
    """Obejrzane i nowe sceny fabuły, rozdział po rozdziale."""
    ile_, h = gra.sceny(s), ""
    rozd: dict = {}
    for nr, x in enumerate(SCENY):
        rozd.setdefault("Prolog" if not nr else "Epilog" if x["o"] is None else x["o"], []).append(nr)
    for r, numery in rozd.items():
        if numery[0] >= ile_:
            continue
        o = r if isinstance(r, int) else 10 if r == "Prolog" else 11
        g = "".join(guzik(f"scena:{nr}", ("Nowa: " if nr >= s["scena"] else "") + ("Wejście do krainy" if r == SCENY[nr]["o"] and nr == numery[0] else e(SCENY[nr]["tytul"])), "m" if nr >= s["scena"] else "m c") for nr in numery if nr < ile_)
        nazwa = f"{r + 1}. {KRAINY[r][0]}" if isinstance(r, int) else r
        h += f'<div class="r"><div class="ob" style="{_tlo(o)}"></div><div class="op"><span style="font-size:23px">{e(nazwa)}</span><div class="k" style="gap:6px">{g}</div></div></div>'
    dalej = "" if ile_ >= len(SCENY) else '<p class="ja" style="margin-top:20px">Kolejne sceny odsłonisz, idąc dalej przez krainy.</p>'
    return f'<h2>Historia Iskry</h2><div class="rozd">{h}</div>{dalej}'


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
{f'<div class="dwp"><div class="sc" data-sc="sprzet"><div class="kaf">{kaf}</div></div>{panel}</div>' if lista else '<p class="ja">Jeszcze nic tu nie ma. Sprzęt zostawiają demony, a resztę wykujesz w kuźni.</p>'}"""


# ---------------------------------------------------------------- zasady, odznaki, ustawienia


def jak(s: dict, _f: dict, _w: dict) -> str:
    """Zasady gry. Liczby biorą się ze stałych w gra.py, więc opis nie rozjedzie się z grą."""
    G = gra

    def dzial(ik: str, tytul: str, *akapity: str) -> str:
        return f'<div class="r jak"><div class="w" style="margin-bottom:10px">{ik}<h2 style="margin:0">{tytul}</h2></div>' + "".join(x if x.startswith("<") else f"<p>{x}</p>" for x in akapity) + "</div>"

    def tab(wiersze: list) -> str:
        return '<div class="tab" style="grid-template-columns:auto 1fr">' + "".join(f"<span>{x}</span>" for w in wiersze for x in w) + "</div>"

    lider = s["druzyna"][0]
    otw = [(f"poziom {n}", ", ".join((["miejsce w drużynie"] if n in G.DRUZYNA else []) + [t for k, t in (("sprzet", "sprzęt"), ("dyzury", "zlecenia"), ("konsylium", "arcydemon tygodnia")) if G.OTWARCIA[k] == n] + (["miejsce na zlecenie"] if n in G.MIEJSCA_ZLECEN[1:] else []))) for n in sorted({*G.DRUZYNA, *G.OTWARCIA.values(), *G.MIEJSCA_ZLECEN} - {1})]
    kroki = "".join(f"<li>{x}</li>" for x in (
        "Ucz się w Anki jak zwykle, na komputerze albo na telefonie. Każda karta to kilka ciosów Twojej drużyny.",
        "Skończona talia na dziś to krok przez krainę i kolejny kawałek historii. Po siedmiu krokach czeka boss.",
        "Za kryształy przyzywasz nowych bohaterów. Rosną, zmieniają formy i razem z Tobą idą aż do tronu Diabła.",
    ))  # fmt: skip
    return f"""<div class="r jak" style="margin-bottom:22px"><h2>W skrócie</h2><ol>{kroki}</ol><p>Jeśli nie chcesz w nic wnikać, raz na jakiś czas kliknij „Ułóż najlepszą” i „Rozwiń drużynę”. Gra nie ma kar. Po przerwie niczego nie stracisz poza serią dni.</p></div><div class="jaki">""" + "".join([
        dzial(ikona("energia", 30), "Nauka i energia", f"Nowa karta daje {G.PKT_NOWA} punkty, powtórka {G.PKT_POWTORKA}, karta w nauce {G.PKT_INNA}. Punkty zamieniają się w energię, a jednostka energii to jedno uderzenie drużyny. Kto zwykle robi mniej kart, dostaje z karty więcej energii.",
              "Ocena karty nie zmienia nagrody, więc odpowiadaj szczerze. Odpowiedzi szybsze niż 0,8 sekundy się nie liczą."),
        dzial(ikona("zeton", 36), "Przyzwania", f"Kryształ wpada co {G.PKT_ZETON} energii, a kolejne za skończone talie, cel dnia, nowy poziom, bossów, arcydemona i serię. Dziesięć przyzwań kosztuje {G.DZIESIEC} kryształów, a jedno dziennie w Odwiecznej Bramie jest za darmo.",
              tab([(r, f"{pct(x)}%") for r, x in zip(RZADKOSCI, G.SZANSE)]),
              f"Epicka postać przychodzi najpóźniej w {G.GWARANCJA[1]}. przyzwaniu z rzędu, legendarna w {G.GWARANCJA[2]}. Od {G.MIEKKA}. przyzwania szansa na legendarną szybko rośnie.",
              "Legendarna z Bramy Tygodnia to w połowie prób postać tygodnia, a po pudle następna na pewno. Z Odwiecznej Bramy częściej wychodzą postacie z Twojej listy życzeń."),
        dzial(ikona("gwiazdka", 36), "Powtórki i odłamki", f"Druga i kolejne takie same postacie dają gwiazdki, najwyżej {G.MAX_GW}. Każda gwiazdka wzmacnia postać:", "<ol>" + "".join(f"<li>{x}</li>" for x in G.GWIAZDKI) + "</ol>",
              "Powtórki dają też odłamki. Wymienisz je w zakładce „Postacie” na kogo chcesz:", tab([(r, f"{x} odłamków") for r, x in zip(RZADKOSCI, G.WYMIANA)])),
        dzial(ikona("mapy", 36), "Krainy i fabuła", f"Do tronu Diabła prowadzi {len(KRAINY)} krain po {W_KRAINIE} kroków. Krok robisz za każdą skończoną partię na dany dzień: talię z planera i wszystkie powtórki. Za krok dostajesz {G.ZA_KROK['monety']} monet i kryształ, a historia rusza kawałek dalej.",
              "W dniu bez talii z planera krokiem jest cel dnia. Większe sceny możesz potem obejrzeć jeszcze raz w Kronice.", "Po pokonaniu Diabła otwiera się Otchłań. Ona nie ma dna."),
        dzial(obraz(adres("demon", "wilk.szar"), 48), "Walka", "Każda karta to ciosy Twojej drużyny. Podczas nauki biją demony krainy, z których wypadają monety i materiały.",
              "Drużyna niesie płomień, który w walce powoli gaśnie. Trzeba pokonać demona, zanim zgaśnie całkiem. W walce nie ma losowania, więc gra z góry wie, czy się uda, i podejmuje tylko takie walki.",
              "Umysł wygrywa z Siłą, Siła z Cieniem, a Cień z Umysłem. Przewaga wzmacnia ataki o jedną czwartą."),
        dzial(obraz(adres("demon", "diabel"), 48), "Bossowie", f"Ostatni krok krainy to boss. Gdy traci życie, przechodzi w kolejną formę i uderza popisowym ciosem, który zabiera {walka.CIOS} płomienia. Im dłużej trwa walka, tym szybciej płomień gaśnie.",
              "Jeśli boss jest za silny, każda skończona talia osłabia go o jedną piątą. Nikt więc nie utknie, a mocniejsza drużyna przejdzie szybciej.", "Za bossa dostajesz kryształy, esencje i lepszy sprzęt."),
        dzial(figurka(s, lider, 48), "Drużyna", "Każda postać ma rolę:", tab([("Natarcie", "zadaje najwięcej obrażeń"), ("Kontrola", "osłabia demona albo chroni płomień przed gaśnięciem"), ("Wsparcie", "wzmacnia i przyspiesza pozostałych"), ("Opieka", "podsyca i osłania płomień")]),
              "Dwie lub trzy osoby z jednej ekipy dają premię całej drużynie. Premia jest też za trzy osoby jednego typu, za wszystkie trzy typy i za cztery różne role.", "Legendarne postacie mają dodatkowo talent."),
        dzial(f'<span class="w" style="gap:4px">{zywiol("ogien")}{zywiol("mroz")}</span>', "Żywioły", "Atak zostawia na demonie znak żywiołu. Gdy zaraz po nim trafi atak innego żywiołu, zachodzi reakcja, na przykład z ognia i mrozu robi się Gejzer. Każda para żywiołów działa inaczej, a reakcje swojej drużyny widzisz w zakładce „Drużyna”."),
        dzial(obraz(adres("postac", lider, 2, False), 64), "Rozwój postaci", f"Drużyna zdobywa doświadczenie z każdym uderzeniem. Co {G.najwyzszy(0)} poziomów potrzebny jest awans: esencje typu tej postaci i monety. Każdy awans wzmacnia atak i daje coś nowego:",
              "<ol>" + "".join(f"<li>{x}</li>" for x in G.CO_DAJE_AWANS) + "</ol>", "Przebudzenie przychodzi w walce samo, gdy drużyna straci dużo płomienia.",
              tab([(ikona("notatnik", 22), f"zwój daje {G.NOTATKA_XP} doświadczenia"), (ikona("skrypty", 22), "runy ulepszają umiejętność"), (ikona("U", 18), "esencje są potrzebne do awansu")])),
        dzial(ikona("a", 36), "Sprzęt", "Każda osoba nosi ostrze, zbroję i amulet. Dwie lub trzy części jednego zestawu dają dodatkową premię. Sprzęt ulepszasz za monety, a niepotrzebny rozkładasz."),
        dzial(ikona("zlecenia", 36), "Zlecenia i arcydemon", "Osoby spoza drużyny możesz wysłać parami na zlecenia gildii. Wracają same, z nagrodą i doświadczeniem.",
              "Arcydemon to jeden potężny przeciwnik na cały tydzień. Trafia w niego każde uderzenie, a kolejne progi dają nagrody."),
        dzial(ikona("medal", 36), "Zadania i seria", "Codziennie masz rozgrzewkę, cel dnia, wszystkie powtórki i fiszki z planera. Cel to 70% Twojego zwykłego dnia, a gdy skończą się karty, zalicza się sam.",
              f"Serię podtrzymuje {G.SERIA_KART} kart dziennie. Masz jeden wolny dzień w zapasie i kolejny za każde 7 dni, najwyżej dwa."),
        dzial(ikona("klodka", 36), "Co się otworzy", "Poziom rośnie od energii. Każdy daje 40 monet i kryształ, a co piąty cztery kryształy.", tab(otw)),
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

    return f"""<div class="k" style="gap:18px;max-width:640px;font-size:23px"><h2 style="margin:0">Gra w Anki</h2>{pole("panel", "Pokazuj drużynę na liście talii")}{pole("pasek", "Pokazuj pasek z drużyną pod kartą")}{pole("ruch", "Pokazuj na nim animacje ataków")}{pole("dymki", "Pokazuj podsumowanie po nauce i ważne nagrody")}
<h2 style="margin:14px 0 0">Nowa gra</h2><p style="line-height:1.25">Kasuje postacie i cały postęp w grze. Karty i postępy w Anki zostają bez zmian.</p><div>{guzik("od_nowa", "Zacznij od nowa…")}</div></div>"""


def strona(s: dict | None, f: dict | None, w: dict) -> str:
    """Całe wnętrze okna. w = {strona, scena, ewo: [(postać, migawka sprzed awansu)], pokaz: (postać, forma), stara, pid, filtr, miejsce, rzecz, kaps, ot, przy, pasek, ruch, dymki, panel}."""
    if not s or not f:
        return start(w)
    if w.get("scena") is not None and w["scena"] < gra.sceny(s):
        return scena(s, w["scena"])
    if w.get("pokaz"):
        return pokaz(s, *w["pokaz"])
    if w.get("ewo"):
        return ewolucja(s, *w["ewo"][0], len(w["ewo"]))
    n = gra.staz(s)
    akt = w.get("strona", "dyzur")
    znak = {"automat": gra.darmowy(s, f["dzis"]) or s["zetony"] >= gra.DZIESIEC, "oddzialy": gra.mozna_obsadzic(s, f["dzis"]), "kronika": s["scena"] < gra.sceny(s)}
    nav = "".join(f'<button class="{"t" if k == akt else ""}" data-a="strona:{k}">{t}{"<b></b>" if znak.get(k) and k != akt else ""}</button>' for k, t in STRONY if k not in gra.OTWARCIA or gra.otwarte(s, k))
    dni, od = s["seria"][0], gra.prog_gracza(n)
    st = f'<span title="Do następnego: {gra.prog_gracza(n + 1) - s["en"]} energii">poziom {n}<span style="display:block;width:96px;margin-top:5px">{pasek(s["en"] - od, gra.prog_gracza(n + 1) - od, 8, "c")}</span></span><span title="Rekord {s["seria"][2]}, wolne dni w zapasie: {s["seria"][1]}">{dni} {gra.odmiana(dni, "dzień", "dni", "dni")} z rzędu</span>{ile("zetony", s["zetony"])}{ile("monety", liczba(s["monety"]))}{ile("odlamki", s["odlamki"])}'
    return f'<div class="nag"><h1>{TYTUL}</h1><div class="w" style="gap:22px;font-size:23px;flex-wrap:wrap">{st}</div></div><nav>{nav}</nav>' + {"dyzur": dyzur, "automat": automat, "druzyna": druzyna, "postacie": postacie, "oddzialy": oddzialy, "kronika": kronika, "sprzet": sprzet, "odznaki": odznaki, "jak": jak, "ustawienia": ustawienia}[akt](s, f, w)


# ---------------------------------------------------------------- panel na liście talii


CSS_PANELU = """<style>
center:has(>#stetoskop-dyzur){display:flex;flex-direction:column;align-items:center}center>#stetoskop-dyzur{order:-1;align-self:stretch;padding:0 12px 12px}
#stetoskop-gra{display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:4px 18px;align-items:center;max-width:660px;margin:18px auto 6px;padding:12px 18px 14px;text-align:left;border:1px solid var(--border,#c4c4c4);border-radius:var(--border-radius-medium,10px);background:var(--canvas-elevated,transparent);cursor:pointer}
#stetoskop-gra:hover{border-color:var(--border-strong,#888)}#stetoskop-gra img{image-rendering:pixelated;display:block}
#stetoskop-gra .sg-d{display:flex;align-items:flex-end}#stetoskop-gra .sg-d img+img{margin-left:-26px}
#stetoskop-gra p{margin:0;line-height:1.35}#stetoskop-gra .sg-f{font-style:italic;font-size:.94em;margin:3px 0 5px}#stetoskop-gra .sg-s{color:var(--fg-subtle,#737373);font-size:.9em}
#stetoskop-gra .sg-p{height:5px;border-radius:3px;background:var(--border-subtle,#ddd);margin-top:7px;overflow:hidden}#stetoskop-gra .sg-p i{display:block;height:100%;background:#2fa8a8}
#stetoskop-gra button{white-space:nowrap;cursor:pointer}
@media(max-width:520px){#stetoskop-gra{grid-template-columns:auto minmax(0,1fr)}#stetoskop-gra button{grid-column:2;justify-self:start}}
</style>"""


def panel_talii(s: dict, f: dict, sesja: str = "") -> str:
    """Drużyna, miejsce na szlaku i ostatni fragment historii na głównym ekranie Anki. Krój i kolory bierze z motywu Anki, z gry są tylko figurki."""
    dr = "".join(f'<img src="{adres("postac", i, gra.opis(s, i)["forma"], gra.opis(s, i)["zlota"])}" width="64" height="64" alt="">' for i in s["druzyna"])
    _, _, ok, jest, cel = gra.zadania(s, f, f["dzis"])[1]
    n, wr = s["kamp"] % ILE // W_KRAINIE, gra.boss(s)
    if gra.przed_bossem(s):
        gdzie = f"{KRAINY[n][0]}: {wr['nazwa']}" + ("" if gra.prognoza(s)["ok"] else " jest jeszcze za silny, ale słabnie z każdą skończoną talią")
    else:
        gdzie = f"{KRAINY[n][0]}, krok {s['kamp'] % W_KRAINIE + 1} z {W_KRAINIE}"
    his = f'<p class="sg-f">{e(_droga(s))}</p>' if _droga(s) else ""
    dol = f"Cel dnia zrobiony, {jest} {gra.odmiana(jest, 'karta', 'karty', 'kart')}" if ok else f"Cel dnia: {jest} z {cel} kart"
    if sesja:
        dol = f"{sesja}. {dol}"
    if s["scena"] < gra.sceny(s):
        g = (f"scena-{s['scena']}", "Nowa scena")
    elif gra.darmowy(s, f["dzis"]):
        g = ("automat", "Darmowe przyzwanie")
    elif s["zetony"] >= gra.DZIESIEC:
        g = ("automat", "Przyzwij bohaterów")
    elif any(gra.moze_awans(s, i) for i in s["druzyna"]):
        g = ("postac-" + next(i for i in s["druzyna"] if gra.moze_awans(s, i)), "Czeka awans")
    elif gra.mozna_obsadzic(s, f["dzis"]):
        g = ("oddzialy", "Wyślij na zlecenia")
    else:
        g = ("", "Wyprawa")
    return f"""{CSS_PANELU}<div id="stetoskop-gra" onclick="pycmd('stetoskop_gra:')"><div class="sg-d">{dr}</div><div><p>{e(gdzie)}</p>{his}<p class="sg-s">{e(dol)}</p><div class="sg-p"><i style="width:{round(100 * min(1, jest / cel)) if not ok else 100}%"></i></div></div><button onclick="event.stopPropagation();pycmd('stetoskop_gra:{g[0]}')">{g[1]}</button></div>"""
