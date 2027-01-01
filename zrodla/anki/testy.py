"""Testy części bez okien na prawdziwej bibliotece Anki: pip install anki; python testy.py
Talie odwzorowują układ talii użytkownika (zrzuty z 27–28.12.2026), zadania pochodzą z planu na sesję zimową."""

import importlib.util
import json
import os
import sys
import tempfile
import time

from anki.collection import Collection

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(TU, "stetoskop_planer"))
spec = importlib.util.spec_from_file_location("rdzen", os.path.join(TU, "stetoskop_planer", "rdzen.py"))
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)

PF = {
    "02. Aminokwasy i puryny": [("2.1 Wrodzone wady metabolizmu", 11), ("2.2 Fenyloketonuria", 20), ("2.3 Tyrozynemia, alkaptonuria, albinizm", 16), ("2.4 Homocystynuria i hiperamonemie", 12), ("2.5 Dna moczanowa", 30)],
    "03. Lipidy i otyłość": [("3.1 Lipoproteiny", 20), ("3.2 Lipidogram i przyczyny dyslipidemii", 8), ("3.3 Dyslipidemie", 27), ("3.4 Leptyna i adipokiny", 21), ("3.5 Otyłość", 20)],
    "04. Węglowodany i cukrzyca": [("4.1 Zaburzenia wchłaniania i enzymopatie", 11), ("4.2 Insulina", 13), ("4.3 Cukrzyca typu 1 i 2", 21), ("4.4 Insulinooporność", 16), ("4.5 Powikłania ostre", 11), ("4.6 Powikłania przewlekłe", 26)],
    "05. OGTT i cukrzyca ciążowa": [("5.1 Test tolerancji glukozy", 9), ("5.2 Rozpoznawanie zaburzeń glikemii", 16), ("5.3 Cukrzyca w ciąży", 16)],
    "06. Zespół metaboliczny i wysiłek": [("6.1 Zespół metaboliczny", 20), ("6.2 Wysiłek fizyczny", 26)],
    "07. Nadciśnienie": [("7.1 Definicja i nadciśnienie pierwotne", 15), ("7.2 Regulacja ciśnienia", 15), ("7.3 Powikłania i przełom", 5), ("7.4 Nadciśnienie wtórne – nerki", 10), ("7.5 Nadciśnienie wtórne – endokrynologia", 32), ("7.6 Bezdech senny, koarktacja, nadciśnienie płucne", 11)],
    "08. Miażdżyca i choroba wieńcowa": [("8.1 Patogeneza miażdżycy", 18), ("8.2 Czynniki ryzyka miażdżycy", 12), ("8.3 Powikłania miażdżycy", 6), ("8.4 Przewlekły zespół wieńcowy", 7), ("8.5 Ostry zespół wieńcowy", 19), ("8.6 Zawał serca", 19)],
    "09. Choroby naczyniowe mózgu": [],
    "10. Niewydolność serca i wady": [("10.1 Ostra niewydolność serca", 15), ("10.2 Wstrząs", 14), ("10.3 Przewlekła niewydolność serca – podział", 19), ("10.4 Przewlekła niewydolność serca – mechanizmy", 25), ("10.5 Przewlekła niewydolność serca – objawy i leczenie", 17), ("10.6 Wady aortalne", 18), ("10.7 Wady mitralne", 13), ("10.8 Wady wrodzone", 25)],
    "11. Podsumowanie układu krążenia – przypadki": 4,
}
PM = {
    "1. Układ płciowy żeński": [("1.1 Szyjka – neoplazja i HPV", 31), ("1.2 Rak szyjki macicy", 35), ("1.3 Cytologia szyjki macicy", 14), ("1.4 Rozrost i rak endometrium", 22), ("1.5 Mięsaki i guzy mieszane trzonu", 25), ("1.6 Ciążowa choroba trofoblastyczna", 47), ("1.7 Jajnik, jajowód, endometrioza", 12)],
    "2. Patologia sutka": [("2.1 Zmiany łagodne", 20), ("2.2 Raki", 30)],
    "3. Układ płciowy męski": [("3.1 Nowotwory jądra", 54), ("3.2 Prostata", 43)],
    "4. Skóra": [("4.1 Budowa", 10), ("4.2 Rogowacenie", 10), ("4.3 Rak kolczystokomórkowy", 14), ("4.4 Rak podstawnokomórkowy", 14), ("4.5 Inne", 14), ("4.6 Czerniak", 39), ("4.7 Znamiona, torbiele, zmiany łagodne", 9)],
    "5. Tarczyca i nadnercza": [("5.1 Zapalenia i wole", 34), ("5.2 Raki tarczycy", 68), ("5.3 Nadnercza", 13)],
    "6. Nowotwory wieku dziecięcego": [("6.1 Neuroblastoma", 27), ("6.2 Nephroblastoma (guz Wilmsa)", 22), ("6.3 Mięsak Ewinga / PNET", 19)],
    "7. Z puli – spoza prezentacji [uzupełnienie]": 29,
}
# podtalie zdjęć mają te same numery co teoria – najtrudniejszy przypadek
ZDJ = [("1. Układ płciowy żeński", 20), ("2. Patologia sutka", 12), ("3. Układ płciowy męski", 12), ("4. Skóra", 15), ("5. Tarczyca i nadnercza", 10)]
DE = {"Choroby alergiczne": (111, 15), "Choroby bakteryjne": (81, 11), "Choroby wirusowe": (31, 13), "Grzybice": (126, 14), "Kiła": (95, 31), "Nowotwory skóry": (89, 5), "Semiotyka": (97, 31), "Stany przednowotworowe i nowotwory skóry": (106, 24), "Łuszczyca i zaburzenia rogowacenia": (122, 22)}
STARE = {"Wysiłek fizyczny": 40, "Leptyna i otyłość": 50, "Nadciśnienie tętnicze": 60, "Niewydolność serca": 40, "Powikłania cukrzycy": 45}


