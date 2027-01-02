"""Postacie do gry (gra.py). Same dane, żeby dało się je zmieniać bez ruszania zasad. Cała ekipa jest wymyślona na potrzeby gry.

Postać: (identyfikator, rzadkość 0–2, typ, rola, żywioł, klasa, [trzy formy], rodzaj umiejętności, [trzy odmiany ataku], przebudzenie, talent, kwestia, historia).
Drugą formę i drugą odmianę ataku daje 1. awans, trzecią 3. awans, a przebudzenie 2. Rodzaje umiejętności, żywioły, role i talenty opisuje walka.py, rysunki są w sylwetki.py.
Identyfikator postaci jest zapisany w postępie gracza, więc raz wydanego NIE zmieniaj ani nie używaj ponownie.
"""

from __future__ import annotations

RZADKOSCI = ["rzadka", "epicka", "legendarna"]
TYPY = {"U": "Umysł", "S": "Siła", "C": "Cień"}  # Umysł > Siła > Cień > Umysł
ROLE = {"N": "Natarcie", "K": "Kontrola", "W": "Wsparcie", "O": "Opieka"}
ZYWIOLY = {"ogien": "Ogień", "mroz": "Mróz", "grom": "Grom", "wicher": "Wicher", "blask": "Blask", "mrok": "Mrok"}
STARTERY = ["zephra", "gideon", "azrel"]

