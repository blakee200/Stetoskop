"""Gra w dodatku: postacie, jajka, spotkania, poziomy i nagrody za naukę. Bez okien (te są w okno_gry.py).

Jak to działa:
- Źródłem prawdy jest historia odpowiedzi z Anki (revlog), więc liczy się też nauka na telefonie i na drugim komputerze.
  Każdy dzień ma liczbę punktów; w stanie gry jest zapisane, ile z nich już rozliczono. Cofnięcie i ponowienie odpowiedzi nic nie daje.
- Ocena odpowiedzi („Znowu”…„Łatwe”) NIE zmienia nagrody, żeby gra nie zachęcała do zawyżania ocen. Nie ma kar ani utraty postaci.
- Stan leży w konfiguracji kolekcji pod kluczem KLUCZ i wędruje przez AnkiWeb. Na konto i stronę Stetoskopu nic stąd nie idzie.
  AnkiWeb przenosi całą konfigurację naraz, więc telefon ze starszą kopią potrafi cofnąć stan. Dlatego każdy zapis ma numer „rev”,
  a komputer trzyma u siebie kopię: wygrywa wyższy numer (`nowszy`), a punkty i tak doliczą się z historii.
- Losowania zależą od ziarna i numeru jajka lub spotkania, więc ta sama nauka daje ten sam wynik na każdym urządzeniu.

Wszystkie liczby do strojenia są w stałych poniżej; tempo sprawdza symulacja w testy_gra.py.
"""

from __future__ import annotations

import json
import math
import random
import time
from datetime import date, timedelta
from statistics import median

try:
    from .postacie import KOLEKCJE, POSTACIE, RZADKOSCI, STARTERY
except ImportError:  # testy_gra.py wczytuje ten plik bez pakietu
    from postacie import KOLEKCJE, POSTACIE, RZADKOSCI, STARTERY

KLUCZ = "stetoskop:gra"
OKNO_DNI = 30  # z tylu dni wstecz dolicza spóźnione odpowiedzi (telefon zsynchronizowany później)
MIN_CZAS = 800  # ms; szybsze odpowiedzi to przeklikiwanie
PKT_NOWA, PKT_POWTORKA, PKT_INNA, MAX_DODATKOWYCH = 3, 2, 1, 2  # dodatkowe = kolejne odpowiedzi na tę samą kartę w tym samym dniu

# jajka: nazwa, ile punktów do wyklucia (przy celu 160 kart dziennie; przy mniejszym celu proporcjonalnie mniej, od 0,3 do 1,2), szanse na rzadkości 0–3
JAJKA = {
    "zwykle": ("Zwykłe jajko", 300, (55, 32, 11, 2)),
    "rzadkie": ("Rzadkie jajko", 450, (0, 65, 29, 6)),
    "epickie": ("Epickie jajko", 700, (0, 0, 82, 18)),
    "legendarne": ("Legendarne jajko", 1000, (0, 0, 0, 100)),
}
INKUBATORY = (1, 3, 8)  # poziom gracza, od którego jest 1., 2. i 3. miejsce
DRUZYNA = (1, 4, 10)
PECH = {2: 12, 3: 40}  # najpóźniej w tylu jajkach z rzędu pojawia się epicka / legendarna
ZLOTA = 50  # jedna na tyle postaci ma złoty wariant
GWIAZDKI = (1, 3, 6, 10, 15)  # ile powtórzonych egzemplarzy na kolejne gwiazdki
MAX_POZIOM = 50
XP_POSTACI = (2, 3, 4, 5)  # doświadczenie na poziom n = XP_POSTACI[rzadkość] · (n − 1)²
PROGI_FORM = {2: (20,), 3: (16, 36)}  # poziom postaci, na którym pojawia się kolejna forma
SPOTKANIA = (62, 28, 8, 2)
CENA_BILETOW = (2, 3, 5, 8)  # ile biletów kosztuje dołączenie spotkanej postaci
MONETY_ZA_DUPLIKAT = (5, 12, 30, 80)
CENA_POSTACI = (150, 300, 700, 1800)
SKLEP = {"bilet": ("Bilet do drużyny", 25), "cukierek": ("Cukierek treningowy", 30), "termofor": ("Termofor do jajka", 40), "zwykle": ("Zwykłe jajko", 90), "rzadkie": ("Rzadkie jajko", 220), "zeton": ("Żeton do automatu", 80), "wybrane": ("Jajko z wybranej kolekcji", 130)}
CUKIEREK_XP, TERMOFOR_PKT = 120, 100
SERIA_KART = 10  # tyle kart dziennie podtrzymuje serię
SERIA_NAGRODY = {3: "bilety", 7: "rzadkie", 14: "rzadkie", 30: "epickie", 60: "epickie", 100: "legendarne"}  # potem co 50 dni epickie
POKONANIE_XP, POKONANIE_MONETY = 25, 6
PRZEWAGA = {"U": "S", "S": "C", "C": "U"}

# premie w procentach. Każda postać w drużynie daje zdolność swojego typu: wartość według rzadkości, a gwiazdka dodaje 1/5 tej wartości
ZDOLNOSCI = {"S": ("atak", (4, 6, 9, 14)), "U": ("xp", (4, 6, 9, 14)), "C": ("monety", (6, 9, 13, 20))}
PREMIE = {"atak": "siła ataku", "xp": "doświadczenie drużyny", "monety": "monety z walk i wypraw", "jajka": "tempo wykluwania", "radar": "rzadsze spotkania", "wyprawy": "krótsze wyprawy", "zetony": "tempo zbierania żetonów"}
WIEZ = {2: 6, 3: 15}  # tyle postaci z tego samego tytułu w drużynie → premia do tempa wykluwania
MIESZANA = 8  # trzy różne typy w drużynie → premia do ataku i doświadczenia
WYPOSAZENIE = {  # id: (nazwa, premia, procent za każdy stopień)
    "lampy": ("Lampy grzewcze", "jajka", 3),
    "notatnik": ("Notatnik trenera", "xp", 5),
    "sakiewka": ("Sakiewka", "monety", 6),
    "radar": ("Radar", "radar", 10),
    "mapy": ("Mapy okolicy", "wyprawy", 5),
    "skarbonka": ("Skarbonka", "zetony", 6),
}
CENY_WYP = (150, 300, 500, 800, 1200)

# tropienie: ślady zbierają się same, a gdy jest ich dość, tropiona postać dołącza
SLADY = (30, 60, 130, 300)
POZLOTA = (30, 1500)  # od którego poziomu postaci i za ile monet można kupić złoty wariant
SLAD_SPOTKANIE, SLAD_JAJKO = 1, 2

# wyprawy: postacie spoza drużyny. Długość w punktach (przy celu 160 kart, skaluje się jak jajka); nagroda: (co, ile), a świetny wynik daje drugą
WYPRAWY = {
    "dyzur": ("Nocny dyżur", 260, ("monety", 25), ("monety", 60)),
    "targ": ("Targ staroci", 380, ("zetony", 1), ("zetony", 2)),
    "oboz": ("Obóz treningowy", 320, ("cukierki", 1), ("cukierki", 3)),
    "zrodla": ("Gorące źródła", 380, ("termofory", 1), ("termofory", 3)),
    "slady": ("Świeże ślady", 420, ("slady", 5), ("slady", 12)),
    "gniazdo": ("Opuszczone gniazdo", 1100, ("zwykle", 1), ("rzadkie", 1)),
}
MIEJSCA_WYPRAW = (2, 6, 12)  # poziom gracza
OFERT, ZALOGA = 3, 3
BOSS_OSLABIENIE = 8  # o tyle setnych karty mocniej trafia każdy punkt za każdą postać w drużynie z przewagą nad przeciwnikiem tygodnia
BOSS_ETAPY = (("bilety", 2), ("cukierki", 2))  # nagrody po 1/3 i 2/3 życia
RZECZ = {"monety": ("moneta", "monety", "monet"), "bilety": ("bilet", "bilety", "biletów"), "cukierki": ("cukierek", "cukierki", "cukierków"), "termofory": ("termofor", "termofory", "termoforów"), "slady": ("ślad", "ślady", "śladów"), "zetony": ("żeton", "żetony", "żetonów")}


