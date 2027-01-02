"""Testy gry: pip install anki; python testy_gra.py. Z argumentem „tempo” pokazuje też symulację nagród dzień po dniu."""

import copy
import json
import os
import random
import sys
import tempfile
import time
from datetime import date, timedelta

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(TU, "stetoskop_planer"))
import gra as G  # noqa: E402
from postacie import KOLEKCJE, POSTACIE, STARTERY  # noqa: E402

D0 = "2027-01-01"


def dz(i: int) -> str:
    return (date.fromisoformat(D0) + timedelta(days=i)).isoformat()


def fakty(dni: dict, dzis: int, **kw) -> dict:
    """dni: {numer dnia: (punkty, karty)}"""
    w = {dz(i): {"p": p, "k": k, "pow": k} for i, (p, k) in dni.items()}
    return {"dzis": dz(dzis), "dni": {d: x for d, x in w.items() if d >= dz(dzis - G.OKNO_DNI)}, "karty": {d: x["k"] for d, x in w.items()}, "czysto": kw.get("czysto"), "plan": kw.get("plan")}


def test_dane():
    for k, (_, poz, lista) in KOLEKCJE.items():
        assert {r for _, r, *_ in lista} == {0, 1, 2, 3}, k  # jajko z kolekcji musi mieć z czego losować
        assert poz >= 1
    assert all(p["typ"] in "USC" and len(p["formy"]) in (2, 3) for p in POSTACIE.values())
    assert {POSTACIE[s]["typ"] for s in STARTERY} == set("USC")
    assert all(any(p == 1 for _, p, _ in [v]) for v in list(KOLEKCJE.values())[:1])


def test_poziomy():
    for n in range(1, 60):
        assert G.poziom_gracza(G.prog_gracza(n)) == n and (n == 1 or G.poziom_gracza(G.prog_gracza(n) - 1) == n - 1)
    for r in range(4):
        for n in range(2, G.MAX_POZIOM + 1):
            assert G.poziom_postaci(r, G.prog_postaci(r, n)) == n and G.poziom_postaci(r, G.prog_postaci(r, n) - 1) == n - 1


