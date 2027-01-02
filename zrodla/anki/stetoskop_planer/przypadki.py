"""Oddziały i przypadki kampanii (gra.py). Same dane. Nazwy to prawdziwe jednostki, ale przebieg walki nie ma nic wspólnego z leczeniem.

Oddział: (nazwa, powikłania, [(przypadek, typ, rysunek)]), ostatni przypadek jest najtrudniejszy. Rysunki są w figurki.py (CHOROBY).
"""

from __future__ import annotations

POWIKLANIA = {  # id: (nazwa, co robi)
    "namnaza": ("Namnażanie", "choroba co chwilę odzyskuje siły, więc trzeba szybko i mocno"),
    "dusznosc": ("Duszność", "im dłużej trwa przypadek, tym szybciej pacjent słabnie"),
    "zaostrzenie": ("Zaostrzenia", "co 20 uderzeń pacjent nagle traci dużo sił, pomaga tarcza"),
    "toksyny": ("Toksyny", "leczenie i tarcze działają o 40% słabiej"),
    "krwotok": ("Krwotok", "na początku pacjent słabnie dużo szybciej"),
    "pancerz": ("Rozregulowanie", "drużyna zadaje o 30% mniej obrażeń"),
    "opornosc": ("Oporność", "umiejętności ataku działają o 40% słabiej"),
    "nawrot": ("Nawrót", "pokonana choroba wraca raz z częścią sił"),
}

ODDZIALY = [
    ("Izba przyjęć", (), [
        ("Skręcona kostka", "S", "kosc"), ("Omdlenie", "U", "mozg"), ("Odwodnienie", "S", "kropla"), ("Oparzenie słoneczne", "C", "plomien"),
        ("Użądlenie", "C", "kropla"), ("Złamany nadgarstek", "S", "kosc"), ("Ból brzucha", "U", "plomien"), ("Wstrząs", "C", "serce")]),
    ("Oddział zakaźny", ("namnaza",), [
        ("Angina paciorkowcowa", "S", "ziarniak"), ("Grypa", "C", "wirus"), ("Zatrucie salmonellą", "S", "paleczka"), ("Róża", "C", "ziarniak"),
        ("Mononukleoza", "U", "wirus"), ("Borelioza", "U", "paleczka"), ("Gruźlica", "S", "paleczka"), ("Sepsa", "C", "ziarniak")]),
    ("Pulmonologia", ("dusznosc",), [
        ("Zapalenie oskrzeli", "S", "pluca"), ("Napad astmy", "U", "pluca"), ("Zapalenie płuc", "S", "ziarniak"), ("POChP", "C", "pluca"),
        ("Odma opłucnowa", "S", "pluca"), ("Mukowiscydoza", "U", "kropla"), ("Zatorowość płucna", "C", "krwinka"), ("ARDS", "U", "pluca")]),
    ("Kardiologia", ("zaostrzenie",), [
        ("Nadciśnienie", "S", "serce"), ("Migotanie przedsionków", "U", "serce"), ("Dławica piersiowa", "C", "serce"), ("Zapalenie osierdzia", "S", "plomien"),
        ("Kardiomiopatia", "U", "serce"), ("Zapalenie wsierdzia", "C", "ziarniak"), ("Niewydolność serca", "S", "serce"), ("Zawał serca", "C", "serce")]),
    ("Nefrologia", ("toksyny",), [
        ("Kamica nerkowa", "S", "kosc"), ("Odmiedniczkowe zapalenie nerek", "C", "paleczka"), ("Zespół nerczycowy", "U", "nerka"), ("Nefropatia IgA", "S", "nerka"),
        ("Wielotorbielowatość nerek", "U", "nerka"), ("Nefropatia cukrzycowa", "C", "nerka"), ("Ostre uszkodzenie nerek", "S", "nerka"), ("Mocznica", "U", "nerka")]),
    ("Hematologia", ("krwotok",), [
        ("Niedobór żelaza", "U", "krwinka"), ("Niedobór witaminy B12", "S", "krwinka"), ("Małopłytkowość", "C", "krwinka"), ("Hemofilia", "U", "kropla"),
        ("Anemia sierpowata", "S", "krwinka"), ("Zakrzepica żył głębokich", "C", "krwinka"), ("Szpiczak", "U", "komorka"), ("DIC", "S", "krwinka")]),
    ("Endokrynologia", ("pancerz",), [
        ("Niedoczynność tarczycy", "U", "gruczol"), ("Choroba Gravesa i Basedowa", "S", "gruczol"), ("Cukrzyca typu 2", "C", "kropla"), ("Zespół Cushinga", "S", "gruczol"),
        ("Choroba Addisona", "U", "gruczol"), ("Akromegalia", "S", "kosc"), ("Guz chromochłonny", "C", "komorka"), ("Przełom tarczycowy", "S", "gruczol")]),
    ("Neurologia", ("opornosc",), [
        ("Migrena", "U", "mozg"), ("Porażenie nerwu twarzowego", "S", "mozg"), ("Padaczka", "C", "mozg"), ("Stwardnienie rozsiane", "U", "mozg"),
        ("Choroba Parkinsona", "S", "mozg"), ("Miastenia", "C", "mozg"), ("Zapalenie opon mózgowych", "U", "paleczka"), ("Udar mózgu", "C", "mozg")]),
    ("Onkologia", ("nawrot",), [
        ("Czerniak", "C", "komorka"), ("Rak jelita grubego", "S", "komorka"), ("Rak piersi", "U", "komorka"), ("Rak płuca", "C", "komorka"),
        ("Chłoniak Hodgkina", "U", "komorka"), ("Ostra białaczka", "S", "krwinka"), ("Glejak", "U", "mozg"), ("Przerzuty", "C", "komorka")]),
    ("Intensywna terapia", ("dusznosc", "zaostrzenie"), [
        ("Ostre zapalenie trzustki", "S", "gruczol"), ("Śpiączka hipoglikemiczna", "U", "mozg"), ("Obrzęk płuc", "C", "pluca"), ("Niewydolność wątroby", "S", "gruczol"),
        ("Tamponada serca", "C", "serce"), ("Wstrząs anafilaktyczny", "U", "plomien"), ("Rozległe oparzenia", "S", "plomien"), ("Niewydolność wielonarządowa", "C", "komorka")]),
]  # fmt: skip
NA_ODDZIALE = 8
assert all(len(o[2]) == NA_ODDZIALE for o in ODDZIALY)
ILE = len(ODDZIALY) * NA_ODDZIALE


def przypadek(c: int) -> dict:
    """Przypadek kampanii o numerze c. Po ostatnim oddziale zaczyna się ostry dyżur: te same przypadki, coraz trudniejsze."""
    o, n = divmod(c % ILE, NA_ODDZIALE)
    nazwa, pow_, lista = ODDZIALY[o]
    tytul, typ, rys = lista[n]
    runda = c // ILE
    return {"c": c, "oddzial": nazwa if not runda else f"Ostry dyżur {runda}: {nazwa}", "o": o, "n": n, "nazwa": tytul, "typ": typ, "rys": rys, "szef": n == NA_ODDZIALE - 1, "pow": pow_, "runda": runda}