def kolekcja():
    col = Collection(os.path.join(tempfile.mkdtemp(), "a.anki2"))
    nt = col.models.by_name("Basic")
    from anki.collection import AddNoteRequest

    zad = []

    def dodaj(talia, ile):
        did = col.decks.id(talia)
        for i in range(ile):
            n = col.new_note(nt)
            n["Front"], n["Back"] = f"{talia.split('::')[-1]} – <b>pytanie</b> {i + 1}&nbsp;?", "odp"
            zad.append(AddNoteRequest(n, did))

    r = "III Rok::Patofizjologia::"
    for d, v in PF.items():
        col.decks.id(r + "Kolokwium 1::" + d)
        if isinstance(v, int):
            dodaj(r + "Kolokwium 1::" + d, v)
        else:
            for n, i in v:
                dodaj(f"{r}Kolokwium 1::{d}::{n}", i)
    for n, i in STARE.items():
        dodaj(r + "Tematy::" + n, i)
    r = "III Rok::Patomorfologia::Kolokwium 2::Prezentacje::"
    for n, i in ZDJ:
        dodaj(r + "1. Zdjęcia::" + n, i)
    for d, v in PM.items():
        if isinstance(v, int):
            dodaj(r + "2. Teoria::" + d, v)
        else:
            for n, i in v:
                dodaj(f"{r}2. Teoria::{d}::{n}", i)
    r = "III Rok::Dermatologia::Prezentacje::Egzamin::"
    for n, (a, b) in DE.items():
        dodaj(r + "Teoria::" + n, a)
        dodaj(r + "Zdjęcia::" + n, b)
    dodaj("Angielski::Wady serca", 30)
    col.add_notes(zad)
    return col


def plan():
    with open(os.path.join(TU, "testy_plan.json"), encoding="utf8") as f:
        return json.load(f)


