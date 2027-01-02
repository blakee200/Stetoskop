"""Wygląd okna gry: z samego stanu robi HTML. Bez Qt i bez zasad gry, żeby dało się go obejrzeć w zwykłej przeglądarce (podglad_gry.py).

Przyciski wysyłają „gra:działanie:argumenty” przez pycmd; odbiera je okno_gry.py. Tekst z danych zawsze przechodzi przez e().
"""

from __future__ import annotations

import base64
import pathlib
import time
from html import escape as e

try:
    from . import gra
    from .figurki import KONTUR, adres, png
    from .postacie import KOLEKCJE, POSTACIE, RZADKOSCI, STARTERY, TYPY
except ImportError:  # podglad_gry.py wczytuje ten plik bez pakietu
    import gra
    from figurki import KONTUR, adres, png
    from postacie import KOLEKCJE, POSTACIE, RZADKOSCI, STARTERY, TYPY

TYTUL = "Oddział jajek"
STRONY = (("oddzial", "Oddział"), ("automat", "Automat"), ("druzyna", "Drużyna"), ("postacie", "Postacie"), ("jajka", "Jajka"), ("wyprawy", "Wyprawy"), ("sklep", "Sklep"), ("odznaki", "Odznaki"), ("jak", "Jak grać"), ("ustawienia", "Ustawienia"))
TLO_RZ = ("#dbe6cf", "#bfe6df", "#dccbf5", "#ffe08a")

