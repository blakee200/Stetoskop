"""Gra w dodatku „Ostatni Płomień”: nauka daje siłę do walki, skończone talie prowadzą przez krainy do Diabła, a za kryształy przyzywa się bohaterów. Bez okien.

Jak to działa:
- Źródłem prawdy jest historia odpowiedzi z Anki (revlog), więc liczy się też nauka na telefonie i na drugim komputerze.
  Każdy dzień ma liczbę punktów; w stanie gry jest zapisane, ile z nich już rozliczono. Cofnięcie i ponowienie odpowiedzi nic nie daje.
- Ocena odpowiedzi („Znowu”…„Łatwe”) NIE zmienia nagrody, żeby gra nie zachęcała do zawyżania ocen. Nie ma kar ani utraty czegokolwiek.
- Punkty zamieniają się w energię: kto zwykle robi mniej kart, dostaje jej z karty więcej (`mnoznik`), ale więcej nauki zawsze daje więcej.
  Cała reszta gry (walka, doświadczenie, kryształy, zlecenia) liczy się już tylko w energii.
- Fabuła idzie naprzód o krok za każdą skończoną partię talii na dany dzień (f["czesci"]): siedem kroków przez krainę, a na końcu boss.
  W trakcie nauki drużyna walczy z demonami krainy, a przed bossem z nim samym. Walka (walka.py) jest bez losowania, więc gra zna wynik z góry
  i zaczyna walkę z bossem dopiero wtedy, gdy się uda. Dopóki się nie uda, każda skończona talia osłabia bossa, więc nikt nie utknie.
- Stan leży w konfiguracji kolekcji pod kluczem KLUCZ i wędruje przez AnkiWeb. Na konto i stronę Stetoskopu nic stąd nie idzie.
  AnkiWeb przenosi całą konfigurację naraz, więc telefon ze starszą kopią potrafi cofnąć stan. Dlatego każdy zapis ma numer „rev”,
  a komputer trzyma u siebie kopię: wygrywa wyższy numer (`nowszy`), a punkty i tak doliczą się z historii.
- Losowania zależą od ziarna i numeru, więc ta sama nauka daje ten sam wynik na każdym urządzeniu.
- Nazwy pól w zapisie są z dawnych wersji: zetony to kryształy, notatki to zwoje, skrypty to runy, prep to esencje, dyz to zlecenia,
  tyg to arcydemon tygodnia, kamp to krok na szlaku, a zdarzenie „oddzial” to ocalona kraina.
- Wersja 2.2 zaczęła grę od zera na prośbę użytkownika. Dawne zapisy („stetoskop:gra” i „stetoskop:gra2”) leżą nietknięte i nic ich nie czyta.

Wszystkie liczby do strojenia są w stałych poniżej i w walka.py; tempo sprawdza symulacja w testy_gra.py.
"""

from __future__ import annotations

import json
import math
import random
import time
from datetime import date, timedelta
from statistics import median

try:
    from . import walka
    from .postacie import EKIPY, POSTACIE, RZADKOSCI, STARTERY, ZYWIOLY
    from .krainy import ARCYDEMONY, ILE, KRAINY, SCENY, W_KRAINIE, fragment, starcie
except ImportError:  # testy_gra.py wczytuje ten plik bez pakietu
    import walka
    from postacie import EKIPY, POSTACIE, RZADKOSCI, STARTERY, ZYWIOLY
    from krainy import ARCYDEMONY, ILE, KRAINY, SCENY, W_KRAINIE, fragment, starcie

KLUCZ, WERSJA_ZAPISU = "stetoskop:gra3", 3
OKNO_DNI = 30  # z tylu dni wstecz dolicza spóźnione odpowiedzi (telefon zsynchronizowany później)
MIN_CZAS = 800  # ms; szybsze odpowiedzi to przeklikiwanie
PKT_NOWA, PKT_POWTORKA, PKT_INNA, MAX_DODATKOWYCH = 3, 2, 1, 2  # dodatkowe = kolejne odpowiedzi na tę samą kartę w tym samym dniu

# poziom gracza (staż) otwiera kolejne części gry, żeby nie pojawiły się wszystkie naraz
DRUZYNA = (1, 1, 2, 4)
OTWARCIA = {"sprzet": 3, "dyzury": 5, "konsylium": 6}
MIEJSCA_ZLECEN = (5, 8, 12)

# postacie
MAX_POZIOM, XP_BAZA = 60, 8  # doświadczenie na poziom n = XP_BAZA · (n − 1)²
ATAK = (10.0, 12.5, 16.0)
MOC = (1.0, 1.2, 1.45)  # siła umiejętności według rzadkości
AWANSE = ((3, 100), (6, 250), (12, 600), (25, 1500), (45, 3500))  # esencje swojego typu i monety; awans podnosi najwyższy poziom o 10
CO_DAJE_AWANS = ("druga forma, mocniejszy atak i ślad żywiołu", "przebudzenie: raz na walkę, w trudnej chwili, atak rośnie o 35%", "trzecia forma, najmocniejszy atak i dwa razy silniejszy ślad", "reakcje żywiołów mocniejsze o połowę", "pełne przebudzenie (atak rośnie o 60%) i złota poświata")
ZA_AWANS, ZA_FORME = 0.18, (1.0, 1.2, 1.45)  # o ile rośnie atak z każdym awansem i ile razy mocniejsza jest umiejętność w każdej formie
MAX_UM = 10
NOTATKA_XP = 250
MAX_GW = 6  # powtórzona postać daje gwiazdkę
GWIAZDKI = ("umiejętność +15%", "atak +10%", "umiejętność o 10% częściej", "umiejętność +15%", "atak +10%", "co trzecia umiejętność działa podwójnie")

# premie drużyny i sprzętu, w procentach
PREMIE = {"atak": "atak", "umiej": "moc umiejętności", "szybkosc": "częstsze umiejętności", "lecz": "leczenie i tarcze", "odporn": "płomień gaśnie wolniej", "xp": "doświadczenie", "monety": "monety"}
MIEJSCA_SPRZETU = {"a": ("Ostrze", "atak"), "b": ("Zbroja", "odporn"), "c": ("Amulet", "umiej")}
ZESTAWY = {  # id: (nazwa, premia, procent za dwie części, za trzy)
    "chir": ("Smoczy Kieł", "atak", 8, 20), "diag": ("Gwiezdny Pył", "umiej", 8, 20), "ratow": ("Pióro Feniksa", "lecz", 10, 25), "dyzur": ("Skrzydła Wichru", "szybkosc", 6, 15), "intens": ("Serce Tytana", "odporn", 10, 25),
}  # fmt: skip
GLOWNA = ((6, 1.0), (9, 1.5), (13, 2.0))  # procent na poziomie 0 i za każdy poziom, według rzadkości
DODATKOWA = ((2, 4), (4, 7), (6, 10))
MAX_SPRZET = (4, 8, 12)
CENA_SPRZETU = (12, 22, 40)  # monety za poziom n to CENA · n
ZLOM = (20, 60, 200)
MAGAZYN = 60

# przyzwania, czyli gacha (nigdy za prawdziwe pieniądze)
PKT_ZETON = 900  # tyle energii daje kryształ
DZIESIEC = 9  # tyle kryształów kosztuje dziesięć przyzwań
SZANSE = (86.5, 12.0, 1.5)
GWARANCJA = {1: 10, 2: 60}  # najpóźniej w tylu przyzwaniach jest epicka / legendarna; licznik wspólny dla obu bram
MIEKKA, MIEKKA_KROK = 45, 6.0  # od tego przyzwania szansa na legendarną rośnie o tyle punktów procentowych z każdą następną
BRAMY = {"tydzien": "Brama Tygodnia", "staly": "Odwieczna Brama", "sprzet": "Kuźnia"}
ZYCZENIA = {2: 1, 1: 2}  # ile legendarnych i epickich można wpisać na listę życzeń
ODLAMKI = (2, 8, 30)  # za powtórkę; przy komplecie gwiazdek MNOZ_PELNE razy więcej
MNOZ_PELNE = 2.5
WYMIANA = (30, 120, 400)
CENA_SKRZYNKI, DZIESIEC_SKRZYNEK = 120, 1100
SZANSE_SPRZETU, GWARANCJA_SPRZETU = (70, 25, 5), 30

# bossowie: życie to (HP0 + HP1 · c^1,1 · 1,008^c) · SZEF_HP, a SILY to ile płomienia gaśnie na uderzenie (na początku i za każdy kolejny krok)
HP0, HP1, SZEF_HP = 1500, 900, 1.7
SILY = (1.6, 0.016)
OSLABIENIE = 0.8  # tyle życia zostaje bossowi po każdej talii skończonej, gdy jest jeszcze za silny
# demony krainy: życie to część życia, jakie miałby tu boss, ale zawsze tyle, żeby walka trwała od PATROL_T[0] do PATROL_T[1] uderzeń
HP_DEMONA, PATROL_T = 0.23, (14, 34)
ZA_KROK = {"monety": 60, "zetony": 1}  # za skończoną talię

