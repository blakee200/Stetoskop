"""Postacie do gry (gra.py). Same dane, żeby dało się je zmieniać bez ruszania zasad.
Nazwy form nie zdradzają dalszych sezonów serii, które jeszcze wychodzą (Haikyū!! po 2. sezonie, Magi, zielarka).

Postać: (identyfikator, rzadkość 0–2, typ, rola, tytuł, [formy], rodzaj umiejętności, jej nazwa, talent, kwestia).
Kolejne formy odsłania awans. Rodzaje umiejętności, role i talenty opisuje walka.py. Kwestie są wymyślone, to nie cytaty.
Identyfikator postaci jest zapisany w postępie gracza, więc raz wydanego NIE zmieniaj ani nie używaj ponownie.
"""

from __future__ import annotations

RZADKOSCI = ["rzadka", "epicka", "legendarna"]
TYPY = {"U": "Umysł", "S": "Siła", "C": "Cień"}  # Umysł > Siła > Cień > Umysł
ROLE = {"N": "Natarcie", "K": "Kontrola", "W": "Wsparcie", "O": "Opieka"}
STARTERY = ["hinata", "grace", "kakashi"]

LISTA = [
    # legendarne
    ("naruto", 2, "S", "N", "Naruto", ["Naruto Uzumaki", "Uczeń Jiraiyi", "Tryb mędrca"], "seria", "Wir klonów", "rozped", "Jeszcze raz. Aż wejdzie."),
    ("itachi", 2, "C", "K", "Naruto", ["Itachi Uchiha", "Akatsuki", "Prawda o Itachim"], "oslab", "Krucza iluzja", "echo", "Zrozum to raz, a nie będzie trzeba tego wkuwać."),
    ("ichigo", 2, "S", "N", "Bleach", ["Ichigo Kurosaki", "Bankai", "Maska pustego"], "cios", "Kieł księżyca", "boss", "Nie ma czasu na strach. Dawaj następną."),
    ("aizen", 2, "U", "K", "Bleach", ["Kapitan Aizen", "Bez okularów", "Władca Hueco Mundo"], "spowolnij", "Doskonała hipnoza", "start", "Ten wynik był do przewidzenia."),
    ("kaneki", 2, "C", "N", "Tokyo Ghoul", ["Ken Kaneki", "Przepaska na oku", "Białe włosy"], "trucizna", "Szkarłatne ostrza", "ratunek", "Jedna strona, potem druga. Tak się czyta grube książki."),
    ("johan", 2, "U", "W", "Monster", ["Johan Liebert", "Bezimienny potwór", "Krajobraz końca"], "wzmocnij", "Cichy szept", "echo", "Diabeł też się czegoś boi. Zapytam go czego."),
    ("thorfinn", 2, "S", "O", "Vinland Saga", ["Thorfinn", "Nie mam wrogów", "Droga do Winlandii"], "tarcza", "Bez wrogów", "lider", "Najtrudniej jest zacząć. Dalej niesie już morze."),
    ("maomao", 2, "U", "O", "The Apothecary Diaries", ["Maomao", "Testerka trucizn", "Aptekarka z pałacu"], "lecz", "Antidotum", "znawca", "Dawka czyni truciznę. Przerwa czyni naukę."),
    ("paul", 2, "U", "W", "Dune", ["Paul Atreides", "Muad'Dib", "Imperator Atreides"], "wzmocnij", "Widzenie przyszłości", "start", "Widzę wiele dróg. Na każdej trzeba zrobić powtórki."),
    ("rocky", 2, "U", "W", "Project Hail Mary", ["Rocky", "Inżynier z Erid", "Najlepszy przyjaciel"], "przyspiesz", "Naprawa w biegu", "mentor", "Dobra robota! Dobra, dobra, dobra!"),
    ("godzilla", 2, "S", "N", "Godzilla Minus One", ["Stwór z wyspy Odo", "Godzilla", "Oddech atomowy"], "zryw", "Oddech atomowy", "boss", "(Niski pomruk. Chyba z aprobatą.)"),
    ("smierc", 2, "C", "N", "The Seventh Seal", ["Śmierć", "Przeciwnik przy szachownicy", "Prowadząca taniec"], "dobicie", "Szach i mat", "start", "Na razie twój ruch."),
    ("geralt", 2, "S", "K", "Wiedźmin 3", ["Geralt z Rivii", "Biały Wilk", "Mistrz Szkoły Wilka"], "przelam", "Srebrny miecz", "znawca", "Hmm. Najpierw bestiariusz, potem miecz."),
    ("sephiroth", 2, "C", "N", "Final Fantasy VII", ["Sephiroth", "Legenda SOLDIER", "Jednoskrzydły anioł"], "seria", "Ostrze długie jak noc", "rozped", "Rozpacz? Nie. Porządny plan powtórek."),
    # epickie
    ("kakashi", 1, "U", "K", "Naruto", ["Kakashi Hatake", "Kopiujący ninja"], "oslab", "Skopiowana technika", "", "Przepraszam za spóźnienie. Zabłądziłem na ścieżce życia."),
    ("sasuke", 1, "C", "N", "Naruto", ["Sasuke Uchiha", "Przeklęta pieczęć", "Mangekyō Sharingan"], "cios", "Tysiąc ptaków", "", "Nie potrzebuję pomocy. No dobrze, może trochę."),
    ("rukia", 1, "U", "K", "Bleach", ["Rukia Kuchiki", "Taniec białego śniegu"], "spowolnij", "Taniec białego śniegu", "", "Narysuję ci schemat. Z królikami."),
    ("urahara", 1, "U", "W", "Bleach", ["Kisuke Urahara", "Sklepikarz w kapeluszu"], "przyspiesz", "Coś z zaplecza sklepu", "", "Mam coś w sam raz na demona. Drugi gratis."),
    ("tenma", 1, "U", "O", "Monster", ["Kenzō Tenma", "Uciekinier", "Każde życie jest równe"], "lecz", "Pewna ręka", "", "Najpierw ratujemy. Potem pytamy kogo."),
    ("hinata", 1, "S", "N", "Haikyū!!", ["Shōyō Hinata", "Szybki atak", "Najlepsza przynęta"], "seria", "Szybki atak", "", "Jeszcze jedna! Ostatnia! No, przedostatnia!"),
    ("kageyama", 1, "U", "W", "Haikyū!!", ["Tobio Kageyama", "Król boiska", "Rozgrywający Karasuno"], "wzmocnij", "Idealne wystawienie", "", "Podam ci to dokładnie tam, gdzie trzeba."),
    ("kuroko", 1, "C", "W", "Kuroko no Basket", ["Tetsuya Kuroko", "Szósty gracz widmo", "Cień światła"], "przyspiesz", "Niewidoczne podanie", "", "Jestem tu od początku wyprawy."),
    ("akashi", 1, "U", "K", "Kuroko no Basket", ["Seijūrō Akashi", "Oko cesarza", "Ten prawdziwy"], "przelam", "Oko cesarza", "", "Wiem, która karta będzie następna."),
    ("isagi", 1, "U", "N", "Blue Lock", ["Yoichi Isagi", "Świadomość przestrzeni", "Pożeracz boiska"], "dobicie", "Strzał bez przyjęcia", "", "Widzę, jak te wszystkie fakty się łączą."),
    ("askeladd", 1, "C", "K", "Vinland Saga", ["Askeladd", "Dowódca bandy", "Prawowity król Brytanii"], "oslab", "Plan w zanadrzu", "", "Z diabłem też można się dogadać. A potem go ograć."),
    ("okabe", 1, "C", "W", "Steins;Gate", ["Rintarō Okabe", "Hōōin Kyōma", "Wrota Steina"], "wzmocnij", "Operacja Ostatni Płomień", "", "Organizacja nazywa go Diabłem. Ja go nazywam królikiem doświadczalnym."),
    ("saiki", 1, "U", "K", "Saiki K.", ["Kusuo Saiki", "Bez ograniczników", "Galaretka kawowa"], "przelam", "Zdjęte ograniczniki", "", "Znam odpowiedź. Nie powiem."),
    ("grace", 1, "U", "O", "Project Hail Mary", ["Ryland Grace", "Samotny astronauta", "Nauczyciel z Erid"], "tarcza", "Improwizacja z taśmą", "", "Dobra, zastanówmy się nad tym jak naukowcy."),
    ("batty", 1, "S", "N", "Blade Runner", ["Roy Batty", "Nexus-6", "Łzy w deszczu"], "zryw", "Łzy w deszczu", "", "Widziałem rzeczy, których nie ma na żadnej mapie."),
    ("batman", 1, "C", "N", "The Batman", ["Bruce Wayne", "Zemsta", "Nadzieja Gotham"], "dobicie", "Z ciemności", "", "Piekło też działa nocą. Dobrze się składa."),
    ("peter", 1, "S", "K", "Spider-Man", ["Peter Parker", "Spider-Man", "Iron Spider"], "spowolnij", "Sieć", "", "Przyjazny pająk z sąsiedniego wymiaru, do usług!"),
    ("lecktor", 1, "C", "K", "Manhunter", ["Hannibal Lecktor", "Więzień z białej celi", "Głos w słuchawce"], "oslab", "Trafne pytanie", "", "Proszę mówić dalej. Demony tak rzadko mówią o dzieciństwie."),
    ("ciri", 1, "S", "N", "Wiedźmin 3", ["Ciri", "Starsza Krew", "Jaskółka"], "cios", "Skok przez światy", "", "Zdążę. Zawsze zdążam."),
    ("joker", 1, "C", "N", "Persona 5", ["Joker", "Zamaskowany złodziej", "Przywódca złodziei serc"], "trucizna", "Atak z zaskoczenia", "", "Ruszamy po wiedzę. Dosłownie."),
    ("cloud", 1, "S", "N", "Final Fantasy VII", ["Cloud Strife", "Najemnik z wielkim mieczem", "Przełamany limit"], "cios", "Przełamany limit", "", "Nie interesuje mnie to. Dobra, interesuje."),
    ("aerith", 1, "S", "O", "Final Fantasy VII", ["Aerith Gainsborough", "Kwiaciarka ze slumsów"], "lecz", "Uzdrawiający wiatr", "", "Nawet w piekle coś kiedyś zakwitnie."),
    ("maelle", 1, "S", "N", "Expedition 33", ["Maelle", "Szermierka", "Ekspedycja 33"], "seria", "Tańcząca szpada", "", "Dla tych, którzy przyjdą po nas."),
    # rzadkie
    ("touka", 0, "C", "N", "Tokyo Ghoul", ["Tōka Kirishima", "Królik"], "seria", "Deszcz kryształów", "", "Kawa stoi na ladzie. Pij, póki ciepła."),
    ("gru", 0, "C", "W", "Minions", ["Mały Gru", "Uczeń złoczyńców", "Superzłoczyńca"], "przyspiesz", "Genialny plan", "", "Mam plan. Są na nim strzałki."),
    ("juuzou", 0, "S", "N", "Tokyo Ghoul", ["Jūzō Suzuya", "Trzynastka"], "dobicie", "Trzynaście noży", "", "Ten demon ma szwy. Mogę je popruć?"),
    ("lunge", 0, "U", "K", "Monster", ["Inspektor Lunge", "Komputer w głowie"], "przelam", "Pamięć jak komputer", "", "Zapisuję. Wszystko zapisuję."),
    ("oikawa", 0, "C", "W", "Haikyū!!", ["Tōru Oikawa", "Wielki król", "Serwis nie do przyjęcia"], "wzmocnij", "Przegląd boiska", "", "Talent się rozwija, a instynkt poleruje. Powtórkami."),
    ("nagi", 0, "S", "K", "Blue Lock", ["Seishirō Nagi", "Leniwy geniusz"], "spowolnij", "Leniwe przyjęcie", "", "Ale to męczące. Ile jeszcze?"),
    ("bachira", 0, "C", "N", "Blue Lock", ["Meguru Bachira", "Potwór z dryblingu"], "seria", "Taniec z potworem", "", "Coś mi mówi, że ta karta będzie fajna!"),
    ("thorkell", 0, "S", "N", "Vinland Saga", ["Thorkell Wysoki", "Radość z bitwy"], "zryw", "Rzut toporem", "", "Ha! Dawajcie coś trudniejszego!"),
    ("kurisu", 0, "U", "W", "Steins;Gate", ["Kurisu Makise", "Asystentka"], "przyspiesz", "Poprawka do teorii", "", "Nie żebym się martwiła, ale wyśpij się dzisiaj."),
    ("mayuri", 0, "U", "O", "Steins;Gate", ["Mayuri Shiina", "Zakładniczka laboratorium"], "lecz", "Herbata dla zakładników", "", "Trzymam kciuki. Obydwa."),
    ("jinshi", 0, "C", "K", "The Apothecary Diaries", ["Jinshi", "Zarządca tylnego pałacu"], "spowolnij", "Zniewalający uśmiech", "", "Mam dla ciebie drobną sprawę do wyjaśnienia."),
    ("yui", 0, "S", "W", "K-ON!", ["Yui Hirasawa", "Gitah", "Koncert Hōkago Tea Time"], "wzmocnij", "Solówka na Gitah", "", "Zróbmy to, a potem ciasto!"),
    ("asta", 0, "S", "N", "Black Clover", ["Asta", "Antymagia", "Czarna forma"], "cios", "Miecz antymagii", "", "Nie mam talentu. Mam za to powtórki!"),
    ("aladdin", 0, "U", "O", "Magi", ["Aladdin", "Chłopiec z fletem"], "tarcza", "Duch z fletu", "", "Opowiesz mi, czego się dziś uczymy?"),
    ("chani", 0, "S", "N", "Dune", ["Chani", "Fedajkinka"], "trucizna", "Cios krysnożem", "", "Pustynia uczy cierpliwości. Piekło ma tylko gorszy piasek."),
    ("bob", 0, "S", "O", "Minions", ["Bob", "Król Bob"], "lecz", "Uścisk misia", "", "Banana? Banana!"),
    ("block", 0, "C", "O", "The Seventh Seal", ["Antonius Block", "Rycerz z krucjaty", "Szachista"], "tarcza", "Odroczenie partii", "", "Póki gramy, płomień nie zgaśnie."),
    ("wokulski", 0, "S", "W", "Lalka", ["Stanisław Wokulski", "Kupiec", "Marzyciel z Paryża"], "wzmocnij", "Kapitał i upór", "", "Za dnia sklep, nocą książki. Znam to."),
    ("yennefer", 0, "U", "N", "Wiedźmin 3", ["Yennefer z Vengerbergu", "Bez i agrest"], "cios", "Błyskawica z obsydianu", "", "Tylko bez błędów, proszę."),
    ("gustave", 0, "U", "K", "Expedition 33", ["Gustave", "Inżynier z Lumière"], "oslab", "Przeciążenie", "", "Jutro będzie komuś łatwiej, bo dziś robimy to."),
    ("owieczka", 0, "C", "O", "Cult of the Lamb", ["Owieczka", "Czerwona Korona", "Głowa kultu"], "lecz", "Rytuał ozdrowienia", "", "Wierni są nakarmieni. Możemy zaczynać."),
    ("leon", 0, "S", "N", "Resident Evil", ["Leon Kennedy", "Pierwszy dzień w pracy", "Agent specjalny"], "dobicie", "Celny strzał", "", "Pierwszy dzień w piekle. Co może pójść źle?"),
    ("selina", 0, "C", "K", "The Batman", ["Selina Kyle", "Kobieta-Kot"], "oslab", "Kocie pazury", "", "Wejdę po cichu, wyjdę z wynikami."),
]  # fmt: skip

