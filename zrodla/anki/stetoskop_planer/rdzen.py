"""Część bez okien i sieci: dopasowanie zadań planera do talii, stan fiszek, talie na dziś.

Wszystko działa na `col` (anki.collection.Collection), więc da się to sprawdzić testy.py bez uruchamiania Anki.
Zadania planera mają format opisany w shared/planer.js; wynik (`stan`) czyta shared/planer-anki.js.
"""

from __future__ import annotations

import html
import re
import time
import unicodedata
from datetime import datetime, timedelta

try:
    from .dopasowanie import POWTORKI, dopasuj_plan
except ImportError:  # testy.py wczytuje ten plik bez pakietu
    from dopasowanie import POWTORKI, dopasuj_plan

WERSJA = "1.10"
PREFIKS = "! Stetoskop "  # talie filtrowane dodatku: „! Stetoskop 1 · Aminokwasy”; wykrzyknik ustawia je na początku listy w Anki
WZOR_TALII = re.compile(r"^(?:! )?Stetoskop \d+ · ")  # bez wykrzyknika = z wersji 1.0
ID_POWTOREK = "powtorki"
PRZEDMIOTY = {"patomorfologia", "patofizjologia", "dermatologia", "pediatria", "choroby wewnetrzne", "ekg"}
# człony ścieżki talii, które niczego nie mówią o temacie („III Rok”, „Kolokwium 1”, „2. Teoria”)
UKLAD = re.compile(r"^(\w+ )?(rok|semestr)( \w+)?$|^(kolokwium|kolos|csm)?( \d+)?$|^(prezentacje?|teoria|zdjecia|egzamin|tematy|claude|stetoskop|anki)$")
FISZKI = re.compile(r"^(fiszki|talia)\b", re.I)
BEZ_LIMITU = 9999
MAX_KART = 450  # tyle treści fiszek najwyżej trafia na konto (reszta zadań ma same liczby)
DNI_NAPRZOD = 2
DNI_HISTORII = 60
ILE = re.compile(r"(\d+)\s*(?:fisz|kart)", re.I)
CZESC = re.compile(r"[,;]?\s*(?:część|czesc|cz\.)\s*(\d+)\s*$", re.I)
SLABE = {"i", "w", "z", "ze", "na", "do", "od", "oraz", "a", "o", "u", "drugi", "pierwszy", "trzeci", "wyklad", "seminarium", "czesc", "prezentacja"}


# ---------------------------------------------------------------- teksty


def norm(t: str) -> str:
    t = unicodedata.normalize("NFD", (t or "").lower().replace("ł", "l"))
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def rdzenie(t: str) -> set:
    """Słowa skrócone do 5 liter, żeby odmiana nie przeszkadzała (cukrzyca / cukrzycy)."""
    return {s[:5] for s in norm(t).split() if s not in SLABE and not s.isdigit() and len(s) > 1}


def podobne(zad: str, talia: str) -> float:
    a, b = rdzenie(zad), rdzenie(talia)
    if not a or not b:
        return 0.0
    w = len(a & b)
    return 0.6 * w / len(a) + 0.4 * w / len(b)


def temat(z: dict) -> tuple:
    """„Fiszki: Kiła, część 2” → („Kiła”, 2)."""
    t = re.sub(r"^\s*(fiszki|talia)\b\s*:?\s*", "", z.get("t") or "", flags=re.I)
    t = re.sub(r"\s*\(\s*\d+\s*(fisz\w*|kart\w*)?\s*\)\s*$", "", t).strip()
    m = CZESC.search(t)
    return (t[: m.start()].strip(), int(m.group(1))) if m else (t, 0)


def klucz_mapy(z: dict) -> str:
    return norm(z.get("p") or "") + "|" + norm(temat(z)[0])


def ile_w_planie(z: dict) -> int:
    m = ILE.search(z.get("n") or "") or re.search(r"\((\d+)\)\s*$", z.get("t") or "")
    return int(m.group(1)) if m else 0


NR = r"(\d+)(?:\.(\d+))?"


