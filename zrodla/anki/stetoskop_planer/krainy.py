"""Świat gry (gra.py): krainy, demony, bossowie i fabuła. Same dane. Świat, postacie poboczne i dialogi są własne.

Fabuła w skrócie: Diabeł Nihael zgasił Wielki Płomień, który pamiętał wszystko, i świat zaczął zapominać. Drużyna schodzi przez dziesięć krain
do piekła z Iskrą, ostatnim ognikiem. Nauka jest pamięcią, a pamięć jest bronią.

Kraina: (nazwa, klątwy, [(demon, typ, rysunek)]), ostatni jest boss. Rysunki są w demony.py jako „wzór.barwa”.
Kolejność typów ustala trudność kampanii, więc przy zmianie nazw zostaw ją bez zmian.
"""

from __future__ import annotations

KLATWY = {  # id: (nazwa, co robi)
    "namnaza": ("Odradzanie", "demon co chwilę odzyskuje siły, więc trzeba szybko i mocno"),
    "dusznosc": ("Gęsta ciemność", "im dłużej trwa walka, tym szybciej przygasa płomień"),
    "zaostrzenie": ("Gromy", "co 20 uderzeń płomień nagle mocno przygasa, pomaga tarcza"),
    "toksyny": ("Trucizna", "leczenie i tarcze działają o 40% słabiej"),
    "krwotok": ("Zasadzka", "na początku walki płomień gaśnie dużo szybciej"),
    "pancerz": ("Lodowy pancerz", "drużyna zadaje o 30% mniej obrażeń"),
    "opornosc": ("Bariera", "umiejętności ataku działają o 40% słabiej"),
    "nawrot": ("Wskrzeszenie", "pokonany demon wstaje raz z częścią sił"),
}