def test_dopasowanie():
    col, z = kolekcja(), plan()
    t0 = time.time()
    w = R.oblicz(col, z)
    print(f"  {len(w['plan'])} zadań, {time.time() - t0:.2f} s, stan {len(json.dumps(w['stan'], ensure_ascii=False).encode()) // 1024} KB")
    zle = 0
    for p in w["plan"]:
        # „Choroby wirusowe” nie mają liczby w planie; części dzielą się po podtaliach, więc mogą się różnić o 1
        ok = p["pewne"] and (not p["wplanie"] or abs(p["razem"] - p["wplanie"]) <= 1)
        zle += not ok
        if not ok or "-v" in sys.argv:
            print("  ", "ok " if ok else "ŹLE", p["p"][:6], p["t"], "| plan", p["wplanie"], "| jest", p["razem"], [n.split("::", 2)[-1] for n in p["talie"]])
    assert not zle, f"{zle} zadań źle dopasowanych"
    a, b = [p for p in w["plan"] if p["t"].startswith("Fiszki: Kiła")]
    assert not set(a["cidy"]) & set(b["cidy"]) and len(set(a["cidy"]) | set(b["cidy"])) == 126, "części mają być rozłączne i dać całość"


def z_dzis(col, ds):
    return {
        "a": {"d": ds, "t": "Fiszki: 11. Podsumowanie układu krążenia", "p": "Patofizjologia", "n": "4 fiszki", "o": 2, "z": 1},
        "b": {"d": ds, "t": "Fiszki: 3.2 Lipidogram", "p": "Patofizjologia", "n": "8 fiszek", "o": 3, "z": 1},
        "c": {"d": ds, "t": "Powtórki Anki", "p": "", "o": 1, "z": 1},
        "d": {"d": ds, "t": "Fiszki: Coś, czego nie ma w Anki", "p": "Patofizjologia", "n": "8 fiszek", "o": 4, "z": 1},
        "e": {"d": ds, "t": "Fiszki: Kiła", "p": "Dermatologia", "u": 1, "z": 1},
        "f": {"d": ds, "k": "b", "od": "10:00", "do": "16:00", "z": 1},
    }


def ucz(col, did, ease, ile=999):
    col.decks.select(did)
    n = 0
    while n < ile:
        c = col.sched.getCard()
        if not c:
            break
        c.start_timer()
        col.sched.answerCard(c, ease)
        n += 1
    return n


def test_dzien():
    col = kolekcja()
    ds = R.dzien_anki(col).strftime("%Y-%m-%d")
    z = z_dzis(col, ds)
    w = R.oblicz(col, z)
    przed = col.db.all("select id, did from cards order by id")
    dz = R.na_dzis(w["plan"], ds)
    assert [x["id"] for x in dz] == ["a", "b"], dz
    t = R.przygotuj(col, dz)
    assert col.db.scalar("select count() from cards where did = ?", t["b"]) == 8
    assert R.przygotuj(col, R.na_dzis(R.oblicz(col, z)["plan"], ds)) == t, "drugie przygotowanie niczego nie zmienia"
    # pełny limit mimo domyślnych 20 nowych dziennie i kolejność jak w talii
    assert ucz(col, t["b"], 3, 3) == 3
    w = R.oblicz(col, z)
    s = w["stan"]["zad"]["b"]
    assert (s["t"], s["n"], s["u"]) == (8, 5, 3), s
    assert [k[1] for k in s["k"]] == [1, 1, 1, 0, 0, 0, 0, 0] and s["k"][0][0] == "3.2 Lipidogram i przyczyny dyslipidemii – pytanie 1 ?", s["k"]
    assert R.przygotuj(col, R.na_dzis(w["plan"], ds)) == t, "w trakcie nauki talia zostaje"
    assert not w["odhacz"]
    ucz(col, t["a"], 4)
    stary = R.przygotuj(col, R.na_dzis(w["plan"], ds))  # plan sprzed nauki
    assert list(stary) == ["b"] and not col.db.scalar("select count() from cards where type = 2 and odid <> 0"), "poznane karty nie wracają"
    w = R.oblicz(col, z)
    assert w["odhacz"] == ["a"] and w["stan"]["dni"][ds][0] == 7, (w["odhacz"], w["stan"]["dni"])
    z2 = R.odhaczone(z, w["odhacz"])
    assert z2["a"]["x"] and z2["a"]["z"] > 1
    # użytkownik cofnął odhaczenie: dodatek nie wciska go drugi raz
    z2["a"] = {**z2["a"], "x": 0}
    assert R.oblicz(col, z2, poprzedni=w["stan"])["odhacz"] == []
    # nieznany temat: bez talii i bez odhaczenia
    assert w["stan"]["zad"]["d"]["t"] == 0 and w["stan"]["zad"]["d"]["pw"] == 0
    # własne dopasowanie wygrywa
    m = {R.klucz_mapy(z["d"]): ["Angielski::Wady serca"]}
    assert R.oblicz(col, z, m)["stan"]["zad"]["d"]["t"] == 30
    # przygotowanie po ukończeniu pierwszego zadania i sprzątanie: żadna karta nie ginie i wraca do siebie
    R.przygotuj(col, R.na_dzis(R.oblicz(col, z2, poprzedni=w["stan"])["plan"], ds))
    assert len(R.nasze_talie(col)) == 1
    R.posprzataj(col)
    assert not R.nasze_talie(col) and col.db.all("select id, did from cards order by id") == przed
    assert col.db.scalar("select count() from cards where odid <> 0") == 0


