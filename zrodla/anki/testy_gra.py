"""Testy gry: pip install anki; python testy_gra.py. Z argumentem „tempo” pokazuje też symulację postępów dzień po dniu."""

import copy
import json
import os
import random
import re
import sys
import tempfile
import time
from datetime import date, timedelta

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(TU, "stetoskop_planer"))
import gra as G  # noqa: E402
import walka  # noqa: E402
from postacie import EKIPY, POSTACIE, ROLE, STARTERY, TYPY, ZYWIOLY  # noqa: E402
from krainy import BOSSY, ILE, KLATWY, KRAINY, OTCHLAN, SCENY, fragment, starcie  # noqa: E402

D0 = "2027-01-01"


def dz(i: int) -> str:
    return (date.fromisoformat(D0) + timedelta(days=i)).isoformat()


def fakty(dni: dict, dzis: int, **kw) -> dict:
    """dni: {numer dnia: (punkty, karty)}"""
    w = {dz(i): {"p": p, "k": k, "pow": k} for i, (p, k) in dni.items()}
    return {"dzis": dz(dzis), "dni": {d: x for d, x in w.items() if d >= dz(dzis - G.OKNO_DNI)}, "karty": {d: x["k"] for d, x in w.items()}, "czysto": kw.get("czysto"), "plan": kw.get("plan"), "czesci": kw.get("czesci", [])}


def gracz(poziom: int = 12, ile: int = 30, x: int = 5000) -> dict:
    """Gra w toku: staż, postacie, zapasy i trochę sprzętu."""
    s = G.nowa_gra("zephra", D0, 5)
    s["en"] = G.prog_gracza(poziom)
    for i in list(POSTACIE)[:ile]:
        s["postacie"].setdefault(i, {**G._nowa_postac(D0), "x": x})
    s.update(monety=50000, zetony=100, odlamki=1000, notatki=20, skrypty=50, prep={"U": 60, "S": 60, "C": 60}, kamp=20, wyl=40)
    r = random.Random(3)
    for n in range(24):
        G._nowy_sprzet(s, r, n % 3)
    return s


def nie(fn) -> None:
    try:
        fn()
    except G.NieMozna:
        return
    raise AssertionError("powinno odmówić")


def test_dane():
    assert len(POSTACIE) == 24 and all(sum(p["r"] == r for p in POSTACIE.values()) == 8 for r in range(3))
    for p in POSTACIE.values():
        assert p["typ"] in TYPY and p["rola"] in ROLE and p["zy"] in ZYWIOLY and p["um"] in walka.UMIEJETNOSCI and len(p["formy"]) == len(p["at"]) == 3 and p["kw"] and p["prz"] and p["hist"], p["id"]
        assert (p["tal"] in walka.TALENTY) == (p["r"] == 2), p["id"]
    assert all(i in POSTACIE for e in EKIPY.values() for i in e[3]) and {i for e in EKIPY.values() for i in e[3]} == set(POSTACIE)
    assert set(STARTERY) <= set(POSTACIE) and len(walka.REAKCJE) == 15 and {v[1] for v in walka.REAKCJE.values()} == set(walka.EFEKTY)
    nazwy = [x for p in POSTACIE.values() for x in (*p["at"], *p["formy"], p["prz"])] + [v[0] for v in walka.REAKCJE.values()]
    assert len(set(nazwy)) == len(nazwy), [x for x in nazwy if nazwy.count(x) > 1]
    assert all(typ in TYPY and rys for o in KRAINY for _, typ, rys in o[2]) and all(x in KLATWY for o in KRAINY for x in o[1])
    assert starcie(ILE)["runda"] == 1 and starcie(7)["szef"]
    assert all(len(f) == len(c) >= 1 for f, c in BOSSY) and [x["od"] for x in SCENY] == sorted(x["od"] for x in SCENY)
    assert all(bool(fragment(c)[1]) == bool(c % 8) for c in range(1, ILE + 40)) and len({fragment(c)[1] for c in range(ILE) if c % 8}) == 70
    for n in range(1, 60):
        assert G.poziom_gracza(G.prog_gracza(n)) == n and G.poziom_gracza(G.prog_gracza(n + 1) - 1) == n