KRAINY = [
    ("Las Ech", (), [
        ("Szlam z paproci", "S", "szlam.ziel"), ("Błędny ognik", "U", "ognik.nieb"), ("Wilk bez imienia", "S", "wilk.szar"), ("Nietoperz zmierzchu", "C", "nietoperz.fiol"),
        ("Szepczący cień", "C", "duch.fiol"), ("Korzenny golem", "S", "golem.braz"), ("Grzyb cudzych snów", "U", "grzyb.czer"), ("Echon, Strażnik Lasu", "C", "dab")]),
    ("Bagna Plag", ("namnaza",), [
        ("Bagienny szlam", "S", "szlam.fiol"), ("Skrzydlata plaga", "C", "nietoperz.ziel"), ("Pająk trzcinowy", "S", "pajak.ziel"), ("Topielec", "C", "duch.ziel"),
        ("Oko bagna", "U", "oko.ziel"), ("Zielony ognik", "U", "ognik.ziel"), ("Żarłoczna rosiczka", "S", "roslina.czer"), ("Zerathe, Królowa Roju", "C", "roj")]),
    ("Zatopione Miasto", ("dusznosc",), [
        ("Ośmiornica z portu", "S", "osmiornica.czer"), ("Głos syreny", "U", "duch.nieb"), ("Zatopiony rycerz", "S", "rycerz.nieb"), ("Czarna meduza", "C", "osmiornica.fiol"),
        ("Koralowy golem", "S", "golem.czer"), ("Perłowe oko", "U", "oko.nieb"), ("Kapitan bez twarzy", "C", "czaszka.nieb"), ("Thalor, Głos Głębin", "U", "lewiatan")]),
    ("Góry Burz", ("zaostrzenie",), [
        ("Golem z urwiska", "S", "golem.szar"), ("Żywa błyskawica", "U", "ognik.zolt"), ("Kruk wichrów", "C", "ptak.fiol"), ("Wilk grzmotu", "S", "wilk.zolt"),
        ("Kryształ burzy", "U", "krysztal.zolt"), ("Gargulec", "C", "diablik.szar"), ("Rycerz gromu", "S", "rycerz.zolt"), ("Vargrim, Smok Burzy", "C", "smok")]),
    ("Ogród Trucizn", ("toksyny",), [
        ("Kolczasta paszcza", "S", "roslina.ziel"), ("Czarna wdowa", "C", "pajak.fiol"), ("Grzybowy mędrzec", "U", "grzyb.fiol"), ("Jadowity szlam", "S", "szlam.zolt"),
        ("Pyłkowa zjawa", "U", "duch.roz"), ("Ćma zapomnienia", "C", "nietoperz.roz"), ("Ogrodnik z gliny", "S", "golem.ziel"), ("Belladonna, Wiedźma Zapomnienia", "U", "wiedzma")]),
    ("Krwawy Zamek", ("krwotok",), [
        ("Szepcząca księga", "U", "ksiega.czer"), ("Pusta zbroja", "S", "rycerz.czer"), ("Zamkowy nietoperz", "C", "nietoperz.czer"), ("Portret, który patrzy", "U", "lustro.czer"),
        ("Kościany gwardzista", "S", "szkielet.biel"), ("Czarna dama", "C", "duch.czer"), ("Krwawy kryształ", "U", "krysztal.czer"), ("Hrabia Morvane", "S", "wampir")]),
    ("Lodowa Cytadela", ("pancerz",), [
        ("Lodowy ognik", "U", "ognik.biel"), ("Biały wilk", "S", "wilk.biel"), ("Zmarznięta dusza", "C", "duch.biel"), ("Lodowy golem", "S", "golem.nieb"),
        ("Zimowe oko", "U", "oko.biel"), ("Rycerz szronu", "S", "rycerz.biel"), ("Śnieżna harpia", "C", "ptak.nieb"), ("Ysolde, Królowa Zimy", "S", "krolowa")]),
    ("Wieża Luster", ("opornosc",), [
        ("Żywe lustro", "U", "lustro.nieb"), ("Szklany golem", "S", "golem.fiol"), ("Cudzy cień", "C", "duch.szar"), ("Księga odbić", "U", "ksiega.nieb"),
        ("Kryształowy pająk", "S", "pajak.nieb"), ("Uśmiech bez twarzy", "C", "czaszka.roz"), ("Pryzmat", "U", "krysztal.roz"), ("Mirael, Książę Luster", "C", "ksiaze")]),
    ("Miasto Umarłych", ("nawrot",), [
        ("Upiór z bramy", "C", "duch.ziel"), ("Kościany wojownik", "S", "szkielet.zolt"), ("Księga kości", "U", "ksiega.ziel"), ("Kruk grabarza", "C", "ptak.szar"),
        ("Błękitna czaszka", "U", "czaszka.ziel"), ("Rycerz bez głowy", "S", "rycerz.fiol"), ("Latarnia dusz", "U", "ognik.fiol"), ("Ossarion, Król Lisz", "C", "lisz")]),
    ("Tron Piekieł", ("dusznosc", "zaostrzenie"), [
        ("Piekielny ogar", "S", "wilk.czer"), ("Ognisty diablik", "U", "diablik.czer"), ("Cień żalu", "C", "duch.czer"), ("Magmowy golem", "S", "golem.poma"),
        ("Czaszka w płomieniach", "C", "czaszka.czer"), ("Oko Otchłani", "U", "oko.czer"), ("Strażnik tronu", "S", "rycerz.czar"), ("Nihael, Diabeł Zapomnienia", "C", "diabel")]),
]  # fmt: skip
W_KRAINIE = 8
assert all(len(o[2]) == W_KRAINIE for o in KRAINY)
ILE = len(KRAINY) * W_KRAINIE