def test_obca_filtrowana():
    """Talia filtrowana użytkownika zostaje, a jej karty nie są zabierane."""
    from anki.decks import DeckId

    col = kolekcja()
    ds = R.dzien_anki(col).strftime("%Y-%m-%d")
    f = col.sched.get_or_create_filtered_deck(DeckId(0))
    f.name = "Moja sesja"
    del f.config.search_terms[:]
    s = f.config.search_terms.add()
    s.search, s.limit = 'deck:"*3.2 Lipidogram*"', 3
    moja = col.sched.add_or_update_filtered_deck(f).id
    z = z_dzis(col, ds)
    w = R.oblicz(col, z)
    assert w["stan"]["zad"]["b"]["t"] == 8, "karty z talii filtrowanej liczą się do swojej talii"
    t = R.przygotuj(col, R.na_dzis(w["plan"], ds))
    assert col.db.scalar("select count() from cards where did = ?", t["b"]) == 5
    assert R.przygotuj(col, R.na_dzis(R.oblicz(col, z)["plan"], ds)) == t
    R.posprzataj(col)
    assert col.db.scalar("select count() from cards where did = ?", moja) == 3


def test_historia():
    """Reset postępu: karta poznana drugi raz znowu liczy się jako nowa. Powtórki odhaczają „Powtórki Anki”."""
    col = kolekcja()
    ds = R.dzien_anki(col).strftime("%Y-%m-%d")
    did = col.decks.id_for_name("Angielski::Wady serca")
    ucz(col, did, 4, 5)
    cidy = col.db.list("select distinct cid from revlog where id > ?", (col.sched.day_cutoff - 86400) * 1000)
    col.db.execute("update revlog set id = id - 86400000 * 3")
    d = R.historia(col)[0]
    assert sum(v[0] for v in d.values()) == 5 and ds not in d, d
    col.sched.schedule_cards_as_new(cidy[:2])
    col.sched.set_due_date(cidy[2:], "0")
    z = z_dzis(col, ds)
    w = R.oblicz(col, z)
    assert w["stan"]["pow"] == [3, 0] and not w["odhacz"], w["stan"]["pow"]
    ucz(col, did, 4)
    # zresetowane karty są na końcu kolejki, za limitem nowych, więc idą osobną talią
    ucz(col, R.przygotuj(col, [{"id": "r", "t": "Fiszki: reset", "cidy": cidy[:2]}])["r"], 4)
    w = R.oblicz(col, z)
    nowe = R.historia(col)[1]
    assert set(cidy[:2]) <= nowe and not set(cidy[2:]) & nowe, "po resecie karta jest znowu nowa, zwykła powtórka nie"
    assert w["stan"]["dni"][ds][:2] == [len(nowe), 3], w["stan"]["dni"]
    assert w["stan"]["pow"] == [0, 3] and w["odhacz"] == ["c"], (w["stan"]["pow"], w["odhacz"])