def test_porcje():
    """Ten sam wynik niezależnie od tego, jak często gra dolicza odpowiedzi."""
    a, b = G.nowa_gra("grace", D0, 7), G.nowa_gra("grace", D0, 7)
    G.rozlicz(a, fakty({0: (900, 300)}, 0), 1)
    for p in range(0, 901, 9):
        G.rozlicz(b, fakty({0: (p, p // 3)}, 0), 1)
    for s in (a, b):
        del s["log"], s["cele"], s["zad"], s["monety"], s["bilety"], s["jajka"], s["postacie"]  # nagroda za cel przychodzi w innej chwili
    assert a["pkt"] == b["pkt"] == 900 and a["nspot"] and abs(a["nspot"] - b["nspot"]) <= 1


def test_dwa_razy():
    s = G.nowa_gra("naruto", D0, 1)
    f = fakty({0: (400, 150)}, 0, czysto=True, plan=True)
    ev = G.rozlicz(s, f, 1)
    assert ev and {"rozgrzewka", "cel", "czysto", "plan"} == set(s["zad"][D0])
    kopia = copy.deepcopy(s)
    assert G.rozlicz(s, f, 1) == [] and s == kopia
    # cofnięta i powtórzona odpowiedź
    assert G.rozlicz(s, fakty({0: (398, 149)}, 0), 1) == [] and G.rozlicz(s, f, 1) == [] and s == kopia
    json.dumps(s)


def test_telefon():
    """Nauka z wczoraj, która doszła dopiero dziś, liczy się do wczorajszego celu i do serii."""
    s = G.nowa_gra("kaneki", D0, 2)
    G.rozlicz(s, fakty({0: (200, 80)}, 0), 1)
    G.rozlicz(s, fakty({0: (200, 80), 2: (100, 40)}, 2), 1)
    p = s["pkt"]
    G.rozlicz(s, fakty({0: (200, 80), 1: (200, 80), 2: (100, 40)}, 2), 1)
    assert s["pkt"] == p + 200 and "cel" in s["zad"][dz(1)] and s["seria"][0] == 3


def test_seria():
    k = {dz(i): 20 for i in range(30) if i not in (3, 12, 13)}
    w = G.seria(k, D0, dz(2))
    assert (w["ile"], w["zapas"]) == (3, 1)
    assert G.seria(k, D0, dz(3))["ile"] == 3  # dziś jeszcze można
    w = G.seria(k, D0, dz(4))
    assert (w["ile"], w["zapas"]) == (4, 0)
    w = G.seria(k, D0, dz(11))
    assert (w["ile"], w["zapas"]) == (11, 1)
    w = G.seria(k, D0, dz(14))  # dwa wolne dni z rzędu przy jednym w zapasie
    assert w["ile"] == 1 and w["rekord"] == 11 and w["pocz"] == dz(14)


def test_cel():
    assert G.cel_dnia({}, D0) == 40
    assert G.cel_dnia({dz(-i): 200 for i in range(1, 8)}, D0) == 140
    assert G.cel_dnia({dz(-i): 900 for i in range(1, 8)}, D0) == 250
    s = G.nowa_gra("grace", D0, 3)  # lekki dzień: mało kart, ale wszystko zrobione
    f = fakty({**{-i: (500, 200) for i in range(1, 8)}, 0: (80, 30)}, 0, czysto=True, plan=True)
    G.rozlicz(s, f, 1)
    assert "cel" in s["zad"][D0]
    s = G.nowa_gra("grace", D0, 3)
    G.rozlicz(s, {**f, "plan": False}, 1)
    assert "cel" not in s["zad"][D0] and "czysto" in s["zad"][D0]


def test_figurki():
    """Każda postać ma rysunek dla każdej swojej formy, także jako cień i w złotym wariancie."""
    import figurki as F

    assert set(F.WYGLAD) == set(POSTACIE), set(F.WYGLAD) ^ set(POSTACIE)
    for pid, p in POSTACIE.items():
        assert F.WYGLAD[pid].count("|") + 1 == len(p["formy"]), pid
        for f in range(len(p["formy"])):
            for zlota in (False, True):
                x = F.siatka(pid, f, zlota)
                assert len(x) == len(x[0]) and len({len(w) for w in x}) == 1, (pid, f)
        assert F.adres("cien", pid, "#888888").startswith("data:image/png;base64,")
    for r in G.JAJKA:
        assert F.siatka_jajka(r, 0) != F.siatka_jajka(r, 0.9), r


def test_jajka():
    s = G.nowa_gra("grace", D0, 5)
    for i in range(600):
        G.dodaj_jajko(s, "zwykle")
    rz, ep, leg, od2, od3 = [0] * 4, 0, 0, 0, 0
    while s["jajka"]:
        przed = {i: w["e"] for i, w in s["postacie"].items()}
        G._wykluj(s, s["jajka"][0], D0, [])
        pid = next(i for i, w in s["postacie"].items() if i not in przed or w["e"] != przed[i])
        r = POSTACIE[pid]["r"]
        rz[r] += 1
        od2, od3 = (0 if r >= 2 else od2 + 1), (0 if r == 3 else od3 + 1)
        assert od2 < G.PECH[2] and od3 < G.PECH[3]
        assert POSTACIE[pid]["k"] in ("shonen", "gwiazdy", "gry")
    assert rz[0] > rz[1] > rz[2] > rz[3] > 10, rz
    for k, (_, _, szanse) in G.JAJKA.items():
        assert sum(szanse) == 100, k


def test_decyzje():
    s = G.nowa_gra("grace", D0, 5)
    for zle in (lambda: G.kup(s, "rzadkie", D0), lambda: G.ustaw_druzyne(s, "grace", 1), lambda: G.uzyj_cukierka(s, "grace"), lambda: G.uzyj_termoforu(s, D0)):
        try:
            zle()
            raise AssertionError("powinno się nie udać")
        except G.NieMozna:
            pass
    s["monety"] = 5000
    pid = G.oferta(s, D0)
    G.kup(s, "postac", D0)
    assert pid in s["postacie"] and G.oferta(s, D0) is None
    G.kup(s, "wybrane", D0, "gwiazdy")
    assert s["jajka"][-1]["k"] == "gwiazdy"
    for _ in range(25):
        G.kup(s, "cukierek", D0)
    forma = G.opis(s, "grace")["nazwa"]
    ev = [e for _ in range(20) for e in G.uzyj_cukierka(s, "grace")]
    assert any(r == "forma" for r, _ in ev) and G.opis(s, "grace")["nazwa"] != forma and "forma" in s["odzn"]
    G.kup(s, "termofor", D0), G.kup(s, "termofor", D0)
    n, s["jajka"][0]["c"] = len(s["jajka"]), 2 * G.TERMOFOR_PKT
    G.uzyj_termoforu(s, D0), G.uzyj_termoforu(s, D0)
    assert len(s["jajka"]) == n - 1 and s["licz"]["wyklute"] == 1
    j = s["jajka"][-1]["n"]
    G.jajko_na_poczatek(s, j)
    assert s["jajka"][0]["n"] == j
    s["pkt"] = G.prog_gracza(4)
    G.ustaw_druzyne(s, pid, 0)
    assert s["druzyna"][0] == pid
    if "grace" not in s["druzyna"]:
        G.ustaw_druzyne(s, "grace", 1)
    G.ustaw_druzyne(s, "grace", 0)
    assert s["druzyna"] == ["grace", pid]


def _gracz(pkt: int = 75 * 12 * 11, ile: int = 60) -> dict:
    s = G.nowa_gra("grace", D0, 5)
    s["pkt"], s["tempo"] = pkt, 1.0
    for i in list(POSTACIE)[:ile]:
        s["postacie"].setdefault(i, {"x": 0, "e": 0, "d": D0})
    return s


def _nie(fn) -> None:
    try:
        fn()
    except G.NieMozna:
        return
    raise AssertionError("powinno się nie udać")


def test_stary_zapis():
    """Stan z wersji 1.8 działa dalej i niczego nie traci."""
    s = _gracz()
    stary = {k: v for k, v in copy.deepcopy(s).items() if k not in ("wyp", "slady", "trop", "wypr", "wzlec", "nwyp", "ak", "zetony", "zp", "gacha")}
    stary["licz"] = {k: v for k, v in s["licz"].items() if k not in ("wyprawy", "swietne", "tropy", "losy", "losy3", "wybory")}
    stary["tyg"] = {G.tydzien(D0): {"id": "naruto", "hp": 100, "ok": 1}}
    n = G.uzupelnij(json.loads(json.dumps(stary)))
    assert all(n[k] == v for k, v in stary.items() if k != "licz") and n["licz"] == s["licz"]
    ev = G.rozlicz(n, fakty({0: (300, 120)}, 0), 1)
    assert n["pkt"] == s["pkt"] + 300 and set(stary["postacie"]) <= set(n["postacie"]) and not any(r == "boss" for r, _ in ev)


def test_premie():
    s = _gracz()
    z3 = {}
    for i in s["postacie"]:
        z3.setdefault(POSTACIE[i]["z"], []).append(i)
    tytul, l = next((z, l) for z, l in z3.items() if len(l) >= 3)
    assert G.premie(s, l[:1])["jajka"] == 0 and G.premie(s, l[:2])["jajka"] == G.WIEZ[2] and G.premie(s, l[:3])["jajka"] == G.WIEZ[3]
    G.ustaw_wiez(s, tytul)
    assert len(s["druzyna"]) == 3 and {POSTACIE[i]["z"] for i in s["druzyna"]} == {tytul} and tytul not in [x[0] for x in G.wiezi(s)]
    a = G.zdolnosc(s, l[0])[1]
    s["postacie"][l[0]]["e"] = G.GWIAZDKI[-1]
    assert G.zdolnosc(s, l[0])[1] >= 1.9 * a
    # tempo wykluwania naprawdę rośnie o premię, także przy małych porcjach
    s["wyp"] = {"lampy": 5}
    pr = G.premie(s)["jajka"]
    s["jajka"] = [{"n": 99, "r": "zwykle", "k": None, "p": 0, "c": 10**6}]
    for _ in range(100):
        G._punkty(s, 5, D0, [])
    assert abs(s["jajka"][0]["p"] - 500 * (1 + pr / 100)) <= 1


def test_wyprawy():
    s = _gracz()
    of = G.oferty_wypraw(s, D0)
    assert len(of) == 3 and of == G.oferty_wypraw(s, D0) and len({o["id"] for o in of}) == 3
    _nie(lambda: G.wyslij(s, 0, [s["druzyna"][0]], D0))
    _nie(lambda: G.wyslij(s, 0, [], D0))
    zal = G.najlepsza_zaloga(s, of[0]["typ"])
    assert G.szansa(s, zal, of[0]["typ"]) >= G.szansa(s, G.wolne(s)[:3], of[0]["typ"])
    G.wyslij(s, 0, zal, D0)
    _nie(lambda: G.wyslij(s, 0, G.wolne(s)[:1], D0))  # ta oferta już wyruszyła
    _nie(lambda: G.wyslij(s, 1, zal[:1], D0))  # ta postać jest w drodze
    _nie(lambda: G.ustaw_druzyne(s, zal[0], 0))
    x0 = s["postacie"][zal[0]]["x"]
    ev: list = []
    G._punkty(s, of[0]["c"] - 1, D0, ev)
    assert len(s["wypr"]) == 1
    G._punkty(s, 1, D0, ev)
    assert not s["wypr"] and s["licz"]["wyprawy"] == 1 and s["postacie"][zal[0]]["x"] >= x0 + of[0]["c"] // 2 and any(r == "wyprawa" for r, _ in ev)
    for w in G.WYPRAWY:  # każda nagroda da się wydać, zwykła i świetna
        for szansa in (0, 100):
            s["wypr"] = [{"n": 1, "id": w, "typ": "U", "zal": zal, "p": 0, "c": 1, "s": szansa}]
            G._punkty(s, 1, D0, ev)
    assert not s["wypr"] and s["licz"]["wyprawy"] == 1 + 2 * len(G.WYPRAWY)
    s["pkt"] = 0
    _nie(lambda: G.wyslij(s, 1, zal, D0))  # na poziomie 1 nie ma jeszcze miejsca


def test_trop():
    s = _gracz()
    brak = next(i for i, p in POSTACIE.items() if i not in s["postacie"] and p["k"] in G.kolekcje(s) and p["r"] == 1)
    _nie(lambda: G.ustaw_trop(s, "grace", D0))
    G.ustaw_trop(s, brak, D0)
    s["slady"] = G.SLADY[1] - 1
    ev: list = []
    G._slady(s, 1, D0, ev)
    assert brak in s["postacie"] and s["trop"] is None and s["slady"] == 0 and s["licz"]["tropy"] == 1 and len(ev) == 1
    G._slady(s, 10**6, D0, ev)
    assert s["slady"] == G.SLADY[3] and len(ev) == 1


def test_boss():
    """Przewaga typu przyspiesza walkę, a każdy etap nagradza raz."""
    w = {}
    for atut in (False, True):
        s = _gracz()
        s["tyg"] = {G.tydzien(D0): {"id": "naruto", "hp": 300}}
        przew = next(t for t, na in G.PRZEWAGA.items() if na == POSTACIE["naruto"]["typ"])
        s["druzyna"] = [i for i in s["postacie"] if (POSTACIE[i]["typ"] == przew) == atut and i != "naruto"][:3]
        ile = [sum(r == "boss" for r, _ in G.rozlicz(s, fakty({0: (k * 2, k)}, 0), 1)) for k in (90, 110, 210, 320, 330)]
        w[atut] = ile
        assert sum(ile) == 3 and s["licz"]["boss"] == 1 and s["tyg"][G.tydzien(D0)]["e"] == 3, ile
    assert w[False][:4] == [0, 1, 1, 1] and w[True][0] == 1, w


def test_wyposazenie():
    s = _gracz()
    s["monety"] = 0
    _nie(lambda: G.ulepsz(s, "lampy"))
    s["monety"] = len(G.WYPOSAZENIE) * sum(G.CENY_WYP)
    for k in G.WYPOSAZENIE:
        for _ in G.CENY_WYP:
            G.ulepsz(s, k)
        _nie(lambda: G.ulepsz(s, k))
    assert "sprzet" in s["odzn"] and all(G.premie(s)[co] >= 5 * st for _, co, st in G.WYPOSAZENIE.values())
    s["monety"] = G.POZLOTA[1]
    _nie(lambda: G.pozloc(s, "grace"))
    s["postacie"]["grace"]["x"] = G.prog_postaci(POSTACIE["grace"]["r"], G.POZLOTA[0])
    G.pozloc(s, "grace")
    assert s["postacie"]["grace"]["z"] and s["monety"] == 100 and "zlota" in s["odzn"]  # 100 monet to odznaka


def _los_testowy(s: dict) -> tuple:
    s["zetony"] += 9
    k, ev = G.losuj(s, "staly", 10, D0)
    return k, [x for _, x in ev]


def test_automat():
    s = _gracz()
    s["zetony"] = 0
    _nie(lambda: G.losuj(s, "staly", 1, D0))
    _nie(lambda: G.losuj(s, "dzien", 10, D0))
    k, _ = G.losuj(s, "dzien", 1, D0)  # pierwszy los dnia za darmo
    assert len(k) == 1 and s["zetony"] == 0 and k[0]["id"] in s["postacie"]
    _nie(lambda: G.losuj(s, "dzien", 1, D0))
    # gwarancje, koszt i kapsuła wyboru
    s["zetony"] = 9 * 200
    rz, od2, od3 = [0] * 4, 1 if k[0]["r"] < 2 else 0, 1 if k[0]["r"] < 3 else 0
    for i in range(200):
        for x in G.losuj(s, ("staly", "tydzien", "dzien")[i % 3], 10, dz(i))[0]:
            r = POSTACIE[x["id"]]["r"]
            assert r == x["r"] and x["kolor"] in (r, r - 1)
            rz[r] += 1
            od2, od3 = (0 if r >= 2 else od2 + 1), (0 if r == 3 else od3 + 1)
            assert od2 < G.GWARANCJA[2] and od3 < G.GWARANCJA[3]
    assert s["zetony"] == 0 and s["gacha"]["n"] == 2001 and s["gacha"]["wybor"] == 2001 // G.CO_ILE_WYBOR
    assert rz[0] > rz[1] > rz[2] > rz[3] > 20, rz
    op = s["gacha"]["opcje"]
    assert [POSTACIE[i]["r"] for i in op][:2] == [1, 2] and len(set(op)) == 3
    _nie(lambda: G.wybierz(s, "grace", D0))
    G.wybierz(s, op[1], D0)
    assert op[1] in s["postacie"] and s["gacha"]["wybor"] == 2001 // G.CO_ILE_WYBOR - 1 and len(s["gacha"]["opcje"]) == 3
    json.dumps(s)
    assert sum(G.KAPSULA) == 100


def test_automat_pule():
    """Automat dnia i tygodnia losują tylko to, co obiecują, a awans w ciągu dnia niczego nie przestawia."""
    odmiany = set()
    for i in range(40):
        s = _gracz(75 * 3 * 2)
        s["zetony"] = 90
        _, co, arg = G.automat_dnia(s, dz(i))
        odmiany.add(co)
        for a in G.AUTOMATY:
            assert {POSTACIE[x]["r"] for x in G.pula_automatu(s, a, dz(i))} == {0, 1, 2, 3}, (a, co, arg)
        ids = [x["id"] for _ in range(3) for x in G.losuj(s, "dzien", 10, dz(i))[0]]
        assert co != "typ" or {POSTACIE[x]["typ"] for x in ids} == {arg}
        assert co != "tytul" or {POSTACIE[x]["z"] for x in ids} == {arg}
        przed = G.automat_dnia(s, dz(i)), G.automat_tygodnia(s, dz(i))
        s["pkt"] = 75 * 50 * 49
        assert przed == (G.automat_dnia(s, dz(i)), G.automat_tygodnia(s, dz(i)))
        assert all(POSTACIE[x["id"]]["k"] == przed[1][1] for x in G.losuj(s, "tydzien", 10, dz(i))[0])
    assert odmiany == set(G.ODMIANY_DNIA)
    s = _gracz(ile=0)
    for x in KOLEKCJE["shonen"][2]:
        s["postacie"][x[0]] = {"x": 0, "e": 0, "d": D0}
    for i in range(60):
        s["gacha"]["tyg"] = s["gacha"]["dz"] = None
        assert G.automat_tygodnia(s, dz(7 * i))[1] != "shonen" and G.automat_dnia(s, dz(i))[2] not in {x[3] for x in KOLEKCJE["shonen"][2]}


def test_gwiazda():
    """Po pudle następna epicka w automacie tygodnia jest gwiazdą tygodnia."""
    trafione = pudla = 0
    for z in range(60):
        s = G.uzupelnij(G.nowa_gra("grace", D0, z))
        s["zetony"] = 900
        ep = G.automat_tygodnia(s, D0)[2]
        for _ in range(60):
            byl = 2 in s["gacha"]["gw"]
            x = G.losuj(s, "tydzien", 1, D0)[0][0]
            if x["r"] == 2:
                assert not byl or x["id"] == ep
                trafione, pudla = trafione + (x["id"] == ep), pudla + (x["id"] != ep)
                if x["id"] == ep:
                    break
    assert trafione == 60 and 10 < pudla < 50, pudla


def test_zetony():
    s = _gracz()
    s["zetony"], s["druzyna"] = 0, ["grace"]
    G._punkty(s, G.PKT_ZETON * 3, D0, [])
    assert s["zetony"] >= 3
    s["zetony"], s["zp"], s["wyp"] = 0, 0, {"skarbonka": 5}
    s["pkt"] = G.prog_gracza(40)
    G._punkty(s, G.PKT_ZETON * 10, D0, [])
    assert s["zetony"] == 13


def test_widok():
    """Każda zakładka składa się dla pustej, średniej i pełnej gry, a przyciski wysyłają znane polecenia."""
    import re

    import widok_gry as W

    okno = open(os.path.join(TU, "stetoskop_planer", "okno_gry.py"), encoding="utf-8").read()
    for s in (G.nowa_gra("naruto", D0, 1), _gracz(), _gracz(75 * 50 * 49, len(POSTACIE))):
        f = fakty({0: (100, 40)}, 0)
        G.rozlicz(s, f, 1)
        for k, _ in W.STRONY:
            for w in ({}, {"wyp": 0, "zal": G.wolne(s)[:3], "kol": "gry", "pid": "geralt", **dict(zip(("kaps", "przy"), _los_testowy(s)))}):
                h = W.strona(s, f, {"strona": k, **w})
                assert h.count("<div") == h.count("</div>") and "None" not in h, k
                for a in re.findall(r'data-a="([^":]+)', h):
                    assert f'"{a}"' in okno, (k, a)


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
    s = G.nowa_gra("naruto", dzis, 1)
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
    col.close()


def symulacja(dni: int = 120, kart: int = 230, ziarno: int = 1, druk: bool = False, nowe: bool = True) -> dict:
    """Zwykły dzień: 3/4 powtórek i 1/4 nowych, słabsze niedziele, co jakiś czas dzień przerwy. Gracz kupuje postać dnia i wyposażenie, używa przedmiotów, wysyła wyprawy i tropi."""
    r = random.Random(ziarno)
    s = G.nowa_gra("naruto", D0, ziarno)
    h = {-i: (600, kart) for i in range(1, 15)}
    slad = []
    for i in range(dni):
        d = date.fromisoformat(dz(i))
        k = 0 if r.random() < 0.04 else round(kart * r.uniform(0.6, 1.3) * (0.5 if d.weekday() == 6 else 1))
        h[i] = (round(k * 2.6), k)
        G.rozlicz(s, fakty(h, i, czysto=r.random() < 0.85, plan=r.random() < 0.75), 1)
        while s["cukierki"]:
            c = next((x for x in s["druzyna"] if G.opis(s, x)["poziom"] < G.MAX_POZIOM), None)
            if not c:
                break
            G.uzyj_cukierka(s, c)
        while s["termofory"] and s["jajka"]:
            G.uzyj_termoforu(s, dz(i))
        o = G.oferta(s, dz(i))
        if o and s["monety"] >= G.CENA_POSTACI[POSTACIE[o]["r"]] + 50:
            G.kup(s, "postac", dz(i))
        if nowe:
            for o in G.oferty_wypraw(s, dz(i)):
                if len(s["wypr"]) < G.miejsca(s, G.MIEJSCA_WYPRAW) and len(G.wolne(s)) >= 3:
                    G.wyslij(s, o["nr"], G.najlepsza_zaloga(s, o["typ"]), dz(i))
            brak = sorted((x for x, p in POSTACIE.items() if p["k"] in G.kolekcje(s) and x not in s["postacie"]), key=lambda x: (-POSTACIE[x]["r"], x))
            if brak and not s["trop"]:
                G.ustaw_trop(s, brak[0], dz(i))
            if G.darmowy(s, dz(i)):
                G.losuj(s, "dzien", 1, dz(i))
            while s["zetony"] >= G.DZIESIEC:
                G.losuj(s, r.choice(list(G.AUTOMATY)), 10, dz(i))
            while s["gacha"]["wybor"]:
                G.wybierz(s, next((x for x in s["gacha"]["opcje"] if x not in s["postacie"]), s["gacha"]["opcje"][0]), dz(i))
            tani = min(G.WYPOSAZENIE, key=lambda x: s["wyp"].get(x, 0))
            if s["wyp"].get(tani, 0) < len(G.CENY_WYP) and s["monety"] >= G.CENY_WYP[s["wyp"].get(tani, 0)] + 100:
                G.ulepsz(s, tani)
        for m, p in enumerate(s["druzyna"]):  # wymiana wytrenowanych
            if G.opis(s, p)["poziom"] >= 40:
                n = min((x for x in s["postacie"] if x not in s["druzyna"] and x not in G.na_wyprawie(s)), key=lambda x: (-POSTACIE[x]["r"], s["postacie"][x]["x"]), default=None)
                if n:
                    G.ustaw_druzyne(s, n, m)
                break
        if druk and i + 1 in (1, 2, 3, 7, 14, 21, 30, 45, 60, 90, 120, 180, 240):
            print(f"dzień {i + 1:3}: poz. {G.poziom_gracza(s['pkt']):2}, postaci {len(s['postacie']):3}/{len(POSTACIE)}, leg. {sum(POSTACIE[x]['r'] == 3 for x in s['postacie']):2}, wyklute {s['licz']['wyklute']:3}, czeka jajek {len(s['jajka']):2}, rekruci {s['licz']['rekruci']:3}, bilety {s['bilety']:3}, monety {s['monety']:4}, odznaki {len(s['odzn']):2}, ewolucje {s['licz']['formy']:3}, wyprawy {s['licz']['wyprawy']:3} ({s['licz']['swietne']}), tropy {s['licz']['tropy']:2}, sprzęt {sum(s['wyp'].values()):2}, kapsuły {s['licz']['losy']:3}, stan {len(json.dumps(s)) // 1024} KB")
        slad.append(len(s["postacie"]))
    return {"s": s, "slad": slad}


def test_tempo():
    w = symulacja(90)
    assert w["slad"][0] >= 3 and 30 <= w["slad"][13] <= 110 and w["slad"][89] < len(POSTACIE), (w["slad"][0], w["slad"][13], w["slad"][89])
    assert len(w["s"]["jajka"]) < 15 and len(json.dumps(w["s"])) < 40000


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_") and callable(f):
            print(n)
            f()
    if "tempo" in sys.argv:
        for kart in (60, 230, 400):
            print(f"\n{kart} kart dziennie")
            symulacja(240, kart, 1, True)
    print("OK")