# Bossowie mają kolejne formy, a każdą zmianę formy zaczyna popisowy cios: (formy po pierwszej, ciosy)
BOSSY = [
    (["Echon Rozszalały"], ["Tysiąc Korzeni"]),
    (["Zerathe, Matka Głodu"], ["Szarańcza"]),
    (["Thalor, Żywa Fala"], ["Wielka Fala"]),
    (["Vargrim, Serce Cyklonu"], ["Ryk Gromu"]),
    (["Belladonna w Pełnym Rozkwicie"], ["Trzeci Łyk"]),
    (["Morvane, Krwawy Księżyc"], ["Ostatnia Strona"]),
    (["Ysolde, Wieczna Zamieć"], ["Zero Absolutne"]),
    (["Mirael o Tysiącu Twarzy"], ["Siedem Lat Nieszczęścia"]),
    (["Ossarion, Pan Ostatniej Bramy"], ["Marsz Umarłych"]),
    (["Nihael, Skrzydła Nocy", "Nihael, Ostatnie Wspomnienie"], ["Cisza", "Zaćmienie Świata"]),
]
assert len(BOSSY) == len(KRAINY)

# Arcydemon tygodnia. Typy idą w tej samej kolejności co typy bossów, bo losuje się numer.
ARCYDEMONY = [
    ("Tytan Korzeni", "C", "dab.noc"), ("Matka Much", "C", "roj.noc"), ("Wąż Otchłani", "U", "lewiatan.noc"), ("Nidrax, Czarny Smok", "C", "smok.noc"), ("Lunaria, Wiedźma Księżyca", "U", "wiedzma.noc"),
    ("Valdis, Krwawy Książę", "S", "wampir.noc"), ("Pani Lawin", "S", "krolowa.noc"), ("Pan Tysiąca Masek", "C", "ksiaze.noc"), ("Kościej Nieśmiertelny", "C", "lisz.noc"), ("Aurum, Smok Żądzy", "C", "smok.zlo"),
]  # fmt: skip
assert [x[1] for x in ARCYDEMONY] == [o[2][-1][1] for o in KRAINY]


def starcie(c: int) -> dict:
    """Walka kampanii o numerze c. Po tronie Diabła zaczyna się Otchłań: te same krainy, coraz trudniejsze."""
    o, n = divmod(c % ILE, W_KRAINIE)
    nazwa, klatwy, lista = KRAINY[o]
    demon, typ, rys = lista[n]
    runda, szef = c // ILE, n == W_KRAINIE - 1
    formy, ciosy = BOSSY[o] if szef else ([], [])
    if runda and szef and o == len(KRAINY) - 1:  # Nihael jest już po naszej stronie
        demon, rys, formy, ciosy = "Bezimienny Głód", "diabel.noc", ["Głód bez Dna", "Koniec Wszystkich Słów"], ciosy
    return {"c": c, "oddzial": nazwa if not runda else f"Otchłań {runda}: {nazwa}", "o": o, "n": n, "nazwa": demon, "typ": typ, "rys": rys, "szef": szef, "pow": klatwy, "runda": runda, "formy": formy, "ciosy": ciosy}


# ---------------------------------------------------------------- fabuła

I, N = "Iskra", "Nihael"  # "" to narrator