def test_powtorki():
    """Talia „Powtórki” ma wszystkie dzisiejsze powtórki mimo limitu talii, stoi przed resztą i nie zmienia się w trakcie nauki."""
    col = kolekcja()
    ds = R.dzien_anki(col).strftime("%Y-%m-%d")
    wszystkie = col.db.list('select id from cards where did in (select id from decks where name like "%Grzybice" or name like "%Kiła" or name like "%alergiczne") order by id')
    col.sched.set_due_date(wszystkie[:300], "0")
    col.sched.set_due_date(wszystkie[300:310], "2")
    miedzydn, zalegle, swieze = wszystkie[310:313], wszystkie[313:315], wszystkie[315:317]
    q = "update cards set type = 1, queue = ?, due = ?, left = 1001 where id = ?"
    for c in miedzydn:
        col.db.execute(q, 3, col.sched.today, c)
    for c in zalegle:
        col.db.execute(q, 1, col.sched.day_cutoff - 86400 - 5000, c)
    for c in swieze:
        col.db.execute(q, 1, col.sched.day_cutoff - 100, c)
    # wszystkie poznane trzy dni temu
    for i, c in enumerate(wszystkie[:317]):
        col.db.execute("insert into revlog values (?, ?, -1, 3, 1, 0, 2500, 4000, 0)", (col.sched.day_cutoff - 4 * 86400 + 7200) * 1000 + i, c)
    przed = col.db.all("select id, did, type, queue, due from cards order by id")
    ma_byc = set(wszystkie[:300] + miedzydn + zalegle + swieze)  # „swieze” = w trakcie nauki z dzisiaj, bez zadania na dziś
    assert set(R.karty_powtorek(col)) == ma_byc
    z = z_dzis(col, ds)
    w = R.oblicz(col, z)
    assert w["stan"]["pow"] == [307, 0] and R.oblicz(col, z, wszystkie=False)["stan"]["pow"][0] == 204, w["stan"]["pow"]
    # talie z wersji 1.0 (bez wykrzyknika) i 1.1 (powtórki bez podziału) zostają zastąpione
    from anki.decks import DeckId

    for nazwa, szukaj in (("Stetoskop 1 · stara", 'deck:"*3.2 Lipidogram*"'), ("! Stetoskop 0 · Powtórki", "is:due")):
        f = col.sched.get_or_create_filtered_deck(DeckId(0))
        f.name = nazwa
        del f.config.search_terms[:]
        s = f.config.search_terms.add()
        s.search, s.limit = szukaj, 999
        col.sched.add_or_update_filtered_deck(f)
    dz = R.na_dzis(w["plan"], ds)
    t = R.przygotuj(col, dz)
    did = t[R.ID_POWTOREK]
    gora = [n.name for n in col.sched.deck_due_tree().children]
    assert gora[:3] == ["! Stetoskop 0 · Powtórki", "! Stetoskop 1 · 11. Podsumowanie układu krążenia", "! Stetoskop 2 · 3.2 Lipidogram"] and "Stetoskop 1 · stara" not in gora, gora
    pod = {n.name: n for n in col.sched.deck_due_tree().children[0].children}
    assert list(pod) == ["Dermatologia"] and [(n.name, n.review_count + n.learn_count) for n in pod["Dermatologia"].children] == [(x, y) for x, y in w["stan"]["powt"][0][1]], pod
    assert not any(n.collapsed for n in (col.sched.deck_due_tree().children[0], pod["Dermatologia"])), "przedmioty i tematy są rozwinięte"
    assert [x for x, _ in w["stan"]["powt"][0][1]] == ["Choroby alergiczne", "Grzybice", "Kiła"] and sum(y for _, y in w["stan"]["powt"][0][1]) == 307
    assert sum((col.sched.deck_due_tree().children[0].review_count, col.sched.deck_due_tree().children[0].learn_count)) == 307, "limit 200 nie obcina talii nadrzędnej"
    assert set(col.db.list("select id from cards where did in (%s)" % ",".join(str(v) for k, v in t.items() if k.startswith(R.ID_POWTOREK)))) == ma_byc
    assert R.karty_powtorek(col) and R.do_powtorki(col) == 307 and R.zamiar(col, dz) == (t, [], []), "gotowe talie zostają"
    # dobrze ×40, źle ×2: pomylone zostają w talii i liczą się jako niedokończone, talia się nie przebudowuje
    ucz(col, did, 3, 40)
    ucz(col, did, 1, 2)
    zost = R.do_powtorki(col)
    assert 263 <= zost <= 267 and R.zamiar(col, dz)[1:] == ([], []), (zost, R.zamiar(col, dz)[1:])
    d = R.historia(col)[0][ds]
    assert d[0] == 0 and d[4] == d[1] and 40 <= d[1] <= 42 and 1 <= d[4] - d[3] <= 2, d
    # sprzątanie: nietknięte karty wracają dokładnie na swoje miejsce
    R.posprzataj(col)
    ruszone = set(col.db.list("select distinct cid from revlog where id > ?", (col.sched.day_cutoff - 86400) * 1000))
    po = {k[0]: k for k in col.db.all("select id, did, type, queue, due from cards")}
    assert all(po[k[0]] == k for k in przed if k[0] not in ruszone) and not col.db.scalar("select count() from cards where odid")
    assert not R.nadrzedne(col)
    # karta dodana przez użytkownika do talii nadrzędnej nigdy nie ginie razem z nią
    t = R.przygotuj(col, dz)
    n = col.new_note(col.models.by_name("Basic"))
    n["Front"] = "moja"
    col.add_note(n, t[R.ID_POWTOREK + "::Dermatologia"])
    ile = col.card_count()
    R.posprzataj(col)
    assert col.card_count() == ile and len(R.nadrzedne(col)) == 2 and not R.nasze_talie(col)
    R.przygotuj(col, dz)
    assert col.card_count() == ile and R.zamiar(col, dz)[1:] == ([], [])
    col.remove_notes([n.id])
    R.posprzataj(col)
    assert not R.nadrzedne(col)
    # powtórki wyłączone
    assert R.ID_POWTOREK not in R.przygotuj(col, dz, powtorki=False)


