"""Walka z demonem: drużyna musi go pokonać, zanim zgaśnie jej płomień. Czyste liczby, bez losowania, bez Anki i bez stanu gry.

Jedno uderzenie (tyk) to jedna jednostka nauki. Bez losowania wynik da się policzyć naprzód (`prognoza`),
więc gra podejmuje tylko te walki, które się udadzą, a gracz od razu widzi, czego brakuje.
Drużyna to lista słowników z gra.zespol: {id, typ, rola, zy (żywioł), f (forma 0–2), aw (ile awansów), a (atak), u (moc umiejętności), co (co ile uderzeń), um, tal, gw}.

Umiejętność zostawia na demonie znak żywiołu. Gdy trafi w niego umiejętność innego żywiołu, zachodzi reakcja i znak znika.
Od drugiej formy żywioł daje też stały ślad, a po drugim awansie bohater raz na walkę się przebudza, gdy drużyna straci dość płomienia.
"""

from __future__ import annotations

PRZEWAGA = {"U": "S", "S": "C", "C": "U"}
ROLA_ATAK = {"N": 1.0, "K": 0.6, "W": 0.5, "O": 0.4}
CZAS = 10  # tyle uderzeń trwają osłabienia i wzmocnienia
UMIEJETNOSCI = {  # rodzaj: (co ile uderzeń, siła, opis; {x} to siła już z mocą postaci)
    "cios": (12, 10, "zadaje {x}-krotność swojego ataku"),
    "seria": (8, 4, "zadaje {x}-krotność ataku, za każdym razem o ćwierć więcej (do 10 razy)"),
    "dobicie": (14, 8, "zadaje {x}-krotność ataku, a podwójnie, gdy demonowi zostało mniej niż 40% życia"),
    "trucizna": (10, 0.6, "przez 20 kolejnych zadaje dodatkowo {x}-krotność ataku, efekty się sumują"),
    "zryw": (24, 1.6, "przez 10 kolejnych atakuje mocniej o {x}-krotność ataku"),
    "oslab": (18, 22, "przez 10 kolejnych demon dostaje o {x}% więcej obrażeń"),
    "spowolnij": (18, 35, "przez 10 kolejnych płomień przygasa o {x}% wolniej"),
    "przelam": (20, 14, "na 10 kolejnych wyłącza klątwy i dokłada {x}% obrażeń"),
    "wzmocnij": (18, 26, "przez 10 kolejnych cała drużyna atakuje o {x}% mocniej"),
    "przyspiesz": (16, 3, "pozostali używają umiejętności o {x} uderzenia wcześniej"),
    "klony": (14, 0.75, "przyzywa odbicie, które przez 24 kolejne atakuje z {x} jego siły, odbicia się sumują"),
    "przyzwij": (20, 0.42, "przyzywa bestię, która przez 12 kolejnych atakuje z {x} siły całej drużyny"),
    "skok": (16, 16, "znika w chmurach i po 4 uderzeniach spada, zadając {x}-krotność ataku"),
    "brama": (24, 2.4, "przez 10 kolejnych atakuje mocniej o {x}-krotność ataku, ale zużywa 4 płomienia"),
    "kopia": (15, 1, "powtarza ostatnią umiejętność kogoś z drużyny z {x} jej siły"),
    "lecz": (14, 8, "podsyca płomień o {x}"),
    "tarcza": (18, 11, "osłania płomień przed utratą {x}"),
}  # fmt: skip
SUFIT = {"oslab": 90, "spowolnij": 80, "przelam": 60, "wzmocnij": 120, "przyspiesz": 8, "przyzwij": 1.5, "lecz": 16, "tarcza": 22}
TALENTY = {
    "rozped": ("Rozpęd", "z każdym uderzeniem atakuje mocniej, do 30%"),
    "echo": ("Echo", "co trzecia umiejętność działa podwójnie"),
    "boss": ("Pogromca", "o 30% mocniej atakuje bossów i arcydemona"),
    "start": ("Gotowość", "zaczyna walkę od umiejętności"),
    "ratunek": ("Ostatnia szansa", "raz na walkę podsyca płomień o 25, gdy zostaje go mniej niż 30"),
    "lider": ("Duch zespołu", "ekipy w drużynie dają o połowę większą premię"),
    "znawca": ("Łamacz klątw", "klątwy są o połowę słabsze"),
    "mentor": ("Nauczyciel", "cała drużyna zdobywa o 20% więcej doświadczenia"),
}
MAKS = 400  # bezpiecznik: dłużej niż tyle uderzeń żadna walka nie trwa
SLAD_OPIS = {  # żywioł: co dodaje do umiejętności od drugiej formy; {x} podwaja się w trzeciej
    "ogien": ("demon płonie przez 6 uderzeń, tracąc po {x}% ataku bohatera", 40), "mroz": ("przez 10 uderzeń płomień gaśnie o {x}% wolniej", 9), "grom": ("następna umiejętność jest gotowa o {x} uderzenie wcześniej", 1),
    "wicher": ("umiejętności pozostałych są gotowe o {x} uderzenia wcześniej", 0.5), "blask": ("płomień rośnie o {x}", 1.5), "mrok": ("przez 10 uderzeń demon dostaje o {x}% więcej obrażeń", 8),
}  # fmt: skip
EFEKTY = {  # skutki reakcji: (siła, opis)
    "wybuch": (7, "zadaje {x}-krotność ataku"), "pekniecie": (18, "przez 10 uderzeń demon dostaje o {x}% więcej obrażeń"), "zastoj": (25, "przez 10 uderzeń płomień gaśnie o {x}% wolniej"),
    "iskra": (6, "płomień rośnie o {x}"), "zar": (0.9, "przez 10 uderzeń zadaje dodatkowo {x}-krotność ataku"),
}  # fmt: skip
REAKCJE = {frozenset(k.split()): v for k, v in {
    "ogien mroz": ("Gejzer", "wybuch"), "ogien grom": ("Burza ognia", "wybuch"), "grom wicher": ("Oko burzy", "wybuch"),
    "mroz grom": ("Piorun w lodzie", "pekniecie"), "mroz blask": ("Pryzmat", "pekniecie"), "blask mrok": ("Zmierzch", "pekniecie"),
    "mroz wicher": ("Zamieć", "zastoj"), "mroz mrok": ("Wieczna zmarzlina", "zastoj"), "grom mrok": ("Cichy grom", "zastoj"),
    "ogien blask": ("Świt", "iskra"), "grom blask": ("Grom z jasnego nieba", "iskra"), "wicher blask": ("Poranna bryza", "iskra"),
    "ogien wicher": ("Pożoga", "zar"), "ogien mrok": ("Czarny ogień", "zar"), "wicher mrok": ("Szept otchłani", "zar"),
}.items()}  # fmt: skip
ZNAK = 12  # tyle uderzeń trzyma się znak żywiołu
PROGI_PRZEB = (30, 55, 85, 120)  # po takiej łącznej stracie płomienia (leczenie jej nie cofa) przebudza się pierwszy, drugi, trzeci i czwarty bohater
SZAL = 80  # boss wpada w szał: po tylu uderzeniach płomień gaśnie dwa razy szybciej niż na początku, po dwa razy tylu trzy razy
CIOS = 8  # tyle płomienia zabiera popisowy cios bossa przy zmianie formy, jeśli nie osłoni go tarcza


