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
from postacie import DAWNE, EKIPY, POSTACIE, ROLE, STARTERY, TYPY  # noqa: E402
from krainy import BOSSY, ILE, KLATWY, KRAINY, SCENY, starcie  # noqa: E402

D0 = "2027-01-01"


def dz(i: int) -> str:
    return (date.fromisoformat(D0) + timedelta(days=i)).isoformat()


def fakty(dni: dict, dzis: int, **kw) -> dict:
    """dni: {numer dnia: (punkty, karty)}"""
    w = {dz(i): {"p": p, "k": k, "pow": k} for i, (p, k) in dni.items()}
    return {"dzis": dz(dzis), "dni": {d: x for d, x in w.items() if d >= dz(dzis - G.OKNO_DNI)}, "karty": {d: x["k"] for d, x in w.items()}, "czysto": kw.get("czysto"), "plan": kw.get("plan")}


def gracz(poziom: int = 12, ile: int = 30, x: int = 5000) -> dict:
    """Gra w toku: staż, postacie, zapasy i trochę sprzętu."""
    s = G.nowa_gra("hinata", D0, 5)
    s["en"] = G.prog_gracza(poziom)
    for i in list(POSTACIE)[:ile]:
        s["postacie"].setdefault(i, {**G._nowa_postac(D0), "x": x})
    s.update(monety=50000, zetony=100, odlamki=1000, notatki=20, skrypty=50, prep={"U": 60, "S": 60, "C": 60}, kamp=20, wyl=40)
    r = random.Random(3)
    for n in range(24):
        G._nowy_sprzet(s, r, n % 3)
    return s


def dawny() -> dict:
    """Zapis, jaki zostawiała wersja 1.10."""
    p = {"itachi": {"x": 5000, "e": 2, "d": D0}, "geralt": {"x": 90, "e": 0, "d": D0, "z": 1}, "aomine": {"x": 300, "e": 1, "d": D0}, "iruka": {"x": 20, "e": 0, "d": D0}}
    return {
        "v": 1, "rev": 7, "ziarno": 11, "start": D0, "pkt": 2600, "roz": {D0: [500, 200]}, "monety": 300, "bilety": 5, "cukierki": 3, "termofory": 2, "postacie": p, "druzyna": ["aomine", "itachi"],
        "jajka": [{"n": 1, "r": "zwykle", "k": "gry", "p": 10, "c": 90}, {"n": 2, "r": "rzadkie", "k": None, "p": 0, "c": 200}], "cele": {D0: 80}, "zad": {D0: ["rozgrzewka", "cel"]}, "seria": [4, 1, 4], "sn": [D0 + ":3"],
        "licz": {"karty": 900, "czysto": 2, "plan": 3, "cele": 4}, "wyp": {"lampy": 2}, "slady": 65, "zetony": 9, "gacha": {"wybor": 1}, "log": [],
    }  # fmt: skip


def nie(fn) -> None:
    try:
        fn()
    except G.NieMozna:
        return
    raise AssertionError("powinno odmówić")


def test_dane():
    assert len(POSTACIE) == 60 and sorted({p["r"] for p in POSTACIE.values()}) == [0, 1, 2]
    for p in POSTACIE.values():
        assert p["typ"] in TYPY and p["rola"] in ROLE and p["um"] in walka.UMIEJETNOSCI and 2 <= len(p["formy"]) <= 3 and p["kw"] and p["un"], p["id"]
        assert (p["tal"] in walka.TALENTY) == (p["r"] == 2), p["id"]
    assert all(i in POSTACIE for e in EKIPY.values() for i in e[3]) and {i for e in EKIPY.values() for i in e[3]} == set(POSTACIE)
    assert len(DAWNE) == 299 and set(STARTERY) <= set(POSTACIE)
    assert all(typ in TYPY and rys for o in KRAINY for _, typ, rys in o[2]) and all(x in KLATWY for o in KRAINY for x in o[1])
    assert starcie(ILE)["runda"] == 1 and starcie(7)["szef"]
    assert all(len(f) == len(c) >= 1 for f, c in BOSSY) and [x["od"] for x in SCENY] == sorted(x["od"] for x in SCENY)
    for n in range(1, 60):
        assert G.poziom_gracza(G.prog_gracza(n)) == n and G.poziom_gracza(G.prog_gracza(n + 1) - 1) == n