def test_w_nauce():
    """Karty w trakcie nauki z zadania, które użytkownik sam odhaczył, trafiają do „Powtórek” (zrzut z 1.01.2027: 55 „Uczonych”, a powtórek 0)."""
    col = kolekcja()
    ds = R.dzien_anki(col).strftime("%Y-%m-%d")
    z = z_dzis(col, ds)
    w = R.oblicz(col, z)
    t = R.przygotuj(col, R.na_dzis(w["plan"], ds))
    ucz(col, t["b"], 3, 5)  # 5 w trakcie nauki, 3 nowe
    w = R.oblicz(col, z)
    assert w["stan"]["pow"] == [0, 0] and w["stan"]["zad"]["b"]["u"] == 5, "karty z dzisiejszego zadania są w jego talii, nie w powtórkach"
    z["b"] = {**z["b"], "x": 5, "z": 5}
    w = R.oblicz(col, z)
    assert w["stan"]["pow"] == [5, 0] and w["stan"]["powt"] == [["Patofizjologia", [["03. Lipidy i otyłość", 5]]]] and not w["odhacz"], w["stan"]["pow"]
    t = R.przygotuj(col, R.na_dzis(w["plan"], ds))
    assert col.db.scalar("select count() from cards where did = ?", t[R.ID_POWTOREK + "::Patofizjologia::03. Lipidy i otyłość"]) == 5
    assert col.sched.deck_due_tree().children[0].learn_count == 5
    # dodatek odhaczył powtórki, potem doszły karty: cofa swoje odhaczenie, ale nie odhaczenie użytkownika
    z["c"] = {**z["c"], "x": 1000}
    assert R.oblicz(col, z, poprzedni={"odh": {"c": 1000}})["zmien"] == {"c": {"x": 0}}
    assert R.oblicz(col, z, poprzedni={"odh": {}})["zmien"] == {} and R.oblicz(col, z, poprzedni={"odh": {"c": 999999}})["zmien"] == {}
    # plan bez powtórek na dziś: zadanie dochodzi samo, na początek listy, a usunięte nie wraca
    del z["c"]
    w = R.oblicz(col, z)
    assert w["zmien"] == {f"pa-{ds}": {"d": ds, "t": "Powtórki Anki", "p": "", "n": "", "o": 1}}, w["zmien"]
    assert R.oblicz(col, {**z, f"pa-{ds}": {"u": 1, "z": 9}})["zmien"] == {}
    n = R.zmienione({**z}, z, w["zmien"], 77)
    assert n[f"pa-{ds}"]["z"] == 77 and R.oblicz(col, n)["zmien"] == {}