# zlecenia: postacie spoza drużyny. (nazwa, ile energii trwa, co przynosi, ile bez pasującego typu, z jednym, z dwoma)
ZLECENIA = {
    "apteka": ("Zbiór rosy w Ogrodzie", 400, "prep", (2, 3, 4)), "biblioteka": ("Runy z ruin", 520, "skrypty", (1, 2, 3)), "szkolenie": ("Zaginiona biblioteka", 400, "notatki", (1, 2, 3)),
    "sekretariat": ("Eskorta karawany", 360, "monety", (60, 90, 130)), "laboratorium": ("Gwiezdne kratery", 440, "odlamki", (3, 5, 7)), "magazyn": ("Kryształowa grota", 560, "zetony", (1, 1, 1)),
}  # fmt: skip
OFERT, ZALOGA = 3, 2

# arcydemon: co tydzień jeden potężny przeciwnik, w którego trafia każde uderzenie; kolejne progi to kolejne nagrody
PROG_ARCYDEMONA, KROK_ARCYDEMONA = 20000, 1.75
NAGRODY_ARCYDEMONA = (("monety", 100), ("zetony", 1), ("skrypty", 2), ("notatki", 3), ("zetony", 1), ("odlamki", 10), ("monety", 300), ("zetony", 2), ("skrypty", 5), ("odlamki", 20), ("zetony", 2), ("zetony", 3))

SERIA_KART = 10  # tyle kart dziennie podtrzymuje serię
SERIA_NAGRODY = {3: 1, 7: 3, 14: 5, 30: 8, 60: 10, 100: 15}  # kryształy; potem co 50 dni 10
RZECZ = {
    "monety": ("moneta", "monety", "monet"), "zetony": ("kryształ", "kryształy", "kryształów"), "odlamki": ("odłamek", "odłamki", "odłamków"), "notatki": ("zwój", "zwoje", "zwojów"), "skrypty": ("runa", "runy", "run"), "prep": ("esencja", "esencje", "esencji"),
}  # fmt: skip


class NieMozna(Exception):
    pass


def odmiana(n: int, jeden: str, dwa: str, piec: str) -> str:
    return jeden if n == 1 else dwa if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14 else piec


def ile_czego(co: str, n: int) -> str:
    return f"{n} {odmiana(n, *RZECZ[co])}"


# ---------------------------------------------------------------- stan


def nowa_gra(starter: str, dzis: str, ziarno: int | None = None) -> dict:
    assert starter in POSTACIE
    s = {
        "v": WERSJA_ZAPISU, "rev": 0, "ziarno": ziarno if ziarno is not None else random.SystemRandom().randrange(2**31), "start": dzis, "en": 0, "ul": 0, "roz": {}, "cz": {},
        "monety": 200, "zetony": 10, "odlamki": 0, "notatki": 2, "skrypty": 0, "prep": {"U": 0, "S": 0, "C": 0}, "postacie": {}, "druzyna": [],
        "gacha": {"n": 0, "pl": 0, "pe": 0, "gw": 0, "zycz": [], "tyg": None, "darmo": "", "ns": 0, "ps": 0}, "sprzet": {}, "nsp": 0,
        "kamp": 0, "os": 0, "walka": None, "wyl": 0, "akt": {"xp": 0, "nad": 0, "zet": 0}, "dyz": [], "wzd": {}, "ndyz": 0, "tyg": {},
        "zad": {}, "cele": {}, "seria": [0, 0, 0], "sn": [], "odzn": {}, "licz": dict.fromkeys(LICZNIKI, 0), "log": [], "scena": 0,
    }  # fmt: skip
    s["postacie"][starter] = _nowa_postac(dzis)
    s["druzyna"].append(starter)
    return s


LICZNIKI = ("karty", "czysto", "plan", "cele", "awanse", "dyzury", "konsylia", "losy", "legendy", "wymiany", "talie", "reakcje", "przeb")


def _nowa_postac(dzis: str) -> dict:
    return {"x": 0, "g": 0, "a": 0, "u": 1, "d": dzis, "sp": {}}


def uzupelnij(s: dict) -> dict:
    """Dokłada pola, których nie ma w zapisie ze starszej wersji."""
    wzor = nowa_gra(STARTERY[0], s["start"], 0)
    for k, v in wzor.items():
        s.setdefault(k, v)
    for k in ("gacha", "licz", "akt", "prep"):
        for a, b in wzor[k].items():
            s[k].setdefault(a, b)
    return s


def sceny(s: dict) -> int:
    """Ile scen fabuły jest już odsłoniętych. s["scena"] mówi, ile z nich gracz obejrzał."""
    return sum(s["kamp"] >= x["od"] for x in SCENY)


def los(s: dict, *klucz) -> random.Random:
    return random.Random(":".join(map(str, (s["ziarno"], *klucz))))