IKONY = {k: v.strip("\n").split("\n") for k, v in {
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
"bilet": """
...........
kkkkkkkkkkk
krrrrrrkrrk
krwwwrrrrrk
.krrrrrkrk.
.krwwwrrrk.
krrrrrrkrrk
krrrrrrrrrk
kkkkkkkkkkk
...........""",
"cukierek": """
kk.......kk
kpk.kkk.kpk
.kpkpppkpk.
..kpwpppk..
.kpwppppqk.
.kppppppqk.
..kppppqk..
.kpkqqqkpk.
kpk.kkk.kpk
kk.......kk""",
"termofor": """
....kkk....
....kwk....
...kkkkk...
..kccccck..
.kcwccccdk.
.kcwccccdk.
.kccccccdk.
.kcwccccdk.
.kccccccdk.
..kdddddk..
...kkkkk...""",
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
"slady": """
...kk.kk...
..kookook..
..kookook..
kk.kk.kk.kk
kok.....kok
kok.kkk.kok
.k.kooook..
..koooooook
..koooooook
..kkooookk.
....kkkk...""",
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
"skarbonka": """
...........
..kk...kk..
.kppkkkppk.
.kpppkppppk
kppkpppppkk
kpppppppppk
kqppppppppk
kqqpppppppk
.kqqqqqqqk.
..kqkkkqk..
..kkk.kkk..""",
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
"lampy": """
.....k.....
.....k.....
....kkk....
...krrrk...
..krrrrrk..
.krrwrrrrk.
.kkkkkkkkk.
...kzzzk...
....kzk....
.z...k...z.
...z...z...""",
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
"sakiewka": """
...kk.kk...
...kokok...
....kkk....
...kzzzk...
..koooook..
.koowooook.
.kowooooook
kooooooooook
kooooooooook
.koooooook.
..kkkkkkk..""",
"radar": """
...kkkkk...
..kdddddk..
.kddcccddk.
kddcdddcddk
kdcdddwdcdk
kdcddwdddck
kdcdkddddck
kddcdddcddk
.kddcccddk.
..kdddddk..
...kkkkk...""",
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
PALETA = {"k": KONTUR, "z": "#ffc42e", "o": "#e0902a", "w": "#ffffff", "r": "#ff6f61", "b": "#3566c8", "p": "#f48fb1", "q": "#d43a8a", "c": "#2fa8a8", "d": "#1f7476"}
_ikony: dict = {}


def ikona(n: str, w: int = 22) -> str:
    if n not in _ikony:
        sz = max(map(len, IKONY[n]))  # krótsze wiersze dopełniamy
        _ikony[n] = "data:image/png;base64," + base64.b64encode(png([[PALETA.get(z) for z in x.ljust(sz, ".")] for x in IKONY[n]])).decode()
    return f'<img class="px" src="{_ikony[n]}" style="width:{w}px" alt="">'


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
.scena{height:262px;position:relative;overflow:hidden;background:linear-gradient(var(--sc) 0 180px,var(--po2) 180px 188px,var(--po) 188px)}
.okno{position:absolute;left:20px;top:16px;width:92px;height:72px;margin:0;background:linear-gradient(#5fb0e6 0 46px,#7cc76a 46px)}.nightMode .okno{background:linear-gradient(#1b2550 0 46px,#22443a 46px)}
.okno:after{content:"";position:absolute;left:44px;top:0;width:4px;height:72px;background:var(--sl)}
.scena .lid{position:absolute;left:22px;bottom:18px}.scena .prz{position:absolute;right:24px;bottom:26px;transform:scaleX(-1)}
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
.trzy{display:grid;grid-template-columns:212px minmax(0,1fr) 262px;gap:20px;height:calc(100vh - 176px);min-height:470px}.trzy>*{min-height:0}.sc{overflow-y:auto;padding:0 6px 6px 0}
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
.kap .now{background:var(--ko);color:#2a2140;padding:2px 9px 3px}.kap.ot[data-rz="2"]{box-shadow:0 -4px 0 #a877e8,0 4px 0 #a877e8,-4px 0 0 #a877e8,4px 0 0 #a877e8}.kap.ot[data-rz="3"]{box-shadow:0 -4px 0 #ffb800,0 4px 0 #ffb800,-4px 0 0 #ffb800,4px 0 0 #ffb800,0 0 0 9px rgba(255,255,255,.55)}
.wyniki:not(.gotowe)~*{display:none!important}.wyniki .przy,.wyniki .kon{display:none}.wyniki.gotowe .przy,.wyniki.gotowe .kon{display:block}.wyniki.gotowe [data-wsz]{display:none}.przy{margin-top:12px;line-height:1.25}
@keyframes spad{from{transform:translateY(-46px);opacity:0}}@keyframes drg{25%{transform:translateX(-5px) rotate(-8deg)}75%{transform:translateX(5px) rotate(8deg)}}@keyframes wysk{from{transform:scale(.4)}60%{transform:scale(1.15)}}
@media (prefers-reduced-motion:no-preference){.swieze .kap .zam{animation:spad .32s steps(5) backwards;animation-delay:calc(var(--i)*70ms)}.kap:not(.ot):hover .zam img{animation:drg .3s steps(3) infinite}.kap.ul .k2{animation:wysk .35s steps(6)}.kap.swk .wn img{animation:wysk .35s steps(6)}}
@media (max-width:760px){.stan{grid-template-columns:1fr}.skl3,.dwr{grid-template-columns:1fr}.jaki{columns:1}}
@media (max-width:900px){.dwa{grid-template-columns:1fr}.trzy{grid-template-columns:190px minmax(0,1fr);height:auto}.trzy>:last-child{grid-column:1/-1}}
@keyframes odd{50%{transform:translateY(-5px)}}@keyframes odp{50%{transform:scaleX(-1) translateY(-5px)}}
@media (prefers-reduced-motion:no-preference){.lid{animation:odd 1.6s steps(2) infinite}.prz{animation:odp 1.3s steps(2) infinite}}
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


def gwiazdki(n: int) -> str:
    return '<span class="gw" title="Gwiazdki za powtórzone egzemplarze">' + "".join(f'<span class="{"" if i < n else "n"}">{ikona("gwiazdka", 18)}</span>' for i in range(5)) + "</span>"


def typ(t: str) -> str:
    return f'<span class="typ {t}">{TYPY[t]}</span>'


def nazwa_jajka(r: str) -> str:
    return gra.JAJKA[r][0].split()[0].lower()


# ---------------------------------------------------------------- strony


def start(_s=None, _f=None, _w=None) -> str:
    k = "".join(
        f'<div class="r" style="padding:20px;display:flex;flex-direction:column;align-items:center;gap:12px;width:220px">{obraz(adres("postac", p, 0, False), 160)}<h2 style="margin:0">{e(POSTACIE[p]["formy"][0])}</h2>{typ(POSTACIE[p]["typ"])}{guzik("start:" + p, "Wybieram")}</div>'
        for p in STARTERY
    )
    return f"""<h1>{TYTUL}</h1><p style="max-width:720px;line-height:1.3;font-size:23px;margin:16px 0 24px">Każda karta w Anki, także na telefonie, daje punkty. Punkty trenują drużynę, wykluwają jajka i osłabiają napotkane postacie, które możesz wtedy dołączyć do kolekcji. Ocena karty nie ma znaczenia, więc odpowiadaj szczerze. Resztę zasad znajdziesz potem w zakładce „Jak grać”.</p>
<h2>Wybierz pierwszą postać</h2><div style="display:flex;gap:18px;flex-wrap:wrap">{k}</div><p style="margin-top:22px;font-size:22px">Umysł wygrywa z Siłą, Siła z Cieniem, a Cień z Umysłem.</p>"""


def _inkubatory(s: dict) -> str:
    ile, out = gra.miejsca(s, gra.INKUBATORY), []
    for i in range(3):
        if i >= ile:
            tresc, pod = f'<div style="margin:auto;opacity:.6">{ikona("klodka", 45)}</div>', f"<span>od poziomu {gra.INKUBATORY[i]}</span>"
        elif i < len(s["jajka"]):
            j = s["jajka"][i]
            zost = j["c"] - j["p"]
            tresc, pod = obraz(adres("jajko", j["r"], j["p"] / j["c"]), 96, f"jajko {nazwa_jajka(j['r'])}"), f"<span>{nazwa_jajka(j['r'])}</span><span>{zost} pkt</span>"
        else:
            tresc, pod = "", "<span>wolny</span>"
        out.append(f'<div><div class="r szk">{tresc}</div><div class="r pod">{pod}</div></div>')
    return f'<div class="ink">{"".join(out)}</div>'


def _kafelek(s: dict, pid: str, w: int = 64, wybrana: bool = False) -> str:
    o = gra.opis(s, pid)
    if not o["ma"]:
        return f'<button class="r" style="background:var(--pus)" data-a="postac:{pid}" title="{e(o["nazwa"])}, {RZADKOSCI[o["r"]]}, jeszcze jej nie masz">{obraz(adres("cien", pid, "#8d7ba8"), w, "nieznana postać")}<span class="pz">{RZADKOSCI[o["r"]]}</span></button>'.replace('class="r"', f'class="r{" t" if wybrana else ""}"')
    return f'<button class="r{" t" if wybrana else ""}{" zl" if o["zlota"] else ""}" style="background:{TLO_RZ[o["r"]]}" data-a="postac:{pid}" title="{e(o["nazwa"])}, {RZADKOSCI[o["r"]]}">{figurka(s, pid, w)}<span class="pz">poz. {o["poziom"]}</span></button>'


def oddzial(s: dict, f: dict, _w: dict) -> str:
    lid = s["druzyna"][0]
    o = gra.opis(s, lid)
    sp = s["spot"]
    if sp:
        p = POSTACIE[sp["id"]]
        ma = sp["id"] in s["postacie"]
        cena = gra.CENA_BILETOW[p["r"]]
        dop = "już w kolekcji" if ma else f"dołączy za {cena} {gra.odmiana(cena, 'bilet', 'bilety', 'biletów')}"
        prz = f'<div class="cien" style="right:34px;bottom:20px;width:108px"></div>{obraz(adres("postac", sp["id"], 0, False), 128, p["formy"][0], "prz")}<div class="r dymek">{e(p["formy"][0])}<div style="margin:6px 0">{pasek(sp["hp"], sp["max"], 14)}</div><span class="ja">{RZADKOSCI[p["r"]]}, {dop}</span></div>'
    else:
        prz = '<div class="r dymek">Ktoś przyjdzie przy następnej karcie</div>'
    scena = f'<div class="r scena"><div class="r okno"></div><div class="cien" style="left:36px;bottom:12px;width:132px"></div>{figurka(s, lid, 160, "lid")}{prz}</div>'
    nast = next((n for n in gra.PROGI_FORM[len(o["formy"])] if n > o["poziom"]), None)
    baza = gra.prog_postaci(o["r"], o["poziom"])
    karta = f"""<div class="r" style="padding:13px 16px 15px"><div class="w mb" style="margin-bottom:9px"><h2 style="margin:0">{e(o["nazwa"])}</h2><span>poziom {o["poziom"]}</span></div>{pasek(o["xp"] - baza, o["nast"] - baza) if o["nast"] else pasek(1, 1)}
<div class="w mb ja" style="margin-top:9px"><span>{f"ewolucja na poziomie {nast}" if nast else "ostatnia forma"}</span>{typ(o["typ"])}</div></div>"""
    z = ""
    for _, nazwa, ok, jest, cel in gra.zadania(s, f, f["dzis"]):
        z += f'<span class="pole{" p" if ok else ""}"></span><span>{e(nazwa)}</span><span>{f"{jest} z {cel}" if cel > 1 else ("gotowe" if ok else "")}</span>'
    b = gra.boss(s, f, gra.tydzien(f["dzis"]))
    z += f'<span class="pole{" p" if b["jest"] >= b["hp"] else ""}"></span><span>Przeciwnik tygodnia: {e(POSTACIE[b["id"]]["formy"][-1])}</span><span>{b["jest"]} z {b["hp"]}</span>'
    if s["trop"] in POSTACIE:
        z += f'<span class="ikz">{ikona("slady", 20)}</span><span>Trop: {e(POSTACIE[s["trop"]]["formy"][0])}</span><span>{s["slady"]} z {gra.SLADY[POSTACIE[s["trop"]]["r"]]}</span>'
    for x in s["wypr"]:
        z += f'<span class="ikz">{ikona("mapy", 20)}</span><span>Wyprawa: {e(gra.WYPRAWY[x["id"]][0])}</span><span>{x["c"] - x["p"]} pkt</span>'
    nowe = sorted(s["postacie"], key=lambda i: s["postacie"][i].get("d", ""))[::-1]  # najnowsze najpierw
    nowe = [i for i in nowe if i in POSTACIE][:10]
    log = "".join(f'<span class="ja">{time.strftime("%d.%m %H:%M", time.localtime(t))}</span><span>{e(x)}</span>' for t, x in reversed(s["log"][-4:])) or "<span></span><span>Jeszcze nic się nie wydarzyło.</span>"
    return f"""<div class="dwa"><div class="k">{scena}{karta}<div class="r zad">{z}</div></div>
<div class="k" style="gap:18px"><div><h2>Inkubatory</h2>{_inkubatory(s)}</div>
<div><div class="w mb" style="margin-bottom:12px"><h2 style="margin:0">Ostatnio dołączyli</h2>{guzik("strona:postacie", f"Cała kolekcja: {len(s['postacie'])} z {len(POSTACIE)}", "c m")}</div><div class="kaf">{"".join(_kafelek(s, i) for i in nowe)}</div></div>
<div><h2>Ostatnie zdarzenia</h2><div class="r log">{log}</div></div></div></div>"""


def postacie(s: dict, _f: dict, w: dict) -> str:
    otwarte, kol = gra.kolekcje(s), w.get("kol") or "shonen"
    kl = ""
    for k, (nazwa, poz, lista) in KOLEKCJE.items():
        ile = sum(x[0] in s["postacie"] for x in lista)
        kl += f'<button class="{"t" if k == kol else ""}" data-a="kol:{k}"><span>{e(nazwa)}</span><span>{f"{ile}/{len(lista)}" if k in otwarte or ile else f"od poz. {poz}"}</span></button>'
    lista = sorted((gra.opis(s, x[0]) for x in KOLEKCJE[kol][2]), key=lambda o: (not o["ma"], -o["r"], -o["poziom"]))
    pid = w.get("pid") if w.get("pid") in POSTACIE and POSTACIE[w["pid"]]["k"] == kol else lista[0]["id"]
    siatka = "".join(_kafelek(s, o["id"], 64, o["id"] == pid) for o in lista)
    o = gra.opis(s, pid)
    formy = "".join(obraz(adres("postac", pid, i, o["zlota"]) if o["ma"] and i <= o["forma"] else adres("cien", pid, "#8d7ba8"), 56, x if i <= o["forma"] else "jeszcze nieznana forma") for i, x in enumerate(o["formy"]))
    if o["ma"]:
        baza = gra.prog_postaci(o["r"], o["poziom"])
        miejsca = gra.miejsca(s, gra.DRUZYNA)
        gdzie = s["druzyna"].index(pid) if pid in s["druzyna"] else None
        co, ile = gra.zdolnosc(s, pid)
        poza = pid in gra.na_wyprawie(s)
        dr = "".join(guzik(f"druzyna:{pid}:{i}", str(i + 1), "m" + ("" if gdzie == i else " c"), poza or i >= miejsca or gdzie == i) for i in range(3))
        dol = f"""{pasek(o["xp"] - baza, o["nast"] - baza, 16) if o["nast"] else ""}<div class="w mb"><span>poziom {o["poziom"]}</span>{gwiazdki(o["gw"])}</div>
<div class="w" style="gap:6px">{formy}</div><div style="line-height:1.15">W drużynie: {gra.PREMIE[co]} +{ile}%{"<br><span class='ja'>Teraz na wyprawie</span>" if poza else ""}</div><div class="w mb"><span>Miejsce</span><span class="w" style="gap:6px">{dr}</span></div>{guzik("cukierek:" + pid, f"Daj cukierek ({s['cukierki']})", "m", not s["cukierki"])}"""
        if not o["zlota"] and o["poziom"] >= gra.POZLOTA[0]:
            dol += guzik("pozloc:" + pid, f"Pozłoć za {gra.POZLOTA[1]} monet", "m c", s["monety"] < gra.POZLOTA[1])
    else:
        dol = f'<div class="w" style="gap:6px">{formy}</div><p style="line-height:1.2">Jeszcze jej nie masz. {"Może wykluć się z jajka albo przyjść podczas nauki." if kol in otwarte else f"Ta kolekcja otworzy się na poziomie {KOLEKCJE[kol][1]}."}</p>'
        if kol in otwarte:
            koszt, tropi = gra.SLADY[o["r"]], s["trop"] == pid
            dol += f'{pasek(s["slady"], koszt, 16)}<span class="ja" style="line-height:1.15">Ślady: {s["slady"]} z {koszt}.{" Gdy się zbiorą, dołączy sama." if tropi else ""}</span>{guzik("trop:" + ("" if tropi else pid), "Przestań tropić" if tropi else "Tropię tę postać", "m" + (" c" if tropi else ""))}'
    duza = figurka(s, pid, 160) if o["ma"] else obraz(adres("cien", pid, "#8d7ba8"), 160, "nieznana postać")
    panel = f"""<div class="r sc" style="padding:0"><div style="background:{TLO_RZ[o["r"]] if o["ma"] else "var(--pus)"};display:flex;justify-content:center;padding:14px 0 10px"{' class="zl"' if o["zlota"] else ""}>{duza}</div>
<div class="k" style="padding:14px 16px 16px;gap:13px"><div><h2 style="margin:0 0 6px">{e(o["nazwa"])}</h2><span class="ja">{e(o["z"])}{", złoty wariant" if o["zlota"] else ""}</span></div><div class="w">{typ(o["typ"])}<span>{RZADKOSCI[o["r"]]}</span></div>{dol}</div></div>"""
    return f'<div class="trzy"><div class="kol sc" data-sc="kol">{kl}</div><div class="sc" data-sc="kaf-{kol}"><div class="kaf">{siatka}</div></div>{panel}</div>'


def jajka(s: dict, _f: dict, _w: dict) -> str:
    ile = gra.miejsca(s, gra.INKUBATORY)
    cz = ""
    for j in s["jajka"][ile:]:
        cz += f'<div class="r" style="padding:12px 14px;display:flex;gap:12px;align-items:center">{obraz(adres("jajko", j["r"], j["p"] / j["c"]), 64)}<div style="flex:1;line-height:1.15">{e(gra.JAJKA[j["r"]][0])}<div class="ja">{e(KOLEKCJE[j["k"]][0]) if j["k"] else "dowolna kolekcja"}</div><div class="ja">{j["c"] - j["p"]} pkt</div></div>{guzik("jajko:" + str(j["n"]), "Na początek", "m c")}</div>'
    opis = "".join(f'<div style="line-height:1.25">{i + 1}. {e(gra.JAJKA[j["r"]][0])}, {e(KOLEKCJE[j["k"]][0]) if j["k"] else "dowolna kolekcja"}: {j["p"]} z {j["c"]} pkt</div>' for i, j in enumerate(s["jajka"][:ile]))
    return f"""<div class="k" style="gap:24px;max-width:900px"><div style="max-width:600px"><h2>W inkubatorach</h2>{_inkubatory(s)}<div style="margin:14px 4px 0">{opis}</div></div>
<div class="w">{ikona("termofor", 44)}{guzik("termofor", f"Ogrzej pierwsze jajko (termofory: {s['termofory']})", "", not s["termofory"] or not s["jajka"])}<span class="ja">dodaje {gra.TERMOFOR_PKT} pkt</span></div>
<div><h2>Czekają na miejsce</h2>{f'<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(370px,1fr));gap:12px">{cz}</div>' if cz else '<p class="ja">Nic nie czeka. Nowe jajko dostaniesz za cel dnia.</p>'}</div></div>"""


def sklep(s: dict, f: dict, w: dict) -> str:
    def towar(obr: str, nazwa: str, opis: str, akcja: str, cena: int, dod: str = "") -> str:
        return f'<div class="r"><div style="height:88px;display:flex;align-items:center">{obr}</div><div style="font-size:23px;line-height:1.05">{e(nazwa)}</div><div class="ja" style="line-height:1.1">{e(opis)}</div>{dod}{guzik(akcja, f"{cena} monet", "", s["monety"] < cena)}</div>'

    of = gra.oferta(s, f["dzis"])
    if of:
        p = POSTACIE[of]
        t = towar(obraz(adres("postac", of, 0, False), 88), p["formy"][0], f"postać dnia, {RZADKOSCI[p['r']]}", "kup:postac", gra.CENA_POSTACI[p["r"]])
    else:
        t = f'<div class="r"><div style="height:88px;display:flex;align-items:center">{ikona("klodka", 54)}</div><div style="font-size:23px">Postać dnia</div><div class="ja">wróć jutro</div></div>'
    S = gra.SKLEP
    wyb = w.get("kjaj") if w.get("kjaj") in gra.kolekcje(s) else gra.kolekcje(s)[0]
    kol = '<select data-z="kjaj" aria-label="Kolekcja jajka">' + "".join(f'<option value="{k}"{" selected" if k == wyb else ""}>{e(KOLEKCJE[k][0])}</option>' for k in gra.kolekcje(s)) + "</select>"
    jaj = lambda r: obraz(adres("jajko", r, 0), 80)  # noqa: E731
    t += towar(jaj("zwykle"), S["zwykle"][0], "dowolna otwarta kolekcja", "kup:zwykle", S["zwykle"][1]) + towar(jaj("rzadkie"), S["rzadkie"][0], "w środku co najmniej rzadka postać", "kup:rzadkie", S["rzadkie"][1])
    t += towar(jaj("zwykle"), S["wybrane"][0], "zwykłe jajko z jednej kolekcji", "kup:wybrane:" + wyb, S["wybrane"][1], kol)
    t += towar(ikona("bilet", 66), S["bilet"][0], f"masz {s['bilety']}, dołącza spotkaną postać", "kup:bilet", S["bilet"][1]) + towar(ikona("zeton", 66), S["zeton"][0], f"masz {s['zetony']}, jeden los w automacie", "kup:zeton", S["zeton"][1]) + towar(ikona("cukierek", 66), S["cukierek"][0], f"masz {s['cukierki']}, przyspiesza poziom postaci", "kup:cukierek", S["cukierek"][1]) + towar(ikona("termofor", 66), S["termofor"][0], f"masz {s['termofory']}, dodaje {gra.TERMOFOR_PKT} pkt jajku", "kup:termofor", S["termofor"][1])
    bil = '<select data-z="minbilet" aria-label="Na kogo wydawać bilety">' + "".join(f'<option value="{i}"{" selected" if i == s["min_bilet"] else ""}>{"na każdego" if not i else f"od rzadkości: {r} ({gra.CENA_BILETOW[i]} bil.)"}</option>' for i, r in enumerate(RZADKOSCI)) + "</select>"
    wyp = ""
    for k, (nazwa, co, st) in gra.WYPOSAZENIE.items():
        n, mx = s["wyp"].get(k, 0), len(gra.CENY_WYP)
        ile = f"{gra.PREMIE[co]}: {n * st}%" + (f", potem {(n + 1) * st}%" if n < mx else "")
        stopnie = pasek(n, mx, mx)
        wyp += f'<div class="r"><div style="height:88px;display:flex;align-items:center">{ikona(k, 66)}</div><div style="font-size:23px;line-height:1.05">{e(nazwa)}</div><div class="ja" style="line-height:1.1">{e(ile)}</div><div style="width:100%">{stopnie}</div>{guzik("ulepsz:" + k, f"{gra.CENY_WYP[n]} monet", "c", s["monety"] < gra.CENY_WYP[n]) if n < mx else guzik("", "najwyższy stopień", "c", True)}</div>'
    return f'<div class="skl">{t}</div><div class="w" style="margin-top:22px"><span>Bilety wydawaj</span>{bil}</div><h2 style="margin-top:30px">Wyposażenie oddziału</h2><p class="ja" style="margin:-4px 0 14px;line-height:1.2">Działa na stałe i nigdy się nie psuje.</p><div class="skl">{wyp}</div>'


KOLOR_RZ = (("#9fc27a", "#7d9f5c"), ("#35b5aa", "#23857d"), ("#a877e8", "#7f52bd"), ("#ffc42e", "#e0902a"))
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
        j, c = KOLOR_RZ[(n * 3 + 1) % 4]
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


def _wynik(s: dict, i: int, k: dict, otwarta: bool) -> str:
    p = POSTACIE[k["id"]]
    if k["nowa"]:
        dop = '<span class="now">nowa!</span>'
    else:
        dop = f'<span class="ja">{"kolejna gwiazdka" if k["gw"] else "powtórka"}, {gra.ile_czego("slady", k["slady"])}</span>'
    return f"""<button class="r kap{" ot" if otwarta else ""}" style="--i:{i}" data-kap="{i}" data-rz="{k["r"]}" data-kol="{k["kolor"]}" aria-label="Kapsuła {i + 1}">
<span class="zam">{kapsula(k["kolor"], 84, "k1")}{kapsula(k["r"], 84, "k2") if k["kolor"] != k["r"] else ""}</span>
<span class="wn{" zl" if k["zl"] else ""}" style="background-color:{TLO_RZ[k["r"]]}">{obraz(adres("postac", k["id"], 0, k["zl"]), 84, p["formy"][0])}</span><span class="op"><span class="nz">{e(p["formy"][0])}</span><span>{RZADKOSCI[p["r"]]}{", złota" if k["zl"] else ""}</span>{dop}</span></button>"""


def automat(s: dict, f: dict, w: dict) -> str:
    dzis, g = f["dzis"], s["gacha"]
    gora = ""
    if w.get("kaps"):
        ot = w.get("ot") or set()
        wszystkie = len(ot) >= len(w["kaps"])
        przy = f'<p class="przy">Przy okazji: {e("; ".join(w["przy"]))}</p>' if w.get("przy") else ""
        gora = f"""<div class="wyniki{" gotowe" if wszystkie else ""}"><div class="w mb" style="margin-bottom:12px;flex-wrap:wrap"><h2 style="margin:0">{"Twoja kapsuła" if len(w["kaps"]) == 1 else "Twoje kapsuły"}</h2><div class="w"><button class="g m c" data-wsz="1">Otwórz wszystkie</button>{guzik("kaps_koniec", "Schowaj", "m c kon")}</div></div>
<div class="kapsuly">{"".join(_wynik(s, i, k, i in ot) for i, k in enumerate(w["kaps"]))}</div>{przy}</div>"""
    if g["wybor"] and g["opcje"]:
        k = "".join(f'<div class="r wyp" style="align-items:center;text-align:center"><div style="background:{TLO_RZ[POSTACIE[i]["r"]]};align-self:stretch;display:flex;justify-content:center;padding:10px 0">{obraz(adres("postac", i, 0, False), 96, POSTACIE[i]["formy"][0])}</div><span style="font-size:23px">{e(POSTACIE[i]["formy"][0])}</span><span class="ja">{RZADKOSCI[POSTACIE[i]["r"]]}, {e(POSTACIE[i]["z"])}{", już ją masz" if i in s["postacie"] else ""}</span>{guzik("wybor:" + i, "Biorę", "m")}</div>' for i in g["opcje"])
        gora += f'<div><h2>Kapsuła wyboru: weź jedną z trzech</h2><div class="skl3">{k}</div></div>'
    _, kol, ep, leg = gra.automat_tygodnia(s, dzis)
    _, co, arg = gra.automat_dnia(s, dzis)
    zasada = {"typ": f"dziś tylko postacie typu {TYPY.get(arg, '')}", "tytul": f"dziś tylko postacie z: {arg}", "zloto": f"dziś co {gra.ZLOTA_W_ZLOTYM}. postać jest złota, zwykle co {gra.ZLOTA}.", "nowe": "dziś rzadziej trafiają się powtórki"}[co]
    gwiazdy = "".join(f'<span class="w" style="gap:6px">{obraz(adres("postac", i, 0, False), 48, POSTACIE[i]["formy"][0])}<span style="line-height:1.05">{e(POSTACIE[i]["formy"][0])}<br><span class="ja">{"już ją masz" if i in s["postacie"] else RZADKOSCI[POSTACIE[i]["r"]]}</span></span></span>' for i in (leg, ep))
    dane = {
        "staly": (("#ff6f61", "#c9473f"), "postacie ze wszystkich otwartych kolekcji", ""),
        "tydzien": (("#35a8a2", "#1f7476"), f"do niedzieli tylko kolekcja „{KOLEKCJE[kol][0]}”", f'<div class="k" style="gap:6px;text-align:left">{gwiazdy}</div>'),
        "dzien": (("#a877e8", "#7f52bd"), zasada, ""),
    }
    k = ""
    for a, nazwa in gra.AUTOMATY.items():
        (j, c), opis, dod = dane[a]
        pula = gra.pula_automatu(s, a, dzis)
        ma = sum(i in s["postacie"] for i in pula)
        gratis = a == "dzien" and gra.darmowy(s, dzis)
        rys = f'<img class="px" src="{_adres(("a", j), lambda j=j, c=c: _siatka_automatu(j, c))}" style="width:120px;height:160px" alt="">'
        jeden = guzik(f"los:{a}:1", "Los za darmo" if gratis else "1 los za 1", "m", not gratis and s["zetony"] < 1)
        k += f'<div class="r wyp aut">{rys}<span style="font-size:24px">{nazwa}</span><span class="ja">{e(opis)}</span>{dod}<span class="ja">masz {ma} z {len(pula)}</span><div class="w los">{jeden}{guzik(f"los:{a}:10", f"10 losów za {gra.DZIESIEC}", "m c", s["zetony"] < gra.DZIESIEC)}</div></div>'
    de, dl = gra.do_gwarancji(s)
    prog = round(gra.PKT_ZETON * s["tempo"])
    zost = max(1, prog - s["zp"] // 100)
    dowyb = gra.CO_ILE_WYBOR - g["n"] % gra.CO_ILE_WYBOR
    szanse = ", ".join(f"{RZADKOSCI[i]} {x}%" for i, x in enumerate(gra.KAPSULA))
    stan = f"""<div class="r stan"><div class="w">{ikona("zeton", 44)}<div style="line-height:1.15"><span style="font-size:25px">{gra.ile_czego("zetony", s["zetony"])}</span><div class="ja">następny za {zost} pkt nauki</div></div></div>
<div class="gwar"><span>Epicka najpóźniej za</span>{pasek(g["pech"][0], gra.GWARANCJA[2], 10)}<span>{de}</span><span>Legendarna najpóźniej za</span>{pasek(g["pech"][1], gra.GWARANCJA[3], 10)}<span>{dl}</span><span>Kapsuła wyboru za</span>{pasek(g["n"] % gra.CO_ILE_WYBOR, gra.CO_ILE_WYBOR, 10)}<span>{dowyb}</span></div></div>"""
    return f"""<div class="k" style="gap:26px">{gora}{stan}<div class="skl3">{k}</div><p class="ja" style="line-height:1.25">Szanse w każdym automacie: {szanse}. Powtórka daje monety, przybliża do gwiazdki i zostawia ślady.</p></div>"""


def druzyna(s: dict, f: dict, _w: dict) -> str:
    miejsc, k = gra.miejsca(s, gra.DRUZYNA), ""
    for i in range(3):
        if i < len(s["druzyna"]):
            pid = s["druzyna"][i]
            o = gra.opis(s, pid)
            co, ile = gra.zdolnosc(s, pid)
            k += f'<div class="r czl"><div class="tlo" style="background:{TLO_RZ[o["r"]]}">{figurka(s, pid, 112)}</div><div class="tr"><div style="font-size:23px;line-height:1.05">{e(o["nazwa"])}</div><div class="w">{typ(o["typ"])}<span>poziom {o["poziom"]}</span></div><div class="ja">{gra.PREMIE[co]} +{ile}%</div>{guzik("", "Walczy", "m", True) if i == 0 else guzik(f"druzyna:{pid}:0", "Na czoło", "m c")}</div></div>'
        elif i < miejsc:
            k += f'<div class="r czl"><div class="tlo" style="background:var(--pus)"></div><div class="tr"><div style="font-size:23px">Wolne miejsce</div><div class="ja">Wybierz kogoś z kolekcji.</div>{guzik("strona:postacie", "Postacie", "m c")}</div></div>'
        else:
            k += f'<div class="r czl"><div class="tlo" style="background:var(--pus)">{ikona("klodka", 54)}</div><div class="tr"><div style="font-size:23px">Miejsce {i + 1}</div><div class="ja">otworzy się na poziomie {gra.DRUZYNA[i]}</div></div></div>'
    zr, pr, tab = gra.zrodla_premii(s), gra.premie(s), ""
    for co, nazwa in gra.PREMIE.items():
        if pr[co]:
            tab += f'<span>{nazwa}</span><span class="ile">+{pr[co]}%</span><span class="ja">{e(", ".join(f"{x} {n}%" for c, n, x in zr if c == co))}</span>'
    b = gra.boss(s, f, gra.tydzien(f["dzis"]))
    p = POSTACIE[b["id"]]
    slaby = next(t for t, na in gra.PRZEWAGA.items() if na == p["typ"])
    ilu = sum(POSTACIE[i]["typ"] == slaby for i in s["druzyna"] if i in POSTACIE)
    etapy = "".join(f'<span class="w" style="gap:8px"><span class="pole{" p" if b["jest"] * 3 >= b["hp"] * n else ""}"></span>{t}</span>' for n, t in [*((n, gra.ile_czego(*x)) for n, x in enumerate(gra.BOSS_ETAPY, 1)), (3, "80 monet, 3 żetony i rzadkie jajko")])
    wrog = f"""<div class="r" style="display:flex;gap:16px;padding:14px 16px;align-items:center">{obraz(adres("postac", b["id"], len(p["formy"]) - 1, False), 112, p["formy"][-1])}<div class="k" style="flex:1;gap:9px"><div class="w mb"><span style="font-size:23px">{e(p["formy"][-1])}</span><span>{b["jest"]} z {b["hp"]}</span></div>{pasek(b["jest"], b["hp"], 21)}
<div class="w" style="flex-wrap:wrap;gap:6px 16px">{etapy}</div><div class="w" style="flex-wrap:wrap">Słaby punkt: {typ(slaby)}<span class="ja">{f"w drużynie: {ilu}, trafiasz mocniej" if ilu else "wstaw taką postać, żeby trafiać mocniej"}</span></div></div></div>"""
    w = "".join(f'<div class="r wiez"><div class="w" style="gap:2px">{"".join(figurka(s, i, 48) for i in sk)}</div><div style="flex:1;line-height:1.1">{e(t)}<div class="ja">jajka +{ile}%</div></div>{guzik("wiez:" + t, "Ustaw", "m c")}</div>' for t, sk, ile in gra.wiezi(s)[:8])
    return f"""<div class="k" style="gap:26px"><div class="skl3">{k}</div><div class="dwr"><div class="k" style="gap:26px"><div><h2>Premie</h2>{f'<div class="r prem">{tab}</div>' if tab else '<p class="ja">Na razie żadnych.</p>'}</div><div><h2>Przeciwnik tygodnia</h2>{wrog}</div></div>
<div><h2>Więzi do ułożenia</h2>{f'<div class="k" style="gap:10px">{w}</div>' if w else '<p class="ja" style="line-height:1.25">Zbierz dwie lub trzy postacie z jednego tytułu i wstaw je razem do drużyny, a jajka będą się szybciej wykluwać.</p>'}</div></div></div>"""


def _nagroda(x: tuple) -> str:
    co, ile = x
    if co in gra.JAJKA:
        return f'<span class="w" style="gap:6px">{obraz(adres("jajko", co, 0), 28)}{nazwa_jajka(co)}</span>'
    return f'<span class="w" style="gap:6px">{ikona({"bilety": "bilet", "cukierki": "cukierek", "termofory": "termofor", "zetony": "zeton"}.get(co, co), 24)}{ile}</span>'


def wyprawy(s: dict, f: dict, w: dict) -> str:
    miejsc, droga = gra.miejsca(s, gra.MIEJSCA_WYPRAW), ""
    for i in range(3):
        if i < len(s["wypr"]):
            x = s["wypr"][i]
            droga += f'<div class="r wyp"><div class="w mb"><span style="font-size:23px">{e(gra.WYPRAWY[x["id"]][0])}</span><span>{x["c"] - x["p"]} pkt</span></div><div class="w" style="gap:4px">{"".join(figurka(s, p, 64) for p in x["zal"] if p in POSTACIE)}</div>{pasek(x["p"], x["c"], 16)}<span class="ja">szansa na świetny wynik: {x["s"]}%</span></div>'
        elif i < miejsc:
            droga += '<div class="r wyp pusta"><span style="font-size:23px">Wolne miejsce</span><span class="ja">Wybierz wyprawę poniżej.</span></div>'
        else:
            droga += f'<div class="r wyp pusta">{ikona("klodka", 36)}<span class="ja">od poziomu {gra.MIEJSCA_WYPRAW[i]}</span></div>'
    wolne, of, k = gra.wolne(s), gra.oferty_wypraw(s, f["dzis"]), ""
    pelno = len(s["wypr"]) >= miejsc
    akt = next((o for o in of if o["nr"] == w.get("wyp") and not o["wzieta"]), None) if not pelno else None
    for o in of:
        nazwa, _, zw, sw = gra.WYPRAWY[o["id"]]
        napis = "Już wyruszyła" if o["wzieta"] else "Brak miejsca" if pelno else "Nikt nie jest wolny" if not wolne else "Wybierasz załogę" if akt is o else "Wybierz załogę"
        k += f'<div class="r wyp{" t" if akt is o else ""}"><span style="font-size:23px">{e(nazwa)}</span><div class="w">Najlepiej: {typ(o["typ"])}<span class="ja">{o["c"]} pkt</span></div><div class="nagr"><span class="ja">zwykły wynik</span>{_nagroda(zw)}<span class="ja">świetny wynik</span>{_nagroda(sw)}</div>{guzik("wyp:" + str(o["nr"]), napis, "m", o["wzieta"] or pelno or not wolne or akt is o)}</div>'
    zaloga = ""
    if akt:
        zal = [i for i in w.get("zal", []) if i in wolne]
        lista = sorted(wolne, key=lambda i: (-gra.nadaje_sie(s, i, akt["typ"]), i))[:40]
        kaf = "".join(f'<button class="r{" t" if i in zal else ""}" style="background:{TLO_RZ[POSTACIE[i]["r"]]}" data-a="zaloga:{i}" aria-pressed="{"true" if i in zal else "false"}" title="{e(gra.opis(s, i)["nazwa"])}">{figurka(s, i, 64)}<span class="pz">+{gra.nadaje_sie(s, i, akt["typ"])}%</span></button>' for i in lista)
        zaloga = f'<div><div class="w mb" style="margin-bottom:12px;flex-wrap:wrap"><h2 style="margin:0">Załoga: {len(zal)} z {gra.ZALOGA}</h2><div class="w"><span>szansa na świetny wynik: {gra.szansa(s, zal, akt["typ"])}%</span>{guzik("wyslij", "Wyślij", "", not zal)}</div></div><div class="kaf sz">{kaf}</div></div>'
    return f"""<div class="k" style="gap:26px"><div><h2>W drodze</h2><div class="skl3">{droga}</div></div><div><h2>Wyprawy na dziś</h2><div class="skl3">{k}</div></div>{zaloga}</div>"""


def jak(s: dict, _f: dict, _w: dict) -> str:
    """Zasady gry. Liczby biorą się ze stałych w gra.py, więc opis nie rozjedzie się z grą."""
    G = gra

    def dzial(ik: str, tytul: str, *akapity: str) -> str:
        return f'<div class="r jak"><div class="w" style="margin-bottom:10px">{ik}<h2 style="margin:0">{tytul}</h2></div>' + "".join(x if x.startswith("<") else f"<p>{x}</p>" for x in akapity) + "</div>"

    def tab(wiersze: list, kol: int = 2) -> str:
        return f'<div class="tab" style="grid-template-columns:repeat({kol - 1},auto) 1fr">' + "".join(f"<span>{x}</span>" for w in wiersze for x in w) + "</div>"

    jaj = lambda r: obraz(adres("jajko", r, 0.5), 40)  # noqa: E731
    lider = s["druzyna"][0]
    progi = sorted({*G.INKUBATORY, *G.DRUZYNA, *G.MIEJSCA_WYPRAW, *(v[1] for v in KOLEKCJE.values())} - {1})
    otw = [(f"poziom {n}", e(", ".join([f"kolekcja „{v[0]}”" for v in KOLEKCJE.values() if v[1] == n] + (["inkubator"] if n in G.INKUBATORY else []) + (["miejsce w drużynie"] if n in G.DRUZYNA else []) + (["miejsce na wyprawę"] if n in G.MIEJSCA_WYPRAW else [])))) for n in progi]
    kroki = "".join(f'<li>{x}</li>' for x in (
        "Ucz się w Anki jak zwykle, na komputerze albo na telefonie. Każda karta daje punkty.",
        "Punkty same trenują drużynę, grzeją jajka, posuwają wyprawy i osłabiają napotkane postacie.",
        "Raz dziennie zajrzyj tutaj: weź darmowy los z automatu, wyślij wyprawy, ułóż drużynę i wydaj monety.",
    ))  # fmt: skip
    return f"""<div class="r jak" style="margin-bottom:22px"><h2>W skrócie</h2><ol>{kroki}</ol><p>Gra nie ma kar. Gdy zrobisz przerwę, niczego nie stracisz poza serią dni.</p></div><div class="jaki">""" + "".join([
        dzial(ikona("gwiazdka", 36), "Punkty", f"Nowa karta daje {G.PKT_NOWA} punkty, powtórka {G.PKT_POWTORKA}, karta w nauce {G.PKT_INNA}. Kolejne odpowiedzi na tę samą kartę tego samego dnia dają po jednym, najwyżej {G.MAX_DODATKOWYCH}.",
              "Ocena karty nie zmienia nagrody, więc odpowiadaj szczerze. Odpowiedzi szybsze niż 0,8 sekundy się nie liczą."),
        dzial(figurka(s, lider, 40), "Drużyna", "Pierwsza postać walczy i dostaje całe doświadczenie, pozostałe połowę. Każda dokłada do drużyny premię swojego typu:",
              tab([(typ(t), f"{G.PREMIE[G.ZDOLNOSCI[t][0]]}, od {G.ZDOLNOSCI[t][1][0]}% do {G.ZDOLNOSCI[t][1][3]}% zależnie od rzadkości") for t in "SUC"]),
              f"Więź: dwie postacie z tego samego tytułu przyspieszają jajka o {G.WIEZ[2]}%, trzy o {G.WIEZ[3]}%. Trzy różne typy naraz dają {G.MIESZANA}% do ataku i doświadczenia.",
              "Umysł wygrywa z Siłą, Siła z Cieniem, a Cień z Umysłem. Przewaga wzmacnia ataki o jedną czwartą."),
        dzial(ikona("bilet", 36), "Spotkania", "Podczas nauki podchodzą do Ciebie postacie. Gdy osłabną, nowa dołączy za bilety, a znana zostawi monety i czasem przedmiot.",
              tab([(RZADKOSCI[i], f"{G.CENA_BILETOW[i]} {G.odmiana(G.CENA_BILETOW[i], 'bilet', 'bilety', 'biletów')}") for i in range(4)]), "W sklepie ustawisz, na kogo bilety mają się wydawać."),
        dzial(ikona("zeton", 36), "Automat", f"Kapsuły z postaciami kupujesz za żetony. Jeden żeton wpada co {round(G.PKT_ZETON * s['tempo'])} punktów, kolejne za zadania dnia, nowy poziom i przeciwnika tygodnia. Dziesięć losów naraz kosztuje {G.DZIESIEC} żetonów.",
              tab([("Stary automat", "wszystkie otwarte kolekcje"), ("Automat tygodnia", "jedna kolekcja i dwie gwiazdy; epicka lub legendarna to w połowie przypadków gwiazda, a po pudle następna na pewno"), ("Automat dnia", "codziennie inna zasada i jeden los za darmo")]),
              f"Szanse: {', '.join(f'{RZADKOSCI[i]} {x}%' for i, x in enumerate(G.KAPSULA))}. Epicka wypada najpóźniej w {G.GWARANCJA[2]}. kapsule z rzędu, legendarna w {G.GWARANCJA[3]}. Licznik jest wspólny dla wszystkich automatów.",
              f"Co {G.CO_ILE_WYBOR}. kapsuła daje kapsułę wyboru, z której bierzesz jedną z trzech postaci. Tropiona postać wypada {G.TROP_RAZY} razy częściej niż inne tej samej rzadkości."),
        dzial(jaj("rzadkie"), "Jajka", f"Wykluwają się od punktów, a im krótszy zwykle masz dzień nauki, tym mniej ich potrzebują. Szanse na postać {', '.join(('zwykłą', 'rzadką', 'epicką', 'legendarną'))}:",
              tab([(e(v[0]), " / ".join(f"{x}%" for x in v[2])) for v in G.JAJKA.values()]), f"Epicka trafi się najpóźniej w {G.PECH[2]}. jajku z rzędu, a legendarna w {G.PECH[3]}."),
        dzial(ikona("slady", 36), "Tropienie", f"Każde spotkanie zostawia {G.SLAD_SPOTKANIE} ślad, a wyklute jajko {G.SLAD_JAJKO}. Ślady zostawiają też powtórki z automatu. W zakładce „Postacie” wybierz brakującą postać. Gdy uzbierasz dość śladów, dołączy na pewno.",
              tab([(RZADKOSCI[i], f"{G.SLADY[i]} śladów") for i in range(4)]), "Zmiana tropu nic nie kosztuje, ślady zostają."),
        dzial(ikona("mapy", 36), "Wyprawy", f"Codziennie są {G.OFERT} nowe. Wyślij na nie do {G.ZALOGA} postaci spoza drużyny. Wracają same, gdy zbierzesz dość punktów, zawsze z nagrodą i doświadczeniem.",
              "Właściwy typ, rzadkość i poziom załogi zwiększają szansę na świetny wynik, czyli lepszą nagrodę."),
        dzial(ikona("medal", 36), "Zadania i przeciwnik", "Codziennie masz rozgrzewkę, cel dnia, wszystkie powtórki i fiszki z planera. Cel to 70% Twojego zwykłego dnia, a gdy skończą się karty, zalicza się sam.",
              "Przeciwnika tygodnia osłabia każda karta od poniedziałku do niedzieli. Po każdej trzeciej części życia jest nagroda. Postacie z typem, który jest jego słabym punktem, trafiają mocniej.",
              f"Serię podtrzymuje {G.SERIA_KART} kart dziennie. Masz jeden wolny dzień w zapasie i kolejny za każde 7 dni, najwyżej dwa."),
        dzial(obraz(adres("postac", lider, len(POSTACIE[lider]["formy"]) - 1, False), 40), "Rozwój postaci", f"Postacie rosną do poziomu {G.MAX_POZIOM} i zmieniają formę na poziomie {G.PROGI_FORM[2][0]} albo, jeśli mają trzy formy, na {G.PROGI_FORM[3][0]} i {G.PROGI_FORM[3][1]}.",
              f"Powtórzony egzemplarz daje monety i przybliża do gwiazdki. Każda z {len(G.GWIAZDKI)} gwiazdek wzmacnia atak i premię w drużynie.",
              f"Jedna na {G.ZLOTA} postaci jest złota. Od poziomu {G.POZLOTA[0]} możesz też pozłocić postać za {G.POZLOTA[1]} monet. To tylko ozdoba."),
        dzial(ikona("sakiewka", 36), "Sklep i wyposażenie", f"Cukierek daje postaci {G.CUKIEREK_XP} doświadczenia, termofor {G.TERMOFOR_PKT} punktów pierwszemu jajku. Postać dnia zmienia się codziennie.",
              "Wyposażenie działa na stałe:", tab([(e(n), f"{G.PREMIE[co]}, {st}% za stopień") for n, co, st in G.WYPOSAZENIE.values()])),
        dzial(ikona("klodka", 36), "Co się otworzy", f"Poziom gracza rośnie od punktów. Każdy nowy daje 20 monet, bilet i żeton, a co piąty rzadkie jajko.", tab(otw)),
        dzial(ikona("notatnik", 36), "Telefon i drugi komputer", "Karty zrobione na telefonie doliczą się, gdy Anki na komputerze zsynchronizuje się z AnkiWeb. Spóźnione odpowiedzi liczą się do 30 dni wstecz."),
    ]) + "</div>"


def odznaki(s: dict, _f: dict, _w: dict) -> str:
    k = ""
    for i, (nazwa, opis, *_r) in sorted(gra.ODZNAKI.items(), key=lambda x: x[0] not in s["odzn"]):
        k += f'<div class="r{"" if i in s["odzn"] else " brak"}">{ikona("medal", 44)}<div><div style="font-size:22px">{e(nazwa)}</div><div class="ja">{e(opis)}</div></div></div>'
    return f'<h2>Masz {len(s["odzn"])} z {len(gra.ODZNAKI)}</h2><div class="od">{k}</div>'


def ustawienia(s: dict, _f: dict, w: dict) -> str:
    def pole(n: str, t: str) -> str:
        return f'<label><input type="checkbox" data-z="{n}"{" checked" if w.get(n, True) else ""}><span>{t}</span></label>'

    return f"""<div class="k" style="gap:18px;max-width:640px;font-size:23px"><h2 style="margin:0">Podczas powtórek</h2>{pole("pasek", "Pokazuj pasek z postacią i jajkiem pod kartą")}{pole("dymki", "Pokazuj nagrody od razu, gdy je dostaję")}
<h2 style="margin:14px 0 0">Nowa gra</h2><p style="line-height:1.25">Kasuje całą kolekcję. Karty i postępy w Anki zostają bez zmian.</p><div>{guzik("od_nowa", "Zacznij od nowa…")}</div></div>"""


def strona(s: dict | None, f: dict | None, w: dict) -> str:
    """Całe wnętrze okna. w = {strona, kol, pid, kjaj, pasek, dymki}."""
    if not s or not f:
        return start()
    n = gra.poziom_gracza(s["pkt"])
    akt = w.get("strona", "oddzial")
    nav = "".join(f'<button class="{"t" if k == akt else ""}" data-a="strona:{k}">{t}</button>' for k, t in STRONY)
    dni = s["seria"][0]
    st = f'<span title="Do następnego: {gra.prog_gracza(n + 1) - s["pkt"]} pkt">poziom {n}</span><span title="Rekord {s["seria"][2]}, wolne dni w zapasie: {s["seria"][1]}">{dni} {gra.odmiana(dni, "dzień", "dni", "dni")} z rzędu</span><span class="w" style="gap:7px" title="Monety">{ikona("moneta")}{s["monety"]}</span><span class="w" style="gap:7px" title="Bilety">{ikona("bilet")}{s["bilety"]}</span><span class="w" style="gap:7px" title="Żetony do automatu">{ikona("zeton")}{s["zetony"]}</span>'
    return f'<div class="nag"><h1>{TYTUL}</h1><div class="w" style="gap:22px;font-size:23px">{st}</div></div><nav>{nav}</nav>' + {"oddzial": oddzial, "postacie": postacie, "jajka": jajka, "sklep": sklep, "odznaki": odznaki, "ustawienia": ustawienia, "druzyna": druzyna, "wyprawy": wyprawy, "jak": jak, "automat": automat}[akt](s, f, w)