def test_dopasowanie_planu():
    from dopasowanie import dopasuj_plan as D

    def zad(d, t, o, p="A", **k):
        return {"d": d, "t": t, "p": p, "o": o, "z": 1, **k}

    def blok(d, do="16:00"):
        return {"d": d, "k": "b", "od": "10:00", "do": do}

    # 4.01.2027 = poniedziałek, 10.01 = niedziela; 6 h bloku = 306 min nauki
    bl = {f"b{i}": blok(f"2027-01-{i:02}") for i in range(4, 17)}
    ter = [{"przedmiot": "A", "data": "2027-01-16"}, {"przedmiot": "B", "data": "2027-02-20"}]
    z = {
        **bl,
        "pw": zad("2027-01-04", "Powtórki Anki", 1, ""),
        "a1": zad("2027-01-04", "Prezentacja: A1", 2, n="100 slajdów"),
        "a2": zad("2027-01-04", "Fiszki: A1", 3, n="60 fiszek"),
        "b1": zad("2027-01-04", "Pytania: B (40)", 4, "B"),
        "pw5": zad("2027-01-05", "Powtórki Anki", 1, ""),
        "a3": zad("2027-01-05", "Prezentacja: A2", 2, n="40 slajdów"),
    }
    t = (30, 10)
    w = D(z, "2027-01-04", ter, {"a2": 60}, [60, 0], [], t)
    assert w["zm"] == [] and w["min"] == 10 + 150 + 30 + 40 and w["cap"] == 306, w
    # dużo powtórek: przechodzi dalszy ciąg, w kolejności, zaraz po powtórkach następnego dnia; drugi przedmiot zostaje, jeśli się mieści
    w = D(z, "2027-01-04", ter, {"a2": 60}, [1000, 100], [], t)
    assert [x[0] for x in w["zm"]] == ["a2", "b1"] and all(x[2] == "2027-01-05" for x in w["zm"]), w
    assert 1 < w["pola"]["a2"]["o"] < w["pola"]["b1"]["o"] < 2 and not w["brak"]
    # dzień opuszczony: zaległe idą na dziś, przed resztę; odhaczone i stare „Powtórki Anki” zostają
    w = D({**z, "b1": {**z["b1"], "x": 5}}, "2027-01-05", ter, {"a2": 60}, [60, 0], [], t)
    assert [(x[0], x[2]) for x in w["zm"]] == [("a1", "2027-01-05"), ("a2", "2027-01-05")] and w["pola"]["a2"]["o"] < 2, w
    # niedziela: nic nowego, zaległe czekają do poniedziałku
    w = D(z, "2027-01-10", [ter[1]], {"a2": 60}, [60, 0], [], t)
    assert {x[2] for x in w["zm"]} == {"2027-01-11"} and len(w["zm"]) == 4, w
    # ostatni dzień na nowy materiał (7 dni przed terminem): zostaje mimo braku miejsca i jest zgłoszony
    w = D({**bl, "a": zad("2027-01-09", "Prezentacja: A", 2, n="200 slajdów"), "b": zad("2027-01-09", "Prezentacja: B", 3, "B", n="50 slajdów")}, "2027-01-09", ter, {}, [600, 0], [], t)
    assert [(x[0], x[2]) for x in w["zm"]] == [("b", "2027-01-11")] and w["brak"] == ["A"], w
    # przedmiot po terminie i zadania bez przedmiotu: nie ruszamy
    w = D({**bl, "a": zad("2027-01-04", "Fiszki: A", 2), "c": zad("2027-01-04", "Kupić zeszyt", 2, "")}, "2027-01-05", [{"przedmiot": "A", "data": "2027-01-04"}], {}, [0, 0], [], t)
    assert w["zm"] == [], w
    # przyszły nawał powtórek widać w prognozie
    w = D(z, "2027-01-04", ter, {"a2": 60}, [60, 0], [(1, 3, 1700)], t)
    assert [(x[0], x[2]) for x in w["zm"]] == [("a3", "2027-01-06")], w