def numery(t: str) -> list:
    """Numery działów z treści: „4.1–4.5 i 4.7 Skóra” → [(4,1)…(4,5),(4,7)], „8. Miażdżyca, 11. Przypadki” → [(8,None),(11,None)].
    Zwraca [(numer, opis po numerze)]."""
    wynik, poz = [], []
    for m in re.finditer(r"(?<![\d.])(\d+)\.(\d+)(?:\s*[–—-]\s*(\d+)\.(\d+))?(?![\d.])|(?<![\d.])(\d+)\.(?=\s|$)", t):
        if m.group(5):
            nr = [(int(m.group(5)), None)]
        else:
            a, b = int(m.group(1)), int(m.group(2))
            c, d = (int(m.group(3)), int(m.group(4))) if m.group(3) else (a, b)
            nr = [(a, x) for x in range(b, d + 1)] if a == c and b <= d <= b + 60 else [(a, b), (c, d)]
        poz.append((m.start(), m.end(), nr))
    for i, (_, kon, nr) in enumerate(poz):
        opis = t[kon : poz[i + 1][0] if i + 1 < len(poz) else len(t)]
        wynik += [(n, opis) for n in nr]
    return wynik


def numer_talii(nazwa: str):
    m = re.match(r"\s*0*(\d+)(?:\.0*(\d+))?\.?(?=\s|$)", nazwa)
    return (int(m.group(1)), int(m.group(2)) if m.group(2) else None) if m else None


# ---------------------------------------------------------------- talie i dopasowanie


class Talie:
    """Drzewo talii bez talii filtrowanych i liczba kart w każdej (z podtaliami)."""

    def __init__(self, col):
        self.nazwy = {d.id: d.name for d in col.decks.all_names_and_ids(include_filtered=False)}
        self.karty = {}  # did → [(cid, nid, ord, type, queue, due, ivl, did)]
        for w in col.db.execute(
            "select id, nid, ord, type, queue, due, ivl, case when odid then odid else did end, did from cards where queue != -1 order by nid, ord"
        ):
            self.karty.setdefault(w[7], []).append((w[0], w[1], w[2], w[3], w[4], w[5], w[6], w[8]))
        self.po_nazwie = {n: i for i, n in self.nazwy.items()}
        self.ile = {}
        for did, n in self.nazwy.items():
            k = len(self.karty.get(did, ()))
            cz = n.split("::")
            for j in range(1, len(cz) + 1):
                p = "::".join(cz[:j])
                self.ile[p] = self.ile.get(p, 0) + k

    def z_podtaliami(self, nazwy) -> list:
        """Nazwy talii wraz z podtaliami, bez powtórzeń, w kolejności z Anki."""
        out = [n for n in self.nazwy.values() if any(n == x or n.startswith(x + "::") for x in nazwy)]
        return sorted(out, key=lambda n: [klucz_kolejnosci(c) for c in n.split("::")])

    def suma(self, nazwy) -> int:
        return sum(self.ile.get(n, 0) for n in bez_zagniezdzonych(nazwy))


def klucz_kolejnosci(cz: str):
    nr = numer_talii(cz)
    return (0, nr[0], nr[1] or 0, cz) if nr else (1, 0, 0, cz.lower())


def bez_zagniezdzonych(nazwy) -> list:
    return [n for n in nazwy if not any(n != x and n.startswith(x + "::") for x in nazwy)]


def _blisko(jest: int, plan: int) -> float:
    if not plan or not jest:
        return 0.0
    r = abs(jest - plan) / plan
    return 3.0 if r <= 0.03 else 1.5 if r <= 0.15 else 0.0


def dopasuj(z: dict, talie: Talie, czesci: int = 1) -> tuple:
    """→ (lista nazw talii, czy pewne). `czesci` = na ile części plan dzieli ten temat."""
    t, _ = temat(z)
    plan = ile_w_planie(z) * max(1, czesci)
    p = norm(z.get("p") or "")
    pula = [n for n in talie.ile if talie.ile[n] and not n.startswith(PREFIKS)]
    if p:
        wprz = [n for n in pula if any(norm(c).startswith(p[:9]) or p in norm(c) for c in n.split("::"))]
        if wprz:
            # sama talia przedmiotu nie jest tematem
            pula = [n for n in wprz if not (norm(n.split("::")[-1]) == p)]
        else:
            return [], False
    if not pula:
        return [], False
    nr = numery(t)
    if nr:
        r = _po_numerach(t, nr, pula, talie, plan)
        if r[0]:
            return r
    return _po_nazwie(t, pula, talie, plan)


