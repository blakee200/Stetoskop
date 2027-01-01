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
STRONY = (("oddzial", "Oddział"), ("postacie", "Postacie"), ("jajka", "Jajka"), ("sklep", "Sklep"), ("odznaki", "Odznaki"), ("ustawienia", "Ustawienia"))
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
        sz = max(map(len, IKONY[n]))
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
nav button{background:none;color:var(--tx);padding:7px 14px;font-size:23px;line-height:1}nav button.t{background:var(--wyb);color:var(--wybt)}nav button:hover:not(.t){background:var(--pan)}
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
@media (max-width:900px){.dwa{grid-template-columns:1fr}.trzy{grid-template-columns:190px minmax(0,1fr);height:auto}.trzy>:last-child{grid-column:1/-1}}
@keyframes odd{50%{transform:translateY(-5px)}}@keyframes odp{50%{transform:scaleX(-1) translateY(-5px)}}
@media (prefers-reduced-motion:no-preference){.lid{animation:odd 1.6s steps(2) infinite}.prz{animation:odp 1.3s steps(2) infinite}}
"""

JS = """
document.addEventListener('keydown',e=>{if(e.key==='Tab')document.body.classList.add('kb')});
function gra(x){pycmd('gra:'+x)}
document.addEventListener('click',function(z){var b=z.target.closest('[data-a]');if(b&&!b.disabled)gra(b.dataset.a)});
document.addEventListener('change',function(z){var b=z.target;if(b.dataset.z)gra(b.dataset.z+':'+(b.type=='checkbox'?(b.checked?1:0):b.value))});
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


def odmiana(n: int, jeden: str, dwa: str, piec: str) -> str:
    return jeden if n == 1 else dwa if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14 else piec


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
    return f"""<h1>{TYTUL}</h1><p style="max-width:720px;line-height:1.3;font-size:23px;margin:16px 0 24px">Każda karta w Anki, także na telefonie, daje punkty. Punkty trenują drużynę, wykluwają jajka i osłabiają napotkane postacie, które możesz wtedy dołączyć do kolekcji. Ocena karty nie ma znaczenia, więc odpowiadaj szczerze.</p>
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
        dop = "już w kolekcji" if ma else f"dołączy za {cena} {odmiana(cena, 'bilet', 'bilety', 'biletów')}"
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
        dr = "".join(guzik(f"druzyna:{pid}:{i}", str(i + 1), "m" + ("" if gdzie == i else " c"), i >= miejsca or gdzie == i) for i in range(3))
        dol = f"""{pasek(o["xp"] - baza, o["nast"] - baza, 16) if o["nast"] else ""}<div class="w mb"><span>poziom {o["poziom"]}</span>{gwiazdki(o["gw"])}</div>
<div class="w" style="gap:6px">{formy}</div><div class="w mb"><span>W drużynie</span><span class="w" style="gap:6px">{dr}</span></div>{guzik("cukierek:" + pid, f"Daj cukierek ({s['cukierki']})", "m", not s["cukierki"])}"""
    else:
        dol = f'<div class="w" style="gap:6px">{formy}</div><p style="line-height:1.2">Jeszcze jej nie masz. {"Może wykluć się z jajka albo przyjść podczas nauki." if kol in otwarte else f"Ta kolekcja otworzy się na poziomie {KOLEKCJE[kol][1]}."}</p>'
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
    t += towar(ikona("bilet", 66), S["bilet"][0], f"masz {s['bilety']}, dołącza spotkaną postać", "kup:bilet", S["bilet"][1]) + towar(ikona("cukierek", 66), S["cukierek"][0], f"masz {s['cukierki']}, przyspiesza poziom postaci", "kup:cukierek", S["cukierek"][1]) + towar(ikona("termofor", 66), S["termofor"][0], f"masz {s['termofory']}, dodaje {gra.TERMOFOR_PKT} pkt jajku", "kup:termofor", S["termofor"][1])
    bil = '<select data-z="minbilet" aria-label="Na kogo wydawać bilety">' + "".join(f'<option value="{i}"{" selected" if i == s["min_bilet"] else ""}>{"na każdego" if not i else f"od rzadkości: {r} ({gra.CENA_BILETOW[i]} bil.)"}</option>' for i, r in enumerate(RZADKOSCI)) + "</select>"
    return f'<div class="skl">{t}</div><div class="w" style="margin-top:22px"><span>Bilety wydawaj</span>{bil}</div>'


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
    st = f'<span title="Do następnego: {gra.prog_gracza(n + 1) - s["pkt"]} pkt">poziom {n}</span><span title="Rekord {s["seria"][2]}, wolne dni w zapasie: {s["seria"][1]}">{dni} {odmiana(dni, "dzień", "dni", "dni")} z rzędu</span><span class="w" style="gap:7px" title="Monety">{ikona("moneta")}{s["monety"]}</span><span class="w" style="gap:7px" title="Bilety">{ikona("bilet")}{s["bilety"]}</span>'
    return f'<div class="nag"><h1>{TYTUL}</h1><div class="w" style="gap:22px;font-size:23px">{st}</div></div><nav>{nav}</nav>' + {"oddzial": oddzial, "postacie": postacie, "jajka": jajka, "sklep": sklep, "odznaki": odznaki, "ustawienia": ustawienia}[akt](s, f, w)