# automaty z kapsułami: postacie za żetony zdobywane nauką (nigdy za prawdziwe pieniądze)
KAPSULA = (62, 29, 8, 1)  # szanse na rzadkości 0–3
PKT_ZETON = 400  # żeton za tyle punktów (przy celu 160 kart, skaluje się jak jajka)
DZIESIEC = 9  # tyle żetonów kosztuje dziesięć losów
GWARANCJA = {2: 10, 3: 80}  # najpóźniej w tylu kapsułach z rzędu pojawia się epicka / legendarna; licznik wspólny dla automatów
CO_ILE_WYBOR = 25  # co tyle kapsuł jest kapsuła wyboru: jedna z trzech pokazanych postaci
SLADY_ZA_DUPLIKAT = (1, 2, 4, 10)
TROP_RAZY = 3  # tyle razy częściej wypada tropiona postać
AUTOMATY = {"staly": "Stary automat", "tydzien": "Automat tygodnia", "dzien": "Automat dnia"}
ODMIANY_DNIA = ("typ", "tytul", "zloto", "nowe")  # co potrafi automat dnia
ZLOTA_W_ZLOTYM = 10


def odmiana(n: int, jeden: str, dwa: str, piec: str) -> str:
    return jeden if n == 1 else dwa if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14 else piec


def ile_czego(co: str, n: int) -> str:
    return JAJKA[co][0].lower() if co in JAJKA else f"{n} {odmiana(n, *RZECZ[co])}"


# ---------------------------------------------------------------- poziomy