POSTACIE: dict = {i: {"id": i, "r": r, "typ": t, "rola": ro, "z": z, "formy": f, "um": um, "un": un, "tal": tal, "kw": kw} for i, r, t, ro, z, f, um, un, tal, kw in LISTA}

# ekipy: nazwa → (premia, procent za dwie osoby, za trzy lub więcej, kto)
EKIPY = {
    "Drużyna siódma": ("atak", 10, 20, "naruto sasuke kakashi"),
    "Bracia Uchiha": ("umiej", 15, 15, "sasuke itachi"),
    "Społeczność Dusz": ("umiej", 10, 20, "ichigo rukia urahara aizen"),
    "Tokijska noc": ("atak", 10, 20, "kaneki touka juuzou"),
    "Boisko": ("szybkosc", 8, 16, "hinata kageyama oikawa kuroko akashi isagi nagi bachira"),
    "Uzdrowiciele": ("lecz", 15, 30, "tenma maomao aerith grace"),
    "Laboratorium": ("xp", 15, 30, "grace rocky okabe kurisu mayuri gustave gru"),
    "Wikingowie i rycerze": ("odporn", 10, 20, "thorfinn askeladd thorkell block"),
    "Wielkie miecze": ("atak", 8, 16, "cloud sephiroth geralt asta maelle ichigo"),
    "Wiedźmiński szlak": ("umiej", 10, 20, "geralt ciri yennefer"),
    "Kwiaty z Midgaru": ("lecz", 12, 24, "cloud aerith sephiroth"),
    "Ekspedycja 33": ("atak", 12, 12, "maelle gustave"),
    "Zamaskowani": ("szybkosc", 7, 14, "batman joker selina peter kakashi"),
    "Ciemne umysły": ("umiej", 8, 16, "johan lecktor lunge tenma"),
    "Pustynia": ("monety", 15, 30, "paul chani aladdin"),
    "Słodki chaos": ("monety", 12, 25, "yui bob gru mayuri saiki owieczka"),
    "Partia szachów": ("odporn", 10, 20, "smierc block akashi aizen"),
    "Potwory": ("atak", 8, 16, "godzilla kaneki owieczka batty sephiroth"),
    "Sami przeciw wszystkim": ("odporn", 8, 16, "leon batty thorfinn okabe wokulski"),
    "Salony": ("monety", 12, 25, "jinshi wokulski yennefer lecktor aizen"),
}  # fmt: skip
EKIPY = {n: (co, a, b, kto.split()) for n, (co, a, b, kto) in EKIPY.items()}