def nowa(wrog: dict) -> dict:
    """Stan walki: hp to życie demona, st to płomień drużyny. wrog = {c, hp, sl (ile płomienia gaśnie na uderzenie), typ, pow (klątwy), szef, formy (kolejne formy bossa)}"""
    return {"c": wrog["c"], "hp": wrog["hp"], "max": wrog["hp"], "st": 100.0, "t": 0, "cd": {}, "uz": {}, "ef": {}, "dot": [], "tar": 0.0, "raz": [], "faza": 0}


def sila_umiejetnosci(z: dict) -> float:
    x = UMIEJETNOSCI[z["um"]][1] * z["u"]
    return min(x, SUFIT.get(z["um"], x))


def reakcje(d: list) -> list:
    """Wszystkie reakcje, które drużyna umie wywołać: [(żywioł, żywioł, nazwa, skutek)]."""
    zy = list(dict.fromkeys(z["zy"] for z in d))
    return [(a, b, *REAKCJE[frozenset((a, b))]) for n, a in enumerate(zy) for b in zy[n + 1 :]]


def tyk(w: dict, d: list, b: dict, wrog: dict, zd: list | None = None) -> tuple:
    """Jedno uderzenie. Zmienia w; zwraca (obrażenia, [kto użył umiejętności], koniec: None | True wygrana | False).
    Do `zd` dopisuje, co się stało: ("um", kto), ("reakcja", kto, nazwa, żywioł), ("przeb", kto)."""
    w["t"] += 1
    t, ef, typ = w["t"], w["ef"], wrog["typ"]
    zd = [] if zd is None else zd
    czynny = lambda k: ef[k][1] if k in ef and ef[k][0] >= t else 0  # noqa: E731
    sila_pow = 0 if czynny("przelam") else 0.5 if b["znawca"] else 1
    pow_ = wrog["pow"]
    razy = (1 + czynny("wzmocnij") / 100) * (1 + czynny("oslab") / 100) * (1 + czynny("przelam") / 100) * (1 + czynny("mrok") / 100) * (1 + czynny("pekniecie") / 100)
    if "pancerz" in pow_:
        razy *= 1 - 0.3 * sila_pow
    um_razy = 1 - 0.4 * sila_pow if "opornosc" in pow_ else 1
    lecz_razy = 1 - 0.4 * sila_pow if "toksyny" in pow_ else 1
    gotowi = [z["id"] for z in d if z["aw"] >= 2]
    for n, i in enumerate(gotowi[: len(PROGI_PRZEB)]):  # przebudzenie: umiejętność od razu i mocniejszy atak do końca walki
        if w.get("str", 0) >= PROGI_PRZEB[n] and "p:" + i not in w["raz"]:
            w["raz"].append("p:" + i)
            w["cd"][i] = 0
            zd.append(("przeb", i))
    obr, uzyli = 0.0, []
    sila = {}  # atak każdego bohatera w tej chwili
    for z in d:
        a = z["a"] * (1.25 if PRZEWAGA[z["typ"]] == typ else 0.8 if PRZEWAGA[typ] == z["typ"] else 1)
        if z["tal"] == "rozped":
            a *= 1 + min(30, t) / 100
        elif z["tal"] == "boss" and wrog["szef"]:
            a *= 1.3
        if "p:" + z["id"] in w["raz"]:
            a *= 1.6 if z["aw"] >= 5 else 1.35
        sila[z["id"]] = a

    def premia(k: str, x: float, ile: int = CZAS) -> None:  # słabsza nie zastępuje silniejszej, a równa ją przedłuża
        ef[k] = [t + ile, max(x, czynny(k))]

    for z in d:
        i, a = z["id"], sila[z["id"]]
        obr += a * ROLA_ATAK[z["rola"]] * razy
        zryw = ef.get("zryw:" + i)
        if zryw and zryw[0] >= t:
            obr += a * zryw[1] * razy
        cd = w["cd"].get(i)
        if cd is None:
            cd = 1 if z["tal"] == "start" else z["co"]
        cd -= 1
        if cd > 0:
            w["cd"][i] = cd
            continue
        w["cd"][i] = max(0, cd) + z["co"]
        n = w["uz"][i] = w["uz"].get(i, 0) + 1
        uzyli.append(i)
        zd.append(("um", i))
        podwojnie = 2 if (z["tal"] == "echo" or z["gw"] >= 6) and n % 3 == 0 else 1
        u, x = z["um"], sila_umiejetnosci(z) * podwojnie
        if u == "kopia":
            u = w.get("ost") or "cios"
            x = sila_umiejetnosci({**z, "um": u}) * podwojnie
        else:
            w["ost"] = u
        if u == "cios":
            obr += a * x * um_razy * razy
        elif u == "seria":
            obr += a * x * (1 + 0.25 * min(10, n - 1)) * um_razy * razy
        elif u == "dobicie":
            obr += a * x * (2 if w["hp"] < 0.4 * w["max"] else 1) * um_razy * razy
        elif u == "skok":
            w.setdefault("skok", []).append([t + 4, a * x * um_razy])
        elif u in ("trucizna", "klony"):
            w["dot"].append([t + (20 if u == "trucizna" else 24), a * x * um_razy])
        elif u == "przyzwij":
            w["dot"].append([t + 12, sum(sila.values()) * min(x, SUFIT[u]) * um_razy])
        elif u in ("zryw", "brama"):
            ef["zryw:" + i] = [t + CZAS, x * um_razy]
            if u == "brama":
                w["st"] = max(1.0, w["st"] - 4)
        elif u == "przyspiesz":
            for j in d:
                if j is not z and j["id"] in w["cd"]:
                    w["cd"][j["id"]] = max(0.0, w["cd"][j["id"]] - x)
        elif u == "lecz":
            w["st"] = min(100.0, w["st"] + x * lecz_razy)
        elif u == "tarcza":
            w["tar"] = min(60.0, w["tar"] + x * lecz_razy)
        else:
            premia(u, min(x, SUFIT[u]))

        zy, f = z["zy"], z["f"]
        if f:  # ślad żywiołu
            y = SLAD_OPIS[zy][1] * f
            if zy == "ogien":
                w["dot"].append([t + 6, a * y / 100])
            elif zy == "mroz":
                premia("mroz", y)
            elif zy == "grom":
                w["cd"][i] = max(1.0, w["cd"][i] - y)
            elif zy == "wicher":
                for j in d:
                    if j is not z and j["id"] in w["cd"]:
                        w["cd"][j["id"]] = max(0.0, w["cd"][j["id"]] - y)
            elif zy == "blask":
                w["st"] = min(100.0, w["st"] + y * lecz_razy)
            else:
                premia("mrok", y)
        znak = w.get("znak")
        if znak and znak[1] >= t and znak[0] != zy:
            nazwa, sk = REAKCJE[frozenset((znak[0], zy))]
            y = EFEKTY[sk][0] * (1.5 if z["aw"] >= 4 else 1)
            if sk == "wybuch":
                obr += a * y * razy
            elif sk == "iskra":
                w["st"] = min(100.0, w["st"] + y * lecz_razy)
            elif sk == "zar":
                w["dot"].append([t + CZAS, a * y])
            else:
                premia(sk, y)
            w["znak"] = None
            zd.append(("reakcja", i, nazwa, zy))
        else:
            w["znak"] = [zy, t + ZNAK]
    for q in [q for q in w.get("skok", ()) if q[0] <= t]:
        obr += q[1] * razy
        w["skok"].remove(q)
    if w["dot"]:
        w["dot"] = [q for q in w["dot"] if q[0] >= t]
        obr += sum(q[1] for q in w["dot"]) * razy
    w["hp"] -= obr
    if w["hp"] <= 0:
        if "nawrot" in pow_ and "nawrot" not in w["raz"]:
            w["raz"].append("nawrot")
            w["hp"] = w["max"] * 0.35 * (sila_pow or 0.5)
        else:
            w["hp"] = 0
            return obr, uzyli, True
    if "namnaza" in pow_:
        w["hp"] = min(w["max"], w["hp"] + w["max"] * 0.004 * sila_pow)
    strata = wrog["sl"] * (1 + t / SZAL if wrog["szef"] else 1)
    if "dusznosc" in pow_:
        strata *= 1 + sila_pow * t / 70
    if "krwotok" in pow_ and t <= 25:
        strata *= 1 + 0.9 * sila_pow
    if "zaostrzenie" in pow_ and t % 20 == 0:
        strata += 11 * sila_pow
    formy = len(wrog.get("formy") or ())
    while w.get("faza", 0) < formy and w["hp"] < w["max"] * (1 - (w.get("faza", 0) + 1) / (formy + 1)):
        w["faza"] = w.get("faza", 0) + 1
        strata += CIOS
    strata *= (1 - czynny("spowolnij") / 100) * (1 - czynny("mroz") / 100) * (1 - czynny("zastoj") / 100) * (1 - b["odporn"] / 100)
    w["str"] = w.get("str", 0) + strata
    osl = min(w["tar"], strata)
    w["tar"] -= osl
    w["st"] -= strata - osl
    if w["st"] < 30 and b["ratunek"] and "ratunek" not in w["raz"]:
        w["raz"].append("ratunek")
        w["st"] += 25
    return obr, uzyli, False if w["st"] <= 0 or t >= MAKS else None


def prognoza(d: list, b: dict, wrog: dict) -> dict:
    """Cała walka naprzód: {ok, st (płomień na końcu), hp (ile % życia zostało demonowi), t}."""
    w = nowa(wrog)
    while True:
        k = tyk(w, d, b, wrog)[2]
        if k is not None:
            return {"ok": k, "st": max(0, round(w["st"])), "hp": max(1, round(100 * w["hp"] / w["max"])) if not k else 0, "t": w["t"]}