def poziom_gracza(pkt: int) -> int:
    return (1 + math.isqrt(1 + 4 * (pkt // 75))) // 2


def prog_gracza(n: int) -> int:
    """Suma punktów potrzebna na poziom n."""
    return 75 * n * (n - 1)


def prog_postaci(r: int, n: int) -> int:
    return XP_POSTACI[r] * (n - 1) ** 2


def poziom_postaci(r: int, xp: int) -> int:
    return min(MAX_POZIOM, 1 + math.isqrt(xp // XP_POSTACI[r]))


def gwiazdki(egz: int) -> int:
    return sum(egz >= x for x in GWIAZDKI)


def opis(s: dict, pid: str) -> dict:
    """Wszystko, co okno musi wiedzieć o postaci (także nieposiadanej)."""
    p, w = POSTACIE[pid], s["postacie"].get(pid)
    o = {**p, "ma": bool(w), "nazwa": p["formy"][0], "poziom": 0, "forma": 0, "gw": 0, "zlota": False}
    if w:
        n = poziom_postaci(p["r"], w["x"])
        f = sum(n >= x for x in PROGI_FORM[len(p["formy"])])
        o.update(poziom=n, forma=f, nazwa=p["formy"][f], gw=gwiazdki(w.get("e", 0)), zlota=bool(w.get("z")), xp=w["x"])
        o["nast"] = prog_postaci(p["r"], n + 1) if n < MAX_POZIOM else None
    return o


# ---------------------------------------------------------------- stan


def nowa_gra(starter: str, dzis: str, ziarno: int | None = None) -> dict:
    assert starter in STARTERY
    s = {
        "v": 1, "rev": 0, "ziarno": ziarno if ziarno is not None else random.SystemRandom().randrange(2**31), "start": dzis, "pkt": 0, "roz": {}, "monety": 50, "bilety": 3, "cukierki": 0, "termofory": 0,
        "postacie": {starter: {"x": 0, "e": 0, "d": dzis}}, "druzyna": [starter], "jajka": [], "njaj": 0, "tempo": 0.3, "pech": [0, 0], "spot": None, "nspot": 0,
        "cele": {}, "zad": {}, "tyg": {}, "seria": [0, 0, 0], "sn": [], "odzn": {}, "licz": {"karty": 0, "wyklute": 0, "spotkania": 0, "rekruci": 0, "czysto": 0, "plan": 0, "cele": 0, "boss": 0, "formy": 0},
        "kup": {}, "min_bilet": 0, "log": [],
    }  # fmt: skip
    dodaj_jajko(s, "zwykle")
    return uzupelnij(s)


def uzupelnij(s: dict) -> dict:
    """Dokłada pola, których nie ma w zapisie ze starszej wersji. „v” zostaje, żeby starszy dodatek na drugim komputerze dalej czytał ten sam stan."""
    for k, v in {"wyp": {}, "slady": 0, "trop": None, "wypr": [], "wzlec": {}, "nwyp": 0, "ak": {"xp": 0, "jajka": 0}, "zetony": 10, "zp": 0, "gacha": {"n": 0, "pech": [0, 0], "gw": [], "wybor": 0, "opcje": [], "nw": 0, "darmo": "", "dz": None, "tyg": None}}.items():
        s.setdefault(k, v)
    for k in ("wyprawy", "swietne", "tropy", "losy", "losy3", "wybory"):
        s["licz"].setdefault(k, 0)
    return s


def los(s: dict, *klucz) -> random.Random:
    return random.Random(":".join(map(str, (s["ziarno"], *klucz))))


def kolekcje(s: dict) -> list:
    n = poziom_gracza(s["pkt"])
    return [k for k, (_, p, _l) in KOLEKCJE.items() if p <= n]


def miejsca(s: dict, progi: tuple) -> int:
    n = poziom_gracza(s["pkt"])
    return sum(n >= p for p in progi)


def zdolnosc(s: dict, pid: str) -> tuple:
    """(premia, procent), które ta postać daje w drużynie."""
    p = POSTACIE[pid]
    co, ile = ZDOLNOSCI[p["typ"]]
    return co, round(ile[p["r"]] * (1 + 0.2 * gwiazdki(s["postacie"].get(pid, {}).get("e", 0))))


def zrodla_premii(s: dict, druzyna: list | None = None) -> list:
    """[(premia, procent, skąd)] z drużyny i wyposażenia."""
    d = [i for i in (druzyna if druzyna is not None else s["druzyna"]) if i in POSTACIE]
    out = [(*zdolnosc(s, i), opis(s, i)["nazwa"]) for i in d]
    for tytul in dict.fromkeys(POSTACIE[i]["z"] for i in d):
        n = sum(POSTACIE[i]["z"] == tytul for i in d)
        if n in WIEZ:
            out.append(("jajka", WIEZ[n], f"więź: {tytul}"))
    if len({POSTACIE[i]["typ"] for i in d}) == 3:
        out += [("atak", MIESZANA, "trzy różne typy"), ("xp", MIESZANA, "trzy różne typy")]
    return out + [(co, st * s["wyp"][k], n) for k, (n, co, st) in WYPOSAZENIE.items() if s["wyp"].get(k)]


def premie(s: dict, druzyna: list | None = None) -> dict:
    out = dict.fromkeys(PREMIE, 0)
    for co, ile, _ in zrodla_premii(s, druzyna):
        out[co] += ile
    return out


def _monety(s: dict, ile: int) -> int:
    """Monety z walk, wypraw i powtórzonych postaci, razem z premią."""
    n = round(ile * (1 + premie(s)["monety"] / 100))
    s["monety"] += n
    return n


def dodaj_jajko(s: dict, rodzaj: str, kol: str | None = None) -> None:
    s["njaj"] += 1
    s["jajka"].append({"n": s["njaj"], "r": rodzaj, "k": kol, "p": 0, "c": round(JAJKA[rodzaj][1] * s["tempo"])})


def _losuj_rzadkosc(r: random.Random, szanse) -> int:
    return r.choices(range(4), weights=szanse)[0]


def _losuj_postac(s: dict, r: random.Random, rz: int, kol: list, nowa_szansa: bool = True) -> str:
    pula = [i for i, p in POSTACIE.items() if p["k"] in kol and p["r"] == rz]
    x = r.choice(pula)
    return r.choice(pula) if nowa_szansa and x in s["postacie"] else x  # druga próba, gdy trafi się powtórka


def _zdobadz(s: dict, pid: str, dzien: str, r: random.Random, skad: str, ev: list, zlota_na: int = ZLOTA) -> None:
    p, w = POSTACIE[pid], s["postacie"].get(pid)
    zlota = r.randrange(zlota_na) == 0
    n = p["formy"][0]
    if w is None:
        s["postacie"][pid] = {"x": 0, "e": 0, "d": dzien, **({"z": 1} if zlota else {})}
        ev.append(("nowa", f"{skad}: {n} ({RZADKOSCI[p['r']]}{', złoty wariant' if zlota else ''}, {p['z']})"))
        if len(s["druzyna"]) < miejsca(s, DRUZYNA):
            s["druzyna"].append(pid)
        return
    przed = gwiazdki(w["e"])
    w["e"] += 1
    m = _monety(s, MONETY_ZA_DUPLIKAT[p["r"]])
    if zlota and not w.get("z"):
        w["z"] = 1
        ev.append(("nowa", f"{skad}: {n} w złotym wariancie"))
    elif gwiazdki(w["e"]) > przed:
        ev.append(("gwiazdka", f"{skad}: {n} ma {gwiazdki(w['e'])}. gwiazdkę"))
    else:
        ev.append(("duplikat", f"{skad}: {n} jeszcze raz (+{m} monet)"))


def _wykluj(s: dict, j: dict, dzien: str, ev: list) -> None:
    s["jajka"].remove(j)
    s["licz"]["wyklute"] += 1
    r = los(s, "jajko", j["n"])
    rz = _losuj_rzadkosc(r, JAJKA[j["r"]][2])
    s["pech"] = [s["pech"][0] + 1, s["pech"][1] + 1]
    if s["pech"][1] >= PECH[3]:
        rz = 3
    elif s["pech"][0] >= PECH[2]:
        rz = max(rz, 2)
    if rz >= 2:
        s["pech"][0] = 0
    if rz == 3:
        s["pech"][1] = 0
    _zdobadz(s, _losuj_postac(s, r, rz, [j["k"]] if j["k"] else kolekcje(s)), dzien, r, "Z jajka", ev)
    _slady(s, SLAD_JAJKO, dzien, ev)


def _nowe_spotkanie(s: dict) -> None:
    s["nspot"] += 1
    r = los(s, "spotkanie", s["nspot"])
    x = premie(s)["radar"] / 100  # radar zabiera część szans zwykłym postaciom i oddaje rzadszym
    a, b, c, d = SPOTKANIA
    pid = _losuj_postac(s, r, _losuj_rzadkosc(r, (a * (1 - 0.5 * x), b + a * 0.3 * x, c + a * 0.15 * x, d + a * 0.05 * x)), kolekcje(s))
    n = max(1, opis(s, s["druzyna"][0])["poziom"] + r.randint(-3, 3))
    hp = round((60 + 15 * POSTACIE[pid]["r"]) * (1 + n / 50))
    s["spot"] = {"id": pid, "n": n, "hp": hp, "max": hp}


def _koniec_spotkania(s: dict, dzien: str, ev: list) -> None:
    sp = s["spot"]
    p, r = POSTACIE[sp["id"]], los(s, "wynik", s["nspot"])
    s["licz"]["spotkania"] += 1
    if sp["id"] not in s["postacie"] and s["bilety"] >= CENA_BILETOW[p["r"]] and p["r"] >= s["min_bilet"]:
        s["bilety"] -= CENA_BILETOW[p["r"]]
        s["licz"]["rekruci"] += 1
        _zdobadz(s, sp["id"], dzien, r, "Spotkanie", ev)
    else:
        m = _monety(s, POKONANIE_MONETY + 4 * p["r"])
        _xp(s, s["druzyna"][0], POKONANIE_XP + 10 * p["r"], ev)
        lup = r.random()
        co = "bilety" if lup < 0.1 else "cukierki" if lup < 0.2 else "termofory" if lup < 0.27 else ""
        if co:
            s[co] += 1
        ev.append(("walka", f"Pokonany przeciwnik: {p['formy'][0]}, poz. {sp['n']} (+{m} monet{', ' + {'bilety': 'bilet', 'cukierki': 'cukierek', 'termofory': 'termofor'}[co] if co else ''})"))
    _slady(s, SLAD_SPOTKANIE, dzien, ev)
    _nowe_spotkanie(s)


def _slady(s: dict, ile: int, dzien: str, ev: list) -> None:
    """Ślady zbierają się także bez wybranego tropu (najwyżej tyle, ile kosztuje legendarna), więc zmiana zdania nic nie kosztuje."""
    s["slady"] = min(SLADY[3], s["slady"] + ile)
    pid = s["trop"]
    if pid and (pid in s["postacie"] or pid not in POSTACIE):  # dołączyła inną drogą
        s["trop"] = pid = None
    if pid and s["slady"] >= SLADY[POSTACIE[pid]["r"]]:
        s["slady"] -= SLADY[POSTACIE[pid]["r"]]
        s["trop"] = None
        s["licz"]["tropy"] += 1
        _zdobadz(s, pid, dzien, los(s, "trop", s["licz"]["tropy"]), "Wytropiona", ev)


def sila(s: dict, przeciwnik: str | None = None) -> float:
    """Ile punktów obrażeń daje jeden punkt nauki."""
    o = opis(s, s["druzyna"][0])
    m = (1 + o["poziom"] / 50) * (1 + 0.04 * o["gw"]) * (1 + premie(s)["atak"] / 100)
    if przeciwnik:
        t = POSTACIE[przeciwnik]["typ"]
        m *= 1.25 if PRZEWAGA[o["typ"]] == t else 0.85 if PRZEWAGA[t] == o["typ"] else 1
    return m


def _xp(s: dict, pid: str, ile: int, ev: list) -> None:
    w, p = s["postacie"][pid], POSTACIE[pid]
    szczyt = prog_postaci(p["r"], MAX_POZIOM)
    if w["x"] >= szczyt:
        return
    if poziom_postaci(p["r"], w["x"]) == poziom_postaci(p["r"], w["x"] + ile):
        w["x"] = min(szczyt, w["x"] + ile)
        return
    przed = opis(s, pid)
    w["x"] = min(szczyt, w["x"] + ile)
    po = opis(s, pid)
    if po["forma"] > przed["forma"]:
        s["licz"]["formy"] += po["forma"] - przed["forma"]
        ev.append(("forma", f"Ewolucja: {przed['nazwa']} → {po['nazwa']}"))
    elif po["poziom"] // 10 > przed["poziom"] // 10:
        ev.append(("poziom", f"{po['nazwa']} ma poziom {po['poziom']}"))


def _punkty(s: dict, ile: int, dzien: str, ev: list, tyg: dict | None = None) -> None:
    """Rozdziela punkty: poziom gracza, doświadczenie drużyny, inkubatory, wyprawy, spotkanie i przeciwnika tygodnia.
    Po jednym, żeby wynik nie zależał od wielkości porcji; ułamki premii czekają w s["ak"] jako setne."""
    poz = poziom_gracza(s["pkt"])
    obr = pr = oslab = None
    stan: tuple = ()
    zeton = round(PKT_ZETON * s["tempo"]) * 100
    for _ in range(ile):
        s["pkt"] += 1
        if s["pkt"] >= prog_gracza(poz + 1):
            poz += 1
            _awans(s, poz, ev)
        if pr is None or stan != (len(ev), len(s["druzyna"])):  # premie zmienia tylko coś, co zostawia zdarzenie
            pr, stan = premie(s), (len(ev), len(s["druzyna"]))
            oslab = sum(PRZEWAGA[POSTACIE[i]["typ"]] == POSTACIE[tyg["id"]]["typ"] for i in s["druzyna"] if i in POSTACIE) * BOSS_OSLABIENIE if tyg else 0
        dod = {}
        for k in ("xp", "jajka"):
            s["ak"][k] += pr[k]
            dod[k], s["ak"][k] = divmod(s["ak"][k], 100)
        s["zp"] += 100 + pr["zetony"]
        if s["zp"] >= zeton:
            s["zp"] -= zeton
            s["zetony"] += 1
        if oslab:
            tyg["d"] = tyg.get("d", 0) + oslab
        for i, pid in enumerate(s["druzyna"]):
            if i == 0 or s["pkt"] % 2 == 0:  # pierwsza postać dostaje wszystko, pozostałe połowę
                _xp(s, pid, 1 + dod["xp"], ev)
        for j in s["jajka"][: sum(poz >= x for x in INKUBATORY)]:
            j["p"] += 1 + dod["jajka"]
            if j["p"] >= j["c"]:
                _wykluj(s, j, dzien, ev)
        for w in list(s["wypr"]):
            w["p"] += 1
            if w["p"] >= w["c"]:
                _koniec_wyprawy(s, w, dzien, ev)
        if not s["spot"]:
            _nowe_spotkanie(s)
            obr = None
        if obr is None or s["pkt"] % 10 == 0:
            obr = sila(s, s["spot"]["id"])
        s["spot"]["hp"] = round(s["spot"]["hp"] - obr, 2)
        if s["spot"]["hp"] <= 0:
            _koniec_spotkania(s, dzien, ev)
            obr = None


def _awans(s: dict, n: int, ev: list) -> None:
    s["monety"] += 20
    s["bilety"] += 1
    s["zetony"] += 1
    if n % 5 == 0:
        dodaj_jajko(s, "rzadkie")
    nowe = [x[0] for x in KOLEKCJE.values() if x[1] == n]
    extra = [f"nowa kolekcja „{x}”" for x in nowe] + (["kolejny inkubator"] if n in INKUBATORY else []) + (["miejsce w drużynie"] if n in DRUZYNA else []) + (["miejsce na wyprawę"] if n in MIEJSCA_WYPRAW else []) + (["rzadkie jajko"] if n % 5 == 0 else [])
    ev.append(("awans", f"Poziom gracza {n}: 20 monet, bilet, żeton" + "".join(", " + x for x in extra)))


# ---------------------------------------------------------------- wyprawy


def na_wyprawie(s: dict) -> set:
    return {i for w in s["wypr"] for i in w["zal"]}


def wolne(s: dict) -> list:
    """Kto może iść na wyprawę: postacie spoza drużyny i innych wypraw."""
    zaj = na_wyprawie(s) | set(s["druzyna"])
    return [i for i in s["postacie"] if i in POSTACIE and i not in zaj]


def oferty_wypraw(s: dict, dzis: str) -> list:
    """Trzy wyprawy na dziś: [{nr, id, typ (kto się najlepiej nadaje), c (długość), wzieta}]."""
    r = los(s, "wyprawy", dzis)
    rodz = r.sample(list(WYPRAWY), OFERT)
    krocej = 1 - premie(s)["wyprawy"] / 100
    return [{"nr": i, "id": k, "typ": r.choice("USC"), "c": max(20, round(WYPRAWY[k][1] * s["tempo"] * krocej)), "wzieta": i in s["wzlec"].get(dzis, [])} for i, k in enumerate(rodz)]


def nadaje_sie(s: dict, pid: str, typ: str) -> int:
    """Ile procent szansy na świetny wynik dokłada ta postać."""
    o = opis(s, pid)
    return 3 + (9 if o["typ"] == typ else 0) + 2 * o["r"] + o["poziom"] // 8


def szansa(s: dict, zal: list, typ: str) -> int:
    return min(90, sum(nadaje_sie(s, i, typ) for i in zal))


def najlepsza_zaloga(s: dict, typ: str) -> list:
    return sorted(wolne(s), key=lambda i: (-nadaje_sie(s, i, typ), i))[:ZALOGA]


def wyslij(s: dict, nr: int, zal: list, dzis: str) -> list:
    of = next((o for o in oferty_wypraw(s, dzis) if o["nr"] == nr), None)
    if not of or of["wzieta"]:
        raise NieMozna("Ta wyprawa już wyruszyła.")
    if len(s["wypr"]) >= miejsca(s, MIEJSCA_WYPRAW):
        raise NieMozna("Wszystkie miejsca na wyprawy są zajęte.")
    zal = list(dict.fromkeys(zal))
    if not 1 <= len(zal) <= ZALOGA or not set(zal) <= set(wolne(s)):
        raise NieMozna("Wybierz od jednej do trzech postaci spoza drużyny.")
    s["nwyp"] += 1
    s["wzlec"].setdefault(dzis, []).append(nr)
    s["wypr"].append({"n": s["nwyp"], "id": of["id"], "typ": of["typ"], "zal": zal, "p": 0, "c": of["c"], "s": szansa(s, zal, of["typ"])})
    ev = [("wyprawa", f"Na wyprawę „{WYPRAWY[of['id']][0]}”: " + ", ".join(opis(s, i)["nazwa"] for i in zal))]
    _zapisz_log(s, ev)
    return ev


def _koniec_wyprawy(s: dict, w: dict, dzien: str, ev: list) -> None:
    s["wypr"].remove(w)
    nazwa, _, zwykla, swietna = WYPRAWY[w["id"]]
    ok = los(s, "wyprawa", w["n"]).random() * 100 < w["s"]
    co, ile = swietna if ok else zwykla
    s["licz"]["wyprawy"] += 1
    s["licz"]["swietne"] += ok
    if co in JAJKA:
        dodaj_jajko(s, co)
    elif co == "monety":
        ile = _monety(s, ile)
    elif co != "slady":
        s[co] += ile
    ev.append(("wyprawa", f"{nazwa}, {'świetny wynik' if ok else 'załoga wróciła'}: {ile_czego(co, ile)}"))
    for i in w["zal"]:
        if i in s["postacie"] and i in POSTACIE:
            _xp(s, i, w["c"] // 2, ev)
    if co == "slady":
        _slady(s, ile, dzien, ev)


# ---------------------------------------------------------------- automaty


def automat_dnia(s: dict, dzis: str) -> list:
    """[dzień, odmiana, szczegół]: codziennie inna zasada losowania."""
    x = s["gacha"]["dz"]
    if x and x[0] == dzis:
        return x
    r, otwarte = los(s, "automat", dzis), kolekcje(s)
    co = ODMIANY_DNIA[(date.fromisoformat(dzis).toordinal() + s["ziarno"]) % len(ODMIANY_DNIA)]
    ile: dict = {}
    for p in POSTACIE.values():
        if p["k"] in otwarte:
            ile.setdefault(p["z"], set()).add(p["r"])
    tytuly = sorted(z for z, rz in ile.items() if len(rz) == 4)
    tytuly = [z for z in tytuly if any(p["z"] == z and i not in s["postacie"] for i, p in POSTACIE.items())] or tytuly  # najpierw niepełne
    return [dzis, co, r.choice("USC") if co == "typ" else r.choice(tytuly) if co == "tytul" else ""]


def automat_tygodnia(s: dict, dzis: str) -> list:
    """[poniedziałek, kolekcja, epicka, legendarna]: jedna kolekcja i dwie gwiazdy tygodnia, w miarę możliwości takie, których jeszcze nie ma."""
    pon, x = tydzien(dzis), s["gacha"]["tyg"]
    if x and x[0] == pon:
        return x
    r = los(s, "gwiazdy", pon)
    kol = r.choice([k for k in kolekcje(s) if any(x[0] not in s["postacie"] for x in KOLEKCJE[k][2])] or kolekcje(s))  # najpierw niepełne

    def gwiazda(rz: int) -> str:
        pula = [i for i, p in POSTACIE.items() if p["k"] == kol and p["r"] == rz]
        return r.choice([i for i in pula if i not in s["postacie"]] or pula)

    return [pon, kol, gwiazda(2), gwiazda(3)]


def pula_automatu(s: dict, ktory: str, dzis: str) -> list:
    otwarte = kolekcje(s)
    if ktory == "tydzien":
        kol = automat_tygodnia(s, dzis)[1]
        return [i for i, p in POSTACIE.items() if p["k"] == kol]
    _, co, arg = automat_dnia(s, dzis) if ktory == "dzien" else ("", "", "")
    return [i for i, p in POSTACIE.items() if p["k"] in otwarte and (co != "typ" or p["typ"] == arg) and (co != "tytul" or p["z"] == arg)]


def darmowy(s: dict, dzis: str) -> bool:
    return s["gacha"]["darmo"] != dzis


def cena_losu(s: dict, ktory: str, ile: int, dzis: str) -> int:
    return 0 if ktory == "dzien" and ile == 1 and darmowy(s, dzis) else DZIESIEC if ile == 10 else ile


def do_gwarancji(s: dict) -> tuple:
    """Za ile kapsuł najpóźniej będzie epicka i legendarna."""
    a, b = s["gacha"]["pech"]
    return GWARANCJA[2] - a, GWARANCJA[3] - b


def _kapsula(s: dict, ktory: str, pula: list, dzis: str, ev: list) -> dict:
    g = s["gacha"]
    g["n"] += 1
    s["licz"]["losy"] += 1
    r = los(s, "kapsula", g["n"])
    rz = _losuj_rzadkosc(r, KAPSULA)
    if g["pech"][1] + 1 >= GWARANCJA[3]:
        rz = 3
    elif g["pech"][0] + 1 >= GWARANCJA[2]:
        rz = max(rz, 2)
    g["pech"] = [0 if rz >= 2 else g["pech"][0] + 1, 0 if rz == 3 else g["pech"][1] + 1]
    wybor = [i for i in pula if POSTACIE[i]["r"] == rz]
    co = automat_dnia(s, dzis)[1] if ktory == "dzien" else ""
    gwiazda = automat_tygodnia(s, dzis)[rz] if ktory == "tydzien" and rz >= 2 else ""
    szczescie = r.random()
    if gwiazda and gwiazda not in s["postacie"]:  # pół na pół, a po przegranej następnym razem na pewno
        if rz in g["gw"] or szczescie < 0.5:
            pid, g["gw"] = gwiazda, [x for x in g["gw"] if x != rz]
        else:
            pid, g["gw"] = r.choice([i for i in wybor if i != gwiazda] or [gwiazda]), [*g["gw"], rz]
    elif s["trop"] in wybor and szczescie < TROP_RAZY / (len(wybor) + TROP_RAZY - 1):
        pid = s["trop"]
    else:
        for _ in range(4 if co == "nowe" else 2):  # powtórka daje kolejną próbę
            pid = r.choice(wybor)
            if pid not in s["postacie"]:
                break
    nowa, gw, zl = pid not in s["postacie"], gwiazdki(s["postacie"].get(pid, {}).get("e", 0)), s["postacie"].get(pid, {}).get("z")
    _zdobadz(s, pid, dzis, r, "Automat", ev, ZLOTA_W_ZLOTYM if co == "zloto" else ZLOTA)
    slad = 0 if nowa else SLADY_ZA_DUPLIKAT[rz]
    _slady(s, slad, dzis, ev)
    s["licz"]["losy3"] += rz == 3
    if g["n"] % CO_ILE_WYBOR == 0:
        g["wybor"] += 1
        _opcje(s)
    w = s["postacie"][pid]
    # kapsuła czasem udaje gorszą i zmienia kolor dopiero przy otwieraniu
    return {"id": pid, "r": rz, "kolor": rz - 1 if rz and r.random() < 0.35 else rz, "nowa": nowa, "gw": gwiazdki(w["e"]) if gwiazdki(w["e"]) > gw else 0, "zl": bool(w.get("z")) and not zl, "slady": slad}


def losuj(s: dict, ktory: str, ile: int, dzis: str) -> tuple:
    """Zwraca (kapsuły, pozostałe zdarzenia). Wynik zależy od ziarna i numeru kapsuły, więc ponowne otwarcie okna go nie zmieni."""
    if ktory not in AUTOMATY or ile not in (1, 10):
        raise NieMozna("Nie ma takiego automatu.")
    cena, g = cena_losu(s, ktory, ile, dzis), s["gacha"]
    if s["zetony"] < cena:
        raise NieMozna(f"Brakuje {ile_czego('zetony', cena - s['zetony'])}.")
    g["dz"], g["tyg"] = automat_dnia(s, dzis), automat_tygodnia(s, dzis)
    if not cena:
        g["darmo"] = dzis
    s["zetony"] -= cena
    ev: list = []
    pula = pula_automatu(s, ktory, dzis)
    kaps = [_kapsula(s, ktory, pula, dzis, ev) for _ in range(ile)]
    _odznaki(s, None, ev)
    _zapisz_log(s, ev)
    return kaps, [(r, x) for r, x in ev if not x.startswith("Automat: ")]


def _opcje(s: dict) -> None:
    """Trzy postacie do kapsuły wyboru: rzadka, epicka i jeszcze jedna, czasem legendarna. Najpierw takie, których nie ma."""
    g = s["gacha"]
    if not g["wybor"] or g["opcje"]:
        return
    g["nw"] += 1
    r, out = los(s, "wybor", g["nw"]), []
    for rz in (1, 2, 3 if r.random() < 0.25 else 2):
        pula = [i for i, p in POSTACIE.items() if p["r"] == rz and p["k"] in kolekcje(s) and i not in out]
        out.append(r.choice([i for i in pula if i not in s["postacie"]] or pula))
    g["opcje"] = out


def wybierz(s: dict, pid: str, dzis: str) -> list:
    g = s["gacha"]
    if not g["wybor"] or pid not in g["opcje"]:
        raise NieMozna("Nie ma teraz kapsuły wyboru.")
    ev: list = []
    nr = g["nw"]
    g["wybor"] -= 1
    g["opcje"] = []
    s["licz"]["wybory"] += 1
    _zdobadz(s, pid, dzis, los(s, "wybrana", nr), "Kapsuła wyboru", ev)
    _slady(s, 0, dzis, ev)
    _opcje(s)
    _odznaki(s, None, ev)
    _zapisz_log(s, ev)
    return ev


# ---------------------------------------------------------------- zadania dnia, tygodnia, seria, odznaki


def seria(karty: dict, start: str, dzis: str) -> dict:
    """Seria dni z nauką. Jeden wolny dzień na początek i kolejny za każde 7 dni serii (w zapasie najwyżej 2); wolny dzień nie przerywa serii."""
    d, kon = date.fromisoformat(start), date.fromisoformat(dzis)
    ile, zapas, rekord, pocz = 0, 1, 0, None
    while d <= kon:
        ds = d.isoformat()
        if karty.get(ds, 0) >= SERIA_KART:
            ile += 1
            pocz = pocz or ds
            zapas = min(2, zapas + 1) if ile % 7 == 0 else zapas
            rekord = max(rekord, ile)
        elif d == kon:
            pass  # dzisiejszy dzień jeszcze trwa
        elif ile and zapas:
            zapas -= 1
        else:
            ile, pocz = 0, None
        d += timedelta(days=1)
    return {"ile": ile, "zapas": zapas, "rekord": rekord, "pocz": pocz}


def cel_dnia(karty: dict, dzien: str) -> int:
    """70% zwykłego dnia z ostatnich dwóch tygodni, więc cel rośnie i maleje razem z planem."""
    d = date.fromisoformat(dzien)
    x = [n for n in (karty.get((d - timedelta(days=i)).isoformat(), 0) for i in range(1, 15)) if n >= SERIA_KART]
    return max(20, min(250, round(0.7 * median(x) / 5) * 5)) if len(x) >= 3 else 40


def _nagroda(s: dict, dzien: str, co: str, ev: list, tekst: str, monety: int = 0, bilety: int = 0, jajko: str = "", kol: str | None = None, zetony: int = 0) -> None:
    s["zad"].setdefault(dzien, []).append(co)
    s["monety"] += monety
    s["bilety"] += bilety
    s["zetony"] += zetony
    if jajko:
        dodaj_jajko(s, jajko, kol)
    cz = ([f"{monety} monet"] if monety else []) + ([f"bilety: {bilety}"] if bilety else []) + ([ile_czego("zetony", zetony)] if zetony else []) + ([JAJKA[jajko][0].lower()] if jajko else [])
    ev.append(("zadanie", f"{tekst}: " + ", ".join(cz)))


def zadania(s: dict, f: dict, dzien: str) -> list:
    """Zadania dnia: [(id, nazwa, zrobione, jest, cel)]. Stan powtórek i planu znamy tylko dla dzisiaj."""
    k = f["dni"].get(dzien, {}).get("k", 0)
    zr = s["zad"].get(dzien, [])
    cel = s["cele"].get(dzien) or cel_dnia(f["karty"], dzien)
    out = [("rozgrzewka", "Rozgrzewka", "rozgrzewka" in zr or k >= 20, min(k, 20), 20), ("cel", "Cel dnia", "cel" in zr or k >= cel, min(k, cel), cel)]
    if dzien == f["dzis"]:
        cz = f.get("czysto") is True and f["dni"].get(dzien, {}).get("pow", 0) >= 10
        out.append(("czysto", "Wszystkie powtórki na dziś", "czysto" in zr or cz, int(cz or "czysto" in zr), 1))
        if f.get("plan") is not None or "plan" in zr:
            out.append(("plan", "Fiszki z planera na dziś", "plan" in zr or bool(f["plan"]), int(bool(f["plan"]) or "plan" in zr), 1))
        if cz and f.get("plan") is not False:  # gdy nie ma już czego się uczyć, cel też jest zaliczony
            out[1] = ("cel", "Cel dnia", True, cel, cel)
    return out


NAGRODY = {"rozgrzewka": dict(monety=10, bilety=1), "cel": dict(monety=20, jajko="zwykle"), "czysto": dict(monety=25, bilety=1, zetony=1), "plan": dict(monety=25, zetony=1)}


def tydzien(dzien: str) -> str:
    d = date.fromisoformat(dzien)
    return (d - timedelta(days=d.weekday())).isoformat()


def boss(s: dict, f: dict, pon: str) -> dict:
    """Przeciwnik tygodnia: legendarna postać z otwartej kolekcji; życie = pięć celów dnia. Zadaje mu obrażenia każda karta w tygodniu, a postacie z przewagą typu dodają swoje („d”, w setnych karty)."""
    t = s["tyg"].get(pon) or {"id": _losuj_postac(s, los(s, "boss", pon), 3, kolekcje(s), False), "hp": 5 * cel_dnia(f["karty"], pon)}
    d = date.fromisoformat(pon)
    od = max(pon, s["start"])
    jest = sum(f["karty"].get(x, 0) for x in ((d + timedelta(days=i)).isoformat() for i in range(7)) if x >= od)
    return {**t, "jest": t["hp"] if t.get("ok") else min(jest + t.get("d", 0) // 100, t["hp"])}


def _m(n: int):
    return lambda s, f: len(s["postacie"]) >= n


def _l(k: str, n: int):
    return lambda s, f: s["licz"][k] >= n


ODZNAKI = {  # id: (nazwa, opis, warunek(s, f), nagroda)
    "start": ("Pierwszy krok", "Wykluj pierwsze jajko", _l("wyklute", 1), dict(monety=20)),
    "k500": ("Pół tysiąca", "500 kart", _l("karty", 500), dict(monety=40)),
    "k2500": ("Maratończyk", "2500 kart", _l("karty", 2500), dict(jajko="rzadkie")),
    "k10000": ("Żelazna pamięć", "10 000 kart", _l("karty", 10000), dict(jajko="epickie")),
    "k30000": ("Chodzący atlas", "30 000 kart", _l("karty", 30000), dict(jajko="legendarne")),
    "p10": ("Ekipa", "10 postaci", _m(10), dict(monety=50)),
    "p50": ("Pełny przedział", "50 postaci", _m(50), dict(jajko="rzadkie")),
    "p100": ("Setka", "100 postaci", _m(100), dict(jajko="epickie")),
    "p200": ("Kustosz", "200 postaci", _m(200), dict(jajko="legendarne")),
    "forma": ("Przemiana", "Pierwsza ewolucja", _l("formy", 1), dict(monety=40)),
    "formy25": ("Szkoła przemian", "25 ewolucji", _l("formy", 25), dict(jajko="epickie")),
    "max": ("Szczyt", f"Postać na poziomie {MAX_POZIOM}", lambda s, f: any(opis(s, i)["poziom"] >= MAX_POZIOM for i in s["postacie"] if i in POSTACIE), dict(jajko="epickie")),
    "s7": ("Tydzień bez przerwy", "Seria 7 dni", lambda s, f: s["seria"][2] >= 7, dict(monety=50)),
    "s30": ("Miesiąc", "Seria 30 dni", lambda s, f: s["seria"][2] >= 30, dict(monety=150)),
    "s100": ("Sto dni", "Seria 100 dni", lambda s, f: s["seria"][2] >= 100, dict(monety=400)),
    "czysto7": ("Czyste konto", "7 razy wszystkie powtórki", _l("czysto", 7), dict(monety=60)),
    "czysto30": ("Zero zaległości", "30 razy wszystkie powtórki", _l("czysto", 30), dict(jajko="epickie")),
    "plan7": ("Zgodnie z planem", "7 razy fiszki z planera", _l("plan", 7), dict(monety=60)),
    "plan30": ("Plan to plan", "30 razy fiszki z planera", _l("plan", 30), dict(jajko="epickie")),
    "boss1": ("Pogromca", "Pierwszy przeciwnik tygodnia", _l("boss", 1), dict(monety=50)),
    "boss8": ("Dwa miesiące walk", "8 przeciwników tygodnia", _l("boss", 8), dict(jajko="epickie")),
    "wypr1": ("W drogę", "Pierwsza wyprawa", _l("wyprawy", 1), dict(monety=30)),
    "wypr50": ("Biuro podróży", "50 wypraw", _l("wyprawy", 50), dict(jajko="epickie")),
    "swietne10": ("Zgrana załoga", "10 wypraw ze świetnym wynikiem", _l("swietne", 10), dict(jajko="rzadkie")),
    "trop1": ("Dobry nos", "Pierwsza wytropiona postać", _l("tropy", 1), dict(monety=50)),
    "trop10": ("Detektyw", "10 wytropionych postaci", _l("tropy", 10), dict(jajko="epickie")),
    "los1": ("Pierwsza kapsuła", "Jeden los w automacie", _l("losy", 1), dict(monety=20)),
    "los100": ("Stały klient", "100 kapsuł", _l("losy", 100), dict(jajko="epickie")),
    "los500": ("Kolekcjoner kapsuł", "500 kapsuł", _l("losy", 500), dict(jajko="legendarne")),
    "los3": ("Szczęściarz", "Legendarna postać z automatu", _l("losy3", 1), dict(monety=80)),
    "wybor5": ("Własny gust", "5 kapsuł wyboru", _l("wybory", 5), dict(jajko="rzadkie")),
    "wiez": ("Zgrana paczka", "Trzy postacie z jednego tytułu w drużynie", lambda s, f: len(s["druzyna"]) == 3 and len({POSTACIE[i]["z"] for i in s["druzyna"] if i in POSTACIE}) == 1, dict(monety=60)),
    "sprzet": ("Oddział marzeń", "Całe wyposażenie na najwyższym stopniu", lambda s, f: all(s["wyp"].get(k, 0) >= len(CENY_WYP) for k in WYPOSAZENIE), dict(jajko="legendarne")),
    "legenda": ("Legenda", "Pierwsza legendarna postać", lambda s, f: any(POSTACIE[i]["r"] == 3 for i in s["postacie"] if i in POSTACIE), dict(monety=50)),
    "zlota": ("Złota edycja", "Postać w złotym wariancie", lambda s, f: any(w.get("z") for w in s["postacie"].values()), dict(monety=100)),
    **{f"pol:{k}": (f"Półmetek: {n}", "Połowa kolekcji", lambda s, f, k=k, n2=(len(lst) + 1) // 2: sum(POSTACIE[i]["k"] == k for i in s["postacie"] if i in POSTACIE) >= n2, dict(jajko="rzadkie", kol=k)) for k, (n, _, lst) in KOLEKCJE.items()},
    **{f"cal:{k}": (f"Komplet: {n}", "Cała kolekcja", lambda s, f, k=k, n2=len(lst): sum(POSTACIE[i]["k"] == k for i in s["postacie"] if i in POSTACIE) >= n2, dict(monety=300, jajko="legendarne")) for k, (n, _, lst) in KOLEKCJE.items()},
}  # fmt: skip


def rozlicz(s: dict, f: dict, teraz: int | None = None) -> list:
    """Dolicza wszystko, czego w grze jeszcze nie ma. Zmienia `s`, zwraca zdarzenia [(rodzaj, tekst)]. Drugie wywołanie z tymi samymi danymi nic nie robi.
    f = {dzis, dni: {dzień: {p: punkty, k: karty, pow: powtórki}} z okna OKNO_DNI, karty: {dzień: karty} z całej historii, czysto: bool|None, plan: bool|None}"""
    ev: list = []
    s["tempo"] = max(0.3, min(1.2, round(cel_dnia(f["karty"], f["dzis"]) / 160, 2)))
    for d in sorted(f["dni"]):
        x = f["dni"][d]
        if not s["start"] <= d <= f["dzis"]:
            continue
        bylo = s["roz"].get(d, [0, 0])
        pon = tydzien(d)
        if x["k"] and pon not in s["tyg"]:
            b = boss(s, f, pon)
            s["tyg"][pon] = {"id": b["id"], "hp": b["hp"]}
        if x["p"] > bylo[0]:
            _punkty(s, x["p"] - bylo[0], d, ev, s["tyg"].get(pon))
        s["licz"]["karty"] += max(0, x["k"] - bylo[1])
        nowe = [max(x["p"], bylo[0]), max(x["k"], bylo[1])]
        if nowe != bylo:
            s["roz"][d] = nowe
        if x["k"] and d not in s["cele"]:
            s["cele"][d] = cel_dnia(f["karty"], d)
        for zid, nazwa, ok, _, _ in zadania(s, f, d):
            if ok and zid not in s["zad"].get(d, []):
                _nagroda(s, d, zid, ev, nazwa, **NAGRODY[zid])
                if zid != "rozgrzewka":
                    s["licz"]["cele" if zid == "cel" else zid] += 1
        if x["k"]:
            b, t = boss(s, f, pon), s["tyg"][pon]
            for n, (co, ile) in enumerate(BOSS_ETAPY, 1):
                if t.get("e", 0) < n and b["jest"] * 3 >= b["hp"] * n and not t.get("ok"):
                    t["e"] = n
                    s[co] += ile
                    ev.append(("boss", f"Przeciwnik tygodnia, etap {n} z 3: {ile_czego(co, ile)}"))
            if b["jest"] >= b["hp"] and not t.get("ok"):
                t["ok"], t["e"] = 1, 3
                s["licz"]["boss"] += 1
                s["monety"] += 80
                s["zetony"] += 3
                dodaj_jajko(s, "rzadkie", POSTACIE[b["id"]]["k"])
                ev.append(("boss", f"Przeciwnik tygodnia pokonany: {POSTACIE[b['id']]['formy'][-1]} (80 monet, 3 żetony, rzadkie jajko z jego kolekcji)"))
    se = seria(f["karty"], s["start"], f["dzis"])
    s["seria"] = [se["ile"], se["zapas"], max(s["seria"][2], se["rekord"])]
    for n in [n for n in (*SERIA_NAGRODY, *range(150, se["ile"] + 1, 50)) if n <= se["ile"]]:
        if f"{se['pocz']}:{n}" not in s["sn"]:
            s["sn"] = [x for x in s["sn"] if x.startswith(se["pocz"])] + [f"{se['pocz']}:{n}"]
            co = SERIA_NAGRODY.get(n, "epickie")
            if co == "bilety":
                s["bilety"] += 2
            else:
                dodaj_jajko(s, co)
            ev.append(("seria", f"Seria {n} dni: " + ("2 bilety" if co == "bilety" else JAJKA[co][0].lower())))
    s["gacha"]["dz"], s["gacha"]["tyg"] = automat_dnia(s, f["dzis"]), automat_tygodnia(s, f["dzis"])  # zamrożone, bo awans otwiera kolekcje
    _odznaki(s, f, ev)
    stare = (date.fromisoformat(f["dzis"]) - timedelta(days=OKNO_DNI + 7)).isoformat()
    for k in ("roz", "cele", "zad", "tyg", "kup", "wzlec"):
        s[k] = {d: v for d, v in s[k].items() if d >= stare}
    _zapisz_log(s, ev, teraz)
    return ev


def _odznaki(s: dict, f: dict | None, ev: list) -> None:
    for i, (n, _, war, nag) in ODZNAKI.items():
        if i not in s["odzn"] and war(s, f):
            s["odzn"][i] = 1
            s["monety"] += nag.get("monety", 0)
            if nag.get("jajko"):
                dodaj_jajko(s, nag["jajko"], nag.get("kol"))
            cz = ([f"{nag['monety']} monet"] if nag.get("monety") else []) + ([JAJKA[nag["jajko"]][0].lower()] if nag.get("jajko") else [])
            ev.append(("odznaka", f"Odznaka „{n}”: " + ", ".join(cz)))


def _zapisz_log(s: dict, ev: list, teraz: int | None = None) -> None:
    t = teraz or int(time.time())
    s["log"] = (s["log"] + [[t, x] for _, x in ev])[-60:]


# ---------------------------------------------------------------- decyzje gracza


class NieMozna(Exception):
    pass


def ustaw_druzyne(s: dict, pid: str, miejsce: int) -> None:
    """Wstawia postać na miejsce (0 = prowadzi). Jeśli była już w drużynie, zamienia się miejscami."""
    if pid not in s["postacie"] or not 0 <= miejsce < miejsca(s, DRUZYNA):
        raise NieMozna("To miejsce w drużynie nie jest jeszcze dostępne.")
    if pid in na_wyprawie(s):
        raise NieMozna("Ta postać jest na wyprawie. Wróci, gdy ją skończy.")
    d = s["druzyna"]
    if pid in d:
        i, m = d.index(pid), min(miejsce, len(d) - 1)
        d[i], d[m] = d[m], d[i]
    elif miejsce < len(d):
        d[miejsce] = pid
    else:
        d.append(pid)


def wiezi(s: dict) -> list:
    """Więzi, które da się teraz ułożyć: [(tytuł, [postacie], procent)], najsilniejsze najpierw. Obecny skład pomija."""
    ile, zaj, tyt = miejsca(s, DRUZYNA), na_wyprawie(s), {}
    for i in s["postacie"]:
        if i in POSTACIE and i not in zaj:
            tyt.setdefault(POSTACIE[i]["z"], []).append(i)
    out = []
    for z, l in tyt.items():
        n = min(ile, len(l), 3)
        if n < 2:
            continue
        sklad = sorted(l, key=lambda i: (-POSTACIE[i]["r"], -s["postacie"][i]["x"], i))[:n]
        if set(sklad) != set(s["druzyna"]):
            out.append((z, sklad, WIEZ[n]))
    return sorted(out, key=lambda x: (-x[2], -sum(POSTACIE[i]["r"] for i in x[1]), x[0]))


def ustaw_wiez(s: dict, tytul: str) -> None:
    sklad = next((l for z, l, _ in wiezi(s) if z == tytul), None)
    if not sklad:
        raise NieMozna("Tej więzi nie da się teraz ułożyć.")
    reszta = [i for i in s["druzyna"] if i not in sklad]
    s["druzyna"] = (sklad + reszta)[: miejsca(s, DRUZYNA)]


def ustaw_trop(s: dict, pid: str | None, dzis: str) -> list:
    """Wybiera tropioną postać. Gdy śladów już wystarcza, dołącza od razu."""
    if pid and (pid not in POSTACIE or pid in s["postacie"] or POSTACIE[pid]["k"] not in kolekcje(s)):
        raise NieMozna("Tropić można tylko brakującą postać z otwartej kolekcji.")
    s["trop"] = pid or None
    ev: list = []
    _slady(s, 0, dzis, ev)
    _odznaki(s, None, ev)
    _zapisz_log(s, ev)
    return ev


def pozloc(s: dict, pid: str) -> list:
    if pid not in s["postacie"] or s["postacie"][pid].get("z"):
        raise NieMozna("Tej postaci nie da się pozłocić.")
    if opis(s, pid)["poziom"] < POZLOTA[0]:
        raise NieMozna(f"Pozłocić można postać od poziomu {POZLOTA[0]}.")
    if s["monety"] < POZLOTA[1]:
        raise NieMozna(f"Brakuje {POZLOTA[1] - s['monety']} monet.")
    s["monety"] -= POZLOTA[1]
    s["postacie"][pid]["z"] = 1
    ev = [("zloto", f"{opis(s, pid)['nazwa']} w złotym wariancie")]
    _odznaki(s, None, ev)
    _zapisz_log(s, ev)
    return ev


def ulepsz(s: dict, co: str) -> list:
    n = s["wyp"].get(co, 0)
    if co not in WYPOSAZENIE or n >= len(CENY_WYP):
        raise NieMozna("To wyposażenie ma już najwyższy stopień.")
    if s["monety"] < CENY_WYP[n]:
        raise NieMozna(f"Brakuje {CENY_WYP[n] - s['monety']} monet.")
    s["monety"] -= CENY_WYP[n]
    s["wyp"][co] = n + 1
    ev = [("sprzet", f"{WYPOSAZENIE[co][0]}: stopień {n + 1}")]
    _odznaki(s, None, ev)
    _zapisz_log(s, ev)
    return ev


def jajko_na_poczatek(s: dict, n: int) -> None:
    """Pierwsze jajka z listy są w inkubatorach. Postęp odłożonego jajka zostaje."""
    j = next((j for j in s["jajka"] if j["n"] == n), None)
    if j:
        s["jajka"].remove(j)
        s["jajka"].insert(0, j)


def oferta(s: dict, dzis: str) -> str | None:
    """Postać dnia do kupienia: taka, której jeszcze nie ma."""
    if dzis in s["kup"]:
        return None
    r = los(s, "oferta", dzis)
    pula = [i for i, p in POSTACIE.items() if p["k"] in kolekcje(s) and i not in s["postacie"]]
    return r.choice(pula) if pula else None


def kup(s: dict, co: str, dzis: str, kol: str | None = None) -> list:
    ev: list = []
    if co == "postac":
        pid = oferta(s, dzis)
        if not pid:
            raise NieMozna("Na dziś nie ma już postaci do kupienia.")
        cena = CENA_POSTACI[POSTACIE[pid]["r"]]
    else:
        cena = SKLEP[co][1]
    if s["monety"] < cena:
        raise NieMozna(f"Brakuje {cena - s['monety']} monet.")
    if co == "wybrane" and kol not in kolekcje(s):
        raise NieMozna("Ta kolekcja nie jest jeszcze otwarta.")
    s["monety"] -= cena
    if co == "postac":
        s["kup"][dzis] = pid
        _zdobadz(s, pid, dzis, los(s, "kupno", dzis), "Sklep", ev)
    elif co in JAJKA:
        dodaj_jajko(s, co)
    elif co == "wybrane":
        dodaj_jajko(s, "zwykle", kol)
    else:
        s[{"bilet": "bilety", "cukierek": "cukierki", "termofor": "termofory", "zeton": "zetony"}[co]] += 1
    _odznaki(s, None, ev)
    _zapisz_log(s, ev)
    return ev


def uzyj_cukierka(s: dict, pid: str) -> list:
    if not s["cukierki"] or pid not in s["postacie"]:
        raise NieMozna("Nie masz cukierków.")
    if opis(s, pid)["poziom"] >= MAX_POZIOM:
        raise NieMozna("Ta postać ma już najwyższy poziom.")
    ev: list = []
    s["cukierki"] -= 1
    _xp(s, pid, CUKIEREK_XP, ev)
    _odznaki(s, None, ev)
    _zapisz_log(s, ev)
    return ev


def uzyj_termoforu(s: dict, dzis: str) -> list:
    if not s["termofory"] or not s["jajka"]:
        raise NieMozna("Nie masz termoforu albo jajka.")
    ev: list = []
    s["termofory"] -= 1
    j = s["jajka"][0]
    j["p"] += TERMOFOR_PKT
    if j["p"] >= j["c"]:
        _wykluj(s, j, dzis, ev)
    _odznaki(s, None, ev)
    _zapisz_log(s, ev)
    return ev


# ---------------------------------------------------------------- Anki


def dzis_anki(col) -> str:
    """Dzień według lokalnego zegara z granicą z ustawień Anki (zwykle 4:00)."""
    return col.db.scalar("select date(? - ?, 'unixepoch', 'localtime')", int(time.time()), _granica(col))


def _granica(col) -> int:
    return int(col.get_config("rollover", 4) or 0) * 3600


def fakty(col, s: dict, czysto: bool | None = None, plan: bool | None = None) -> dict:
    """Historia odpowiedzi w postaci, której używa rozlicz(). Nic nie zmienia w kolekcji."""
    g, dzis = _granica(col), dzis_anki(col)
    war = f"ease > 0 and type in (0, 1, 2, 3) and time >= {MIN_CZAS}"
    hist = (date.fromisoformat(s["start"]) - timedelta(days=15)).isoformat()
    ms = f"{int(time.mktime(date.fromisoformat(hist).timetuple())) * 1000}"
    karty = dict(col.db.all(f"select date(id / 1000 - {g}, 'unixepoch', 'localtime') d, count(distinct cid) from revlog where id >= {ms} and {war} group by d"))
    od = max(s["start"], (date.fromisoformat(dzis) - timedelta(days=OKNO_DNI)).isoformat())
    ms = int(time.mktime(date.fromisoformat(od).timetuple())) * 1000
    dni: dict = {}
    for d, typ, n, _ in col.db.all(f"select date(id / 1000 - {g}, 'unixepoch', 'localtime') d, type, count(), min(id) from revlog where id >= {ms} and {war} group by d, cid"):
        x = dni.setdefault(d, {"p": 0, "k": 0, "pow": 0})  # typ pochodzi z pierwszej odpowiedzi dnia (min(id))
        x["p"] += (PKT_NOWA if typ == 0 else PKT_POWTORKA if typ == 1 else PKT_INNA) + min(MAX_DODATKOWYCH, n - 1)
        x["k"] += 1
        x["pow"] += typ != 0
    return {"dzis": dzis, "dni": {d: x for d, x in dni.items() if d >= od}, "karty": karty, "czysto": czysto, "plan": plan}


def nowszy(a, b) -> dict | None:
    """Nowszy z dwóch zapisów (kolekcja i kopia na komputerze)."""
    x = [s for s in (a, b) if isinstance(s, dict) and isinstance(s.get("rev"), int)]
    return max(x, key=lambda s: s["rev"], default=None)


def wczytaj(col, kopia: dict | None = None) -> dict | None:
    """Stan gry albo None, gdy gra jeszcze się nie zaczęła (lub została skasowana)."""
    s = nowszy(col.get_config(KLUCZ, None), kopia)
    return uzupelnij(json.loads(json.dumps(s))) if s and s.get("v") == 1 else None


def zapisz(col, s: dict) -> dict:
    """Zapisuje i zwraca kopię do schowania na komputerze. Nie czyści „Cofnij” w Anki."""
    s["rev"] += 1
    col.set_config(KLUCZ, s)
    return json.loads(json.dumps(s))


def zacznij(col, starter: str, kopia: dict | None = None) -> dict:
    s = nowa_gra(starter, dzis_anki(col))
    s["rev"] = (nowszy(col.get_config(KLUCZ, None), kopia) or {"rev": 0})["rev"]
    return s


def skasuj(col, kopia: dict | None = None) -> dict:
    """Zostawia znacznik z wyższym numerem, żeby drugi komputer nie przywrócił skasowanej gry ze swojej kopii."""
    z = {"v": 0, "rev": (nowszy(col.get_config(KLUCZ, None), kopia) or {"rev": 0})["rev"] + 1}
    col.set_config(KLUCZ, z)
    return z
