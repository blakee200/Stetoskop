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
    (I, "Dawni bohaterowie Lumarii śpią za bramami. Świat zapomniał ich imiona, ale ja pamiętam. Mogę ich wezwać."),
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

# Fragmenty drogi: po każdej skończonej talii drużyna idzie krok dalej i widać jedno zdanie lub dwa. Dla każdej krainy siedem kroków, ostatni prowadzi pod bossa.
# Kto mówi: "" narrator, I Iskra, "*" pierwszy bohater z drużyny (kwestia musi pasować do każdego), inaczej imię.
DROGA = [
    [("", "Ścieżka za wami znika. Ta przed wami dopiero się namyśla."), (I, "Echo powtórzyło moje imię, zanim je powiedziałam. Nie lubię tego lasu."), ("", "Na korze ktoś wyrył strzałkę. Wszystkie drzewa mają taką samą, każda w inną stronę."),
     ("*", "Zostawiam znaki na kamieniach. Jeśli je zapomnimy, kamienie nie."), ("", "Mijacie chatę z nakrytym stołem. Zupa dawno wystygła, łyżka wciąż się kołysze."), (I, "Czuję żywicę i dym. Ktoś tu kiedyś palił ogniska dla zgubionych."), ("", "Drzewa rozstępują się same. W środku polany jedno z nich otwiera oczy.")],
    [("", "Pomost kończy się w połowie bagna. Dalej niosą was kępy trawy, które chyba oddychają."), (I, "Nie strącajcie tych światełek. To moi dalecy kuzyni, bardzo niewychowani."), ("", "W opuszczonej wiosce wszystkie drzwi są zabite deskami od środka."),
     ("*", "Coś idzie za nami od rana. Sądząc po krokach, ma stanowczo za dużo nóg."), ("", "Znajdujecie pustą kołyskę uplecioną z trzciny. Jest jeszcze ciepła."), (I, "Słyszycie to brzęczenie? To nie muchy. To kołysanka."), ("", "Mgła opada. Cała dolina jest jednym wielkim gniazdem.")],
    [("", "Schodzicie po schodach ratusza. Na czterdziestym stopniu zaczyna się morze."), ("", "Ryby pływają między straganami. Sprzedawca waży jedną z nich i prosi o trzy miedziaki."), (I, "Bąbel powietrza wokół nas trzyma się na mojej silnej woli. Mówcie do mnie miłe rzeczy."),
     ("", "Na rynku stoi pomnik bez głowy. Ktoś co roku kładzie pod nim świeże wodorosty."), ("*", "Ludzie machają do nas z okien. Nie wiem, czy witają, czy proszą o pomoc."), ("", "Dzwonnica jest zamknięta na siedem łańcuchów. Ostatni pękł dawno temu."), ("", "Cień nad miastem się porusza. To nie jest chmura. Chmury nie mają zębów.")],
    [("", "Szlak prowadzi po grani. Po obu stronach jest tylko niebo."), (I, "Liczcie od błysku do huku. Jeśli nie zdążycie powiedzieć „raz”, padnijcie."), ("", "Mijacie pole stopionych mieczy. Ktoś już tu kiedyś przyszedł walczyć ze smokiem."),
     ("*", "Wysoko. Pięknie. Nie patrzę w dół."), ("", "W jaskini znajdujecie ludzkie siodło, zrobione na smoczy grzbiet."), (I, "Kto jeździ na burzy? I dlaczego przestał?"), ("", "Grzmot nie milknie, tylko nabiera powietrza. Na szczycie rozkładają się skrzydła.")],
    [("", "Brama ogrodu jest otwarta. Kwiaty odwracają głowy w waszą stronę."), (I, "Czy ktoś pamięta, po co tu przyszliśmy? Żartuję. Chyba."), ("", "Wśród róż stoją posągi z filiżankami w dłoniach. Mają bardzo spokojne twarze."),
     ("", "Strumień płynie tu herbatą. Nikt nie pije, choć pachnie jak dom."), ("*", "Na wszelki wypadek noszę swoje imię zapisane na dłoni."), (I, "Pod tym krzewem ktoś zakopał listy. Setki listów, wszystkie zaczynają się od „Kochana”."), ("", "Na końcu alejki stoi stolik nakryty dla was. Zgadza się nawet liczba krzeseł.")],
    [("", "Kareta bez woźnicy czeka na rozdrożu. Drzwiczki otwierają się same."), (I, "Świece zapalają się, gdy przechodzimy. Jedna próbowała mnie poderwać."), ("", "W bibliotece księgi szepczą przez sen. Każda innym głosem."),
     ("*", "Na tym portrecie jesteśmy my. Farba jest jeszcze mokra."), ("", "W galerii brakuje jednego obrazu. Na ścianie został po nim jaśniejszy prostokąt i zaschnięta róża."), (I, "Ktoś powyrywał tu strony. Zawsze tę samą, w każdym egzemplarzu."), ("", "Zegar wybija północ trzeci raz z rzędu. Ktoś na górze zaczyna grać na organach.")],
    [("", "Śnieg pada tu do góry. Płatki wracają do chmur."), ("", "Na zamarzniętym jeziorze trwa bal. Tancerze stoją w pół kroku od stu zim."), (I, "Zimno mi. To znaczy: ja świecę z zimna. To bardzo zły znak u ognika."),
     ("*", "Ślady na śniegu prowadzą przed nami. Zgadza się nawet rozmiar naszych butów."), ("", "Pod lodem ktoś trzyma uniesioną rękę, jakby chciał o coś zapytać."), (I, "Nie patrzcie w tafle. Ja nie patrzę. Wam też nie radzę."), ("", "Wrota cytadeli są z jednego kawałka lodu. Pękają, zanim ktokolwiek zapuka.")],
    [("", "Wieża nie ma drzwi. Ma za to wasze odbicie, które wchodzi pierwsze."), ("", "Na każdym piętrze jesteście trochę starsi. Na siódmym ktoś z was się nie pojawia."), ("*", "Moje odbicie mrugnęło. Ja nie."),
     (I, "Szepczą do mnie jakimś imieniem. Nie moim. Nie słuchajcie ich."), ("", "Jedno lustro jest zasłonięte płótnem. Ktoś wyszył na nim małe, krzywe gwiazdy."), ("", "Schody prowadzą w dół, choć cały czas idziecie w górę."), ("", "Ostatnie lustro niczego nie odbija. Ktoś stoi po drugiej stronie i klaszcze.")],
    [("", "Ulice są puste, ale latarnie zapalają się jedna po drugiej. Ktoś was oczekuje."), (I, "Od kiedy znacie moje imię, jaśniej świecę. Zauważyliście? Ja tak."), ("", "Stara kobieta pyta każdego z was o godzinę. Zegarek nosi na własnej szyi."),
     ("", "Na murze ciągną się imiona. Ostatnie trzysta lat jest puste, bo nikt ich nie pamiętał."), ("*", "Jeden z umarłych ukłonił mi się jak staremu znajomemu."), (I, "Jest tu mały grób bez napisu. Możemy chwilę postać? Dziękuję."), ("", "Dzwony milkną. Na schodach katedry siedzi król i liczy dusze na liczydle z kości.")],
    [("", "Popiół pod stopami jest jeszcze ciepły. Każdy krok zostawia ślad, a ślad od razu znika."), (I, "Tam był mój pokój. Teraz jest tam jezioro lawy. Widok się poprawił."), ("", "Demony schodzą wam z drogi. Patrzą na Iskrę i nie wiedzą, czemu się boją."),
     ("*", "Cokolwiek czeka na dole, pamiętam, po co tu jestem. To już więcej niż on."), ("", "Na ścianach ktoś wydrapał kreski. Jedna na każdy dzień bez ognia. Jest ich ponad sto tysięcy."), (I, "Kiedyś zbiegałam po tych schodach boso. Miały siedemdziesiąt siedem stopni. Policzmy razem."), ("", "Ostatnie drzwi nie są zamknięte. Nigdy nie były. Nikt po prostu nie zapukał.")],
]  # fmt: skip
OTCHLAN = [
    ("", "Otchłań nie ma podłogi, ale ma bardzo stanowcze poglądy na temat gości."), (N, "Idę z przodu. Znam tu każdy cień. Sam je kiedyś karmiłem."), (I, "Im głębiej schodzimy, tym jaśniej świecę. Ktoś tu dobrze powtarza."), ("*", "Byliśmy tu już? Nie. Tamten kamień był bardziej zielony."),
    ("", "W ciemności ktoś liczy po cichu. Gdy się zatrzymujecie, on też przerywa."), (N, "Lira śpi w latarni. Mówcie ciszej. Albo głośniej, ona to lubi."), (I, "Zapominanie wraca co noc. My też."), ("", "Na dnie przepaści jest druga przepaść. Ktoś ustawił przy niej ławkę z widokiem."),
]  # fmt: skip
assert len(DROGA) == len(KRAINY) and all(len(x) == W_KRAINIE - 1 for x in DROGA)