def _po_numerach(t, nr, pula, talie, plan):
    zdjecia = "zdjec" in norm(t)
    grupy = {}  # numer główny → [(numer, opis)]
    for n, opis in nr:
        grupy.setdefault(n[0], []).append((n, opis))
    wynik, pewne = [], True
    for a, poz in grupy.items():
        kand = {}  # rodzic → {numer: talia}
        szukane = {n for n, _ in poz}
        for d in pula:
            cz = d.split("::")
            nd = numer_talii(cz[-1])
            if nd in szukane:
                # numer bez kropki każda talia sama dla siebie, „4.1” razem z rodzeństwem
                kand.setdefault(d if nd[1] is None else "::".join(cz[:-1]), {})[nd] = d
        naj = None
        for rodzic, m in kand.items():
            opis = " ".join(dict.fromkeys(o for _, o in poz))
            suma = talie.suma(m.values())
            podob = max([podobne(opis, d.split("::")[-1]) for d in m.values()] + [podobne(opis, c) for c in rodzic.split("::")[-2:]])
            pkt = 3 * len(m) / len(szukane) + 2 * podob
            if len(grupy) == 1:
                pkt += _blisko(suma, plan)
            if not zdjecia and "zdjec" in norm(rodzic):
                pkt -= 2
            if naj is None or pkt > naj[0]:
                naj = (pkt, m, podob)
        if naj is None:
            pewne = False
            continue
        if len(naj[1]) < len(szukane) or (naj[2] == 0 and not plan):
            pewne = False
        if next(iter(szukane))[1] is None and naj[2] < 0.3:
            pewne = False
        wynik += list(naj[1].values())
    if plan and abs(talie.suma(wynik) - plan) > 0.25 * plan:
        pewne = False
    return bez_zagniezdzonych(wynik), pewne and bool(wynik)


def _po_nazwie(t, pula, talie, plan):
    po = {}  # nazwa ostatniego członu → talie (Teoria::Kiła i Zdjęcia::Kiła to ten sam temat)
    for d in pula:
        po.setdefault(norm(re.sub(r"^\s*[\d.]+\s*", "", d.split("::")[-1])), []).append(d)
    opcje = []
    for lista in po.values():
        pod = podobne(t, re.sub(r"^\s*[\d.]+\s*", "", lista[0].split("::")[-1]))
        if pod < 0.45:
            continue
        zestawy = [bez_zagniezdzonych(lista)]
        for poziom in (1, 2):  # ta sama nazwa w dwóch różnych taliach nadrzędnych = możliwa kopia
            gr = {}
            for d in zestawy[0]:
                gr.setdefault("::".join(d.split("::")[:-poziom]), []).append(d)
            if len(gr) > 1:
                zestawy += list(gr.values())
        for i, zs in enumerate(zestawy):
            opcje.append((3 * pod + _blisko(talie.suma(zs), plan) - 0.01 * i, zs, pod))
    if not opcje:
        return [], False
    opcje.sort(key=lambda o: -o[0])
    _, zs, pod = opcje[0]
    s = talie.suma(zs)
    wspolne = len(rdzenie(t) & rdzenie(zs[0].split("::")[-1])) / max(1, len(rdzenie(t)))
    pewne = pod >= 0.6 and wspolne >= 0.5 and (not plan or abs(s - plan) <= 0.25 * plan)
    if not pewne and plan and _blisko(s, plan) == 3.0 and pod >= 0.5:
        pewne = True
    if not plan and len(opcje) > 1 and opcje[1][2] == pod and opcje[1][1] != zs and not set(opcje[1][1]) & set(zs):
        pewne = False
    return zs, pewne