def test_figurki():
    import figurki as F
    import sylwetki as S

    for i in POSTACIE:
        rozne = set()
        for n in range(3):
            g = F.siatka(i, n)
            assert len(g) == len(g[0]) == 32 and F.png(g)[:4] == b"\x89PNG" and len(F.portret(i, n)) == 16
            rozne.add(json.dumps(g))
        assert len(rozne) == 3, i
    assert set(S.WYGLAD) == set(POSTACIE)
    import demony as M

    cien = M.siatka_demona("nieznany")
    for _, _, rys in (x for o in (*(k[2] for k in KRAINY), G.ARCYDEMONY) for x in o):
        n, _, b = rys.partition(".")
        assert (n in M.WIELKIE and b in ("", *M.ODMIANY)) or (n in M.MALE and b in M.BARWY), rys
        g = M.siatka_demona(rys)
        assert g != cien and len(g) == len(g[0]) and F.png(g)
    assert all(len(M.tlo(o)) == M.WYS for o in range(12))


def test_porcje():
    """Ten sam dzień doliczony naraz i po kawałku daje ten sam stan."""
    a, b = gracz(4, 8, 300), gracz(4, 8, 300)
    a["kamp"] = b["kamp"] = 7
    G.rozlicz(a, fakty({0: (900, 300)}, 0), 1)
    for p in (1, 7, 90, 91, 400, 655, 900):
        G.rozlicz(b, fakty({0: (p, p // 3)}, 0), 1)
    for k in ("postacie", "kamp", "wyl", "walka", "en", "tyg", "prep", "notatki", "akt", "monety", "zetony"):
        assert a[k] == b[k], k


def test_dwa_razy():
    s = gracz()
    f = fakty({0: (600, 240)}, 0, czysto=True, plan=True, czesci=[("z1", "Dna moczanowa")])
    assert G.rozlicz(s, f, 1)
    k = copy.deepcopy(s)
    assert G.rozlicz(s, f, 2) == [] and s == k
    G.rozlicz(s, fakty({0: (500, 200)}, 0), 2)  # cofnięta odpowiedź niczego nie zabiera
    assert s["en"] == k["en"] and s["monety"] == k["monety"]


def test_telefon():
    """Dzień z telefonu doliczony później daje to samo co na bieżąco: energię, rozgrzewkę i cel dnia."""
    a, b = G.nowa_gra("gideon", D0, 2), G.nowa_gra("gideon", D0, 2)
    G.rozlicz(a, fakty({0: (300, 120)}, 0), 1)
    G.rozlicz(a, fakty({0: (300, 120), 1: (400, 160)}, 1), 1)
    G.rozlicz(b, fakty({0: (300, 120), 1: (400, 160)}, 1), 1)
    for k in ("en", "zetony", "kamp", "zad"):
        assert a[k] == b[k], k
    assert abs(a["monety"] - b["monety"]) < 30  # łup zależy od kroku, na którym była drużyna
    assert b["zad"][dz(0)] == ["rozgrzewka", "cel"]


def test_seria_i_cel():
    k = {dz(i): 30 for i in range(7)}
    assert G.seria(k, D0, dz(7)) == {"ile": 7, "zapas": 2, "rekord": 7, "pocz": D0}
    assert G.seria(k, D0, dz(9))["ile"] == 7 and G.seria(k, D0, dz(10))["ile"] == 0
    assert G.cel_dnia({}, D0) == 40 and G.cel_dnia({dz(i): 200 for i in range(5)}, dz(5)) == 140
    assert G.mnoznik({dz(i): 60 for i in range(5)}, dz(5)) > G.mnoznik({dz(i): 200 for i in range(5)}, dz(5))
    s, h = G.nowa_gra("gideon", D0, 1), {}
    for i in range(8):
        h[i] = (100, 50)
        ev = G.rozlicz(s, fakty(h, i), 1)
        assert (any(r == "seria" for r, _ in ev)) == (i + 1 in (3, 7)), i


def test_walka():
    """Prognoza jest dokładna, a walka podjęta przez grę zawsze kończy się wygraną."""
    s = gracz(x=2000)
    for c in (7, 15, 31, 47, 63, 79, 95):
        s["kamp"] = c
        d, b = G.zespol(s)
        wr = G.wrog(c)
        p, w, n = walka.prognoza(d, b, wr), walka.nowa(wr), 0
        while True:
            n += 1
            k = walka.tyk(w, d, b, wr)[2]
            if k is not None:
                break
        assert (k, n) == (p["ok"], p["t"]), c
        assert walka.prognoza(d, b, G._patrol(s))["ok"], c
    sam = G.nowa_gra("gideon", D0, 1)
    for c in (0, 40, 79, 130):  # z demonami krainy radzi sobie nawet jedna najsłabsza osoba
        sam["kamp"] = c
        for i in POSTACIE:
            sam["postacie"] = {i: G._nowa_postac(D0)}
            sam["druzyna"] = [i]
            sam["wyl"] = c + len(i)
            assert walka.prognoza(*G.zespol(sam), G._patrol(sam))["ok"], (i, c)


def _bij(d: list, wr: dict, ile: int) -> tuple:
    w, zd, suma = walka.nowa(wr), [], 0.0
    for _ in range(ile):
        suma += walka.tyk(w, d, {"znawca": False, "ratunek": False, "odporn": 0}, wr, zd)[0]
    return w, zd, suma


def test_umiejetnosci():
    """Każda umiejętność, żywioł i przebudzenie naprawdę coś zmienia."""
    wr = {"c": 7, "hp": 10**9, "sl": 1.0, "typ": "U", "pow": [], "szef": True, "formy": []}
    s = gracz(ile=24)
    for i, p in POSTACIE.items():
        d = [z for z in G.zespol(s, [i, "gideon" if i != "gideon" else "mila"])[0]]
        w, zd, suma = _bij(d, wr, 60)
        d2 = [{**d[0], "co": 999}, d[1]]
        w2, _, suma2 = _bij(d2, wr, 60)
        assert suma > suma2 * 1.02 or w["st"] > w2["st"] + 1, i
        assert any(x[0] == "um" and x[1] == i for x in zd)
    # druga forma zostawia ślad żywiołu
    for i in ("bram", "hyoran", "finn", "zephra", "lirael", "sable"):
        a = G.zespol(s, [i, "greta", "pik"])[0]
        b = [{**a[0], "f": 2}, *a[1:]]
        (w, _, x), (v, _, y) = _bij(a, wr, 240), _bij(b, wr, 240)
        assert y > x * 1.005 or v["st"] > w["st"] + 1, i
    # dwa różne żywioły dają reakcję, a dwa takie same nie
    naz = {x[2] for x in _bij(G.zespol(s, ["bram", "hyoran"])[0], wr, 80)[1] if x[0] == "reakcja"}
    assert naz == {"Gejzer"} and not any(x[0] == "reakcja" for x in _bij(G.zespol(s, ["bram", "pik"])[0], wr, 80)[1])
    assert len(walka.reakcje(G.zespol(s, ["bram", "hyoran", "finn", "mila"])[0])) == 6
    # przebudzenie: od drugiego awansu, raz na walkę, po kolei i mocniej po piątym
    def prz(aw):
        d = [{**z, "aw": aw} for z in G.zespol(s, ["bram", "seren"])[0]]
        return _bij(d, wr, 99)

    w0, z0, x0 = prz(1)
    w2, z2, x2 = prz(2)
    w5, z5, x5 = prz(5)
    assert [x[1] for x in z2 if x[0] == "przeb"] == ["bram", "seren"] and not any(x[0] == "przeb" for x in z0) and x0 < x2 < x5


def test_bossowie():
    """Boss zmienia formę po każdej części życia, uderza przy tym popisowym ciosem, a wieść trafia na pasek."""
    s = gracz(60, 24, 99999)
    G.uloz_druzyne(s)
    d, b = G.zespol(s)
    d = [{**x, "zy": "mrok", "aw": 0} for x in d if x["um"] not in ("lecz", "tarcza", "spowolnij", "brama", "kopia")]
    b = {**b, "odporn": 0, "ratunek": False}
    for c, n in ((7, 1), (79, 2)):
        wr = {**G.wrog(c), "pow": [], "sl": 0.1}
        bez, z = walka.nowa(wr), walka.nowa(wr)
        while walka.tyk(z, d, b, wr)[2] is None:
            pass
        while walka.tyk(bez, d, b, {**wr, "formy": []})[2] is None:
            pass
        assert len(wr["formy"]) == n and z["faza"] <= n and bez["faza"] == 0 and abs(bez["st"] - z["st"] - z["faza"] * walka.CIOS) < 0.01, (c, z, bez)
    s = gracz(8, 20, 3000)
    s["kamp"] = 7
    G.uloz_druzyne(s)
    ev = []
    G._energia(s, 200, D0, ev)
    assert ("faza", "Echon Rozszalały: Tysiąc Korzeni!") in ev and s["kamp"] == 8


def test_partie():
    """Każda skończona talia to krok naprzód, a za silny boss słabnie, aż da się go pokonać."""
    s = G.nowa_gra("zephra", D0, 3)
    dni = {0: (60, 25)}
    ev = G.rozlicz(s, fakty(dni, 0, czysto=False, plan=False, czesci=[("a", "Dna moczanowa")]), 1)
    assert s["kamp"] == 1 and any(r == "krok" and x.startswith("Dna moczanowa") for r, x in ev) and sum(r == "droga" for r, _ in ev) == 1
    assert not any(r == "krok" for r, _ in G.rozlicz(s, fakty(dni, 0, czysto=False, plan=False, czesci=[("a", "Dna moczanowa")]), 1))
    G.rozlicz(s, fakty(dni, 0, czysto=True, plan=True, czesci=[("a", "Dna moczanowa"), ("b", "Lipidy")]), 1)
    assert s["kamp"] == 3 and s["cz"][D0] == ["a", "b", f"p:{D0}"]
    # następny dzień tylko na telefonie: liczy się cel dnia, a talia przeniesiona w planerze nie liczy się drugi raz
    dni[1] = (200, 90)
    dni[2] = (0, 0)
    G.rozlicz(s, fakty(dni, 2, czysto=False, plan=False, czesci=[("a", "Dna moczanowa")]), 1)
    assert s["kamp"] == 4, s["cz"]
    # bez planera partiami są powtórki i cel dnia
    b = G.nowa_gra("gideon", D0, 3)
    G.rozlicz(b, fakty({0: (100, 45)}, 0, czysto=True), 1)
    assert b["kamp"] == 2
    # przed bossem: bez siły nie ma walki, ale każda talia go osłabia i w końcu pada
    s["kamp"], s["walka"] = 79, None
    s["tyg"] = {}
    hp = G.boss(s)["hp"]
    n = 0
    while s["kamp"] == 79:
        n += 1
        G.krok(s, "Talia", [])
        G._energia(s, 150, D0, [])
        assert n < 60
    assert n > 3 and s["kamp"] == 80 and s["os"] == 0 and hp > G.wrog(79, 3)["hp"]


OBCE = re.compile(r"pacjent|oddzia[łl]|dyżur|szpital|chorob|lekarz|recept|stażyst|fartuch|konsyli|obchod|obchód|przypad(?:ek|ki|ków|ku)\b|powikłan|preparat|skrypt|notatk|żeton|kapsuł|automat|stetoskop|innych światów|None", re.I)


def test_fabula():
    """Każda scena się składa, każdy mówiący ma portret, a w całej grze nie ma już szpitala."""
    import widok_gry as W

    s = gracz(40, 24, 99999)
    s["kamp"] = ILE
    assert G.sceny(s) == len(SCENY) and G.sceny({"kamp": 0}) == 2
    h = "".join(W.strona(s, fakty({0: (0, 0)}, 0), {"scena": n}) for n in range(len(SCENY)))
    assert h.count('class="kwe') == sum(len(x["kwestie"]) for x in SCENY)
    G.rozlicz(s, fakty({0: (900, 300)}, 0), 1)
    strony = [W.start()] + [W.strona(x, fakty({0: (100, 40)}, 0), {"strona": k}) for x in (s, G.nowa_gra("zephra", D0, 1)) for k, _ in W.STRONY] + [W.panel_talii(s, fakty({0: (100, 40)}, 0))]
    dane = [json.dumps([p["kw"], p["at"], p["formy"], p["hist"]], ensure_ascii=False) for p in POSTACIE.values()] + [json.dumps([walka.UMIEJETNOSCI, walka.TALENTY, [x[:2] for x in G.ODZNAKI.values()], [x[0] for x in G.ZLECENIA.values()], list(EKIPY), OTCHLAN], ensure_ascii=False)]
    for x in (h, *strony, *dane):
        t = re.sub(r"<style>.*?</style>|<[^>]+>", " ", x, flags=re.S) + " ".join(re.findall(r'title="([^"]*)"', x))
        assert not OBCE.search(t), OBCE.search(t)


def test_mocniejsza_druzyna():
    """Poziom, awans, gwiazdki, umiejętność, sprzęt i ekipa naprawdę coś dają."""
    s = gracz(x=0)
    s["druzyna"] = ["kael", "ishara", "orwen", "gideon"]
    m = G.moc(s)
    w = s["postacie"]["kael"]
    for k, v in (("x", 4000), ("a", 1), ("g", 2), ("u", 4)):
        w[k] = v
        assert (n := G.moc(s)) > m, k
        m = n
    G.zaloz_najlepsze(s)
    assert G.moc(s) > m
    assert G.premie(["kael", "seren", "hyoran"])["atak"] == 20 and G.premie(["kael", "seren"])["atak"] == 10
    s["kamp"] = 30
    p = G.prognoza(s)
    G.uloz_druzyne(s)
    q = G.prognoza(s)
    assert (q["ok"], q["st"] if q["ok"] else -q["hp"]) >= (p["ok"], p["st"] if p["ok"] else -p["hp"])


def test_losy():
    s = G.nowa_gra("zephra", D0, 9)
    s["zetony"] = 10000
    od, naj, n, leg, tyg = [0, 0], [0, 0], 0, 0, []
    for i in range(600):
        gw = G.brama_tygodnia(s, D0)[1]
        k, _ = G.losuj(s, "tydzien", 10, D0)
        for x in k:
            n += 1
            od = [0 if x["r"] >= 1 else od[0] + 1, 0 if x["r"] == 2 else od[1] + 1]
            naj = [max(a, b) for a, b in zip(naj, od)]
            leg += x["r"] == 2
            if x["r"] == 2:
                tyg.append(x["id"] == gw)
            assert x["id"] in POSTACIE and POSTACIE[x["id"]]["r"] == x["r"]
    assert naj[0] < 10 and naj[1] < 60 and 0.018 < leg / n < 0.04, (naj, leg / n)
    assert not any(not a and not b for a, b in zip(tyg, tyg[1:])) and sum(tyg) / len(tyg) > 0.6
    assert s["zetony"] >= 10000 - 600 * G.DZIESIEC and len(s["postacie"]) == 24
    # darmowy los raz dziennie, a to samo ziarno daje te same kapsuły
    a, b = G.nowa_gra("gideon", D0, 4), G.nowa_gra("gideon", D0, 4)
    assert G.losuj(a, "staly", 1, D0)[0] == G.losuj(b, "staly", 1, D0)[0] and a["zetony"] == 10
    G.losuj(a, "staly", 1, D0)
    assert a["zetony"] == 9 and G.darmowy(a, dz(1))
    a["zetony"] = 0
    nie(lambda: G.losuj(a, "staly", 1, D0))
    nie(lambda: G.losuj(a, "sprzet", 1, D0))  # jeszcze zamknięty


def test_zyczenia_i_wymiana():
    s = gracz(ile=9)
    G.zyczenie(s, "dorn")
    G.zyczenie(s, "ruo")
    assert s["gacha"]["zycz"] == ["ruo"]
    nie(lambda: G.zyczenie(s, "pik"))
    for i in ("seren", "bram", "corvin"):
        G.zyczenie(s, i)
    assert s["gacha"]["zycz"] == ["ruo", "bram", "corvin"]
    G.zyczenie(s, "corvin")
    assert "corvin" not in s["gacha"]["zycz"]
    ma = s["odlamki"]
    G.wymien(s, "seren", D0)
    assert "seren" in s["postacie"] and s["odlamki"] == ma - G.WYMIANA[1]
    G.wymien(s, "seren", D0)
    assert s["postacie"]["seren"]["g"] == 1
    s["odlamki"] = 0
    nie(lambda: G.wymien(s, "corvin", D0))


def test_rozwoj():
    s = gracz(x=0)
    s["druzyna"] = ["kael", "ishara"]
    w = s["postacie"]["kael"]
    nie(lambda: G.awansuj(s, "kael"))
    w["x"] = G.prog_postaci(10)
    assert G.moze_awans(s, "kael")
    G.awansuj(s, "kael")
    o = G.opis(s, "kael")
    assert w["a"] == 1 and o["nazwa"] == "Kael, Przebudzone Ostrze" and o["atak"] == "Cięcie krwawej kwadry" and o["maks"] == 20
    nie(lambda: G.awansuj(s, "kael"))
    for _ in range(G.max_um(1) - 1):
        G.ulepsz_um(s, "kael")
    nie(lambda: G.ulepsz_um(s, "kael"))
    moc = []
    for a in range(len(G.AWANSE) + 1):  # każdy awans widać w sile, a formy przychodzą po 1. i 3.
        w["a"] = a
        moc.append(G.moc_postaci(s, "kael"))
        assert G.opis(s, "kael")["forma"] == (0, 1, 1, 2, 2, 2)[a] and G.opis_um(s, "kael")
    assert all(b > a * 1.05 for a, b in zip(moc, moc[1:])), moc
    assert G.najwyzszy(5) == G.MAX_POZIOM and len(G.CO_DAJE_AWANS) == len(G.AWANSE)
    w["a"] = 1
    k = copy.deepcopy(s)
    G.rozwin_druzyne(s, na_sucho=True)
    assert s == k
    assert G.rozwin_druzyne(s) and s["notatki"] == 0 and all(v >= 0 for v in (s["monety"], s["skrypty"], *s["prep"].values()))
    # bez awansu doświadczenie nie przepada, tylko zamienia się w zwoje
    z = G.nowa_gra("gideon", D0, 1)
    z["postacie"]["gideon"]["x"] = G.prog_postaci(10)
    G._energia(z, 2 * G.NOTATKA_XP, D0, [])
    assert z["notatki"] >= 3 and z["postacie"]["gideon"]["x"] == G.prog_postaci(10)


def test_sprzet():
    s = gracz()
    a, b = s["druzyna"][0], "ishara"
    i = next(j for j, x in s["sprzet"].items() if x["m"] == "a")
    G.zaloz(s, i, a)
    G.zaloz(s, i, b)
    assert "a" not in s["postacie"][a]["sp"] and G.zalozone(s) == {i: b}
    G.ulepsz_sprzet(s, i)
    assert s["sprzet"][i]["l"] == 1
    ile = len(s["sprzet"])
    G.rozloz_slabe(s)
    assert len(s["sprzet"]) < ile and i in s["sprzet"]
    for _ in range(20):
        G.losuj(s, "sprzet", 10, D0)
        s["monety"] = 5000
    assert len(s["sprzet"]) <= G.MAGAZYN and i in s["sprzet"]
    zestaw = {m: str(n) for n, m in enumerate("abc", 900)}
    for m, j in zestaw.items():
        s["sprzet"][j] = {"m": m, "z": "chir", "r": 0, "l": 0, "p": ["lecz", 2]}
    assert G.premie_sprzetu(s, zestaw)["atak"] == 6 + 20
    z = G.nowa_gra("gideon", D0, 1)
    nie(lambda: G.zaloz_najlepsze(z))


def test_dyzury():
    s = gracz(12)
    assert len(G.oferty(s, D0)) == G.OFERT and G.mozna_obsadzic(s, D0)
    G.obsadz(s, D0)
    assert len(s["dyz"]) == 3 and not G.mozna_obsadzic(s, D0)
    nie(lambda: G.obsadz(s, D0))
    zaj = G.na_zleceniu(s)
    assert len(zaj) == 6 and not zaj & set(s["druzyna"])
    nie(lambda: G.ustaw_druzyne(s, next(iter(zaj)), 0))
    G._energia(s, 600, D0, [])
    assert not s["dyz"] and s["licz"]["dyzury"] == 3
    nie(lambda: G.obsadz(G.nowa_gra("gideon", D0, 1), D0))


def test_konsylium():
    s = gracz(20, 24, 20000)
    G.uloz_druzyne(s)
    ev = G.rozlicz(s, fakty({0: (3000, 900)}, 0), 1)
    t = s["tyg"][G.tydzien(D0)]
    assert t["e"] >= 3 and sum(r == "konsylium" for r, _ in ev) == t["e"] and t["o"] < G.prog_arcydemona(t["e"])


def test_widok():
    """Każda zakładka składa się dla pustej, średniej i pełnej gry, a przyciski wysyłają znane polecenia."""
    import widok_gry as W

    okno = open(os.path.join(TU, "stetoskop_planer", "okno_gry.py"), encoding="utf-8").read()
    for s in (G.nowa_gra("zephra", D0, 1), gracz(4, 7, 200), gracz(), gracz(40, 24, 99999)):
        f = fakty({0: (100, 40)}, 0)
        G.rozlicz(s, f, 1)
        kaps = G.losuj(s, "staly", 1, D0)[0] + (G.losuj(s, "sprzet", 10, D0)[0] if G.otwarte(s, "sprzet") else [])
        for k, _ in W.STRONY:
            for w in ({}, {"kaps": kaps, "ot": {0}, "przy": ["x"], "pid": "dorn"}, {"pid": s["druzyna"][0], "rzecz": next(iter(s["sprzet"]), None), "filtr": "C"}):
                h = W.strona(s, f, {"strona": k, **w})
                assert h.count("<div") == h.count("</div>") and h.count("<span") == h.count("</span>") and "None" not in h, k
                for a in re.findall(r'data-[az]="([^":]+)', h):
                    assert f'"{a}"' in okno, (k, a)
        assert W.panel_talii(s, f)


def test_anki():
    from anki.collection import Collection

    kat = tempfile.mkdtemp()
    col = Collection(os.path.join(kat, "a.anki2"))
    nt = col.models.by_name("Basic")
    for i in range(4):
        n = col.new_note(nt)
        n["Front"] = str(i)
        col.add_note(n, 1)
    dzis = G.dzis_anki(col)
    s = G.nowa_gra("zephra", dzis, 1)
    for ocena in (1, 3):
        k = col.sched.getCard()
        k.timer_started = time.time() - 5
        col.sched.answerCard(k, ocena)
    k = col.sched.getCard()
    k.start_timer()
    col.sched.answerCard(k, 3)  # za szybko
    f = G.fakty(col, s)
    assert f["dni"][dzis]["k"] == 2 and f["dni"][dzis]["p"] == 2 * G.PKT_NOWA, f  # „Znowu” i „Dobre” tyle samo
    G.rozlicz(s, f)
    G.zapisz(col, s)
    assert col.undo_status().undo  # zapis gry nie psuje „Cofnij” w Anki
    col.undo()
    assert G.wczytaj(col) == json.loads(json.dumps(s))
    # granica doby o 4:00, pierwszy dzień gry i wpisy bez oceny
    t0 = int(time.mktime(date.fromisoformat(dzis).timetuple()))
    s["start"] = (date.fromisoformat(dzis) - timedelta(days=3)).isoformat()
    wczoraj = (date.fromisoformat(dzis) - timedelta(days=1)).isoformat()
    for i, (sek, cid, ease, typ) in enumerate([(3 * 3600, 11, 3, 1), (-3600, 12, 1, 1), (-3500, 12, 3, 2), (-3400, 12, 3, 2), (-3300, 12, 3, 2), (-3200, 13, 0, 4), (-9 * 86400, 14, 3, 1)]):
        col.db.execute("insert into revlog values (?,?,-1,?,1,1,2500,3000,?)", (t0 + sek) * 1000 + i, cid, ease, typ)
    f = G.fakty(col, s)
    assert f["dni"][wczoraj] == {"p": 2 + 2 + G.MAX_DODATKOWYCH, "k": 2, "pow": 2}, f
    assert len(f["dni"]) == 2 and len(f["karty"]) == 3
    # telefon ze starszą kopią konfiguracji cofa stan w kolekcji, ale nie na komputerze
    stary = G.zapisz(col, s)
    s["monety"] = 777
    kopia = G.zapisz(col, s)
    col.set_config(G.KLUCZ, stary)
    assert G.wczytaj(col)["monety"] != 777 and G.wczytaj(col, kopia)["monety"] == 777
    G.skasuj(col, kopia)
    assert G.wczytaj(col) is None and G.wczytaj(col, kopia) is None
    s = G.zacznij(col, "gideon", kopia)
    G.zapisz(col, s)
    assert G.wczytaj(col, kopia)["druzyna"] == ["gideon"]
    # dawne gry zostają nietknięte i nikt ich nie czyta
    col.remove_config(G.KLUCZ)
    for k, v in (("stetoskop:gra", 1), ("stetoskop:gra2", 2)):
        col.set_config(k, {"v": v, "rev": 50, "postacie": {"kael": {}}})
    assert G.wczytaj(col) is None
    n = G.zacznij(col, "azrel")
    G.zapisz(col, n)
    assert G.wczytaj(col)["rev"] == 1 and list(G.wczytaj(col)["postacie"]) == ["azrel"] and col.get_config("stetoskop:gra2")["rev"] == 50
    col.close()


def symulacja(dni: int = 90, kart: int = 230, ziarno: int = 1, druk: bool = False, talii: int = 2) -> dict:
    """Gracz, który codziennie losuje i używa przycisków „ułóż”, „rozwiń”, „załóż najlepsze” i „obsadź”. Ma codziennie powtórki i `talii` talii z planera."""
    r = random.Random(ziarno)
    s = G.nowa_gra("zephra", D0, ziarno)
    h = {-i: (round(kart * 2.2), kart) for i in range(1, 15)}
    slad = []
    for i in range(dni):
        d = date.fromisoformat(dz(i))
        k = 0 if r.random() < 0.04 else round(kart * r.uniform(0.6, 1.3) * (0.5 if d.weekday() == 6 else 1))
        t, cz = dz(i), []
        czesci = [(f"{i}-{n}", f"Talia {n + 1}") for n in range(talii) if k and d.weekday() < 6 and r.random() < 0.9]
        ile = len(czesci) + 1
        czysto = r.random() < 0.85
        for n in range(ile):  # dzień składa się z partii, a po każdej fabuła idzie dalej
            h[i] = (round(k * 2.6 * (n + 1) / ile), round(k * (n + 1) / ile))
            cz = czesci[: n + 1]
            G.rozlicz(s, fakty(h, i, czysto=czysto and n == ile - 1, plan=len(czesci) == talii and n == ile - 1, czesci=cz), 1)
        G.losuj(s, "staly", 1, t)
        while s["zetony"] >= G.DZIESIEC:
            G.losuj(s, "tydzien", 10, t)
        brak = sorted((x for x in POSTACIE if x not in s["postacie"]), key=lambda x: (-POSTACIE[x]["r"], x))
        if brak and s["odlamki"] >= G.WYMIANA[POSTACIE[brak[0]]["r"]]:
            G.wymien(s, brak[0], t)
        if G.otwarte(s, "sprzet"):
            if s["monety"] > 1500 + 20 * i:
                G.losuj(s, "sprzet", 10, t)
            G.zaloz_najlepsze(s)
        if i < 7 or i % 2 == 0:
            G.uloz_druzyne(s)
        G.rozwin_druzyne(s)
        if G.mozna_obsadzic(s, t):
            G.obsadz(s, t)
        slad.append((len(s["postacie"]), s["kamp"], s["os"]))
        if druk and i + 1 in (1, 2, 3, 5, 7, 10, 14, 21, 30, 45, 60, 90, 120, 180):
            n = [sum(POSTACIE[x]["r"] == q for x in s["postacie"]) for q in range(3)]
            dr = " ".join(f"{G.poziom_postaci(s['postacie'][x])}/{s['postacie'][x]['a']}" for x in s["druzyna"])
            print(f"dzień {i + 1:3}: poziom {G.staz(s):2}, postaci {len(s['postacie']):2} {n}, krok {s['kamp']:3} (osł. {s['os']}), walki {s['wyl']:4}, moc {G.moc(s):5}, drużyna {dr}, przyzw. {s['licz']['losy']:4}, monety {s['monety']:5}, reak. {s['licz']['reakcje']:5} przeb. {s['licz']['przeb']:3}, {len(json.dumps(s)) // 1024} KB")
    return {"s": s, "slad": slad}


def test_tempo():
    w = symulacja(45)
    p, k, _ = zip(*w["slad"])
    assert p[0] >= 4 and 10 <= p[13] <= 21 and 16 <= p[44] and k[0] >= 2 and k[6] >= 10 and 25 <= k[13] <= 45 and 70 <= k[44] <= 130, (p[0], p[13], p[44], k[6], k[13], k[44])
    assert len(json.dumps(w["s"])) < 40000


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_") and callable(f) and (len(sys.argv) < 2 or sys.argv[1] in ("tempo", n)):
            print(n)
            f()
    if "tempo" in sys.argv:
        for kart in (60, 230, 400):
            print(f"\n{kart} kart dziennie")
            symulacja(120, kart, 1, True)
    print("OK")