def test_figurki():
    import figurki as F

    for i, p in POSTACIE.items():
        for n in range(len(p["formy"])):
            g = F.siatka(i, n)
            assert len({len(w) for w in g}) == 1 and F.png(g)[:4] == b"\x89PNG"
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
    a["kamp"] = b["kamp"] = 2
    G.rozlicz(a, fakty({0: (900, 300)}, 0), 1)
    for p in (1, 7, 90, 91, 400, 655, 900):
        G.rozlicz(b, fakty({0: (p, p // 3)}, 0), 1)
    for k in ("postacie", "kamp", "wyl", "walka", "en", "tyg", "prep", "notatki", "akt", "monety", "zetony"):
        assert a[k] == b[k], k


def test_dwa_razy():
    s = gracz()
    f = fakty({0: (600, 240)}, 0, czysto=True, plan=True)
    assert G.rozlicz(s, f, 1)
    k = copy.deepcopy(s)
    assert G.rozlicz(s, f, 2) == [] and s == k
    G.rozlicz(s, fakty({0: (500, 200)}, 0), 2)  # cofnięta odpowiedź niczego nie zabiera
    assert s["en"] == k["en"] and s["monety"] == k["monety"]


def test_telefon():
    """Dzień z telefonu doliczony później daje to samo co na bieżąco: energię, rozgrzewkę i cel dnia."""
    a, b = G.nowa_gra("grace", D0, 2), G.nowa_gra("grace", D0, 2)
    G.rozlicz(a, fakty({0: (300, 120)}, 0), 1)
    G.rozlicz(a, fakty({0: (300, 120), 1: (400, 160)}, 1), 1)
    G.rozlicz(b, fakty({0: (300, 120), 1: (400, 160)}, 1), 1)
    for k in ("en", "zetony", "monety", "kamp", "zad", "odlamki"):
        assert a[k] == b[k], k
    assert b["zad"][dz(0)] == ["rozgrzewka", "cel"]


def test_seria_i_cel():
    k = {dz(i): 30 for i in range(7)}
    assert G.seria(k, D0, dz(7)) == {"ile": 7, "zapas": 2, "rekord": 7, "pocz": D0}
    assert G.seria(k, D0, dz(9))["ile"] == 7 and G.seria(k, D0, dz(10))["ile"] == 0
    assert G.cel_dnia({}, D0) == 40 and G.cel_dnia({dz(i): 200 for i in range(5)}, dz(5)) == 140
    assert G.mnoznik({dz(i): 60 for i in range(5)}, dz(5)) > G.mnoznik({dz(i): 200 for i in range(5)}, dz(5))
    s, h = G.nowa_gra("grace", D0, 1), {}
    for i in range(8):
        h[i] = (100, 50)
        ev = G.rozlicz(s, fakty(h, i), 1)
        assert (any(r == "seria" for r, _ in ev)) == (i + 1 in (3, 7)), i


def test_walka():
    """Prognoza jest dokładna, a walka podjęta przez grę zawsze kończy się wygraną."""
    s = gracz(x=2000)
    for c in (0, 7, 15, 31, 47, 63, 79, 95):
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
        ob = G._patrol(s)
        assert walka.prognoza(d, b, ob)["ok"], c
    sam = G.nowa_gra("grace", D0, 1)
    for i in POSTACIE:  # patrol udaje się nawet jednej najsłabszej osobie
        sam["postacie"] = {i: G._nowa_postac(D0)}
        sam["druzyna"] = [i]
        for w_ in range(6):
            sam["wyl"] = w_
            assert walka.prognoza(*G.zespol(sam), G._patrol(sam))["ok"], i


def test_bossowie():
    """Boss zmienia formę po każdej części życia, uderza przy tym popisowym ciosem, a wieść trafia na pasek."""
    s = gracz(60, 60, 99999)
    G.uloz_druzyne(s)
    d, b = G.zespol(s)
    for c, n in ((7, 1), (79, 2)):
        wr = {**G.wrog(c), "pow": [], "sl": 0.1}
        bez, z = walka.nowa(wr), walka.nowa(wr)
        b = {**b, "odporn": 0, "ratunek": False}
        d = [x for x in d if x["um"] not in ("lecz", "tarcza", "spowolnij")]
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
    assert ("faza", "Echon Rozszalały: Tysiąc Korzeni!") in ev and s["kamp"] > 7


def test_swiat_z_2_0():
    """Zapis z wersji 2.0 (świat szpitala) zachowuje cały postęp, a nazwy i rysunki dostaje nowe."""
    s = gracz()
    G.rozlicz(s, fakty({0: (900, 300)}, 0), 1)
    stary = copy.deepcopy(s)
    for k in ("swiat", "scena"):
        del stary[k]
    wr = G.wrog(stary["kamp"])
    stary["walka"] = {**walka.nowa(wr), "hp": 50.0, "wr": {k: v for k, v in {**wr, "nazwa": "Zawał serca", "oddzial": "Kardiologia", "rys": "serce"}.items() if k not in ("formy", "ciosy")}}
    del stary["walka"]["faza"]
    stary["tyg"][G.tydzien(D0)].update(nazwa="Sepsa", rys="ziarniak")
    stary["log"] = [[1, "Grypa: pacjent zdrowy"]]
    n = G.uzupelnij(copy.deepcopy(stary))
    for k in ("postacie", "druzyna", "sprzet", "kamp", "wyl", "monety", "zetony", "odlamki", "notatki", "skrypty", "prep", "odzn", "licz", "en", "roz", "gacha", "dyz"):
        assert n[k] == stary[k], k
    assert n["walka"]["hp"] == 50.0 and n["walka"]["wr"]["nazwa"] == starcie(n["kamp"])["nazwa"] and n["tyg"][G.tydzien(D0)]["o"] == stary["tyg"][G.tydzien(D0)]["o"]
    assert n["scena"] == 0 and G.sceny(n) > 1 and len(n["nowosci"]) == 1
    tekst = json.dumps(n, ensure_ascii=False)
    assert not any(x in tekst for x in ("Zawał", "Kardiologia", "Sepsa", "ziarniak", "pacjent zdrowy"))
    G.rozlicz(n, fakty({0: (1800, 600)}, 0), 2)
    assert n["kamp"] >= stary["kamp"] and G.uzupelnij(copy.deepcopy(n)) == n


SZPITAL = re.compile(r"pacjent|oddzia[łl]|dyżur|szpital|chorob|lekarz|recept|stażyst|fartuch|konsyli|obchod|obchód|przypad(?:ek|ki|ków|ku)\b|powikłan|preparat|skrypt|notatk|żeton|kapsuł|automat|stetoskop", re.I)


def test_fabula():
    """Każda scena się składa, każdy mówiący ma portret, a w całej grze nie ma już szpitala."""
    import widok_gry as W

    s = gracz(40, 60, 99999)
    s["kamp"] = ILE
    assert G.sceny(s) == len(SCENY) and G.sceny({"kamp": 0}) == 2
    h = "".join(W.strona(s, fakty({0: (0, 0)}, 0), {"scena": n}) for n in range(len(SCENY)))
    assert h.count('class="kwe') == sum(len(x["kwestie"]) for x in SCENY)
    G.rozlicz(s, fakty({0: (900, 300)}, 0), 1)
    strony = [W.start()] + [W.strona(x, fakty({0: (100, 40)}, 0), {"strona": k}) for x in (s, G.nowa_gra("hinata", D0, 1)) for k, _ in W.STRONY] + [W.panel_talii(s, fakty({0: (100, 40)}, 0))]
    dane = [json.dumps([p["kw"], p["un"], p["formy"]], ensure_ascii=False) for p in POSTACIE.values()] + [json.dumps([walka.UMIEJETNOSCI, walka.TALENTY, [x[:2] for x in G.ODZNAKI.values()], G.ZLECENIA and [x[0] for x in G.ZLECENIA.values()], list(EKIPY)], ensure_ascii=False)]
    for x in (h, *strony, *dane):
        t = re.sub(r"<style>.*?</style>|<[^>]+>", " ", x, flags=re.S) + " ".join(re.findall(r'title="([^"]*)"', x))
        assert not SZPITAL.search(t), SZPITAL.search(t)


def test_mocniejsza_druzyna():
    """Poziom, awans, gwiazdki, umiejętność, sprzęt i ekipa naprawdę coś dają."""
    s = gracz(x=0)
    s["druzyna"] = ["naruto", "itachi", "paul", "thorfinn"]
    m = G.moc(s)
    w = s["postacie"]["naruto"]
    for k, v in (("x", 4000), ("a", 1), ("g", 2), ("u", 4)):
        w[k] = v
        assert (n := G.moc(s)) > m, k
        m = n
    G.zaloz_najlepsze(s)
    assert G.moc(s) > m
    assert G.premie(["naruto", "sasuke", "kakashi"])["atak"] == 20 and G.premie(["naruto", "sasuke"])["atak"] == 10
    s["kamp"] = 30
    p = G.prognoza(s)
    G.uloz_druzyne(s)
    q = G.prognoza(s)
    assert (q["ok"], q["st"] if q["ok"] else -q["hp"]) >= (p["ok"], p["st"] if p["ok"] else -p["hp"])


def test_losy():
    s = G.nowa_gra("hinata", D0, 9)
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
    assert s["zetony"] >= 10000 - 600 * G.DZIESIEC and len(s["postacie"]) == 60
    # darmowy los raz dziennie, a to samo ziarno daje te same kapsuły
    a, b = G.nowa_gra("grace", D0, 4), G.nowa_gra("grace", D0, 4)
    assert G.losuj(a, "staly", 1, D0)[0] == G.losuj(b, "staly", 1, D0)[0] and a["zetony"] == 10
    G.losuj(a, "staly", 1, D0)
    assert a["zetony"] == 9 and G.darmowy(a, dz(1))
    a["zetony"] = 0
    nie(lambda: G.losuj(a, "staly", 1, D0))
    nie(lambda: G.losuj(a, "sprzet", 1, D0))  # jeszcze zamknięty


def test_zyczenia_i_wymiana():
    s = gracz(ile=14)
    G.zyczenie(s, "rocky")
    G.zyczenie(s, "aizen")
    assert s["gacha"]["zycz"] == ["aizen"]
    nie(lambda: G.zyczenie(s, "gru"))
    for i in ("ciri", "cloud", "joker"):
        G.zyczenie(s, i)
    assert s["gacha"]["zycz"] == ["aizen", "cloud", "joker"]
    G.zyczenie(s, "joker")
    assert "joker" not in s["gacha"]["zycz"]
    ma = s["odlamki"]
    G.wymien(s, "ciri", D0)
    assert "ciri" in s["postacie"] and s["odlamki"] == ma - G.WYMIANA[1]
    G.wymien(s, "ciri", D0)
    assert s["postacie"]["ciri"]["g"] == 1
    s["odlamki"] = 0
    nie(lambda: G.wymien(s, "joker", D0))


def test_rozwoj():
    s = gracz(x=0)
    s["druzyna"] = ["naruto", "itachi"]
    w = s["postacie"]["naruto"]
    nie(lambda: G.awansuj(s, "naruto"))
    w["x"] = G.prog_postaci(20)
    assert G.moze_awans(s, "naruto")
    G.awansuj(s, "naruto")
    assert w["a"] == 1 and G.opis(s, "naruto")["nazwa"] == "Uczeń Jiraiyi" and G.opis(s, "naruto")["maks"] == 30
    nie(lambda: G.awansuj(s, "naruto"))
    for _ in range(G.max_um(1) - 1):
        G.ulepsz_um(s, "naruto")
    nie(lambda: G.ulepsz_um(s, "naruto"))
    k = copy.deepcopy(s)
    G.rozwin_druzyne(s, na_sucho=True)
    assert s == k
    assert G.rozwin_druzyne(s) and s["notatki"] == 0 and all(v >= 0 for v in (s["monety"], s["skrypty"], *s["prep"].values()))
    # bez awansu doświadczenie nie przepada, tylko zamienia się w notatki
    z = G.nowa_gra("grace", D0, 1)
    z["postacie"]["grace"]["x"] = G.prog_postaci(20)
    G._energia(z, 2 * G.NOTATKA_XP, D0, [])
    assert z["notatki"] >= 3 and z["postacie"]["grace"]["x"] == G.prog_postaci(20)


def test_sprzet():
    s = gracz()
    a, b = s["druzyna"][0], "itachi"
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
    z = G.nowa_gra("grace", D0, 1)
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
    nie(lambda: G.obsadz(G.nowa_gra("grace", D0, 1), D0))


def test_konsylium():
    s = gracz(20, 60, 20000)
    G.uloz_druzyne(s)
    ev = G.rozlicz(s, fakty({0: (3000, 900)}, 0), 1)
    t = s["tyg"][G.tydzien(D0)]
    assert t["e"] >= 3 and sum(r == "konsylium" for r, _ in ev) == t["e"] and t["o"] < G.prog_arcydemona(t["e"])


def test_przeniesienie():
    st = dawny()
    k = copy.deepcopy(st)
    s = G.przenies(st, dz(1))
    assert st == k and set(s["postacie"]) == {"itachi", "geralt"} and s["druzyna"][0] == "itachi"
    assert s["postacie"]["itachi"]["g"] == 2 and G.poziom_postaci(s["postacie"]["itachi"]) == 20 and G.opis(s, "geralt")["zlota"]
    assert s["en"] == 2600 and s["zetony"] == 9 + 8 + 1 + (1 + 3) + 3 + 2 + 5 and s["monety"] == 300 + 150 + 300 + 80
    en = s["en"]
    G.rozlicz(s, fakty({0: (500, 200)}, 1), 1)  # dzień rozliczony w starej grze nie liczy się drugi raz
    assert s["en"] == en and all(isinstance(x, str) for x in s["nowosci"]) and len(s["nowosci"]) == 4
    st["postacie"] = {"iruka": {"x": 1, "e": 0, "d": D0}}
    st["druzyna"] = ["iruka"]
    assert list(G.przenies(st, dz(1))["postacie"]) == [STARTERY[0]]


def test_widok():
    """Każda zakładka składa się dla pustej, średniej i pełnej gry, a przyciski wysyłają znane polecenia."""
    import widok_gry as W

    okno = open(os.path.join(TU, "stetoskop_planer", "okno_gry.py"), encoding="utf-8").read()
    for s in (G.nowa_gra("hinata", D0, 1), G.przenies(dawny(), D0), gracz(4, 7, 200), gracz(), gracz(40, 60, 99999)):
        f = fakty({0: (100, 40)}, 0)
        G.rozlicz(s, f, 1)
        kaps = G.losuj(s, "staly", 1, D0)[0] + (G.losuj(s, "sprzet", 10, D0)[0] if G.otwarte(s, "sprzet") else [])
        for k, _ in W.STRONY:
            for w in ({}, {"kaps": kaps, "ot": {0}, "przy": ["x"], "pid": "geralt"}, {"pid": s["druzyna"][0], "rzecz": next(iter(s["sprzet"]), None), "filtr": "C"}):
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
    s = G.nowa_gra("hinata", dzis, 1)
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
    s = G.zacznij(col, "grace", kopia)
    G.zapisz(col, s)
    assert G.wczytaj(col, kopia)["druzyna"] == ["grace"]
    # zapis sprzed 2.0: przenosi się raz, a sam zostaje nietknięty
    col.remove_config(G.KLUCZ)
    assert G.wczytaj(col) is None
    st = dawny()
    st["start"] = (date.fromisoformat(dzis) - timedelta(days=5)).isoformat()
    col.set_config(G.STARY, st)
    n = G.wczytaj(col)
    assert n["v"] == 2 and "itachi" in n["postacie"] and n["zetony"] > st["zetony"]
    G.zapisz(col, n)
    n = G.wczytaj(col)
    G.rozlicz(n, G.fakty(col, n))
    G.zapisz(col, n)
    assert col.get_config(G.STARY) == st and G.wczytaj(col, None, st)["rev"] == 2
    col.set_config(G.STARY, {"v": 0, "rev": 9})  # dawna gra skasowana przez gracza nie wraca
    col.remove_config(G.KLUCZ)
    assert G.wczytaj(col) is None
    col.close()


def symulacja(dni: int = 90, kart: int = 230, ziarno: int = 1, druk: bool = False) -> dict:
    """Gracz, który codziennie losuje i używa przycisków „ułóż”, „rozwiń”, „załóż najlepsze” i „obsadź”."""
    r = random.Random(ziarno)
    s = G.nowa_gra("hinata", D0, ziarno)
    h = {-i: (round(kart * 2.2), kart) for i in range(1, 15)}
    slad = []
    for i in range(dni):
        d = date.fromisoformat(dz(i))
        k = 0 if r.random() < 0.04 else round(kart * r.uniform(0.6, 1.3) * (0.5 if d.weekday() == 6 else 1))
        h[i], t = (round(k * 2.6), k), dz(i)
        G.rozlicz(s, fakty(h, i, czysto=r.random() < 0.85, plan=r.random() < 0.75), 1)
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
        slad.append((len(s["postacie"]), s["kamp"]))
        if druk and i + 1 in (1, 2, 3, 7, 14, 21, 30, 45, 60, 90, 120, 180):
            n = [sum(POSTACIE[x]["r"] == q for x in s["postacie"]) for q in range(3)]
            print(f"dzień {i + 1:3}: poziom {G.staz(s):2}, postaci {len(s['postacie']):2} {n}, kampania {s['kamp']:3}, wygrane {s['wyl']:4}, moc {G.moc(s):5}, przyzwania {s['licz']['losy']:4}, monety {s['monety']:5}, stan {len(json.dumps(s)) // 1024} KB")
    return {"s": s, "slad": slad}


def test_tempo():
    w = symulacja(45)
    p, k = zip(*w["slad"])
    assert p[0] >= 5 and 25 <= p[13] <= 45 and 45 <= p[44] and k[6] >= 10 and 25 <= k[13] <= 60 and 70 <= k[44] <= 125, (p[0], p[13], p[44], k[6], k[13], k[44])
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