LISTA = [
    # legendarne
    ("kael", 2, "S", "N", "blask", "Upadły rycerz", ["Kael Bezimienny", "Kael, Przebudzone Ostrze", "Kael, Pusty Księżyc"], "cios", ["Cięcie nowiu", "Cięcie krwawej kwadry", "Zaćmienie"], "Miecz mówi swoje imię", "boss",
     "Mój miecz ma imię. Zdradzi je, gdy na nie zasłużę.", "Zakon skreślił jego imię, a on nosi ostrze, w którym mieszka czyjś duch."),
    ("ruo", 2, "S", "N", "wicher", "Małpi wojownik", ["Ruo Kamienne Serce", "Ruo Złota Obręcz", "Ruo, Król Chmur"], "klony", ["Kij i trzy cienie", "Taniec dziesięciu odbić", "Armia z jednego włosa"], "Pęknięta obręcz", "rozped",
     "Jeden ja wystarczy. Ale po co się ograniczać?", "Wykluł się ze skały na szczycie świata i od razu zapytał, kto tu rządzi."),
    ("ishara", 2, "C", "K", "grom", "Łowczyni", ["Ishara Łowczyni", "Ishara, Szkarłatne Oko", "Ishara, Ostatnia Noc Łowów"], "oslab", ["Spojrzenie przez krew", "Trzy szkarłatne łzy", "Księżyc w źrenicy"], "Oko otwiera się całe", "echo",
     "Widzę, gdzie pękniesz. Ty też zaraz zobaczysz.", "Poluje od nocy, która się nie skończyła. Jej prawe oko pamięta każdą zwierzynę."),
    ("dorn", 2, "C", "N", "mrok", "Wojownik bez magii", ["Dorn Bez Iskry", "Dorn, Pożeracz Zaklęć", "Dorn, Czarny Róg"], "przelam", ["Cisza stali", "Cięcie, które gasi czary", "Świat bez magii"], "Jedno czarne skrzydło", "znawca",
     "Nie mam ani krzty magii. Wy za chwilę też nie.", "Urodził się bez iskry. Znalazł miecz, którego żaden mag nie mógł podnieść."),
    ("eldrin", 2, "U", "N", "ogien", "Czarny mag", ["Eldrin Zmierzch", "Eldrin Trzech Żywiołów", "Eldrin, Który Woła Gwiazdy"], "seria", ["Iskra, szron i grom", "Potrójne zaklęcie", "Ostatnia gwiazda"], "Cień bez kapelusza", "start",
     "Pod kapeluszem nie ma twarzy. Są za to dobre maniery.", "Nikt nie wie, kto go uszył ani po co. On sam szuka odpowiedzi w gwiazdach."),
    ("yselle", 2, "U", "W", "mroz", "Przyzywaczka", ["Yselle z Mgieł", "Yselle Czterech Paktów", "Yselle, Królowa Głębin"], "przyzwij", ["Pakt z wielorybem mgieł", "Pakt z jeleniem burz", "Wszystkie pakty naraz"], "Bestie przychodzą same", "lider",
     "Nie rozkazuję im. Proszę, a one pamiętają.", "Zawiera pakty z istotami starszymi od morza. Każda wzięła od niej jedno wspomnienie."),
    ("aurelia", 2, "S", "O", "blask", "Święta", ["Aurelia Jasna", "Aurelia Złotego Kręgu", "Aurelia, Skrzydła Świtu"], "lecz", ["Kropla świtu", "Złoty krąg", "Drzewo, które pamięta"], "Korzenie pod całym światem", "ratunek",
     "Połamane da się złożyć. Zapomniane da się przypomnieć.", "Ostatnia kapłanka złotego drzewa. Nosi w dłoni jego jedyne nasienie."),
    ("orwen", 2, "U", "W", "grom", "Mag czasu", ["Orwen Zegarmistrz", "Orwen Cofniętych Godzin", "Orwen, Strażnik Jutra"], "przyspiesz", ["Skradziona sekunda", "Pożyczona godzina", "Dzień, którego nie było"], "Zegar bije trzynastą", "mentor",
     "Spokojnie, mamy czas. Sprawdziłem, ile.", "Widział koniec tej historii. Twierdzi, że za drugim razem był lepszy."),
    # epickie
    ("rhaen", 1, "S", "N", "grom", "Smoczy rycerz", ["Rhaen, Smoczy Hełm", "Rhaen, Jeździec Burzy", "Rhaen, Smocza Krew"], "skok", ["Skok pod chmury", "Skok za chmury", "Smok spada z nieba"], "Łuski pod zbroją", "",
     "Jeśli mnie nie widzisz, to znaczy, że już spadam.", "Zawarł przymierze ze smokiem, a smok zamieszkał w jego włóczni."),
    ("hyoran", 1, "U", "K", "mroz", "Samuraj", ["Hyoran Wędrowiec", "Hyoran, Biały Oddech", "Hyoran, Kwiat Mrozu"], "spowolnij", ["Pierwszy śnieg", "Biały smok z oddechu", "Zima bez końca"], "Kwitnie trzynasty płatek", "",
     "Zatrzymaj się na chwilę. Albo na zimę.", "Wyszedł z domu po wodę dziesięć zim temu. Wciąż twierdzi, że wraca."),
    ("seren", 1, "C", "N", "wicher", "Szermierka róż", ["Seren z Rodu Róż", "Seren, Rozsypane Ostrze", "Seren, Ogród Krwi"], "trucizna", ["Pierwszy płatek", "Sto czerwonych płatków", "Ogród ostrzy"], "Ostrze rozkwita", "",
     "To nie płatki. Ale ładnie pachną, prawda?", "Ostatnia z rodu, którego rapiery rozsypują się na płatki i same wracają."),
    ("bram", 1, "S", "N", "ogien", "Mnich", ["Bram Kamienna Pięść", "Bram Płonący Oddech", "Bram, Ostatnia Brama"], "brama", ["Pierwsza brama", "Piąta brama", "Brama, za którą nic nie ma"], "Serce jak piec", "",
     "Wysiłek też jest talentem. Moim jedynym.", "Nie miał daru, więc codziennie uderzał w skałę. Skała przeprosiła."),
    ("zephra", 1, "U", "N", "wicher", "Elfka wiatru", ["Zephra z Wysokich Traw", "Zephra, Wybrana Wiatru", "Zephra, Skrzydła Wichury"], "cios", ["Nóż wiatru", "Taniec czterech wichrów", "Oko cyklonu"], "Wiatr odpowiada", "",
     "Wiatr zna drogę. Ja znam wiatr. Idziemy?", "Wiatr wybrał ją, zanim nauczyła się chodzić. Od tamtej pory się kłócą."),
    ("corvin", 1, "U", "W", "mrok", "Błękitny mag", ["Corvin, Kruczy Płaszcz", "Corvin, Złodziej Ciosów", "Corvin Tysiąca Mieczy"], "kopia", ["Już to widziałem", "Pożyczone i ulepszone", "Lustro wszystkich ciosów"], "Tysiąc cudzych pamięci", "",
     "Ładny cios. Teraz jest też mój.", "Nigdy nie wymyślił własnej techniki. Zna za to wszystkie pozostałe."),
    ("gideon", 1, "S", "O", "blask", "Paladyn", ["Gideon, Żelazna Przysięga", "Gideon, Tarcza Króla", "Gideon, Niezłomny Bastion"], "tarcza", ["Za moją tarczą", "Mur z przysiąg", "Bastion świtu"], "Przysięga trwa", "",
     "Stań za mną. Od tego jest ta tarcza.", "Złożył tyle przysiąg, że jego zbroja waży już tylko tyle co słowa."),
    ("azrel", 1, "C", "N", "mrok", "Mroczny rycerz", ["Azrel Pusty", "Azrel, Pęknięta Maska", "Azrel, Bestia z Porożem"], "zryw", ["Głód pod maską", "Pęknięta maska", "Ten drugi bierze ster"], "Maska spada", "",
     "Jest nas dwóch. Ten drugi lubi demony. Na śniadanie.", "Oddał połowę duszy, żeby przeżyć. Druga połowa założyła maskę."),
    # rzadkie
    ("finn", 0, "C", "N", "grom", "Łotrzyk", ["Finn Zwinny", "Finn Cichy Krok", "Finn, Król Złodziei"], "dobicie", ["Cios zza pleców", "Dwa sztylety, jeden cień", "Nikt nic nie widział"], "Szybszy niż grom", "",
     "Ukradłem mu miecz. I buty. I chwilę nieuwagi.", "Okradł kiedyś Diabła. Do dziś nie wie, co właściwie zabrał."),
    ("greta", 0, "S", "W", "ogien", "Kowalka run", ["Greta Młotoręka", "Greta Kująca Runy", "Greta, Matka Kuźni"], "wzmocnij", ["Runa w ostrzu", "Rozgrzana stal", "Kuźnia w sercu"], "Młot pradziadów", "",
     "Tępe? Dawaj. Oddam ostre i trochę obrażone.", "Wykuła każdą broń w tej drużynie. O każdej wciąż mówi „moja”."),
    ("lirael", 0, "U", "N", "blask", "Łuczniczka", ["Lirael Srebrny Liść", "Lirael, Łuk z Promieni", "Lirael, Spadająca Gwiazda"], "seria", ["Strzała ze światła", "Deszcz srebrnych strzał", "Tysiąc i jedna gwiazda"], "Cięciwa bez końca", "",
     "Celuję w to, co najjaśniejsze. Potem gasną inne.", "Jej łuk nie ma strzał. Zbiera światło, które i tak by się zmarnowało."),
    ("mila", 0, "U", "O", "wicher", "Druidka", ["Mila Ziółko", "Mila Zielona Dłoń", "Mila, Serce Lasu"], "lecz", ["Zielona dłoń", "Ogród na dłoni", "Wszystko odrasta"], "Las oddycha razem z nią", "",
     "Nie ruszaj tego grzyba. Tamtego też. Najlepiej stój.", "Mały las zamieszkał w jej kapeluszu. Płaci czynsz herbatą."),
    ("oswin", 0, "C", "O", "mroz", "Bard", ["Oswin Złotousty", "Oswin, Pieśniarz Bitew", "Oswin, Głos Umarłych"], "tarcza", ["Ballada na dobranoc", "Refren, który niesie", "Pieśń bez końca"], "Chór zza mgły", "",
     "Ta zwrotka jest o was. Postarajcie się, żeby miała ciąg dalszy.", "Pamięta pieśni, które Diabeł kazał światu zapomnieć. Fałszuje tylko w jednej."),
    ("ragna", 0, "S", "N", "mroz", "Berserkerka", ["Ragna Wilcza Skóra", "Ragna Krwawy Kieł", "Ragna, Matka Watahy"], "zryw", ["Wycie", "Stado w jednym gardle", "Wilk połyka księżyc"], "Wataha przychodzi", "",
     "Policzcie do trzech i zamknijcie drzwi.", "Wychowały ją wilki z północy. Do dziś mówi, że mają lepsze maniery."),
    ("pik", 0, "C", "K", "ogien", "Goblin alchemik", ["Pik Bombiarz", "Pik, Mistrz Mikstur", "Pik, Wielki Wybuch"], "oslab", ["Mikstura, której nie pij", "Kociołek w plecaku", "Wielkie bum"], "Przepis bez zabezpieczeń", "",
     "To miało zmienić kolor. O. Zmieniło.", "Wyrzucili go z trzech gildii. Dwie z nich jeszcze stoją."),
    ("sable", 0, "C", "K", "mrok", "Wiedźma cieni", ["Sable Bez Twarzy", "Sable, Tkaczka Cieni", "Sable, Żywa Noc"], "spowolnij", ["Przyszpilony cień", "Sieć z cieni", "Noc w dłoni"], "Cień wstaje sam", "",
     "Nie odwracaj się. Twój cień już się odwrócił.", "Oddała twarz za sekret. Nie powie, czy było warto."),
]  # fmt: skip

