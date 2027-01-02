"""Podgląd okna gry w zwykłej przeglądarce: zapisuje strony HTML z przykładowym stanem. python podglad_gry.py FOLDER [dni nauki]"""

import pathlib
import sys

TU = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(TU), str(TU / "stetoskop_planer")]
import gra  # noqa: E402
import testy_gra as T  # noqa: E402
import widok_gry as W  # noqa: E402

cel, ile = pathlib.Path(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 12
cel.mkdir(parents=True, exist_ok=True)
s = T.symulacja(ile, 200, 3)["s"]
dzis = T.dz(ile)
f = {**T.fakty({i: (440, 170) for i in range(ile)} | {ile: (230, 92)}, ile, czysto=False, plan=False)}
gra.rozlicz(s, f, 1798800000)
if gra.mozna_obsadzic(s, dzis):
    gra.wyslij(s, next(o["nr"] for o in gra.oferty(s, dzis) if not o["wziety"]), dzis)
s["zetony"] += 20
t = gra.json.loads(gra.json.dumps(s))
kaps, przy = gra.losuj(s, "tydzien", 10, dzis)
if gra.otwarte(s, "sprzet"):
    s["monety"] += 500
    kaps += gra.losuj(s, "sprzet", 1, dzis)[0]
brak = next(i for i in gra.POSTACIE if i not in s["postacie"])
nowy = gra.nowa_gra("zephra", T.D0, 1)
gra.rozlicz(nowy, T.fakty({0: (100, 40)}, 0, czesci=[("a", "Lipidy")]), 1798800000)


def w_walce(c: int, hp: float) -> dict:
    """Gra w środku walki z bossem, który stoi na kroku c."""
    x = gra.json.loads(gra.json.dumps(t))
    x["kamp"], x["scena"] = c, gra.sceny({"kamp": c})
    wr = gra.wrog(c)
    n = len(wr["formy"])
    x["walka"] = {**gra.walka.nowa(wr), "wr": wr, "hp": wr["hp"] * hp, "st": 61.0, "faza": min(n, int((1 - hp) * (n + 1)))}
    return x


def awans(pid: str, a: int, po: int) -> tuple:
    """Ekran ewolucji: postać przed awansem i po nim."""
    x = gra.json.loads(gra.json.dumps(t))
    x["postacie"].setdefault(pid, gra._nowa_postac(dzis)).update(a=a, x=gra.prog_postaci(10 + 10 * a))
    p = W.migawka(x, pid)
    x["postacie"][pid]["a"] = po
    return x, {"ewo": [(pid, p)]}


boss, koniec2, koniec = w_walce(31, 0.8), w_walce(79, 0.5), w_walce(87, 0.7)
STANY = {  # nazwa pliku: (stan, dane okna)
    "start": (None, {}), "start-nowa": (None, {"stara": True}), "poczatek": (nowy, {}), **{k: (s, {"strona": k}) for k, _ in W.STRONY},
    "automat": (t, {"strona": "automat"}), "kapsuly": (s, {"strona": "automat", "kaps": kaps, "ot": set(range(8)), "przy": [x for _, x in przy]}),
    "wybor": (s, {"strona": "druzyna", "miejsce": 1}), "brak": (s, {"strona": "postacie", "pid": brak}),
    "ewolucja": awans("kael", 2, 3), "awans": awans("zephra", 1, 2), **{f"pokaz-{i}": (t, {"pokaz": (i, 2)}) for i in gra.POSTACIE},
    "prolog": (s, {"scena": 0}), "scena": (s, {"scena": 2}), "final": (koniec, {"scena": 30}), "epilog": (koniec, {"scena": 31}), "boss": (boss, {}), "diabel": (koniec2, {}), "otchlan": (koniec, {}), "mapa-koniec": (koniec, {"strona": "oddzialy"}), "kronika-koniec": (koniec, {"strona": "kronika"}),
}  # fmt: skip
for noc in (False, True):
    kl = "nightMode" if noc else ""
    for k, (st, w) in STANY.items():
        ff = T.fakty({0: (100, 40)}, 0) if k == "poczatek" else f
        (cel / f"{k}{'-noc' if noc else ''}.html").write_text(f'<!doctype html><meta charset="utf-8"><style>{W.styl()}</style><body class="{kl}"><div id="app">{W.strona(st, ff, w)}</div><script>function pycmd(x){{console.log(x)}}{W.JS}fab(0);bitwy();rusz()</script>', "utf-8")
    kol = "--canvas-elevated:#363636;--border:#202020;--fg-subtle:#858585;--border-subtle:#252525;background:#2c2c2c;color:#fcfcfc" if noc else "--canvas-elevated:#fff;--border:#c4c4c4;--fg-subtle:#737373;--border-subtle:#e4e4e4;background:#f5f5f5"
    (cel / f"panel{'-noc' if noc else ''}.html").write_text(f'<!doctype html><meta charset="utf-8"><body style="font:15px sans-serif;{kol}"><center>{W.panel_talii(s, f)}{W.panel_talii(nowy, T.fakty({0: (100, 40)}, 0))}{W.panel_talii(t, f, "Ostatnia nauka: 92 karty, 4 wygrane walki, 2 kryształy")}</center>', "utf-8")
print(cel, len(s["postacie"]), "postaci")