# dawna rzadkość (0–3) wszystkich 299 postaci sprzed wersji 2.0; potrzebna tylko do przeniesienia starego zapisu (gra.przenies)
DAWNE = {i: r for r, l in enumerate((
    "iruka konohamaru kon hanataro magna gauche yamaguchi tanaka sugawara daichi riko hyuga gagamaru igaguri hide hinami dieter leif bjorn moeka ui nodoka tonchan xiaolan lihaku hairo kuboyasu gurney hawat kynes ian pris gaff theo alfred ned may happy noda gretchen otto herb nefario reg mandy iris arno shiherlis marcus mathis mia przysiegly9 ochocki starski thao steven ricky deszcz kasjer producent mellotron jaskier plotka sojiro chocobo gestral ratau wyznawca marvin",
    "sakura lee shikamaru hinatahyuga renji ishida orihime chad noelle alibaba morgiana tsukishima asahi kuroo kiyoshi takao chigiri reo kunigami ego amon yoshimura tsukiyama nina eva einar mayuri daru suzuha ritsu mugi sawako gaoshun gyokuyo luomen nendo kaidou chani stilgar duncan stratt abbott costello rachael anderton agatha kee pingwin gordon mj vulture mysterio noriko kevin stuart belle jerry pilat gittes evelyn cross mido tanner toby lechiffre kujo aoki jons jof kruszynski przysiegly3 rzecki penelopa telemach lester krolik mgielka latarnik ksiaze neon triss vesemir morgana ryuji ann yusuke barret redxiii yuffie lune sciel monoco claire kupiec ethan",
    "naruto kakashi jiraiya gaara rukia byakuya zaraki urahara asta yuno yami aladdin hinata nishinoya kenma bokuto ushijima kagami midorima murasakibara kise bachira nagi barou kaneki touka rize juuzou lunge grimmer thorkell canute thors kurisu mio azusa jinshi teruhashi jessica feyd baron grace louise deckard selina riddler peter octopus koichi donnie frank bob scarlet knuckles mabel brian howard graham dollarhyde neil hanna woojin vesper szelestowski przysiegly8 izabela atena polifem walt michael nick piwniczny senny duet czarny geek yennefer makoto futaba tifa aerith gustave malarka esquie leshy jill ada dimitrescu",
    "sasuke itachi ichigo aizen kageyama oikawa kuroko aomine akashi isagi rin tenma johan thorfinn askeladd okabe yui maomao saiki paul czerw rocky batty batman goblin godzilla gru george travis lecktor daesu bond block smierc wokulski odys szaman lodowy karmazyn geralt ciri joker cloud sephiroth maelle owieczka leon",
)) for i in l.split()}  # fmt: skip
