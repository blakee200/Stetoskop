"""Codzienne dopasowanie planu do Anki: raz dziennie przelicza, ile zajmą powtórki i zadania, i przesuwa te, które się nie mieszczą.

Bez okien, sieci i kolekcji (dane z Anki przygotowuje rdzen.py). Zasady:
- zaległe zadania z przedmiotem idą na pierwszy dzień, w którym jest miejsce; nadmiar z dnia przechodzi na następny, w tej samej kolejności,
- czas na naukę = bloki nauki z planera; dni bez bloku, niedziele i dni kolokwiów niczego nowego nie dostają,
- nowy materiał (prezentacje i fiszki) najpóźniej 7 dni przed terminem z przedmiotu, pytania najpóźniej dzień przed; gdy nie ma już późniejszego dnia,
  zadanie zostaje mimo braku miejsca,
- zadania z ostatniego tygodnia przed terminem, zadania bez przedmiotu i „Powtórki Anki” zostają na swoich dniach.
"""

from __future__ import annotations

import re
from datetime import date, timedelta

POWTORKI = re.compile(r"^powt[oó]rki\b.*\banki\b", re.I)
NOWE = re.compile(r"^(prezentacja|fiszki|talia)\b", re.I)
PYTANIA = re.compile(r"^(pytania|pula|quiz)\b", re.I)
MIN_SLAJD, MIN_PYTANIE, MIN_INNE = 1.5, 1.0, 30
PRZERWY = 0.85  # tyle z bloku to sama nauka
LUZ = 1.15  # zadania, które już są na dany dzień, ruszamy dopiero przy wyraźnym nadmiarze
MNOZNIK = 2.5  # o tyle mniej więcej rośnie odstęp po dobrej odpowiedzi


def _d(s: str) -> date:
    return date.fromisoformat(s)


def minuty(z: dict, kart, tempo: tuple) -> float:
    """Szacowany czas zadania. `kart` = ile fiszek zostało (None, gdy nie wiadomo)."""
    t, n = z.get("t") or "", z.get("n") or ""
    if re.match(r"(fiszki|talia)\b", t, re.I):
        if kart is None:
            m = re.search(r"(\d+)\s*(?:fisz|kart)", n)
            kart = int(m.group(1)) if m else 50
        return kart * tempo[0] / 60
    m = re.search(r"(\d+)\s*slajd", n)
    if m:
        return int(m.group(1)) * MIN_SLAJD
    if PYTANIA.match(t):
        m = re.search(r"\((\d+)\)", t) or re.search(r"\b(\d+) losowych", t)
        return int(m.group(1)) * MIN_PYTANIE if m else MIN_INNE
    return 60 if NOWE.match(t) else MIN_INNE