def czesc_kart(talie: Talie, nazwy, nr: int, ile: int) -> list:
    """Karty zadania w stałej kolejności. Przy podziale na części dzieli każdą podtalię osobno,
    więc w części 1 są początki teorii i zdjęć, tak jak w prezentacji."""
    out = []
    for n in talie.z_podtaliami(nazwy):
        k = talie.karty.get(talie.po_nazwie[n], [])
        if ile > 1 and nr:
            k = k[len(k) * (nr - 1) // ile : len(k) * nr // ile]
        out += k
    return out


# ---------------------------------------------------------------- stan fiszek


def status(k: tuple) -> int:
    """0 nowa, 1 w nauce dzisiaj, 2 poznana."""
    _, _, _, typ, kolejka = k[:5]
    if typ == 0:
        return 0
    return 1 if typ == 1 and kolejka != 3 else 2


def tresc(col, cid: int, dl: int = 90) -> str:
    try:
        t = col.get_card(cid).question(browser=True)
    except Exception:
        return "(nie udało się odczytać)"
    obraz = "<img" in t.lower()
    t = re.sub(r"<(style|script)\b.*?</\1>", " ", t, flags=re.S | re.I)
    t = re.sub(r"\[\[type:.*?\]\]|\[anki:play:.*?\]|\[sound:.*?\]", " ", t)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    t = re.sub(r"\s+", " ", t).strip()
    if len(t) > dl:
        t = t[: dl - 1].rstrip() + "…"
    return (t + " (zdjęcie)" if obraz else t) or "(bez tekstu)"


def dzien_anki(col) -> datetime:
    """Data „dzisiaj” według Anki (doba zmienia się o godzinie z ustawień, zwykle o 4:00)."""
    return datetime.fromtimestamp(col.sched.day_cutoff - 86400 + 60)


def _dzien(kon: int, ms: int, cutoff: int) -> str:
    n = (cutoff * 1000 - 1 - ms) // 86400000
    return (datetime.fromtimestamp(kon) - timedelta(days=n)).strftime("%Y-%m-%d")


def historia(col) -> tuple:
    """Dzień po dniu: [nowe, powtórzone, sekundy, dobre, wszystkie odpowiedzi w powtórkach] i zbiór kart poznanych dziś
    oraz tempo z ostatnich dni: (sekundy na nową fiszkę w dniu poznania, sekundy na powtarzaną kartę w ciągu dnia)."""
    cut = col.sched.day_cutoff
    od = (cut - DNI_HISTORII * 86400) * 1000
    pocz = int(dzien_anki(col).timestamp())
    dni, dzis_nowe = {}, set()
    widziane = {}  # cid → czy karta była już poznana (reset postępu kasuje)
    for rid, cid, ease, factor, czas, typ in col.db.execute(
        "select id, cid, ease, factor, time, type from revlog where cid in (select cid from revlog where id >= ?) order by id", od
    ):
        if not ease:
            if typ == 4 and factor == 0:
                widziane[cid] = False
            continue
        nowa = not widziane.get(cid)
        widziane[cid] = True
        if rid < od:
            continue
        ds = _dzien(pocz, rid, cut)
        w = dni.setdefault(ds, {"n": set(), "p": set(), "s": 0, "sn": 0, "ok": 0, "all": 0})
        if nowa:
            w["n"].add(cid)
        elif cid not in w["n"] and cid not in w["p"]:
            w["p"].add(cid)
            w["all"] += 1  # skuteczność = pierwsza odpowiedź dnia na każdą powtarzaną kartę
            w["ok"] += ease > 1
        w["s"] += czas / 1000
        w["sn"] += czas / 1000 if cid in w["n"] else 0
        if rid >= (cut - 86400) * 1000 and nowa:
            dzis_nowe.add(cid)
    return {d: [len(w["n"]), len(w["p"]), round(w["s"]), w["ok"], w["all"]] for d, w in dni.items()}, dzis_nowe, _tempo([dni[d] for d in sorted(dni)[-14:]])


def _tempo(dni: list) -> tuple:
    def sr(ile: int, sek: float, domyslnie: float) -> float:
        return min(120.0, max(5.0, sek / ile)) if ile >= 50 else domyslnie

    return sr(sum(len(w["n"]) for w in dni), sum(w["sn"] for w in dni), 25.0), sr(sum(len(w["p"]) for w in dni), sum(w["s"] - w["sn"] for w in dni), 12.0)


def prognoza(col) -> list:
    """Przyszłe powtórki: [(za ile dni, odstęp karty, ile kart)]."""
    t = "(case when odid and odue then odue else due end)"
    return [(a, b, c) for a, b, c in col.db.all(f"select {t} - ?, max(1, ivl), count() from cards where queue in (2, 3) and {t} > ? group by 1, 2", col.sched.today, col.sched.today)]


def karty_powtorek(col, poza=()) -> list:
    """Wszystkie karty do zrobienia dziś poza nowymi, najbardziej zaległe najpierw: powtórki, nauka z terminem na dziś i na końcu karty
    w trakcie nauki (w Anki kolumna „Uczone”), także z tematów, które w planerze są już odhaczone. `poza` = karty z talii dzisiejszych zadań.
    Limit powtórek z ustawień talii tu nie działa."""
    termin = "(case when odid and (odue or queue != 1) then odue else due end)"
    poza = set(poza)
    return [
        c for c in col.db.list(
            f"select id from cards where (queue in (2, 3) and {termin} <= ?) or (queue = 1 and {termin} < ?) order by queue = 1, {termin}, id", col.sched.today, col.sched.day_cutoff
        ) if c not in poza
    ]  # fmt: skip


def w_zadaniach(plan_dnia: list) -> set:
    return {c for w in plan_dnia for c in w["cidy"]}


def do_powtorki(col, wszystkie: bool = True, poza=()) -> int:
    """Ile powtórek zostało na dziś: wszystkie (tyle jest w talii „Powtórki”) albo tyle, ile Anki pokaże w zwykłych taliach (z limitem)."""
    if wszystkie:
        return len(karty_powtorek(col, poza))
    n = sum(w.review_count for w in col.sched.deck_due_tree().children)
    uczone = col.db.list("select id from cards where (queue = 3 and due <= ?) or (queue = 1 and due < ?)", col.sched.today, col.sched.day_cutoff)
    return n + len(set(uczone) - set(poza))


def przedmiot_i_temat(talia: str) -> tuple:
    """„III Rok::Patofizjologia::Kolokwium 1::02. Aminokwasy::2.1 Wady” → („Patofizjologia”, „02. Aminokwasy”).
    Teoria i zdjęcia tego samego działu to jeden temat."""
    cz = talia.split("::")
    if WZOR_TALII.match(cz[0]):  # karta dodana przez użytkownika prosto do naszej talii
        cz = cz[1:]
    if not cz:
        return "Inne", "Inne"

    def uklad(c: str) -> bool:
        return bool(UKLAD.match(re.sub(r"^\d+ ", "", norm(c)) or norm(c)))

    i = next((i for i, c in enumerate(cz) if norm(c) in PRZEDMIOTY), None)
    if i is None:
        i = next((i for i, c in enumerate(cz) if not uklad(c)), 0)
    reszta = cz[i + 1 :]
    return cz[i], next((c for c in reszta if not uklad(c)), reszta[-1] if reszta else "Inne")


def podziel_powtorki(col, cidy: list) -> dict:
    """{przedmiot: {temat: [cid]}} w kolejności z Anki; w temacie zostaje kolejność z `cidy`."""
    nazwy = {d.id: d.name for d in col.decks.all_names_and_ids()}
    dom = dict(col.db.all(f"select id, case when odid then odid else did end from cards where id in ({','.join(map(str, cidy))})")) if cidy else {}
    pam, out, pisownia = {}, {}, {}
    for c in cidy:
        did = dom[c]
        if did not in pam:  # „Kiła” i „kiła” to dla Anki ta sama nazwa
            pam[did] = tuple(pisownia.setdefault(x.lower(), x) for x in przedmiot_i_temat(nazwy.get(did, "Inne")))
        p, t = pam[did]
        out.setdefault(p, {}).setdefault(t, []).append(c)
    return {p: dict(sorted(out[p].items(), key=lambda x: klucz_kolejnosci(x[0]))) for p in sorted(out, key=str.lower)}


def lista_fiszek(zadania: dict) -> list:
    out = [{"id": i, **z} for i, z in zadania.items() if isinstance(z, dict) and not z.get("u") and z.get("k") != "b" and z.get("d") and FISZKI.search(z.get("t") or "")]
    return sorted(out, key=lambda z: (z["d"], z.get("o") or 0, z["id"]))


def oblicz(col, zadania: dict, mapa: dict | None = None, poprzedni: dict | None = None, teraz: int | None = None, wszystkie: bool = True, terminy: list | None = None) -> dict:
    """Cały stan do wysłania. Nic nie zmienia w kolekcji. `terminy` = kolokwia z kalendarza; podane włączają codzienne dopasowanie planu.
    → {stan, odhacz: [id], zmien: {id: pola zadania do zapisania}, plan: [{id, t, p, d, x, talie, pewne, razem, nowe, nauka, cidy}]}"""
    mapa, poprzedni = mapa or {}, poprzedni or {}
    teraz = teraz or int(time.time() * 1000)
    dzis = dzien_anki(col)
    ds = dzis.strftime("%Y-%m-%d")
    do = (dzis + timedelta(days=DNI_NAPRZOD)).strftime("%Y-%m-%d")
    od = (dzis - timedelta(days=1)).strftime("%Y-%m-%d")
    talie = Talie(col)
    dni, dzis_nowe, tempo = historia(col)
    fis = lista_fiszek(zadania)
    czesci = {}
    for z in fis:
        czesci[klucz_mapy(z)] = max(czesci.get(klucz_mapy(z), 1), temat(z)[1])
    plan, stan_zad, odhacz, miejsce = [], {}, [], MAX_KART
    przed = {}  # przedmiot → {cid: (status, ivl)}
    odh = dict(poprzedni.get("odh") or {})
    pam = {}
    for z in fis:
        kl = klucz_mapy(z)
        if kl not in pam:
            wlasne = [n for n in (mapa.get(kl) or []) if n in talie.ile]
            pam[kl] = (wlasne, True) if wlasne else dopasuj(z, talie, czesci[kl])
        nazwy, pewne = pam[kl]
        karty = czesc_kart(talie, nazwy, temat(z)[1], czesci[kl])
        st = [status(k) for k in karty]
        nowe, nauka = st.count(0), st.count(1)
        w = {
            "id": z["id"], "t": z["t"], "p": z.get("p") or "", "d": z["d"], "x": bool(z.get("x")), "talie": nazwy, "pewne": pewne, "klucz": kl,
            "razem": len(karty), "nowe": nowe, "nauka": nauka, "wplanie": ile_w_planie(z), "cidy": [k[0] for k, s in zip(karty, st) if s < 2],
            "wlasne": bool(mapa.get(kl)),
        }  # fmt: skip
        plan.append(w)
        pr = przed.setdefault(w["p"] or "Inne", {})
        for k, s in zip(karty, st):
            pr[k[0]] = (s, k[6])
        if karty and pewne and not nowe and not nauka and not w["x"] and z["id"] not in odh:
            if z["d"] <= ds or any(k[0] in dzis_nowe for k in karty):
                odhacz.append(z["id"])
                odh[z["id"]] = teraz
                w["x"] = True
        s = {"t": len(karty), "n": nowe, "u": nauka, "tal": list(dict.fromkeys(n.split("::")[-1] for n in nazwy))[:12]}
        if not pewne:
            s["pw"] = 0
        if karty and miejsce > 0 and ((z["d"] <= do and not w["x"]) or od <= z["d"] <= do) and len(karty) <= 400:
            miejsce -= len(karty)
            s["k"] = [[k[0], x] for k, x in zip(karty, st)]
        stan_zad[z["id"]] = s
    for s in stan_zad.values():
        if "k" in s:
            s["k"] = [[tresc(col, cid), x] for cid, x in s["k"]]
    poza = w_zadaniach(na_dzis(plan, ds))
    pow_ = karty_powtorek(col, poza) if wszystkie else []
    zostalo, zrobione = len(pow_) if wszystkie else do_powtorki(col, False, poza), (dni.get(ds) or [0, 0])[1]
    dop = poprzedni.get("dop") if (poprzedni.get("dop") or {}).get("d") == ds else None
    if terminy is not None and not dop:
        w = dopasuj_plan(zadania, ds, terminy, {w["id"]: len(w["cidy"]) for w in plan if w["talie"] and w["pewne"]}, [zostalo, zrobione], prognoza(col), tempo)
        pola = w.pop("pola")
        dop = {"d": ds, **w}
        if pola:  # jeszcze raz, już na przesuniętych zadaniach (talie i listy fiszek na dziś)
            nowe = {i: {**z, **pola[i]} if i in pola else z for i, z in zadania.items()}
            out = oblicz(col, nowe, mapa, {**poprzedni, "dop": dop}, teraz, wszystkie, terminy)
            out["zmien"] = {**{i: dict(p) for i, p in pola.items()}, **out["zmien"]}
            return out
    zmien = {}
    dzisiejsze = [i for i, z in zadania.items() if isinstance(z, dict) and not z.get("u") and z.get("d") == ds and POWTORKI.search(z.get("t") or "")]
    if zostalo and not dzisiejsze and f"pa-{ds}" not in zadania:  # plan nie przewidział dziś powtórek; usuniętego zadania nie dodajemy drugi raz
        kol = [z.get("o") or 0 for z in zadania.values() if isinstance(z, dict) and not z.get("u") and z.get("k") != "b" and z.get("d") == ds]
        zmien[f"pa-{ds}"] = {"d": ds, "t": "Powtórki Anki", "p": "", "n": "", "o": min(kol, default=2) - 1}
    for i in dzisiejsze:
        x = zadania[i].get("x")
        if zostalo and x and i in odh and abs(x - odh[i]) < 60000:  # odhaczył to dodatek, a doszły karty; odhaczenia użytkownika nie cofa
            zmien[i] = {"x": 0}
            del odh[i]
    for i, z in zadania.items():
        if isinstance(z, dict) and not z.get("u") and not z.get("x") and z.get("d") == ds and POWTORKI.search(z.get("t") or "") and i not in odh:
            if not zostalo and zrobione:
                odhacz.append(i)
                odh[i] = teraz
    stan = {
        "v": 1, "wer": WERSJA, "kiedy": teraz, "d": ds, "mod": col.mod, "zad": stan_zad, "dni": dni, "pow": [zostalo, zrobione], "odh": odh,
        "prz": {p: [len(k), sum(1 for s, _ in k.values() if s == 0), sum(1 for _, i in k.values() if i >= 21)] for p, k in przed.items() if k},
    }  # fmt: skip
    if dop:
        stan["dop"] = dop
    if pow_:
        stan["powt"] = [[p, [[t, len(k)] for t, k in tem.items()]] for p, tem in podziel_powtorki(col, pow_).items()]
    return {"stan": stan, "odhacz": odhacz, "zmien": zmien, "plan": plan, "dzis": ds}


def odhaczone(zadania: dict, ids: list, teraz: int | None = None) -> dict:
    """Zadania z dopisanym odhaczeniem; „z” rośnie jak w planer.js, więc strona scali to z własnymi zmianami."""
    teraz = teraz or int(time.time() * 1000)
    for i in ids:
        z = zadania.get(i)
        if z and not z.get("u") and not z.get("x"):
            zadania[i] = {**z, "x": teraz, "z": max(teraz, int(z.get("z") or 0) + 1)}
    return zadania


def zmienione(teraz_na_koncie: dict, widziane: dict, zmien: dict, teraz: int | None = None) -> dict:
    """Nanosi zmiany dodatku na świeży plan z konta. Zadania zmienione w międzyczasie na stronie (inne „z”) zostawia."""
    teraz = teraz or int(time.time() * 1000)
    for i, pola in zmien.items():
        z, w = teraz_na_koncie.get(i), widziane.get(i)
        if (z or {}).get("z") == (w or {}).get("z") and bool(z) == bool(w):
            teraz_na_koncie[i] = {**(z or {}), **pola, "z": max(teraz, int((z or {}).get("z") or 0) + 1)}
    return teraz_na_koncie


# ---------------------------------------------------------------- talie na dziś


def na_dzis(plan: list, dzis: str) -> list:
    """Nieodhaczone zadania na dziś i zaległe, w których zostały fiszki do poznania. Bez zadań z niepewną talią."""
    return [w for w in plan if w["d"] <= dzis and not w["x"] and w["cidy"] and w["pewne"]]


def nazwa_talii(nr: int, w: dict, cyfr: int = 1) -> str:
    t = re.sub(r"^\s*(fiszki|talia)\b\s*:?\s*", "", w["t"], flags=re.I).replace("::", " ").replace('"', "")
    return f"{PREFIKS}{nr:0{cyfr}} · {t}"[:90].strip()


def nasze_talie(col) -> dict:
    return {d.name: d.id for d in col.decks.all_names_and_ids() if WZOR_TALII.match(d.name) and col.decks.is_filtered(d.id)}


def nadrzedne(col) -> dict:
    """Zwykłe talie nad powtórkami („! Stetoskop 0 · Powtórki” i przedmioty). Anki nie pozwala, żeby talia filtrowana miała podtalie."""
    return {d.name: d.id for d in col.decks.all_names_and_ids(include_filtered=False) if WZOR_TALII.match(d.name)}


def id_powtorek(col, chce) -> dict:
    """Identyfikatory do przycisku „Ucz się” dla wszystkich powtórek i dla przedmiotu."""
    nad, out = nadrzedne(col), {}
    for n in chce:
        cz = n.split("::")
        if len(cz) == 3:
            for zid, x in ((ID_POWTOREK, cz[0]), (f"{ID_POWTOREK}::{cz[1]}", "::".join(cz[:2]))):
                if x in nad:
                    out[zid] = nad[x]
    return out


def usun_puste(col, potrzebne=()) -> None:
    """Usuwa niepotrzebne talie nadrzędne, ale tylko całkiem puste: Anki kasuje karty razem ze zwykłą talią,
    a użytkownik mógł do niej coś dodać."""
    for n, did in sorted(nadrzedne(col).items(), key=lambda x: -x[0].count("::")):
        if any(p.startswith(n + "::") for p in potrzebne) or any(d.name.startswith(n + "::") for d in col.decks.all_names_and_ids()):
            continue
        if not col.db.scalar("select count() from cards where did = ? or odid = ?", did, did):
            col.decks.remove([did])


def zamiar(col, zadania_dnia: list, powtorki: bool = True) -> tuple:
    """Co trzeba zmienić, żeby talie zgadzały się z planem. Nic nie zmienia.
    → ({id zadania: id gotowej talii}, [id talii do usunięcia], [(nazwa, id zadania, [cid])] do utworzenia)"""
    gotowe, usun, nowe = {}, [], []

    def lista(war: str, cidy) -> set:
        return set(col.db.list(f"select id from cards where queue not in (-1, -2, -3) and ({war}) and id in ({','.join(map(str, cidy))})")) if cidy else set()

    # plan mógł powstać przed ostatnimi odpowiedziami: karta już poznana nie może wrócić jako przedwczesna powtórka
    zadania_dnia = [{**w, "cidy": [c for c in w["cidy"] if c in zostaly]} for w in zadania_dnia for zostaly in [lista("type = 0 or (type = 1 and queue = 1)", w["cidy"])] if zostaly]
    cyfr = len(str(len(zadania_dnia)))
    chce = {nazwa_talii(i + 1, w, cyfr): w for i, w in enumerate(zadania_dnia)}
    if powtorki:
        pow_ = karty_powtorek(col, w_zadaniach(zadania_dnia))
        if pow_:
            g = nazwa_talii(0, {"t": "Powtórki"}, cyfr)
            chce = {**{f"{g}::{p}::{t}": {"id": f"{ID_POWTOREK}::{p}::{t}", "cidy": k} for p, tem in podziel_powtorki(col, pow_).items() for t, k in tem.items()}, **chce}

    for n, did in nasze_talie(col).items():
        w = chce.get(n)
        if w:
            sa = set(col.db.list("select id from cards where did = ?", did))
            # karty w nauce mogą zostać w swojej talii; talię odnawiamy, gdy brakuje nowych albo są w niej obce
            if sa and not (sa - set(w["cidy"])) and not lista("odid = 0" if w["id"].startswith(ID_POWTOREK) else "type = 0 and odid = 0", set(w["cidy"]) - sa):
                gotowe[w["id"]] = did
                continue
        usun.append(did)
    wolne_w = f"odid = 0 or did in ({','.join(map(str, usun))})" if usun else "odid = 0"
    for n, w in chce.items():
        if w["id"] not in gotowe:
            wolne = lista(wolne_w, w["cidy"])
            if wolne:
                nowe.append((n, w["id"], [c for c in w["cidy"] if c in wolne]))
    return {**gotowe, **id_powtorek(col, chce)}, usun, nowe


def przygotuj(col, zadania_dnia: list, powtorki: bool = True) -> dict:
    """Tworzy talie z dzisiejszymi powtórkami (przedmiot → temat) i talie z dokładnie tymi fiszkami, które są w planie; stare talie dodatku usuwa
    (karty wracają do swoich talii). → {id zadania: id talii}. Nie rusza talii filtrowanych użytkownika."""
    from anki.decks import DeckId

    wynik, usun, nowe = zamiar(col, zadania_dnia, powtorki)
    if usun:
        col.decks.remove(usun)
    for n, zid, cidy in nowe:
        f = col.sched.get_or_create_filtered_deck(DeckId(0))
        f.name = n
        f.config.reschedule = True
        del f.config.search_terms[:]
        s = f.config.search_terms.add()
        s.search, s.limit, s.order = "cid:" + ",".join(map(str, cidy)), 9999, 6 if zid.startswith(ID_POWTOREK) else 5  # 6 = najdawniejszy termin, 5 = kolejność dodania
        wynik[zid] = col.sched.add_or_update_filtered_deck(f).id
    powt = [n for n in nasze_talie(col) if "::" in n]
    usun_puste(col, powt)
    for n, did in nadrzedne(col).items():
        d = col.decks.get(did)
        if d.get("reviewLimit") != BEZ_LIMITU:  # inaczej talia nadrzędna obcina powtórki do limitu z ustawień (zwykle 200)
            d["reviewLimit"] = d["newLimit"] = BEZ_LIMITU
            d["collapsed"] = False  # od razu widać tematy; późniejsze zwinięcie przez użytkownika zostaje
            col.decks.update_dict(d)
    return {k: v for k, v in wynik.items() if not k.startswith(ID_POWTOREK) or k.count("::") == 2} | id_powtorek(col, powt)


def posprzataj(col) -> int:
    t = list(nasze_talie(col).values())
    if t:
        col.decks.remove(t)
    usun_puste(col)
    return len(t)