def test_plan_codziennie():
    """Cały plan na sesję: pierwszy raz w dniu dopasowuje, drugi raz nie; po opuszczonym dniu nic nie ginie i kolejność w przedmiocie zostaje."""
    col, z = kolekcja(), plan()
    ds = R.dzien_anki(col).strftime("%Y-%m-%d")
    ter = [{"przedmiot": "Patofizjologia", "data": "2027-01-22"}, {"przedmiot": "Patomorfologia", "data": "2027-01-29"}, {"przedmiot": "Dermatologia", "data": "2027-02-09"}]
    w = R.oblicz(col, z, terminy=ter)
    assert w["stan"]["dop"]["d"] == ds
    nowy = R.zmienione(json.loads(json.dumps(z)), z, w["zmien"])
    w2 = R.oblicz(col, nowy, poprzedni=w["stan"], terminy=ter)
    assert w2["stan"]["dop"] == w["stan"]["dop"] and not w2["zmien"]
    assert {i: v.get("t") for i, v in z.items()} == {i: nowy[i].get("t") for i in z}


def test_podzial():
    for t, w in {
        "III Rok::Patofizjologia::Kolokwium 1::02. Aminokwasy i puryny::2.1 Wady": ("Patofizjologia", "02. Aminokwasy i puryny"),
        "III Rok::Patofizjologia::Tematy::Nadciśnienie tętnicze": ("Patofizjologia", "Nadciśnienie tętnicze"),
        "III Rok::Patomorfologia::Kolokwium 2::Prezentacje::1. Zdjęcia::4. Skóra": ("Patomorfologia", "4. Skóra"),
        "III Rok::Patomorfologia::Kolokwium 2::Prezentacje::2. Teoria::4. Skóra::4.6 Czerniak": ("Patomorfologia", "4. Skóra"),
        "III Rok::Dermatologia::Prezentacje::Egzamin::Zdjęcia::Kiła": ("Dermatologia", "Kiła"),
        "III Rok::Claude::Stetoskop::Pediatria::CSM1": ("Pediatria", "CSM1"),
        "Angielski::Wady serca": ("Angielski", "Wady serca"),
        "Angielski": ("Angielski", "Inne"),
        "Default": ("Default", "Inne"),
        "III Rok": ("III Rok", "Inne"),
        "! Stetoskop 0 · Powtórki": ("Inne", "Inne"),
        "! Stetoskop 0 · Powtórki::Dermatologia": ("Dermatologia", "Inne"),
    }.items():
        assert R.przedmiot_i_temat(t) == w, (t, R.przedmiot_i_temat(t))


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_") and callable(f):
            print(n)
            f()
    print("OK")