def poziom_gracza(en: int) -> int:
    return (1 + math.isqrt(1 + 4 * (en // 75))) // 2


def prog_gracza(n: int) -> int:
    """Suma energii potrzebna na poziom n."""
    return 75 * n * (n - 1)


def staz(s: dict) -> int:
    return poziom_gracza(s["en"])


def otwarte(s: dict, co: str) -> bool:
    return staz(s) >= OTWARCIA[co]


def miejsca(s: dict, progi: tuple) -> int:
    n = staz(s)
    return sum(n >= p for p in progi)


# ---------------------------------------------------------------- postacie


def prog_postaci(n: int) -> int:
    return XP_BAZA * (n - 1) ** 2


def najwyzszy(a: int) -> int:
    return min(MAX_POZIOM, 10 + 10 * a)


def poziom_postaci(w: dict) -> int:
    return min(najwyzszy(w["a"]), 1 + math.isqrt(w["x"] // XP_BAZA))


def max_um(a: int) -> int:
    return min(MAX_UM, 2 + 2 * a)


def forma(a: int) -> int:
    """Drugą formę odsłania 1. awans, a trzecią 3."""
    return (a >= 1) + (a >= 3)


def opis(s: dict, pid: str) -> dict:
    """Wszystko, co okno musi wiedzieć o postaci (także nieposiadanej)."""
    p, w = POSTACIE[pid], s["postacie"].get(pid)
    o = {**p, "ma": bool(w), "nazwa": p["formy"][0], "poziom": 0, "forma": 0, "gw": 0, "a": 0, "zlota": False, "atak": p["at"][0]}
    if w:
        n, f = poziom_postaci(w), forma(w["a"])
        o.update(poziom=n, forma=f, nazwa=p["formy"][f], gw=w["g"], a=w["a"], ul=w["u"], xp=w["x"], maks=najwyzszy(w["a"]), zlota=w["a"] >= len(AWANSE), atak=p["at"][f])
        o["nast"] = prog_postaci(n + 1) if n < o["maks"] else None
    return o


# ---------------------------------------------------------------- sprzęt


def glowna(x: dict) -> float:
    a, b = GLOWNA[x["r"]]
    return round(a + b * x["l"], 1)


def premie_sprzetu(s: dict, sp: dict) -> dict:
    """Procenty z założonych rzeczy {miejsce: id}, razem z premią zestawu."""
    out: dict = {}
    ile: dict = {}
    for m, i in sp.items():
        x = s["sprzet"].get(str(i))
        if not x:
            continue
        for k, v in ((MIEJSCA_SPRZETU[m][1], glowna(x)), x["p"]):
            out[k] = out.get(k, 0) + v
        ile[x["z"]] = ile.get(x["z"], 0) + 1
    for z, n in ile.items():
        if n >= 2:
            _, k, a, b = ZESTAWY[z]
            out[k] = out.get(k, 0) + (b if n >= 3 else a)
    return out


def _nowy_sprzet(s: dict, r: random.Random, rz: int, z: str | None = None) -> str:
    s["nsp"] += 1
    m = r.choice("abc")
    a, b = DODATKOWA[rz]
    i = str(s["nsp"])
    s["sprzet"][i] = {"m": m, "z": z or r.choice(list(ZESTAWY)), "r": rz, "l": 0, "p": [r.choice([k for k in ("atak", "umiej", "szybkosc", "lecz", "odporn") if k != MIEJSCA_SPRZETU[m][1]]), r.randint(a, b)]}
    if len(s["sprzet"]) > MAGAZYN:  # najsłabsza niezałożona rzecz sama zamienia się w monety
        zal = zalozone(s)
        luz = [j for j in s["sprzet"] if j not in zal and j != i]
        if luz:
            _rozloz(s, min(luz, key=lambda j: (s["sprzet"][j]["r"], s["sprzet"][j]["l"], int(j))))
    return i


def nazwa_sprzetu(x: dict) -> str:
    return f"{MIEJSCA_SPRZETU[x['m']][0]}: {ZESTAWY[x['z']][0].lower()}"


def zalozone(s: dict) -> dict:
    """{id rzeczy: postać}"""
    return {str(i): pid for pid, w in s["postacie"].items() for i in w["sp"].values()}


def _rozloz(s: dict, i: str) -> int:
    x = s["sprzet"].pop(i)
    ile = ZLOM[x["r"]] + sum(CENA_SPRZETU[x["r"]] * n for n in range(1, x["l"] + 1)) // 2
    s["monety"] += ile
    return ile


# jak bardzo dana premia przydaje się roli; tylko do podpowiedzi „załóż najlepsze”
WAGI = {
    "N": {"atak": 1, "umiej": 0.7, "szybkosc": 0.7, "lecz": 0, "odporn": 0.3}, "K": {"atak": 0.5, "umiej": 1, "szybkosc": 0.9, "lecz": 0, "odporn": 0.4},
    "W": {"atak": 0.4, "umiej": 1, "szybkosc": 1, "lecz": 0, "odporn": 0.4}, "O": {"atak": 0.2, "umiej": 0.8, "szybkosc": 0.8, "lecz": 1, "odporn": 0.6},
}  # fmt: skip


def najlepszy_sprzet(s: dict, pid: str, zajete: set) -> dict:
    """Najlepszy komplet dla postaci z rzeczy, których nie nosi nikt z `zajete`, razem z premią zestawu."""
    wagi, na = WAGI[POSTACIE[pid]["rola"]], zalozone(s)
    war = lambda sp: sum(wagi.get(k, 0) * v for k, v in premie_sprzetu(s, sp).items())  # noqa: E731
    kand = {m: sorted((i for i, x in s["sprzet"].items() if x["m"] == m and na.get(i) not in zajete), key=lambda i: (-war({m: i}), int(i)))[:5] for m in MIEJSCA_SPRZETU}
    naj, ile = {}, -1.0
    for a in kand["a"] or [None]:
        for b in kand["b"] or [None]:
            for c in kand["c"] or [None]:
                sp = {m: i for m, i in zip("abc", (a, b, c)) if i}
                if (w := war(sp)) > ile:
                    naj, ile = sp, w
    return naj


def zaloz_najlepsze(s: dict) -> list:
    """Rozdziela sprzęt drużynie: każdy po kolei bierze najlepszy komplet."""
    _wymaga(s, "sprzet")
    przed = {i: dict(s["postacie"][i]["sp"]) for i in s["druzyna"]}
    for i in s["druzyna"]:
        s["postacie"][i]["sp"] = {}
    wzieli: set = set()
    for i in s["druzyna"]:
        sp = najlepszy_sprzet(s, i, wzieli)
        for m, x in sp.items():
            zaloz(s, x, i)
        wzieli.add(i)
    zm = sum(przed[i] != s["postacie"][i]["sp"] for i in s["druzyna"])
    return [("sprzet", f"Nowy sprzęt: {zm} {odmiana(zm, 'osoba', 'osoby', 'osób')}" if zm else "Drużyna ma już najlepszy sprzęt")]


def zaloz(s: dict, i: str, pid: str) -> None:
    """Zakłada rzecz postaci; jeśli nosił ją ktoś inny, zabiera mu ją."""
    _wymaga(s, "sprzet")
    if i not in s["sprzet"] or pid not in s["postacie"]:
        raise NieMozna("Nie ma takiej rzeczy.")
    m = s["sprzet"][i]["m"]
    ma = zalozone(s).get(i)
    if ma:
        s["postacie"][ma]["sp"].pop(m, None)
    s["postacie"][pid]["sp"][m] = i


def zdejmij(s: dict, pid: str, m: str) -> None:
    s["postacie"][pid]["sp"].pop(m, None)


def cena_ulepszenia(x: dict) -> int | None:
    return CENA_SPRZETU[x["r"]] * (x["l"] + 1) if x["l"] < MAX_SPRZET[x["r"]] else None


def ulepsz_sprzet(s: dict, i: str) -> list:
    x = s["sprzet"].get(i)
    cena = cena_ulepszenia(x) if x else None
    if cena is None:
        raise NieMozna("Ta rzecz ma już najwyższy poziom.")
    _zaplac(s, "monety", cena)
    x["l"] += 1
    return [("sprzet", f"{nazwa_sprzetu(x)}, poziom {x['l']}")]


def rozloz_slabe(s: dict) -> list:
    """Zamienia w monety wszystkie rzadkie i nieulepszone rzeczy, których nikt nie nosi."""
    zal = zalozone(s)
    l = [i for i, x in s["sprzet"].items() if i not in zal and x["r"] == 0 and x["l"] == 0]
    if not l:
        raise NieMozna("Nie ma czego rozkładać.")
    ile = sum(_rozloz(s, i) for i in l)
    return [("sprzet", f"Rozłożone rzeczy: {len(l)} (+{ile_czego('monety', ile)})")]


def _wymaga(s: dict, co: str) -> None:
    if not otwarte(s, co):
        raise NieMozna(f"To otworzy się na poziomie {OTWARCIA[co]}.")


def _zaplac(s: dict, co: str, ile: int) -> None:
    if s[co] < ile:
        raise NieMozna(f"Brakuje {ile_czego(co, ile - s[co])}.")
    s[co] -= ile


# ---------------------------------------------------------------- drużyna


def zrodla_premii(druzyna: list) -> list:
    """[(premia, procent, skąd)] z ekip i składu drużyny."""
    d = [POSTACIE[i] for i in druzyna]
    lider = any(p["tal"] == "lider" for p in d)
    out = []
    for n, (co, a, b, kto) in EKIPY.items():
        ile = sum(p["id"] in kto for p in d)
        if ile >= 2:
            out.append((co, round((b if ile >= 3 else a) * (1.5 if lider else 1)), n))
    typy = [p["typ"] for p in d]
    if max((typy.count(t) for t in "USC"), default=0) >= 3:
        out.append(("atak", 12, "trzy osoby jednego typu"))
    if len(set(typy)) == 3:
        out.append(("umiej", 8, "wszystkie trzy typy"))
    if len({p["rola"] for p in d}) == 4:
        out.append(("szybkosc", 8, "cztery różne role"))
    if any(p["tal"] == "mentor" for p in d):
        out.append(("xp", 20, "Nauczyciel"))
    return out


def premie(druzyna: list) -> dict:
    out = dict.fromkeys(PREMIE, 0)
    for co, ile, _ in zrodla_premii(druzyna):
        out[co] += ile
    return out


def zespol(s: dict, druzyna: list | None = None) -> tuple:
    """(lista postaci do walki, premie wspólne) dla walka.py."""
    dr = s["druzyna"] if druzyna is None else druzyna
    b = premie(dr)
    d, odporn = [], b["odporn"]
    for i in dr:
        p, w = POSTACIE[i], s["postacie"][i]
        e = premie_sprzetu(s, w["sp"]) if w["sp"] else {}
        r, g = p["r"], w["g"]
        atak = ATAK[r] * (1 + 0.06 * (poziom_postaci(w) - 1)) * (1 + ZA_AWANS * w["a"]) * (1 + 0.1 * ((g >= 2) + (g >= 5))) * (1 + (b["atak"] + e.get("atak", 0)) / 100)
        f = forma(w["a"])
        u = MOC[r] * ZA_FORME[f] * (1 + 0.08 * (w["u"] - 1)) * (1 + 0.15 * ((g >= 1) + (g >= 4))) * (1 + (b["umiej"] + e.get("umiej", 0)) / 100)
        if p["um"] in ("lecz", "tarcza"):
            u *= 1 + (b["lecz"] + e.get("lecz", 0)) / 100
        co = walka.UMIEJETNOSCI[p["um"]][0] * (0.9 if g >= 3 else 1) / (1 + (b["szybkosc"] + e.get("szybkosc", 0)) / 100)
        odporn += e.get("odporn", 0) / 3
        d.append({"id": i, "typ": p["typ"], "rola": p["rola"], "zy": p["zy"], "f": f, "aw": w["a"], "a": atak, "u": u, "co": max(3.0, co), "um": p["um"], "tal": p["tal"], "gw": g})
    tal = {p["tal"] for p in d}
    return d, {**b, "odporn": min(65, odporn), "znawca": "znawca" in tal, "ratunek": "ratunek" in tal}


def moc(s: dict, druzyna: list | None = None) -> int:
    """Jedna liczba do porównywania drużyn: atak razem z umiejętnościami."""
    return round(sum(z["a"] * (walka.ROLA_ATAK[z["rola"]] + 0.9 * z["u"] * 12 / max(z["co"], 6) * 0.9) for z in zespol(s, druzyna)[0]))


def moc_postaci(s: dict, pid: str) -> int:
    return moc(s, [pid])


def ustaw_druzyne(s: dict, pid: str, miejsce: int) -> None:
    """Wstawia postać na miejsce. Jeśli była już w drużynie, zamienia się miejscami."""
    if pid not in s["postacie"] or not 0 <= miejsce < miejsca(s, DRUZYNA):
        raise NieMozna("To miejsce w drużynie nie jest jeszcze dostępne.")
    if pid in na_zleceniu(s):
        raise NieMozna("Ta postać jest teraz na zleceniu. Wróci, gdy je skończy.")
    d = s["druzyna"]
    if pid in d:
        i, m = d.index(pid), min(miejsce, len(d) - 1)
        d[i], d[m] = d[m], d[i]
    elif miejsce < len(d):
        d[miejsce] = pid
    else:
        d.append(pid)


def najlepsza_druzyna(s: dict) -> list:
    """Szuka składu, który poradzi sobie z następną walką i zajdzie jak najdalej: zaczyna od obecnego i zamienia po jednej osobie, dopóki to pomaga.
    Łatwą walkę wygrywa prawie każdy, więc składy porównuje na pierwszej, z którą obecny już sobie nie radzi."""
    wr = boss(s)
    wolni = [i for i in s["postacie"] if i in POSTACIE and i not in na_zleceniu(s)]
    ile = min(miejsca(s, DRUZYNA), len(wolni))
    kand = sorted(wolni, key=lambda i: (-moc_postaci(s, i), i))
    kand = list(dict.fromkeys(kand[:16] + [i for ro in "KWO" for i in [x for x in kand if POSTACIE[x]["rola"] == ro][:4]]))

    obecna = [i for i in s["druzyna"] if i in wolni][:ile]
    dr = obecna + [i for i in kand if i not in obecna][: ile - len(obecna)]
    z = zespol(s, dr)
    dalej = next((w for w in (wr, *(wrog(wr["c"] + n * W_KRAINIE) for n in range(1, 5))) if not walka.prognoza(*z, w)["ok"]), wrog(wr["c"] + 4 * W_KRAINIE))

    def ocena(dr: list) -> tuple:
        z = zespol(s, dr)
        p = walka.prognoza(*z, dalej)
        return (p["ok"] or dalej["c"] == wr["c"] or walka.prognoza(*z, wr)["ok"], p["ok"], min(30, p["st"]) - p["t"] if p["ok"] else -p["hp"])  # gdy płomień jest bezpieczny, liczy się tempo

    naj = ocena(dr)
    for _ in range(4):
        zm = False
        for m in range(ile):
            for i in kand:
                if i not in dr:
                    t = [*dr[:m], i, *dr[m + 1 :]]
                    if (o := ocena(t)) > naj:
                        dr, naj, zm = t, o, True
        if not zm:
            break
    return sorted(dr, key=lambda i: ("NKWO".index(POSTACIE[i]["rola"]), -moc_postaci(s, i)))


def uloz_druzyne(s: dict) -> list:
    dr = najlepsza_druzyna(s)
    if set(dr) == set(s["druzyna"]):
        return [("druzyna", "To już najlepszy skład na tę walkę")]
    stara = list(s["druzyna"])
    s["druzyna"] = dr
    if s["sprzet"] and otwarte(s, "sprzet"):  # sprzęt idzie za drużyną
        for i in stara:
            if i not in dr:
                s["postacie"][i]["sp"] = {}
        zaloz_najlepsze(s)
    return [("druzyna", "Drużyna: " + ", ".join(opis(s, i)["nazwa"] for i in dr))]


_rady: dict = {}


def rada(s: dict, dzis: str) -> tuple | None:
    """Gdy boss tej krainy jest jeszcze za silny: (co zrobić, polecenie dla okna, napis na przycisku). None, gdy się uda."""
    if prognoza(s)["ok"]:
        return None
    k = json.dumps((s["kamp"], s["os"], s["druzyna"], s["postacie"], s["sprzet"], s["monety"] // 50, s["skrypty"], s["notatki"], s["prep"], s["zetony"], s["gacha"]["darmo"] == dzis), sort_keys=True)
    if k not in _rady:
        _rady.clear()
        _rady[k] = _rada(s, dzis)
    return _rady[k]


def _rada(s: dict, dzis: str) -> tuple:
    dr = najlepsza_druzyna(s)
    if prognoza(s, dr)["ok"]:
        return "Inny skład z Twoich postaci da już radę.", "uloz", "Ułóż drużynę"
    t = json.loads(json.dumps(s))
    if rozwin_druzyne(t):
        return ("Po wydaniu zapasów na rozwój drużyna da radę." if prognoza(t)["ok"] else "Masz zapasy, które wzmocnią drużynę."), "rozwin", "Rozwiń drużynę"
    if set(dr) != set(s["druzyna"]):
        return "Inny skład poradzi sobie lepiej.", "uloz", "Ułóż drużynę"
    if s["zetony"] or darmowy(s, dzis):
        return "Za bramą może czekać ktoś, kto pomoże.", "strona:automat", "Do bram"
    return "Każda karta daje doświadczenie, a każda skończona talia osłabi bossa.", "", ""


# ---------------------------------------------------------------- rozwój


def cena_awansu(w: dict) -> tuple | None:
    return AWANSE[w["a"]] if w["a"] < len(AWANSE) else None


def moze_awans(s: dict, pid: str) -> bool:
    w = s["postacie"][pid]
    c = cena_awansu(w)
    return bool(c) and poziom_postaci(w) >= najwyzszy(w["a"]) and s["prep"][POSTACIE[pid]["typ"]] >= c[0] and s["monety"] >= c[1]


def awansuj(s: dict, pid: str) -> list:
    w = _mam(s, pid)
    c = cena_awansu(w)
    if not c:
        raise NieMozna("Ta postać ma już wszystkie awanse.")
    if poziom_postaci(w) < najwyzszy(w["a"]):
        raise NieMozna(f"Awans będzie możliwy na poziomie {najwyzszy(w['a'])}.")
    t = POSTACIE[pid]["typ"]
    if s["prep"][t] < c[0]:
        raise NieMozna(f"Brakuje {ile_czego('prep', c[0] - s['prep'][t])} tego typu.")
    _zaplac(s, "monety", c[1])
    s["prep"][t] -= c[0]
    f = forma(w["a"])
    w["a"] += 1
    s["licz"]["awanse"] += 1
    n = opis(s, pid)["nazwa"]
    return [("forma", f"{POSTACIE[pid]['formy'][f]} → {n}")] if forma(w["a"]) > f else [("awans_p", f"{n}: awans {w['a']}, poziom do {najwyzszy(w['a'])}")]


def cena_um(w: dict) -> tuple | None:
    """(runy, monety) za następny poziom umiejętności"""
    return (w["u"], 60 * w["u"]) if w["u"] < max_um(w["a"]) else None


def ulepsz_um(s: dict, pid: str) -> list:
    w = _mam(s, pid)
    c = cena_um(w)
    if not c:
        raise NieMozna("Najpierw awans postaci." if w["u"] < MAX_UM else "Umiejętność ma już najwyższy poziom.")
    if s["monety"] < c[1]:
        raise NieMozna(f"Brakuje {ile_czego('monety', c[1] - s['monety'])}.")
    _zaplac(s, "skrypty", c[0])
    _zaplac(s, "monety", c[1])
    w["u"] += 1
    return [("um", f"{opis(s, pid)['atak']}: poziom {w['u']}")]


def daj_notatke(s: dict, pid: str) -> list:
    w = _mam(s, pid)
    if poziom_postaci(w) >= najwyzszy(w["a"]):
        raise NieMozna("Najpierw awans postaci." if w["a"] < len(AWANSE) else "Ta postać ma już najwyższy poziom.")
    _zaplac(s, "notatki", 1)
    przed = poziom_postaci(w)
    w["x"] = min(prog_postaci(najwyzszy(w["a"])), w["x"] + NOTATKA_XP)
    return [("poziom", f"{opis(s, pid)['nazwa']}: poziom {przed} → {poziom_postaci(w)}")]


def liczba(x: float) -> str:
    return f"{x:.1f}".rstrip("0").rstrip(".").replace(".", ",")


def opis_um(s: dict, pid: str, a: int | None = None) -> str:
    """Umiejętność słowami, z liczbami dla obecnego poziomu postaci (bez premii drużyny); `a` to inna liczba awansów, do podglądu."""
    p, w = POSTACIE[pid], s["postacie"].get(pid) or _nowa_postac(s["start"])
    d = zespol({**s, "postacie": {**s["postacie"], pid: {**w, "a": w["a"] if a is None else a}}}, [pid])[0][0]
    o = walka.UMIEJETNOSCI[p["um"]]
    x = walka.sila_umiejetnosci({**d, "um": p["um"]})
    t = f"Co {round(d['co'])} {odmiana(round(d['co']), 'uderzenie', 'uderzenia', 'uderzeń')}: {o[2].format(x=f'{round(100 * x)}%' if p['um'] in ('klony', 'przyzwij', 'kopia') else liczba(x))}."
    if d["f"]:
        opis_sl, ile = walka.SLAD_OPIS[p["zy"]]
        t += f" {ZYWIOLY[p['zy']]}: {opis_sl.format(x=liczba(ile * d['f'])).replace('o 1 uderzenia ', 'o 1 uderzenie ')}."
    return t


def _mam(s: dict, pid: str) -> dict:
    if pid not in s["postacie"] or pid not in POSTACIE:
        raise NieMozna("Nie masz tej postaci.")
    return s["postacie"][pid]


def rozwin_druzyne(s: dict, na_sucho: bool = False) -> list:
    """Wydaje zapasy na drużynę, zaczynając od najsłabszych: awanse, umiejętności, zwoje, sprzęt. Jeden przycisk zamiast kilkunastu."""
    if na_sucho:
        t = json.loads(json.dumps(s))
        return rozwin_druzyne(t)
    ile = {"awans": 0, "um": 0, "poziom": 0, "sprzet": 0}
    ev: list = []
    for _ in range(300):
        d = sorted(s["druzyna"], key=lambda i: (s["postacie"][i]["x"], i))
        a = next((i for i in d if moze_awans(s, i)), None)
        if a:
            ev += [x for x in awansuj(s, a) if x[0] == "forma"]
            ile["awans"] += 1
            continue
        u = next((i for i in sorted(d, key=lambda i: s["postacie"][i]["u"]) if (c := cena_um(s["postacie"][i])) and s["skrypty"] >= c[0] and s["monety"] >= c[1]), None)
        if u:
            ulepsz_um(s, u)
            ile["um"] += 1
            continue
        n = next((i for i in d if s["notatki"] and poziom_postaci(s["postacie"][i]) < najwyzszy(s["postacie"][i]["a"])), None)
        if n:
            daj_notatke(s, n)
            ile["poziom"] += 1
            continue
        nosi = [x for i in d for x in s["postacie"][i]["sp"].values()]
        g = min((x for x in nosi if (c := cena_ulepszenia(s["sprzet"][x])) and c <= s["monety"]), key=lambda x: (cena_ulepszenia(s["sprzet"][x]), x), default=None)
        if g:
            ulepsz_sprzet(s, g)
            ile["sprzet"] += 1
            continue
        break
    cz = [f"{t}: {ile[k]}" for k, t in (("awans", "awanse"), ("um", "umiejętności"), ("poziom", "zwoje"), ("sprzet", "sprzęt")) if ile[k]]
    return ev + ([("rozwoj", "Drużyna rozwinięta, " + ", ".join(cz))] if cz else [])


# ---------------------------------------------------------------- kampania


def wrog(c: int, os: int = 0) -> dict:
    """Boss albo demon z kroku c jako przeciwnik dla walka.py; os to ile talii go osłabiło."""
    p = starcie(c)
    return {**p, "hp": round((HP0 + HP1 * c**1.1 * 1.008**c) * SZEF_HP * OSLABIENIE**os), "sl": round((SILY[0] + SILY[1] * min(c, 120)) * 0.8, 3)}


def boss(s: dict) -> dict:
    """Boss krainy, przez którą idzie drużyna."""
    return wrog(s["kamp"] // W_KRAINIE * W_KRAINIE + W_KRAINIE - 1, s["os"])


def przed_bossem(s: dict) -> bool:
    return s["kamp"] % W_KRAINIE == W_KRAINIE - 1


_prognozy: dict = {}


def prognoza(s: dict, druzyna: list | None = None) -> dict:
    """Jak poszłaby tej drużynie walka z bossem krainy."""
    d, b = zespol(s, druzyna)
    k = json.dumps((s["kamp"] // W_KRAINIE, s["os"], d, b))
    if k not in _prognozy:
        if len(_prognozy) > 200:
            _prognozy.clear()
        _prognozy[k] = walka.prognoza(d, b, boss(s))
    return _prognozy[k]


def _patrol(s: dict) -> dict:
    """Zwykły demon z tej krainy. Silniejsza drużyna pokonuje go szybciej, więc zdobywa więcej łupów."""
    r = los(s, "obchod", s["wyl"])
    p = starcie(s["kamp"] // W_KRAINIE * W_KRAINIE + r.randrange(W_KRAINIE - 1))
    m = 0.8 * moc(s)
    wr = {**p, "c": -1, "pow": [], "hp": round(max(200, PATROL_T[0] * m, min(PATROL_T[1] * m, HP_DEMONA * wrog(s["kamp"])["hp"])))}
    for sl in (2.0, 0.9):  # samotny albo słabszy bohater dostaje łagodniejszą walkę
        if walka.prognoza(*zespol(s), {**wr, "sl": sl})["ok"]:
            return {**wr, "sl": sl}
    return {**wr, "sl": 0.4}


def _nastepny(s: dict) -> None:
    wr = boss(s) if przed_bossem(s) and prognoza(s)["ok"] else _patrol(s)
    s["walka"] = {**walka.nowa(wr), "wr": wr}


def _lup(s: dict, wr: dict, ev: list) -> None:
    s["wyl"] += 1
    r = los(s, "lup", s["wyl"])
    szef = wr["c"] >= 0
    ile = round((10 + 0.6 * min(s["kamp"], 80)) * (6 if szef else 1) * (1 + premie(s["druzyna"])["monety"] / 100))
    s["monety"] += ile
    zdob = [f"+{ile_czego('monety', ile)}"]
    if not szef:
        co = r.choices(("notatki", "prep", "skrypty", "odlamki", "sprzet"), weights=(28, 36, 16, 10, 10 if otwarte(s, "sprzet") else 0))[0]
        if co == "prep":
            s["prep"][wr["typ"]] += 1
            zdob.append(ile_czego("prep", 1))
        elif co == "sprzet":
            zdob.append(nazwa_sprzetu(s["sprzet"][_nowy_sprzet(s, r, 1 if r.random() < 0.15 else 0)]))
        else:
            n = 2 if co == "odlamki" else 1
            s[co] += n
            zdob.append(ile_czego(co, n))
        ev.append(("obchod", f"{wr['nazwa']}: zwycięstwo ({', '.join(zdob)})"))
        return
    s["kamp"], s["os"] = wr["c"] + 1, 0
    s["zetony"] += 3
    for t in s["prep"]:
        s["prep"][t] += 3
    zdob += [ile_czego("zetony", 3), "po 3 esencje każdego typu"]
    if otwarte(s, "sprzet"):
        zdob.append(nazwa_sprzetu(s["sprzet"][_nowy_sprzet(s, r, 2 if r.random() < 0.1 + 0.04 * wr["o"] else 1)]))
    ev.append(("oddzial", f"{wr['nazwa']}: zwycięstwo ({', '.join(zdob)})"))
    ev.append(("oddzial", f"Ocalona kraina: {wr['oddzial']}. Następna: {starcie(s['kamp'])['oddzial']}"))


def kto_mowi(s: dict, kto: str) -> str:
    """Imię mówiącego we fragmencie drogi; „*” to pierwszy bohater z drużyny."""
    return opis(s, s["druzyna"][0])["nazwa"] if kto == "*" else kto


def krok(s: dict, nazwa: str, ev: list) -> None:
    """Skończona partia talii: fabuła rusza o krok albo boss, który jest jeszcze za silny, słabnie."""
    s["licz"]["talie"] += 1
    nag = _daj(s, ZA_KROK)
    if przed_bossem(s):
        s["os"] += 1
        if s["walka"] and s["walka"]["wr"]["c"] >= 0:  # walka już trwa: boss traci część życia od razu, ale kończy ją drużyna
            s["walka"]["hp"] = max(1.0, s["walka"]["hp"] * OSLABIENIE)
        ev.append(("krok", f"{nazwa}: gotowe. {boss(s)['nazwa']} słabnie ({nag})"))
        return
    s["kamp"] += 1
    ev.append(("krok", f"{nazwa}: gotowe, krok naprzód ({nag})"))
    kto, t = fragment(s["kamp"])
    if t:
        ev.append(("droga", f"{kto_mowi(s, kto)}: „{t}”" if kto else t))


def _energia(s: dict, ile: int, dzien: str, ev: list, tyg: dict | None = None, slad: dict | None = None) -> None:
    """Rozdziela energię po jednej jednostce, żeby wynik nie zależał od wielkości porcji. Do `slad` zapisuje obrażenia i użyte umiejętności (dla paska)."""
    poz, a = staz(s), s["akt"]
    Z = None
    for _ in range(ile):
        s["en"] += 1
        if s["en"] >= prog_gracza(poz + 1):
            poz += 1
            _staz(s, poz, ev)
            Z = None
        a["zet"] += 1
        if a["zet"] >= PKT_ZETON:
            a["zet"] = 0
            s["zetony"] += 1
        for w in list(s["dyz"]):
            w["p"] += 1
            if w["p"] >= w["c"]:
                _koniec_zlecenia(s, w, ev)
        if Z is None:  # skład i siły zmieniają się tylko po zdarzeniu
            d, b = zespol(s)
            progi = {i: prog_postaci(poziom_postaci(w) + 1) if poziom_postaci(w) < najwyzszy(w["a"]) else None for i, w in ((i, s["postacie"][i]) for i in s["druzyna"])}
            kon = 1 + sum(0.2 for z in d if tyg and walka.PRZEWAGA[z["typ"]] == tyg["typ"]) + sum(0.1 for z in d if z["tal"] == "boss")
            Z = True
        a["xp"] += 100 + b["xp"]
        xp, a["xp"] = divmod(a["xp"], 100)
        for i in s["druzyna"]:
            w = s["postacie"][i]
            if progi[i] is None:  # bez awansu doświadczenie nie przepada: zbiera się na zwoje
                a["nad"] += xp
                continue
            w["x"] += xp
            if w["x"] >= progi[i]:
                Z = None
                n = poziom_postaci(w)
                if n % 10 == 0:
                    ev.append(("poziom", f"{opis(s, i)['nazwa']}: poziom {n}" + (", czas na awans" if n == najwyzszy(w["a"]) and n < MAX_POZIOM else "")))
        if a["nad"] >= 2 * NOTATKA_XP:
            a["nad"] -= 2 * NOTATKA_XP
            s["notatki"] += 1
        if not s["walka"]:
            _nastepny(s)
        w = s["walka"]
        faza = w.get("faza", 0)
        zd: list = []
        obr, _, kon_w = walka.tyk(w, d, b, w["wr"], zd)
        for q in zd:
            if q[0] == "reakcja":
                s["licz"]["reakcje"] += 1
            elif q[0] == "przeb":
                s["licz"]["przeb"] += 1
                ev.append(("przeb", f"{opis(s, q[1])['nazwa']}: {POSTACIE[q[1]]['prz']}!"))
        if w.get("faza", 0) > faza and kon_w is None:
            ev.append(("faza", f"{w['wr']['formy'][w['faza'] - 1]}: {w['wr']['ciosy'][w['faza'] - 1]}!"))
        if slad is not None:
            slad["obr"] = slad.get("obr", 0) + obr
            slad.setdefault("zd", []).extend(zd)
        if tyg and poz >= OTWARCIA["konsylium"]:
            tyg["o"] += obr * kon
            _arcydemon(s, tyg, ev)
        if kon_w is not None:
            if kon_w:
                _lup(s, w["wr"], ev)
            s["walka"] = Z = None


def _staz(s: dict, n: int, ev: list) -> None:
    z = 4 if n % 5 == 0 else 1
    s["monety"] += 40
    s["zetony"] += z
    nowe = (["kolejne miejsce w drużynie"] if n in DRUZYNA else []) + [t for k, t in (("sprzet", "sprzęt"), ("dyzury", "zlecenia"), ("konsylium", "arcydemon tygodnia")) if OTWARCIA[k] == n] + (["kolejne miejsce na zlecenie"] if n in MIEJSCA_ZLECEN[1:] else [])
    if n == OTWARCIA["sprzet"]:
        for m in range(2):
            _nowy_sprzet(s, los(s, "pierwszy", m), 1)
    ev.append(("awans", f"Poziom {n}: 40 monet, {ile_czego('zetony', z)}" + "".join(f", {x}" for x in nowe)))


# ---------------------------------------------------------------- arcydemon tygodnia


def tydzien(dzien: str) -> str:
    d = date.fromisoformat(dzien)
    return (d - timedelta(days=d.weekday())).isoformat()


def arcydemon(s: dict, pon: str) -> dict:
    """Arcydemon tygodnia: {typ, nazwa, rys, o (ile obrażeń), e (ile progów)}."""
    t = s["tyg"].get(pon)
    if t:
        return t
    nazwa, typ, rys = los(s, "konsylium", pon).choice(ARCYDEMONY)
    return {"typ": typ, "nazwa": nazwa, "rys": rys, "o": 0.0, "e": 0}


def prog_arcydemona(n: int) -> int:
    return round(PROG_ARCYDEMONA * KROK_ARCYDEMONA**n)


def _arcydemon(s: dict, t: dict, ev: list) -> None:
    while t["e"] < len(NAGRODY_ARCYDEMONA) and t["o"] >= prog_arcydemona(t["e"]):
        co, ile = NAGRODY_ARCYDEMONA[t["e"]]
        t["e"] += 1
        s[co] += ile
        s["licz"]["konsylia"] += 1
        ev.append(("konsylium", f"Arcydemon, próg {t['e']} z {len(NAGRODY_ARCYDEMONA)}: {ile_czego(co, ile)}"))


# ---------------------------------------------------------------- zlecenia


def na_zleceniu(s: dict) -> set:
    return {i for w in s["dyz"] for i in w["zal"]}


def wolne(s: dict) -> list:
    zaj = na_zleceniu(s) | set(s["druzyna"])
    return [i for i in s["postacie"] if i in POSTACIE and i not in zaj]


def oferty(s: dict, dzis: str) -> list:
    """Trzy zlecenia na dziś: [{nr, id, typ, c (ile energii trwa), wziety}]"""
    r = los(s, "dyzury", dzis)
    rodz = r.sample(list(ZLECENIA), OFERT)
    return [{"nr": n, "id": k, "typ": r.choice("USC"), "c": ZLECENIA[k][1], "wziety": n in s["wzd"].get(dzis, [])} for n, k in enumerate(rodz)]


def nagroda_zlecenia(x: dict, zal: list) -> tuple:
    _, _, co, ile = ZLECENIA[x["id"]]
    return co, ile[min(2, sum(POSTACIE[i]["typ"] == x["typ"] for i in zal))]


def zaloga(s: dict, typ: str) -> list:
    """Kto pójdzie: najpierw pasujący typem, a z nich najsłabsi, bo mocniejsi przydadzą się w drużynie."""
    return sorted(wolne(s), key=lambda i: (POSTACIE[i]["typ"] != typ, moc_postaci(s, i), i))[:ZALOGA]


def wyslij(s: dict, nr: int, dzis: str) -> list:
    _wymaga(s, "dyzury")
    of = next((o for o in oferty(s, dzis) if o["nr"] == nr), None)
    if not of or of["wziety"]:
        raise NieMozna("To zlecenie jest już zajęte.")
    if len(s["dyz"]) >= miejsca(s, MIEJSCA_ZLECEN):
        raise NieMozna("Wszystkie miejsca są zajęte. Zwolnią się, gdy ktoś wróci ze zlecenia.")
    zal = zaloga(s, of["typ"])
    if len(zal) < ZALOGA:
        raise NieMozna("Na zlecenie potrzeba dwóch osób spoza drużyny.")
    s["ndyz"] += 1
    s["wzd"].setdefault(dzis, []).append(nr)
    s["dyz"].append({"n": s["ndyz"], "id": of["id"], "typ": of["typ"], "zal": zal, "p": 0, "c": of["c"]})
    return [("dyzur", f"{ZLECENIA[of['id']][0]}: " + ", ".join(opis(s, i)["nazwa"] for i in zal))]


def obsadz(s: dict, dzis: str) -> list:
    """Wysyła na tyle zleceń, ile się da."""
    _wymaga(s, "dyzury")
    ev: list = []
    for o in oferty(s, dzis):
        if not o["wziety"] and len(s["dyz"]) < miejsca(s, MIEJSCA_ZLECEN) and len(wolne(s)) >= ZALOGA:
            ev += wyslij(s, o["nr"], dzis)
    if not ev:
        raise NieMozna("Nie ma teraz kogo ani dokąd wysłać.")
    return ev


def mozna_obsadzic(s: dict, dzis: str) -> bool:
    return otwarte(s, "dyzury") and len(s["dyz"]) < miejsca(s, MIEJSCA_ZLECEN) and len(wolne(s)) >= ZALOGA and any(not o["wziety"] for o in oferty(s, dzis))


def _koniec_zlecenia(s: dict, w: dict, ev: list) -> None:
    s["dyz"].remove(w)
    co, ile = nagroda_zlecenia(w, [i for i in w["zal"] if i in POSTACIE])
    if co == "prep":
        s["prep"][w["typ"]] += ile
    else:
        s[co] += ile
    s["licz"]["dyzury"] += 1
    for i in w["zal"]:
        p = s["postacie"].get(i)
        if p:
            p["x"] = min(prog_postaci(najwyzszy(p["a"])), p["x"] + w["c"])
    ev.append(("dyzur", f"{ZLECENIA[w['id']][0]}, zlecenie skończone: {ile_czego(co, ile)}"))


# ---------------------------------------------------------------- przyzwania


def brama_tygodnia(s: dict, dzis: str) -> list:
    """[poniedziałek, legendarna, epicka, epicka]: postacie, które w tym tygodniu wypadają częściej. Najpierw takie, których jeszcze nie ma."""
    pon, x = tydzien(dzis), s["gacha"]["tyg"]
    if x and x[0] == pon:
        return x
    r = los(s, "gwiazdy", pon)

    def wez(rz: int, ile: int) -> list:
        pula = [i for i, p in POSTACIE.items() if p["r"] == rz and not (x and i in x)]
        brak = [i for i in pula if i not in s["postacie"]]
        out = r.sample(brak, min(ile, len(brak)))
        return out + r.sample([i for i in pula if i not in out], ile - len(out))

    return [pon, *wez(2, 1), *wez(1, 2)]


def darmowy(s: dict, dzis: str) -> bool:
    return s["gacha"]["darmo"] != dzis


def cena_losu(s: dict, ktory: str, ile: int, dzis: str) -> tuple:
    if ktory == "sprzet":
        return "monety", DZIESIEC_SKRZYNEK if ile == 10 else CENA_SKRZYNKI
    return "zetony", 0 if ktory == "staly" and ile == 1 and darmowy(s, dzis) else DZIESIEC if ile == 10 else 1


def szansa_legendarnej(pl: int) -> float:
    """Szansa w procentach, gdy od ostatniej legendarnej było pl przyzwań."""
    return 100.0 if pl + 1 >= GWARANCJA[2] else SZANSE[2] + max(0, pl + 1 - MIEKKA) * MIEKKA_KROK


def _zdobadz(s: dict, pid: str, dzis: str, ev: list, skad: str) -> dict:
    p, w = POSTACIE[pid], s["postacie"].get(pid)
    if w is None:
        s["postacie"][pid] = _nowa_postac(dzis)
        if len(s["druzyna"]) < miejsca(s, DRUZYNA):
            s["druzyna"].append(pid)
        ev.append(("nowa", f"{skad}: {p['formy'][0]} ({RZADKOSCI[p['r']]}, {p['z'].lower()})"))
        return {"nowa": True, "gw": 0, "odl": 0}
    pelne = w["g"] >= MAX_GW
    odl = round(ODLAMKI[p["r"]] * (MNOZ_PELNE if pelne else 1))
    s["odlamki"] += odl
    if not pelne:
        w["g"] += 1
    ev.append(("gwiazdka", f"{skad}: {p['formy'][0]}, " + ("" if pelne else f"gwiazdka {w['g']} z {MAX_GW}, ") + ile_czego("odlamki", odl)))
    return {"nowa": False, "gw": 0 if pelne else w["g"], "odl": odl}


def _przyzwanie(s: dict, ktory: str, dzis: str, ev: list) -> dict:
    g = s["gacha"]
    g["n"] += 1
    s["licz"]["losy"] += 1
    r = los(s, "kapsula", g["n"])
    x = r.random() * 100
    leg = szansa_legendarnej(g["pl"])
    rz = 2 if x < leg else 1 if x < leg + SZANSE[1] or g["pe"] + 1 >= GWARANCJA[1] else 0
    g["pl"], g["pe"] = 0 if rz == 2 else g["pl"] + 1, 0 if rz else g["pe"] + 1
    pula = [i for i, p in POSTACIE.items() if p["r"] == rz]
    wybr = [i for i in (brama_tygodnia(s, dzis)[1:] if ktory == "tydzien" else g["zycz"]) if POSTACIE[i]["r"] == rz]
    traf = r.random() < 0.5
    if ktory == "tydzien" and rz == 2:  # pół na pół, a po pudle następna legendarna na pewno jest postacią tygodnia
        traf = traf or bool(g["gw"])
        g["gw"] = 0 if traf else 1
    pid = r.choice(wybr) if wybr and traf else r.choice([i for i in pula if i not in wybr] or pula)
    s["licz"]["legendy"] += rz == 2
    w = _zdobadz(s, pid, dzis, ev, "Przyzwanie")
    # kryształ czasem udaje gorszy i zmienia kolor dopiero przy rozbijaniu
    return {"co": "postac", "id": pid, "r": rz, "kolor": rz - 1 if rz and r.random() < 0.4 else rz, **w}


def _skrzynka(s: dict, ev: list) -> dict:
    g = s["gacha"]
    g["ns"] += 1
    r = los(s, "skrzynka", g["ns"])
    rz = 2 if g["ps"] + 1 >= GWARANCJA_SPRZETU else r.choices(range(3), weights=SZANSE_SPRZETU)[0]
    g["ps"] = 0 if rz == 2 else g["ps"] + 1
    i = _nowy_sprzet(s, r, rz)
    x = s["sprzet"][i]
    return {"co": "sprzet", "id": i, "r": rz, "kolor": rz, "x": dict(x), "nowa": False, "gw": 0, "odl": 0}


def losuj(s: dict, ktory: str, ile: int, dzis: str) -> tuple:
    """Zwraca (kryształy do rozbicia, pozostałe zdarzenia). Wynik zależy od ziarna i numeru przyzwania, więc ponowne otwarcie okna go nie zmieni."""
    if ktory not in BRAMY or ile not in (1, 10):
        raise NieMozna("Nie ma takiej bramy.")
    if ktory == "sprzet":
        _wymaga(s, "sprzet")
    s["gacha"]["tyg"] = brama_tygodnia(s, dzis)
    co, cena = cena_losu(s, ktory, ile, dzis)
    _zaplac(s, co, cena)
    if not cena:
        s["gacha"]["darmo"] = dzis
    ev: list = []
    kaps = [_skrzynka(s, ev) if ktory == "sprzet" else _przyzwanie(s, ktory, dzis, ev) for _ in range(ile)]
    _odznaki(s, ev)
    _zapisz_log(s, ev)
    return kaps, [(r, x) for r, x in ev if not x.startswith("Przyzwanie: ")]


def zyczenie(s: dict, pid: str) -> list:
    """Dopisuje postać do listy życzeń albo ją z niej skreśla."""
    z = s["gacha"]["zycz"]
    if pid in z:
        z.remove(pid)
        return [("zyczenie", "Skreślone z listy życzeń")]
    r = POSTACIE[pid]["r"]
    if r not in ZYCZENIA:
        raise NieMozna("Na listę życzeń można wpisać postacie epickie i legendarne.")
    te = [i for i in z if POSTACIE[i]["r"] == r]
    if len(te) >= ZYCZENIA[r]:  # najstarsze życzenie ustępuje miejsca
        z.remove(te[0])
    z.append(pid)
    return [("zyczenie", "Dopisane do listy życzeń")]


def wymien(s: dict, pid: str, dzis: str) -> list:
    if pid not in POSTACIE:
        raise NieMozna("Nie ma takiej postaci.")
    w = s["postacie"].get(pid)
    if w and w["g"] >= MAX_GW:
        raise NieMozna("Ta postać ma już wszystkie gwiazdki.")
    _zaplac(s, "odlamki", WYMIANA[POSTACIE[pid]["r"]])
    s["licz"]["wymiany"] += 1
    ev: list = []
    if w:
        w["g"] += 1
        ev.append(("gwiazdka", f"Wymiana: {POSTACIE[pid]['formy'][0]}, gwiazdka {w['g']} z {MAX_GW}"))
    else:
        _zdobadz(s, pid, dzis, ev, "Wymiana")
    _odznaki(s, ev)
    _zapisz_log(s, ev)
    return ev


# ---------------------------------------------------------------- zadania dnia, seria, odznaki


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


def mnoznik(karty: dict, dzien: str) -> int:
    """Ile setnych energii daje punkt tego dnia. Przy zwykłym celu 160 kart sto; kto ma cel mniejszy, dostaje z karty więcej."""
    return round(100 * max(0.85, min(2.0, (160 / cel_dnia(karty, dzien)) ** 0.6)))


NAGRODY = {"rozgrzewka": {"monety": 40}, "cel": {"monety": 50, "zetony": 1}, "czysto": {"monety": 80}, "plan": {"monety": 80}}


def zadania(s: dict, f: dict, dzien: str) -> list:
    """Zadania dnia: [(id, nazwa, zrobione, jest, cel)]. Kryształy są za karty, które da się policzyć także po nauce na telefonie.
    Stan powtórek i planu znamy tylko dla dzisiaj."""
    k = f["dni"].get(dzien, {}).get("k", 0)
    zr = s["zad"].get(dzien, [])
    cel = s["cele"].get(dzien) or cel_dnia(f["karty"], dzien)
    out = [("rozgrzewka", "Rozgrzewka", "rozgrzewka" in zr or k >= 20, min(k, 20), 20), ("cel", "Cel dnia", "cel" in zr or k >= cel, min(k, cel), cel)]
    if dzien == f["dzis"]:
        cz = f.get("czysto") is True and f["dni"].get(dzien, {}).get("pow", 0) >= 10
        out.append(("czysto", "Wszystkie powtórki", "czysto" in zr or cz, int(cz or "czysto" in zr), 1))
        if f.get("plan") is not None or "plan" in zr:
            out.append(("plan", "Fiszki z planera", "plan" in zr or bool(f["plan"]), int(bool(f["plan"]) or "plan" in zr), 1))
        if cz and f.get("plan") is not False:  # gdy nie ma już czego się uczyć, cel też jest zaliczony
            out[1] = ("cel", "Cel dnia", True, cel, cel)
    return out


def _daj(s: dict, nag: dict) -> str:
    for k, v in nag.items():
        s[k] += v
    return ", ".join(ile_czego(k, v) for k, v in nag.items())


def _l(k: str, n: int):
    return lambda s: s["licz"][k] >= n


def _ile(n: int, r: int | None = None):
    return lambda s: sum(r is None or POSTACIE[i]["r"] == r for i in s["postacie"] if i in POSTACIE) >= n


def _ktos(fn):
    return lambda s: any(fn(w) for i, w in s["postacie"].items() if i in POSTACIE)


ODZNAKI = {  # id: (nazwa, opis, warunek(s), nagroda)
    "pacjent1": ("Pierwsza krew", "Wygraj jedną walkę", lambda s: s["wyl"] >= 1, {"monety": 50}),
    "pacjent100": ("Łowcy demonów", "Wygraj 100 walk", lambda s: s["wyl"] >= 100, {"zetony": 3}),
    "pacjent1000": ("Postrach piekła", "Wygraj 1000 walk", lambda s: s["wyl"] >= 1000, {"zetony": 10}),
    **{f"odd{n}": (o[0], f"Pokonaj bossa: {o[2][-1][0]}", lambda s, n=n: s["kamp"] >= (n + 1) * W_KRAINIE, {"zetony": 2 + n // 3, "monety": 100 + 50 * n}) for n, o in enumerate(KRAINY)},
    "k500": ("Pół tysiąca", "500 kart", _l("karty", 500), {"monety": 100}),
    "k2500": ("Maraton", "2500 kart", _l("karty", 2500), {"zetony": 3}),
    "k10000": ("Żelazna pamięć", "10 000 kart", _l("karty", 10000), {"zetony": 8}),
    "k30000": ("Chodzący atlas", "30 000 kart", _l("karty", 30000), {"zetony": 15}),
    "s7": ("Tydzień bez przerwy", "Seria 7 dni", lambda s: s["seria"][2] >= 7, {"monety": 150}),
    "s30": ("Miesiąc", "Seria 30 dni", lambda s: s["seria"][2] >= 30, {"monety": 500}),
    "s100": ("Sto dni", "Seria 100 dni", lambda s: s["seria"][2] >= 100, {"monety": 1500}),
    "czysto7": ("Czyste konto", "7 razy wszystkie powtórki", _l("czysto", 7), {"zetony": 2}),
    "czysto30": ("Zero zaległości", "30 razy wszystkie powtórki", _l("czysto", 30), {"zetony": 5}),
    "plan7": ("Zgodnie z planem", "7 razy fiszki z planera", _l("plan", 7), {"zetony": 2}),
    "plan30": ("Plan to plan", "30 razy fiszki z planera", _l("plan", 30), {"zetony": 5}),
    "p8": ("Kompania", "8 bohaterów", _ile(8), {"monety": 200}),
    "p16": ("Mała armia", "16 bohaterów", _ile(16), {"zetony": 5}),
    "p24": ("Wszyscy przy ogniu", f"Wszystkich {len(POSTACIE)} bohaterów", _ile(len(POSTACIE)), {"zetony": 20}),
    "leg1": ("Legenda", "Pierwszy legendarny bohater", _ile(1, 2), {"monety": 200}),
    "leg4": ("Cztery legendy", "4 legendarnych bohaterów", _ile(4, 2), {"zetony": 5}),
    "leg8": ("Panteon", "Wszystkie 8 legend", _ile(8, 2), {"zetony": 15}),
    "talie10": ("Krok za krokiem", "10 skończonych talii", _l("talie", 10), {"zetony": 2}),
    "talie100": ("Długa droga", "100 skończonych talii", _l("talie", 100), {"zetony": 10}),
    "przeb1": ("Coś się budzi", "Pierwsze przebudzenie w walce", _l("przeb", 1), {"zetony": 2}),
    "reak500": ("Taniec żywiołów", "500 reakcji żywiołów", _l("reakcje", 500), {"zetony": 4}),
    "gw6": ("Sześć gwiazdek", "Komplet gwiazdek u jednej postaci", _ktos(lambda w: w["g"] >= MAX_GW), {"zetony": 3}),
    "awans1": ("Pierwszy awans", "Awansuj jedną postać", _l("awanse", 1), {"monety": 150}),
    "awans3": ("Ostateczna forma", "Odsłoń trzecią formę", _ktos(lambda w: w["a"] >= 3), {"zetony": 3}),
    "awans5": ("Żywa legenda", "Bohater po wszystkich awansach", _ktos(lambda w: w["a"] >= len(AWANSE)), {"zetony": 5}),
    "max": ("Szczyt", f"Postać na poziomie {MAX_POZIOM}", _ktos(lambda w: poziom_postaci(w) >= MAX_POZIOM), {"zetony": 8}),
    "um10": ("Opanowane do perfekcji", "Umiejętność na poziomie 10", _ktos(lambda w: w["u"] >= MAX_UM), {"zetony": 5}),
    "ekipa3": ("Zgrana paczka", "Trzy osoby z jednej ekipy w drużynie", lambda s: any(sum(i in v[3] for i in s["druzyna"]) >= 3 for v in EKIPY.values()), {"monety": 200}),
    "dyzur20": ("Gildia poleca", "20 zleceń", _l("dyzury", 20), {"zetony": 3}),
    "kons30": ("Pogromcy arcydemonów", "30 progów arcydemona", _l("konsylia", 30), {"zetony": 5}),
    "los100": ("Gość bram", "100 przyzwań", _l("losy", 100), {"monety": 300}),
    "los500": ("Gwiezdny szlak", "500 przyzwań", _l("losy", 500), {"odlamki": 50}),
    "zestaw": ("Komplet", "Trzy części jednego zestawu na jednej postaci", lambda s: any(len(w["sp"]) == 3 and len({s["sprzet"][str(i)]["z"] for i in w["sp"].values() if str(i) in s["sprzet"]}) == 1 for w in s["postacie"].values()), {"monety": 200}),
}  # fmt: skip


def _odznaki(s: dict, ev: list) -> None:
    for i, (n, _, war, nag) in ODZNAKI.items():
        if i not in s["odzn"] and war(s):
            s["odzn"][i] = 1
            ev.append(("odznaka", f"Odznaka „{n}”: {_daj(s, nag)}"))


def _zapisz_log(s: dict, ev: list, teraz: int | None = None) -> None:
    t = teraz or int(time.time())
    s["log"] = (s["log"] + [[t, x] for r, x in ev if r not in ("obchod", "faza", "przeb")])[-40:]


def _partie(s: dict, f: dict, ev: list) -> None:
    """Każda skończona partia talii liczy się raz, także gdy planer przeniesie ją na inny dzień."""
    bylo = {i for l in s["cz"].values() for i in l}
    teraz = list(f.get("czesci") or [])
    dzis = f["dzis"]
    if f.get("czysto") is True and f["dni"].get(dzis, {}).get("pow", 0) >= 10:
        teraz.append((f"p:{dzis}", "Powtórki"))
    talie = any(i[:2] not in ("p:", "c:") for i in s["cz"].get(dzis, [])) or f.get("plan") is not None
    for d in sorted(f["dni"]):  # dzień bez komputera (sam telefon) albo bez planera: liczy się cel dnia
        if s["start"] <= d <= dzis and "cel" in s["zad"].get(d, []) and f"c:{d}" not in bylo and (d < dzis or not talie):
            teraz.append((f"c:{d}" if d == dzis else f"p:{d}", "Cel dnia"))
    for i, nazwa in teraz:
        if i not in bylo:
            bylo.add(i)
            s["cz"].setdefault(dzis, []).append(i)
            krok(s, nazwa, ev)


def rozlicz(s: dict, f: dict, teraz: int | None = None, slad: dict | None = None) -> list:
    """Dolicza wszystko, czego w grze jeszcze nie ma. Zmienia `s`, zwraca zdarzenia [(rodzaj, tekst)]. Drugie wywołanie z tymi samymi danymi nic nie robi.
    f = {dzis, dni: {dzień: {p: punkty, k: karty, pow: powtórki}} z okna OKNO_DNI, karty: {dzień: karty} z całej historii, czysto: bool|None, plan: bool|None,
    czesci: [(id, nazwa)] skończonych partii talii}; z samych dni gra dolicza partię za cel dnia, gdy planu albo powtórek z tego dnia nie zna."""
    ev: list = []
    s["gacha"]["tyg"] = brama_tygodnia(s, f["dzis"])
    for d in sorted(f["dni"]):
        x = f["dni"][d]
        if not s["start"] <= d <= f["dzis"]:
            continue
        bylo, pon = s["roz"].get(d, [0, 0]), tydzien(d)
        if x["k"] and pon not in s["tyg"]:
            s["tyg"][pon] = arcydemon(s, pon)
        if x["p"] > bylo[0]:
            en = s["ul"] + (x["p"] - bylo[0]) * mnoznik(f["karty"], d)
            s["ul"] = en % 100
            _energia(s, en // 100, d, ev, s["tyg"].get(pon), slad)
        s["licz"]["karty"] += max(0, x["k"] - bylo[1])
        nowe = [max(x["p"], bylo[0]), max(x["k"], bylo[1])]
        if nowe != bylo:
            s["roz"][d] = nowe
        if x["k"] and d not in s["cele"]:
            s["cele"][d] = cel_dnia(f["karty"], d)
        for zid, nazwa, ok, _, _ in zadania(s, f, d):
            if ok and zid not in s["zad"].get(d, []):
                s["zad"].setdefault(d, []).append(zid)
                ev.append(("zadanie", f"{nazwa}: {_daj(s, NAGRODY[zid])}"))
                if zid != "rozgrzewka":
                    s["licz"]["cele" if zid == "cel" else zid] += 1
    _partie(s, f, ev)
    se = seria(f["karty"], s["start"], f["dzis"])
    s["seria"] = [se["ile"], se["zapas"], max(s["seria"][2], se["rekord"])]
    for n in [n for n in (*SERIA_NAGRODY, *range(150, se["ile"] + 1, 50)) if n <= se["ile"]]:
        if f"{se['pocz']}:{n}" not in s["sn"]:
            s["sn"] = [x for x in s["sn"] if x.startswith(se["pocz"])] + [f"{se['pocz']}:{n}"]
            ev.append(("seria", f"Seria {n} dni: {_daj(s, {'zetony': SERIA_NAGRODY.get(n, 10)})}"))
    _odznaki(s, ev)
    stare = (date.fromisoformat(f["dzis"]) - timedelta(days=OKNO_DNI + 7)).isoformat()
    for k in ("roz", "cele", "zad", "tyg", "wzd", "cz"):
        s[k] = {d: v for d, v in s[k].items() if d >= stare}
    _zapisz_log(s, ev, teraz)
    return ev


# ---------------------------------------------------------------- Anki


def dzis_anki(col) -> str:
    """Dzień według lokalnego zegara z granicą z ustawień Anki (zwykle 4:00)."""
    return col.db.scalar("select date(? - ?, 'unixepoch', 'localtime')", int(time.time()), _granica(col))


def _granica(col) -> int:
    return int(col.get_config("rollover", 4) or 0) * 3600


def fakty(col, s: dict, czysto: bool | None = None, plan: bool | None = None, czesci: list | None = None) -> dict:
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
    return {"dzis": dzis, "dni": {d: x for d, x in dni.items() if d >= od}, "karty": karty, "czysto": czysto, "plan": plan, "czesci": czesci or []}


def nowszy(a, b) -> dict | None:
    """Nowszy z dwóch zapisów (kolekcja i kopia na komputerze)."""
    x = [s for s in (a, b) if isinstance(s, dict) and isinstance(s.get("rev"), int)]
    return max(x, key=lambda s: s["rev"], default=None)


def wczytaj(col, kopia: dict | None = None) -> dict | None:
    """Stan gry albo None, gdy gra jeszcze się nie zaczęła (lub została skasowana)."""
    s = nowszy(col.get_config(KLUCZ, None), kopia)
    return uzupelnij(json.loads(json.dumps(s))) if s and s.get("v") == WERSJA_ZAPISU else None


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