PROLOG = [
    ("", "W Lumarii płonął kiedyś Wielki Płomień. Pamiętał wszystko: każde imię, każdą piosenkę i każdą drogę do domu."),
    ("", "Pewnej nocy Diabeł Nihael zgasił go jednym tchem. Od tamtej pory świat zapomina."),
    ("", "Lasy zapominają ścieżek, rzeki brzegów, a ludzie własnych twarzy."),
    (I, "Słyszycie mnie? Dobrze. Jestem Iskra. Tyle zostało z Wielkiego Płomienia, więc proszę na mnie nie chuchać."),
    (I, "Sprowadzam bohaterów z innych światów, bo tutejsi zapomnieli, że nimi byli."),
    (I, "Diabeł żywi się tym, co zapomniane. Dlatego każda rzecz, której się uczycie, parzy go jak ogień."),
    (I, "Przed nami dziesięć krain, a na dnie piekła jego tron. Weźcie mnie ze sobą. Beze mnie będzie ciemno."),
]
ROZDZIALY = [  # dla każdej krainy: (wejście, przed bossem, po bossie)
    ([
        ("", "Las Ech powtarza ostatnie słowa tych, którzy zgubili w nim drogę."),
        (I, "Słyszycie? „Skręć przy…” i koniec. Ktoś nie zdążył dokończyć."),
        (I, "Pilnuje go Echon. Dawniej pokazywał ludziom drogę. Teraz sam nie wie, gdzie rośnie."),
    ], [
        ("Echon", "Kto depcze moje korzenie? Znałem kiedyś to słowo. Gość. A może ogień?"),
        (I, "Echonie, to ja, Iskra! Nie poznaje mnie."),
        ("Echon", "Ogień. Tak. Ogień trzeba zgasić."),
    ], [
        ("Echon", "Pamiętam. Ścieżka do źródła, trzeci pień od rzeki. Dziękuję wam."),
        ("Echon", "Pamiętam też tego, kto nas sadził. Młody strażnik o ciepłych dłoniach. Miał na imię Nihael."),
        (I, "Diabeł sadził drzewa? Echonie, coś ci się pomyliło."),
        ("Echon", "Drzewa się nie mylą, mała. Najwyżej zapominają."),
    ]),
    ([
        ("", "Na bagnach nic nie umiera do końca. Rany zarastają, zanim zdążą zaboleć."),
        (I, "Tutejsze potwory odzyskują siły. Bijcie szybko, zanim się pozbierają."),
    ], [
        ("Zerathe", "Ciszej. Dzieci śpią. Dziewięć tysięcy kołysek i ani jednej pustej."),
        (I, "Zerathe, twój rój pożera wioski!"),
        ("Zerathe", "Nihael obiecał, że żadne moje dziecko nie umrze. Rozumiał mnie jak nikt."),
    ], [
        ("Zerathe", "Na początku było ich siedmioro. Pamiętałam siedem imion. Cała reszta to tylko głód."),
        (I, "Skąd Diabeł miałby wiedzieć, co czuje matka?"),
        ("", "Nikt nie odpowiada. Płomyk Iskry drży, choć nie ma wiatru."),
    ]),
    ([
        ("", "Pod falami świecą okna. Mieszkańcy dalej chodzą na targ, bo zapomnieli, że miasto utonęło."),
        (I, "Ja i woda, świetny pomysł. Im dłużej tu walczymy, tym szybciej gasnę, więc trzymajcie mnie wysoko."),
    ], [
        ("Thalor", "Dzwon milczy, więc nikt nie wie o powodzi. Nie budźcie ich. Śpią tak ładnie."),
        (I, "Oni nie śpią, Thalorze. Oni toną od stu lat."),
        ("Thalor", "W takim razie utońcie razem z nimi."),
    ], [
        ("", "Dzwon bije pierwszy raz od stu lat. Na dnie ludzie podnoszą głowy i przypominają sobie niebo."),
        ("", "W katedrze odsłania się fresk: strażnik Nihael niesie Wielki Płomień, a za rękę trzyma go dziewczynka."),
        (I, "Ktoś zdrapał jej twarz. Tylko jej."),
        (I, "Dziwne. Wiem, że miała sukienkę w gwiazdy. Skąd ja to wiem?"),
    ]),
    ([
        ("", "Nad granią burza trwa od tylu lat, że pioruny mają już swoje ulubione szczyty."),
        (I, "Gdy powietrze zacznie trzeszczeć, szykujcie tarcze. Grom uderza tu równo jak zegar."),
    ], [
        ("Vargrim", "Nosiłem Nihaela na grzbiecie, kiedy był jeszcze człowiekiem. Nikogo innego nie poniosę."),
        (I, "Skoro go znałeś, powiedz, dlaczego zgasił Płomień!"),
        ("Vargrim", "Pokonajcie mnie, a powiem. Smok nie zdradza przyjaciół za darmo."),
    ], [
        ("Vargrim", "Dobrze walczycie. Słuchajcie więc. Nie zgasił go dla władzy."),
        ("Vargrim", "Wielki Płomień pamiętał wszystko, także najgorszy dzień jego życia. Co noc pokazywał mu go od nowa."),
        ("Vargrim", "Chciał zapomnieć o jednej osobie. Tylko że Płomienia nie da się zgasić po kawałku."),
        (I, "Więc cały świat zapłacił za jedno wspomnienie."),
    ]),
    ([
        ("", "Kwiaty pachną tu czymś znajomym. Kto je powącha, nie pamięta już czym."),
        (I, "Nie wąchać, nie dotykać, nie zrywać. Trucizna osłabia tu leczenie i tarcze."),
    ], [
        ("Belladonna", "Goście! Herbaty? Po pierwszym łyku znika smutek. Po drugim powód smutku. Po trzecim wy."),
        (I, "To ty uwarzyłaś mu napój zapomnienia!"),
        ("Belladonna", "Poprosił tak grzecznie. Łzy miał prawdziwe, sprawdziłam. Świetnie się nadały."),
    ], [
        ("Belladonna", "Wypił cały dzban i nic. Pamiętał dalej. Dopiero wtedy poszedł zgasić Płomień."),
        (I, "Jak miała na imię ta, o której chciał zapomnieć?"),
        ("Belladonna", "Ładne imiona zawsze wrzucam do kotła. Zapytajcie hrabiego. On zapisuje wszystko."),
    ]),
    ([
        ("", "W zamku hrabiego jest sto tysięcy ksiąg. W każdej mieszka ktoś, o kim zapomniano."),
        (I, "Tutaj atakują już od progu. Pierwsze chwile walki będą najgorsze."),
    ], [
        ("Morvane", "Spóźniliście się o trzysta lat, ale kolację podamy. Wy nią będziecie."),
        (I, "Szukamy imienia. Dziewczynka, córka strażnika Płomienia."),
        ("Morvane", "Ach, ta strona. Pan Nihael kazał ją wyrwać. Nie znoszę, gdy ktoś niszczy księgi, ale jego boję się bardziej niż was."),
    ], [
        ("", "W wyrwanym miejscu została tylko kołysanka, zapisana drobnym pismem. Imienia brak."),
        (I, "„Śpij, gwiazdo moja, nie gaśnij do rana…”"),
        ("", "Iskra nuci dalej. Następnych słów nie ma w księdze."),
        (I, "Nie patrzcie tak na mnie. Nie wiem, skąd je znam."),
    ]),
    ([
        ("", "Królowa zatrzymała tu czas w ostatniej chwili, w której wszyscy się jeszcze uśmiechali."),
        (I, "Lód chroni ich jak zbroja. Uderzacie słabiej, więc wzmacniajcie się nawzajem."),
    ], [
        ("Ysolde", "To, co zamarznie, nigdy nie zniknie. Jeszcze krok i was też zatrzymam, dokładnie takich, jacy jesteście."),
        (I, "To nie jest pamięć. To więzienie."),
        ("Ysolde", "Mówi to ognik, który boi się własnego odbicia."),
    ], [
        ("", "Lód pęka. W ostatniej tafli odbija się cała drużyna."),
        ("", "Tam, gdzie powinna świecić Iskra, stoi dziewczynka w sukience w gwiazdy."),
        (I, "Nie. Chodźmy stąd. Proszę."),
    ]),
    ([
        ("", "Każde lustro pokazuje tu prawdę. Dlatego nikt nie mieszka w wieży długo."),
        (I, "Magia odbija się od ścian, więc umiejętności będą słabsze. I nie pytajcie, co widzę."),
    ], [
        ("Mirael", "Witaj, Liro. Tak dawno nie było cię w moich lustrach."),
        (I, "Nie znam nikogo takiego."),
        ("Mirael", "Powiesz im, czy ja mam to zrobić? Nie? To najpierw pokażę im, jak wygląda porażka."),
    ], [
        (I, "Mam na imię Lira. Byłam córką Nihaela."),
        (I, "Pewnej zimy zasnęłam i już się nie obudziłam. Nie pomógł nawet strażnik Wielkiego Płomienia."),
        (I, "Płomień mnie zapamiętał. Kiedy tata go gasił, zostało jedno wspomnienie, którego nie umiał zdmuchnąć. To ja."),
        (I, "Jeśli rozpalimy Płomień, wrócę do niego i nie wiem, czy dalej będę sobą. Mimo to chodźmy."),
    ]),
    ([
        ("", "Umarli stoją w kolejce do bramy. Żaden nie pamięta, po co."),
        (I, "Kto tu padnie, ten jeszcze raz wstanie. Zostawcie sobie siły na drugą rundę."),
    ], [
        ("Ossarion", "Liro, dziecko. Oddam ci ciało, oddech i bicie serca. W zamian chcę tylko kryształów tej drużyny."),
        ("", "Przez chwilę w całym mieście jest zupełnie cicho."),
        (I, "Nie chcę, żeby ktoś mnie wskrzeszał. Chcę, żeby ktoś mnie pamiętał."),
    ], [
        ("Ossarion", "Trzy tysiące lat zbieram dusze i pierwszy raz ktoś mi odmówił."),
        ("", "Brama się otwiera. Umarli przypominają sobie, dokąd szli, i odchodząc, kłaniają się po kolei."),
        (I, "Za tą bramą jest już tylko on. Gdybym się zawahała, popchnijcie mnie."),
    ]),
    ([
        ("", "Na dnie piekła prawie nie ma ognia. Jest cisza, popiół i jeden tron."),
        (I, "Kiedyś tu mieszkałam. To była sala Wielkiego Płomienia."),
    ], [
        (N, "Zabierzcie to światełko. Boli mnie od niego głowa, a nie pamiętam dlaczego."),
        (I, "Tato."),
        (N, "Nie znam tego słowa. Zjadłem je dawno temu, razem z resztą świata."),
        (I, "Więc przypomnimy ci wszystko. Po kolei."),
    ], [
        (N, "Sukienka w gwiazdy. Uszyłem ją krzywo, a ty mówiłaś, że gwiazdy wcale nie są równe."),
        (N, "Lira. Masz na imię Lira."),
        (I, "No, nareszcie."),
        ("", "Wielki Płomień budzi się z jednej iskry. W całej Lumarii ludzie stają w miejscu i przypominają sobie, dokąd szli."),
        (I, "Nie dajcie mi zgasnąć, dobrze? Wystarczy, że co jakiś czas coś powtórzycie. Wtedy będę świecić."),
    ]),
]  # fmt: skip
EPILOG = [
    ("", "Nihael znów pilnuje Płomienia. Co wieczór dokłada do niego jedno wspomnienie."),
    (N, "Zapominania nie da się zabić. Zawsze wraca z Otchłani, większe i głodniejsze."),
    (N, "Pójdziecie tam ze mną? Tym razem stoję po waszej stronie."),
    (I, "Otchłań nie ma dna. Ale wy przecież dopiero się rozgrzewacie."),
]
assert len(ROZDZIALY) == len(KRAINY)

# Sceny po kolei: {tytul, o (numer krainy albo None), od (ile walk kampanii trzeba wygrać), kwestie, boss (czy na scenie stoi boss), po (czy już pokonany)}
PO_WALCE = ("Ścieżka do źródła", "Siedem imion", "Dzwon", "Najgorszy dzień", "Pusty dzban", "Wyrwana strona", "Odbicie", "Lira", "Brama", "Imię")
SCENY: list = [{"tytul": "Ostatnia iskra", "o": None, "od": 0, "kwestie": PROLOG, "boss": False, "po": False}]
for _o, _r in enumerate(ROZDZIALY):
    _boss = KRAINY[_o][2][-1][0].split(",")[0]
    for _tytul, _od, _kw, _b, _po in ((KRAINY[_o][0], 0, _r[0], False, False), (_boss, W_KRAINIE - 1, _r[1], True, False), (PO_WALCE[_o], W_KRAINIE, _r[2], True, True)):
        SCENY.append({"tytul": _tytul, "o": _o, "od": _o * W_KRAINIE + _od, "kwestie": _kw, "boss": _b, "po": _po})
SCENY.append({"tytul": "Strażnik Płomienia", "o": None, "od": ILE, "kwestie": EPILOG, "boss": False, "po": True})