POSTACIE: dict = {i: {"id": i, "r": r, "typ": t, "rola": ro, "zy": zy, "z": z, "formy": f, "um": um, "at": at, "prz": prz, "tal": tal, "kw": kw, "hist": hist} for i, r, t, ro, zy, z, f, um, at, prz, tal, kw, hist in LISTA}

# ekipy: nazwa → (premia, procent za dwie osoby, za trzy lub więcej, kto)
EKIPY = {
    "Krąg ostrzy": ("atak", 10, 20, "kael seren hyoran corvin"),
    "Bestie": ("atak", 10, 20, "ruo azrel ragna rhaen"),
    "Nocne łowy": ("szybkosc", 8, 16, "ishara finn sable corvin"),
    "Akademia gwiazd": ("umiej", 12, 24, "eldrin orwen yselle lirael"),
    "Święte przysięgi": ("odporn", 10, 20, "gideon aurelia kael"),
    "Dzieci lasu": ("lecz", 15, 30, "zephra lirael mila"),
    "Wielka kuźnia": ("monety", 15, 30, "greta pik bram"),
    "Wędrowna kompania": ("xp", 12, 25, "finn oswin mila hyoran"),
    "Bez magii": ("atak", 12, 24, "dorn bram ragna"),
    "Przeklęci": ("umiej", 10, 20, "azrel dorn ishara sable"),
    "Ludzie nieba": ("szybkosc", 8, 16, "rhaen zephra ruo"),
    "Pieśń i popiół": ("odporn", 10, 20, "oswin greta yselle gideon"),
}  # fmt: skip
EKIPY = {n: (co, a, b, kto.split()) for n, (co, a, b, kto) in EKIPY.items()}