def dopasuj_plan(zadania: dict, dzis: str, terminy: list, karty: dict, powtorki: list, prognoza: list, tempo: tuple) -> dict:
    """karty: {id zadania: ile fiszek zostało}; powtorki: [zostało, zrobione] dziś; prognoza: [(za ile dni, odstęp, ile kart)] bez dzisiejszych;
    tempo: (sekundy na nową fiszkę, sekundy na powtórkę).
    → {zm: [[id, z dnia, na dzień, dawna kolejność]], pola: {id: {d, o}}, min, cap (dziś, minuty), brak: [przedmioty, które nie mieszczą się przed terminem]}"""
    t0 = _d(dzis)
    zywe = {i: z for i, z in zadania.items() if isinstance(z, dict) and not z.get("u") and z.get("d")}
    egz = {}
    for t in terminy:
        if isinstance(t, dict) and t.get("przedmiot") and (t.get("data") or "") >= dzis:
            egz[t["przedmiot"]] = min(egz.get(t["przedmiot"], "9999"), t["data"])
    dni_egz = {t.get("data") for t in terminy if isinstance(t, dict)}
    byly_egz = {t.get("przedmiot") for t in terminy if isinstance(t, dict)} - set(egz)

    bloki, na_dzien = {}, {}
    for i, z in zywe.items():
        if z.get("k") == "b":
            try:
                a, b = ([int(x) for x in z[k].split(":")] for k in ("od", "do"))
                bloki[z["d"]] = bloki.get(z["d"], 0) + max(0, (b[0] - a[0]) * 60 + b[1] - a[1])
            except (KeyError, ValueError, IndexError):
                pass
        else:
            na_dzien.setdefault(z["d"], []).append(i)

    def kolej(i):
        return (zywe[i]["d"], zywe[i].get("o") or 0, i)

    def dobry(d: str) -> bool:
        return bloki.get(d, 0) > 0 and _d(d).weekday() != 6 and d not in dni_egz

    def ostatni(i):
        """Najpóźniejszy sensowny dzień zadania albo None (bez terminu)."""
        e = egz.get(zywe[i].get("p"))
        return str(_d(e) - timedelta(days=7 if NOWE.match(zywe[i].get("t") or "") else 1)) if e else None

    def ruchome(i) -> bool:
        z = zywe[i]
        if z.get("x") or not z.get("p") or not (NOWE.match(z.get("t") or "") or PYTANIA.match(z.get("t") or "")):
            return False
        e = egz.get(z["p"])
        return not e or z["d"] <= str(_d(e) - timedelta(days=7))

    zalegle = sorted((i for i, z in zywe.items() if z.get("k") != "b" and z["d"] < dzis and not z.get("x") and z.get("p") and z["p"] not in byly_egz and not POWTORKI.match(z.get("t") or "")), key=kolej)
    koniec = max([dzis, *na_dzien, *bloki])
    dobre = [str(t0 + timedelta(days=k)) for k in range((_d(koniec) - t0).days + 1) if dobry(str(t0 + timedelta(days=k)))]
    fala = {}  # dzień od dziś → {odstęp: ile powtórek}
    for za, odstep, ile in prognoza:
        if za > 0:
            w = fala.setdefault(za, {})
            w[odstep] = w.get(odstep, 0) + ile

    def wroci(k: int, odstep: int, ile: float) -> None:
        w = fala.setdefault(k + odstep, {})
        w[odstep] = w.get(odstep, 0) + ile

    wynik = {"zm": [], "pola": {}, "min": 0, "cap": round(bloki.get(dzis, 0) * PRZERWY), "brak": []}
    niesione = zalegle
    for k in range((_d(koniec) - t0).days + 1):
        d = str(t0 + timedelta(days=k))
        if k:
            ile_pow = 0
            for odstep, ile in fala.pop(k, {}).items():
                ile_pow += ile
                wroci(k, max(odstep + 1, round(odstep * MNOZNIK)), ile)
        else:
            ile_pow = sum(powtorki)
        zajete, cap = ile_pow * tempo[1] / 60, bloki.get(d, 0) * PRZERWY
        swoje = sorted(na_dzien.get(d, []), key=kolej)
        czas = {i: minuty(zywe[i], None if zywe[i].get("x") else karty.get(i), tempo) for i in [*niesione, *swoje]}
        stale = [i for i in swoje if not ruchome(i) or not dobry(d)]
        zajete += sum(czas[i] for i in stale if not POWTORKI.match(zywe[i].get("t") or ""))
        przyjete, dalej, stop = list(stale), [], set()
        for i in [*niesione, *(i for i in swoje if i not in stale)]:
            z, swoj, kon = zywe[i], i in swoje, ostatni(i)
            pozniej = [x for x in dobre if x > d and (not kon or x <= kon)]
            miejsce = dobry(d) and z["p"] not in stop and zajete + czas[i] <= cap * (LUZ if swoj else 1)
            if miejsce or not pozniej:
                # bez późniejszego dnia zadanie zostaje tu, gdzie jest; zaległe trafia na dziś
                if not miejsce and dobry(d) and z["p"] not in wynik["brak"]:
                    wynik["brak"].append(z["p"])
                zajete += czas[i]
                przyjete.append(i)
            else:
                dalej.append(i)
                stop.add(z["p"])  # dalsze tematy z tego przedmiotu nie wyprzedzą wcześniejszego
        for i in przyjete:
            if NOWE.match(zywe[i].get("t") or "") and re.match(r"(fiszki|talia)\b", zywe[i]["t"], re.I) and not zywe[i].get("x"):
                wroci(k, 1, karty.get(i) or 0)
        nowi = [i for i in przyjete if zywe[i]["d"] != d]
        if nowi:
            # między „Powtórki Anki” a resztę dnia; ułamki, żeby nie ruszać innych zadań
            o_p = max([zywe[i].get("o") or 0 for i in swoje if POWTORKI.match(zywe[i].get("t") or "")], default=0)
            o_n = min([zywe[i].get("o") or 0 for i in swoje if (zywe[i].get("o") or 0) > o_p and i not in dalej], default=o_p + 1)
            for j, i in enumerate(nowi):
                wynik["pola"][i] = {"d": d, "o": round(o_p + (o_n - o_p) * (j + 1) / (len(nowi) + 1), 6)}
                wynik["zm"].append([i, zywe[i]["d"], d, zywe[i].get("o") or 0])
        if not k:
            wynik["min"] = round(zajete)
        niesione = dalej
    return wynik