def fragment(c: int) -> tuple:
    """(kto, tekst) po dojściu na krok c; po bossie fragmentu nie ma, bo jest cała scena."""
    o, n = divmod(c, W_KRAINIE)
    if not n:
        return ("", "")
    return DROGA[o][n - 1] if c < ILE else OTCHLAN[(c - ILE) % len(OTCHLAN)]


# Sceny po kolei: {tytul, o (numer krainy albo None), od (ile walk kampanii trzeba wygrać), kwestie, boss (czy na scenie stoi boss), po (czy już pokonany)}
PO_WALCE = ("Ścieżka do źródła", "Siedem imion", "Dzwon", "Najgorszy dzień", "Pusty dzban", "Wyrwana strona", "Odbicie", "Lira", "Brama", "Imię")
SCENY: list = [{"tytul": "Ostatnia iskra", "o": None, "od": 0, "kwestie": PROLOG, "boss": False, "po": False}]
for _o, _r in enumerate(ROZDZIALY):
    _boss = KRAINY[_o][2][-1][0].split(",")[0]
    for _tytul, _od, _kw, _b, _po in ((KRAINY[_o][0], 0, _r[0], False, False), (_boss, W_KRAINIE - 1, _r[1], True, False), (PO_WALCE[_o], W_KRAINIE, _r[2], True, True)):
        SCENY.append({"tytul": _tytul, "o": _o, "od": _o * W_KRAINIE + _od, "kwestie": _kw, "boss": _b, "po": _po})
SCENY.append({"tytul": "Strażnik Płomienia", "o": None, "od": ILE, "kwestie": EPILOG, "boss": False, "po": True})
