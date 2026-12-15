"""Pytania „Przypomnij sobie” (active recall) wstawiane do notatek z dermatologii.

Format pytań jak w puli egzaminacyjnej: jedno pytanie, 5 odpowiedzi, jedna poprawna.
Każde pytanie: (treść, poprawna, [4 błędne], krótkie wyjaśnienie z notatek).
Kolejność odpowiedzi jest mieszana deterministycznie w build.py.

KROKI  – pytania po danym kroku (klucz = id sekcji `step`), czyli między podtematami.
POWTORKI – pytania na początku rozdziału (klucz = id rozdziału), mieszane z wcześniejszych
           rozdziałów, czyli między tematami (przeplatanie powtórek).
Wartości merytoryczne pochodzą z tych samych slajdów co notatki – niczego tu nie wymyślamy.
"""

KROKI = {
    # ---------- Rozdział 1: semiotyka ----------
    'sem-k1': [
        ("Która warstwa naskórka zawiera silnie zasadochłonne ziarna keratohialiny?",
         "ziarnista", ["podstawna", "kolczysta", "rogowa", "brodawkowata"],
         "Warstwa ziarnista: 1 do kilku rzędów komórek z ziarnami keratohialiny. Podstawna jest macierzysta (tu też melanocyty i komórki Langerhansa), rogowa ma komórki bez jąder."),
    ],
    'sem-k2': [
        ("Obrzęk przestrzeni międzykomórkowych naskórka, typowy dla wyprysku ostrego, to:",
         "stan gąbczasty", ["zwyrodnienie balonowate", "akantoliza", "papilomatoza", "dyskeratoza"],
         "Obrzęk MIĘDZY komórkami = stan gąbczasty (wyprysk). Obrzęk WEWNĄTRZ komórek = zwyrodnienie balonowate (opryszczka, półpasiec)."),
    ],
    'sem-k3': [
        ("Pęcherze podrogowe są typowe dla:",
         "liszajca zakaźnego", ["pęcherzycy zwykłej", "pemfigoidu", "wyprysku ostrego", "opryszczki zwykłej"],
         "Podrogowy: pokrywa to tylko warstwa rogowa (pęcherzyca liściasta, liszajec). Pęcherzyca zwykła ma pęcherze śródnaskórkowe, pemfigoid – podnaskórkowe, napięte i trwałe."),
        ("Po ucisku przezroczystym szkłem (diaskopia) zmiana znika. Którą zmianę to wskazuje?",
         "teleangiektazje (rozszerzone naczynia)", ["wybroczyny (petechiae)", "podbiegnięcia krwawe", "siniaki (ecchymoses)", "przebarwienie po hemosyderynie"],
         "Wynaczyniona krew pod uciskiem nie znika. Krew w rozszerzonych naczyniach zostaje wyciśnięta, więc zmiana zanika na czas ucisku (rumień zapalny też)."),
    ],
    'sem-k4': [
        ("Do wykwitów wtórnych zaliczamy:",
         "blaszkę", ["plamę", "krostę", "bąbel pokrzywkowy", "pęcherz"],
         "Wtórne: łuska, strup, nadżerka, owrzodzenie, przeczos, rozpadlina, blizna, blaszka. Plama, krosta, bąbel i pęcherz są pierwotne."),
    ],
    'sem-k5': [
        ("Układ „tarczy strzeleckiej” jest charakterystyczny dla:",
         "rumienia wielopostaciowego", ["łupieżu różowego Giberta", "półpaśca", "pokrzywki", "ziarniniaka obrączkowatego"],
         "Gibert – „choinka” wzdłuż fałdów, półpasiec – zgodnie z segmentami, pokrzywka – policykliczne, ziarniniak obrączkowaty – pierścienie."),
    ],

    # ---------- Rozdział 2: łuszczyca ----------
    'lu-k1': [
        ("W łuszczycy czas przejścia komórki z warstwy podstawnej do rogowej wynosi około:",
         "3–4 dni", ["28 dni", "10–14 dni", "7–9 dni", "24 godziny"],
         "Prawidłowo 28 dni, w łuszczycy 3–4 dni (około 8× szybciej), stąd rogowacenie niepełne = parakeratoza."),
        ("Mikroropnie Munro to nagromadzenie:",
         "neutrofili w warstwie rogowej", ["atypowych limfocytów T w naskórku", "neutrofili w górnych warstwach naskórka (krosta gąbczasta)", "eozynofili w skórze właściwej", "komórek plazmatycznych w warstwie podstawnej"],
         "Munro – neutrofile w warstwie rogowej (łuszczyca). Pautrier – atypowe limfocyty T (ziarniniak grzybiasty). Kogoj – neutrofile w górnych warstwach naskórka (łuszczyca krostkowa)."),
    ],
    'lu-k2': [
        ("Łuszczyca typu I (początek przed 40. r.ż., dziedziczona w rodzinie) wiąże się najczęściej z:",
         "HLA-Cw6", ["HLA-B27", "HLA-Cw2", "HLA-B13", "brakiem związku z układem HLA"],
         "Typ I: HLA-Cw6, -B57, DR7 i większe ryzyko zajęcia stawów i paznokci. Typ II (późny): słabszy związek, najczęściej Cw2. B27 – łuszczycowe zapalenie stawów, B13 – erytrodermia."),
        ("Zakażenie paciorkowcowe gardła jest czynnikiem wyzwalającym przede wszystkim łuszczycę:",
         "kropelkową (wysiewną)", ["odwróconą", "dłoni i stóp", "paznokci", "brudźcową"],
         "Zapalenie gardła po paciorkowcach → łuszczyca kropelkowata. HIV → postacie nietypowe. Białko M paciorkowców ma homologię z antygenami keratyny."),
    ],
    'lu-k3': [
        ("Punktowe krwawienie po usunięciu cienkiej, wilgotnej błonki to objaw:",
         "Auspitza", ["Koebnera", "świecy stearynowej", "Nikolskiego", "ostatniego kawałka skóry"],
         "Kolejność: świeca stearynowa → objaw ostatniego kawałka skóry (błonka) → Auspitz (punktowe krwawienie)."),
        ("Objaw Koebnera w łuszczycy polega na tym, że:",
         "po 6–12 dniach nowe zmiany pojawiają się wzdłuż linii zadrapania naskórka", ["po zdrapaniu łusek odsłania się punktowe krwawienie", "łuski odpadają jak zeskrobiny ze świecy", "naskórek spełza po potarciu zdrowej skóry", "zmiany zanikają po ucisku szkłem"],
         "To odczyn izomorficzny w łuszczycy aktywnej. Punktowe krwawienie to Auspitz, a spełzanie naskórka – objaw Nikolskiego."),
    ],
    'lu-k4': [
        ("Objaw patognomoniczny dla łuszczycy paznokci to:",
         "plama olejowa", ["bruzdy Beau", "siatka poprzeczna Alkiewicza", "objaw Hutchinsona", "„polakierowane” paznokcie"],
         "Plama olejowa – grudka łuszczycowa w łożysku, przeświecająca jak kropla oleju. Naparstkowanie też występuje, ale patognomoniczna jest plama olejowa."),
        ("Najcięższą postacią ostrej łuszczycy krostkowej – z gorączką, dreszczami i krostami na dużych powierzchniach – jest:",
         "łuszczyca uogólniona typu von Zumbuscha", ["ropna akrodermatoza Hallopeau", "krostkowa łuszczyca dłoni i stóp", "zespół Sonozakiego", "łuszczyca odwrócona"],
         "Von Zumbusch to stan zagrażający życiu. Hallopeau – dystalne części rąk i stóp z uszkodzeniem paznokci, a krostkowa dłoni i stóp ma dobry stan ogólny."),
    ],
    'lu-k5': [
        ("Lekiem z wyboru w ciężkiej łuszczycy krostkowej uogólnionej i erytrodermii jest:",
         "acytretyna", ["penicylina benzatynowa", "gryzeofulwina", "acyklowir", "glikokortykosteroid ogólnie"],
         "Acytretyna (retinoid). Przeciwwskazania: ciąża, połóg, niewydolność wątroby, hiperlipidemia. Metotreksat – zwłaszcza w łuszczycowym zapaleniu stawów."),
        ("Cyklosporyna A w łuszczycy działa przez hamowanie produkcji w limfocytach T:",
         "IL-2", ["TNFα", "IL-17", "IL-23", "substancji P"],
         "CsA hamuje IL-2. Przeciwwskazana w ciąży, połogu, niewydolności nerek i nieuregulowanym nadciśnieniu."),
    ],
    'lu-k6': [
        ("Rybia łuska zwykła recesywna sprzężona z X wynika z niedoboru:",
         "sulfatazy steroidowej", ["transglutaminazy I", "hydroksylazy kwasu fitanowego", "keratyn 1 i 10", "inhibitora C1 esterazy"],
         "Chorują tylko mężczyźni; duże ciemne łuski od urodzenia, bez rogowacenia mieszkowego i atopii. Lamelarna – transglutaminaza I, Refsum – hydroksylaza fitanowa."),
        ("Prawdziwe stwierdzenie o chorobie Dariera:",
         "jest dziedziczona autosomalnie dominująco i może zajmować błony śluzowe oraz paznokcie", ["jest dziedziczona autosomalnie recesywnie", "występuje tylko u kobiet", "zajmuje wyłącznie skórę, bez błon śluzowych i paznokci", "w histologii cechuje ją parakeratoza z mikroropniami Munro"],
         "Darier: AD, dyskeratoza, brunatne hiperkeratotyczne grudki w okolicach łojotokowych, paznokcie z ubytkami w kształcie litery V. Chorują kobiety i mężczyźni."),
    ],

    # ---------- Rozdział 3: bakteryjne ----------
    'ba-k1': [
        ("Wtórne ropne choroby skóry to takie, które:",
         "występują w przebiegu innych chorób skóry, np. świerzbu czy AZS", ["pojawiają się na skórze niezmienionej", "zawsze wywołują paciorkowce", "zawsze mają etiologię gronkowcową", "dotyczą wyłącznie dzieci"],
         "Pierwotne – na skórze niezmienionej (gronkowcowe, paciorkowcowe, mieszane). Wtórne – nadkażenie świerzbu, wszawicy, AZS, wyprysku, chorób wirusowych."),
    ],
    'ba-k2': [
        ("Toksyna eksfoliatywna S. aureus w zespole oparzonej skóry (SSSS) rozkłada:",
         "desmogleinę 1", ["desmogleinę 3", "kolagen VII", "filagrynę", "keratynę 10"],
         "Desmogleina 1 → pęcherz podrogowy (tylko warstwa rogowa) → dodatni objaw Nikolskiego. Dotyczy niemowląt i dzieci do 5. r.ż."),
        ("Najgroźniejsze powikłanie czyraka na twarzy to:",
         "zakrzepica zatoki jamistej", ["słoniowacizna", "kłębuszkowe zapalenie nerek", "zespół oparzonej skóry", "zapalenie mięśnia sercowego"],
         "Czyrak na twarzy → zakrzepica zatoki jamistej. U chorych z objawami ogólnymi – zapalenie wsierdzia i szpiku."),
    ],
    'ba-k3': [
        ("Różę wywołuje najczęściej:",
         "Streptococcus pyogenes β-hemolizujący grupy A", ["Staphylococcus aureus", "mieszana flora gronkowcowo-paciorkowcowa", "Candida albicans", "Pseudomonas aeruginosa"],
         "Róża to ostre zapalenie skóry i tkanki podskórnej o etiologii paciorkowcowej. Powikłanie nawrotów: słoniowacizna (zamykanie naczyń chłonnych)."),
    ],
    'ba-k4': [
        ("Zakażeniem o etiologii mieszanej, gronkowcowo-paciorkowcowej, jest:",
         "niesztowica", ["róża", "czyrak gromadny", "figówka", "zespół oparzonej skóry"],
         "Mieszane: liszajec zakaźny i niesztowica. Róża – paciorkowiec; czyrak gromadny, figówka i SSSS – gronkowiec."),
        ("Drobne pęcherzyki na rumieniu zasychające w strupy koloru miodu wokół nosa i ust to obraz:",
         "liszajca zakaźnego", ["niesztowicy", "róży", "figówki", "zanokcicy"],
         "Niesztowica – krosta → owrzodzenie z grubym strupem → blizna, zwykle na podudziach."),
    ],

    # ---------- Rozdział 4: kiła ----------
    'ki-k1': [
        ("Prawdziwe stwierdzenie o krętku bladym (Treponema pallidum):",
         "jedynym gospodarzem jest człowiek, a bakterii nie da się hodować", ["łatwo rośnie na podłożu Sabourauda", "jest Gram-dodatnim ziarniakiem", "jest odporny na wysuszenie i mydło", "czas jego replikacji wynosi około 3 godzin"],
         "Gram-ujemna, beztlenowa bakteria spiralna; replikacja 23–33 godziny; wrażliwa na wysuszenie, temperaturę i mydło."),
    ],
    'ki-k2': [
        ("Kiła II okresu wczesna (recens) przypada na:",
         "9–16 tydzień od zakażenia", ["3–6 tydzień", "6–9 tydzień", "okres po 2 latach", "okres powyżej roku"],
         "Inkubacja ~3 tyg.; I okres 3–9 tyg. (seropozytywna od 6–9); II okres 9–16 tyg.; III okres po roku."),
    ],
    'ki-k3': [
        ("Klasyczny objaw pierwotny kiły (I okres) to:",
         "twardy, niebolesny owrzód w miejscu wniknięcia krętka", ["bolesny, miękki owrzód z podminowanymi brzegami", "grupa bolesnych pęcherzyków na rumieniu", "osutka plamista na tułowiu i dłoniach", "guz z kilakami"],
         "Zmiany nietypowe: odbitkowy, szczelinowaty, martwiczy, olbrzymi, poronny, obrzęk stwardniały."),
    ],
    'ki-k4': [
        ("Które twierdzenie jest prawdziwe?",
         "kłykciny płaskie to objaw kiły II okresu, a kłykciny kończyste wywołują HPV 6 i 11", ["kłykciny kończyste to objaw kiły II okresu", "kłykciny płaskie wywołuje HPV 6 i 11", "kłykciny płaskie są objawem kiły I okresu", "łysienie kiłowe jest objawem kiły III okresu"],
         "Do II okresu należą też łysienie i bielactwo kiłowe oraz wielopostaciowa osutka."),
    ],
    'ki-k5': [
        ("Kilaki i perforacja podniebienia są objawami kiły:",
         "późnej (III okresu)", ["I okresu", "II okresu wczesnej", "utajonej wczesnej", "wrodzonej wczesnej"],
         "Późna: kilakowata skóry, kości i stawów, narządów wewnętrznych, sercowo-naczyniowa (tętniak aorty), układu nerwowego."),
    ],
    'ki-k6': [
        ("Bóle strzelające, ataksja, objaw Romberga i brak odruchów głębokich są typowe dla:",
         "wiądu rdzenia", ["porażenia postępującego", "kiły oponowej", "kiły oponowo-naczyniowej", "kiły kilakowej"],
         "Wiąd: zwyrodnienie sznurów i korzeni tylnych (stawy Charcota, wrzód drążący stopy, przełomy wiądowe). Porażenie postępujące – zanik kory, otępienie, urojenia."),
    ],
    'ki-k7': [
        ("Wynik VDRL (+), FTA-ABS (−), TPHA (−) interpretujemy jako:",
         "odczyn biologicznie mylny", ["kiłę wczesną", "kiłę późną", "kiłę wykluczoną", "kiłę utajoną"],
         "Biologicznie mylne: choroby gorączkowe, ciąża, świeży zawał, szczepienia, choroby autoimmunologiczne, nowotwory, narkotyki, osoby starsze."),
        ("Antygenem w odczynach niekrętkowych (VDRL, RPR, USR) jest:",
         "kardiolipina", ["krwinki barana opłaszczone ultrasonatem krętków", "krętki blade utrwalone na szkiełku", "białko M paciorkowców", "toksyna eksfoliatywna"],
         "Niekrętkowe = przesiewowe, kłaczkowanie z kardiolipiną. Krętkowe (FTA-ABS, TPHA) są swoiste i weryfikacyjne."),
    ],
    'ki-k8': [
        ("Lekiem I rzutu w kile wczesnej jest:",
         "penicylina benzatynowa 2,4 mln j. i.m. jednorazowo", ["penicylina benzatynowa 2,4 mln j. i.m. raz w tygodniu przez 3 tygodnie", "doksycyklina 2×100 mg przez 14 dni", "ceftriakson 1–2 g przez 14 dni", "penicylina krystaliczna i.v. 18–24 mln j./dobę"],
         "Tygodniowo przez 3 tyg. – kiła późna. Doksycyklina i ceftriakson – przy alergii. Penicylina krystaliczna i.v. – kiła układu nerwowego."),
        ("Odczyn Jarischa-Herxheimera-Łukasiewicza występuje:",
         "w pierwszych 24 godzinach leczenia penicyliną", ["po 3 miesiącach od leczenia", "wyłącznie u ciężarnych", "po 2 tygodniach leczenia", "tylko po doksycyklinie"],
         "To reakcja na rozpad krętków: gorączka, zaostrzenie osutki, obrzęk węzłów, leukocytoza."),
        ("Pseudoanafilaktyczna reakcja z omamami i lękiem przed śmiercią po penicylinie prokainowej i.m. to:",
         "zespół Hoigné’a", ["odczyn Jarischa-Herxheimera-Łukasiewicza", "wstrząs anafilaktyczny", "zespół Sonozakiego", "zespół SAPHO"],
         "Hoigné: mikrozatory z prokainy w naczyniach OUN, do 30 min. Anafilaksja – zapaść i skurcz oskrzeli."),
    ],
    'ki-k9': [
        ("Triadę Hutchinsona tworzą:",
         "śródmiąższowe zapalenie rogówki, głuchota kiłowa, zęby Hutchinsona", ["zęby Hutchinsona, szablaste podudzia, nos siodełkowaty", "stawy Cluttona, szablaste podudzia, zęby Hutchinsona", "stawy Cluttona, głuchota kiłowa, nos siodełkowaty", "szablaste podudzia, śródmiąższowe zapalenie rogówki, głuchota kiłowa"],
         "Pozostałe cechy (szablaste podudzia, stawy Cluttona, nos siodełkowaty) to stygmaty, ale nie wchodzą do triady."),
        ("Czego NIE zaliczamy do stygmatów kiły wrodzonej?",
         "łysienia kiłowego", ["czoła olimpijskiego", "podniebienia gotyckiego", "zębów Fourniera", "blizn Parrota"],
         "Łysienie kiłowe to objaw kiły II okresu nabytej."),
    ],

    # ---------- Rozdział 5: wirusowe ----------
    'wi-k1': [
        ("Opryszczkę narządów płciowych (zmiany poniżej pasa) wywołuje najczęściej:",
         "HSV-2 (HHV-2)", ["HSV-1 (HHV-1)", "VZV", "HPV 16", "HPV 6"],
         "HSV-1: okolice jamy ustnej i twarzy, zanokcica opryszczkowata, wyprysk opryszczkowaty. HSV-2: narządy płciowe i zakażenia noworodków."),
    ],
    'wi-k2': [
        ("Chory na ospę wietrzną jest zaraźliwy:",
         "od 1–2 dni przed wysypką do około 5. dnia jej trwania", ["dopiero od pojawienia się wysypki", "wyłącznie w okresie strupów", "tylko przed wysypką", "przez 6 tygodni od zakażenia"],
         "Droga kropelkowa i kontakt bezpośredni. Szczepienie jest nieobowiązkowe (obowiązkowe tylko w grupach ryzyka)."),
    ],
    'wi-k3': [
        ("Zespół Ramseya-Hunta (zoster oticus) to półpasiec obejmujący nerw:",
         "VIII – z ostrym bólem uszu i nadżerkami na błonie bębenkowej", ["I gałąź nerwu trójdzielnego", "II i III gałąź nerwu V", "nerwy międzyżebrowe", "skórę owłosioną głowy"],
         "Zoster ophthalmicus – I gałąź n. V; oral zoster – II i III gałąź n. V; cranial zoster – skóra owłosiona głowy."),
        ("Szczepionka przeciw półpaścowi (Shingrix) to:",
         "szczepionka nieżywa rekombinowana, 2 dawki", ["szczepionka żywa atenuowana, 1 dawka", "szczepionka MMR", "szczepionka obowiązkowa u wszystkich dzieci", "szczepionka 3-dawkowa (0, 2, 6 miesięcy)"],
         "Zalecana po 50. r.ż.; refundacja po 65. r.ż. i od 18. r.ż. przy obniżonej odporności. 0, 2, 6 mies. to schemat HPV."),
    ],
    'wi-k4': [
        ("Plamki Koplika są objawem patognomonicznym:",
         "odry", ["różyczki", "ospy wietrznej", "półpaśca", "mięczaka zakaźnego"],
         "Białe grudki z czerwoną obwódką na wysokości górnych zębów trzonowych, po 2–3 dniach od pierwszych objawów. Szczepienie MMR – 2 dawki."),
    ],
    'wi-k5': [
        ("Który opis pasuje do mięczaka zakaźnego?",
         "grudki cieliste lub białe, 2–10 mm, z zagłębieniem centralnym i kaszowatą treścią", ["bolesne pęcherzyki na rumieniu wzdłuż dermatomu", "twarde, niebolesne owrzodzenie", "żółtobrunatne plamy z drobną łuską na tułowiu", "grudki z perełkowatym wałem i teleangiektazjami"],
         "To pokswirus; autoinokulacja, pseudoobjaw Koebnera. Leczenie: KOH albo usunięcie mechaniczne."),
    ],
    'wi-k6': [
        ("Kłykciny kończyste wywołują najczęściej typy HPV:",
         "6 i 11", ["1 i 2", "3", "16 i 18", "31 i 33"],
         "6 i 11 mają niski potencjał onkogenny. Najwyższy: 16, 18, 31, 33, 35… (rak szyjki)."),
        ("Brodawki stóp wnikające głęboko, bolesne, z czerwono-brunatnymi punktami to:",
         "myrmecia (HPV 1)", ["brodawki mozaikowe (HPV 2)", "brodawki płaskie (HPV 3)", "kłykciny kończyste", "mięczak zakaźny"],
         "Mozaikowe są powierzchowne, liczne, zlewające się i niebolesne; płaskie – małe, przebarwione, na twarzy i grzbietach rąk."),
    ],

    # ---------- Rozdział 6: grzybice ----------
    'gr-k1': [
        ("Włosy ułamane 2–3 mm nad skórą na równej wysokości, z zielonkawą fluorescencją w lampie Wooda – to:",
         "grzybica drobnozarodnikowa (M. canis)", ["strzygąca powierzchowna (T. tonsurans)", "woszczynowa", "strzygąca głęboka (kerion)", "łupież pstry"],
         "Strzygąca powierzchowna: włosy ułamane na różnej wysokości („nierówno przystrzyżone”), bez objawów zapalnych."),
    ],
    'gr-k2': [
        ("„Zespół dwóch stóp i jednej ręki” oznacza:",
         "obustronną grzybicę stóp ze współistniejącą jednostronną grzybicą dłoni", ["grzybicę obu dłoni z jedną stopą", "grzybicę paznokci dwóch palców stóp i jednego dłoni", "wyprysk dyshydrotyczny trzech kończyn", "kandydozę fałdów obu pach i jednej pachwiny"],
         "Zmiany na dłoni są jednostronne. Sprawcy: T. rubrum, T. mentagrophytes."),
    ],
    'gr-k3': [
        ("Typowy obraz grzybicy skóry gładkiej to:",
         "ogniska rumieniowo-złuszczające z centralnym przejaśnieniem i aktywnym brzegiem", ["żółtobrunatne plamy z drobną łuską na tułowiu", "srebrzyste łuski na łokciach i kolanach", "miodowe strupy wokół nosa", "rumień z wykwitami satelitarnymi i maceracją w fałdach"],
         "Aktywny brzeg: grudki i pęcherzyki na obwodzie. Wyjątek – zoofilny T. mentagrophytes: naciek z krostami i strupami."),
    ],
    'gr-k4': [
        ("Najczęstsza postać dermatofitowej grzybicy paznokci to:",
         "dystalna i boczna podpłytkowa", ["proksymalna podpłytkowa", "biała powierzchowna", "całkowita dystroficzna", "wewnątrzpłytkowa"],
         "Najczęstszy sprawca: T. rubrum (70%). Białe poprzeczne smugi – siatka poprzeczna Alkiewicza."),
        ("Pleśnica paznokci (Scopulariopsis brevicaulis) zajmuje:",
         "najczęściej paluchy, nigdy paznokci rąk", ["wyłącznie paznokcie rąk", "wały paznokciowe z ropą pod wałem", "tylko dzieci", "paznokcie z bruzdami Beau"],
         "Przewlekła, bez objawów zapalnych; wilgotne obuwie. Drożdżyca (Candida) – paznokcie rąk, bolesne wały."),
    ],
    'gr-k5': [
        ("Kandydozę rzekomobłoniastą jamy ustnej cechują:",
         "białe, łatwo usuwalne naloty i żywoczerwone ogniska pod nimi", ["białe naloty, których nie da się usunąć", "wyłącznie wygładzenie i zaczerwienienie języka", "pęcherzyki na rumieniu", "owrzodzenie z twardym brzegiem"],
         "Rozrostowa (przewlekła) – spoiste białe blaszki, których nie usuwa się. Może towarzyszyć zapalenie kącików ust."),
    ],
    'gr-k6': [
        ("Typową lokalizacją łupieżu pstrego jest:",
         "górna część tułowia, ramiona i kark", ["skóra owłosiona głowy", "przestrzenie międzypalcowe stóp", "płytki paznokciowe", "pachwiny i wewnętrzne powierzchnie ud"],
         "Malassezia; żółtobrunatne plamy z drobną łuską, zejściowo odbarwienia."),
    ],
    'gr-k7': [
        ("Ceglastą lub żółtawą fluorescencję w lampie Wooda daje:",
         "łupież pstry", ["mikrosporia skóry owłosionej głowy", "grzybica woszczynowa", "kandydoza jamy ustnej", "grzybica stóp"],
         "Mikrosporia – zielonkawa, woszczyna – (szaro)zielona."),
        ("Dermatofity rosną na podłożu Sabourauda około:",
         "3–4 tygodni", ["24–48 godzin", "7–14 dni", "3 dni", "6 miesięcy"],
         "Drożdże 24–48 h, pleśnie 7–14 dni. Badanie bezpośrednie: 20% KOH i 40% DMSO."),
    ],

    # ---------- Rozdział 7: alergiczne ----------
    'al-k1': [
        ("Które połączenie choroby i typu nadwrażliwości jest prawidłowe?",
         "pokrzywka ostra – typ I (IgE)", ["leukocytoklastyczne zapalenie naczyń – typ II", "kontaktowe zapalenie skóry – typ I", "niedokrwistość hemolityczna polekowa – typ IV", "choroba posurowicza – typ I"],
         "Typ I: IgE, minuty. II: cytotoksyczna. III: kompleksy (naczyniowa, posurowicza). IV: limfocyty T po ok. 48 h (kontaktowe zapalenie skóry)."),
    ],
    'al-k2': [
        ("Kryterium większym rozpoznania AZS (Hanifin i Rajka) jest:",
         "świąd", ["podwyższone IgE", "suchość skóry", "objaw Dennie-Morgana", "łupież biały"],
         "Cztery większe: świąd, przewlekły nawrotowy przebieg, wywiad atopowy, typowe umiejscowienie. Pozostałe z opcji to kryteria mniejsze."),
    ],
    'al-k3': [
        ("Obficie sączące zmiany na twarzy z „jakby polakierowanymi” policzkami to AZS w fazie:",
         "niemowlęcej (do 2. r.ż.)", ["dzieciństwa", "młodzieńczej", "dorosłych", "niezależnie od fazy"],
         "Dzieciństwo – doły łokciowe i podkolanowe, lichenizacja. Młodzieńcza i dorosła – nacieki z lichenizacją i przeczosami."),
    ],
    'al-k4': [
        ("Pokrzywka przewlekła to taka, w której wysiew bąbli utrzymuje się:",
         "co najmniej 6 tygodni", ["co najmniej 2 tygodnie", "dłużej niż 24 godziny", "co najmniej 6 miesięcy", "tylko po ekspozycji na zimno"],
         "Ostra – poniżej 6 tyg. Przewlekła: ≥ 6 tyg. i wysiew ≥ 2×/tydz."),
        ("Linijne bąble pojawiające się około 10 minut po zadrapaniu to:",
         "dermografizm pokrzywkowy", ["pokrzywka cholinergiczna", "pokrzywka z zimna", "pokrzywka opóźniona z uciskiem", "pokrzywka cieplna"],
         "Najczęstsza postać pokrzywki przewlekłej. Cholinergiczna – drobne bąble po wysiłku i poceniu."),
    ],
    'al-k5': [
        ("Dziedziczny obrzęk naczynioruchowy wynika z:",
         "niedoboru inhibitora esterazy C1 (mediator – bradykinina)", ["nadmiaru IgE", "niedoboru filagryny", "niedoboru sulfatazy steroidowej", "przeciwciał IgG przeciw receptorom FcεRI"],
         "Początek przed 15. r.ż., także przewód pokarmowy (objawy ostrego brzucha). Leczenie ataku: inhibitor C1."),
    ],
    'al-k6': [
        ("Nikiel jest najczęstszym alergenem kontaktowym w:",
         "biżuterii i armaturze łazienkowej", ["farbach do włosów", "skórze garbowanej", "kosmetykach i ubraniach", "gumie w obuwiu"],
         "Chrom – skóra garbowana, cement; parafenylenodwuamina – farby do włosów; formalina – kosmetyki, ubrania."),
        ("Alergologiczne testy płatkowe odczytuje się po:",
         "48 i 72 godzinach", ["15 minutach", "6 godzinach", "24 godzinach", "7 dniach"],
         "Plastry na plecach na 48 h, to typ IV."),
    ],

    # ---------- Rozdział 8: nowotwory ----------
    'no-k1': [
        ("Rogowacenie słoneczne:",
         "to stan przedrakowy – część zmian przechodzi w raka kolczystokomórkowego", ["przechodzi w raka podstawnokomórkowego", "nigdy nie ulega regresji", "najczęściej dotyczy fototypów V–VI", "występuje typowo u dzieci"],
         "Ok. 10–20% ulega transformacji w SCC; może ulec samoistnej regresji. Czynniki: wiek po 40. r.ż., płeć męska, fototyp I–II."),
        ("Xeroderma pigmentosum to defekt:",
         "naprawy DNA uszkodzonego przez UV", ["filagryny", "transglutaminazy I", "inhibitora C1", "desmogleiny 3"],
         "Skrajna nadwrażliwość na światło; mnogie BCC, SCC i czerniaki."),
    ],
    'no-k2': [
        ("Choroba Bowena jest związana przede wszystkim z:",
         "HPV 16 i 18 oraz ekspozycją na arsen", ["promieniowaniem UV", "HPV 6 i 11", "promieniowaniem jonizującym", "zakażeniem HIV"],
         "UV → rogowacenie słoneczne. Bowen – brak związku z promieniowaniem słonecznym."),
        ("Erytroplazja Queyrata to:",
         "rak in situ na błonie śluzowej – czerwona plama o aksamitnej powierzchni", ["rogowacenie słoneczne wargi", "powierzchowny BCC prącia", "łagodna zmiana zapalna sromu", "mięczak zakaźny narządów płciowych"],
         "CIS na błonach śluzowych (prącie, srom, odbyt, jama ustna); gorsze rokowanie niż Bowen na skórze gładkiej."),
    ],
    'no-k3': [
        ("Rak skóry z perełkowatym wałem i teleangiektazjami, rozwijający się de novo, o przerzutach u mniej niż 1% chorych, to:",
         "rak podstawnokomórkowy (BCC)", ["rak kolczystokomórkowy (SCC)", "rogowiak kolczystokomórkowy", "choroba Bowena", "rogowacenie słoneczne"],
         "BCC to ok. 80% raków skóry, bez zmiany prekursorowej."),
        ("Ostra ekspozycja na słońce z oparzeniami zwiększa ryzyko:",
         "BCC i czerniaka", ["tylko SCC", "tylko rogowacenia słonecznego", "choroby Bowena", "ziarniniaka grzybiasty"],
         "Dawka kumulacyjna UV → SCC."),
    ],
    'no-k4': [
        ("Gorsze rokowanie SCC wiąże się m.in. z lokalizacją na:",
         "wargach", ["tułowiu", "kończynach", "plecach", "brzuchu"],
         "Gorzej: wargi, błony śluzowe, narządy płciowe. SCC wargi – zwykle warga dolna."),
        ("Szybko rosnący, kopulasty guzek z centralnym zagłębieniem z masami rogowymi, często ustępujący samoistnie, to:",
         "rogowiak kolczystokomórkowy", ["BCC guzkowy", "mięczak zakaźny", "choroba Bowena", "czerniak guzkowy"],
         "Twarz, grzbiety rąk; regresja zwykle w kilka miesięcy; leczenie: wycięcie, krioterapia."),
    ],
    'no-k5': [
        ("Zalecany margines chirurgiczny przy wycięciu SCC mniejszego niż 2 cm wynosi:",
         "4 mm", ["1 mm", "2 mm", "1 cm", "2 cm"],
         "BCC – 4 mm. SCC wysokiego ryzyka > 2 cm – co najmniej 6 mm. Mohs daje mniej nawrotów."),
        ("W dermatoskopii centralny czop rogowy, białe masy keratynowe i naczynia typu spinek do włosów sugerują:",
         "SCC", ["BCC guzkowy", "BCC powierzchowny", "czerniaka", "łuszczycę"],
         "BCC guzkowy – naczynia drzewkowate, szaroniebieskie gniazda."),
    ],
    'no-k6': [
        ("Najważniejszym czynnikiem rokowniczym w czerniaku jest:",
         "grubość guza wg Breslowa", ["poziom wg Clarka", "wiek chorego", "płeć", "lokalizacja"],
         "Clark – najmniej istotny. Margines zależy od Breslowa."),
        ("Margines wycięcia czerniaka o grubości powyżej 2 mm (pT3, pT4) wynosi:",
         "2 cm", ["0,5 cm", "1 cm", "3 cm", "5 mm"],
         "In situ – 0,5 cm; < 2 mm (pT1, pT2) – 1 cm; > 2 mm – 2 cm. Znamion nie usuwa się profilaktycznie."),
    ],
    'no-k7': [
        ("Plamy, potem nacieki i guzy oraz mikroropnie Pautriera to obraz:",
         "ziarniniaka grzybiastego", ["zespołu Sézary’ego", "łuszczycy", "czerniaka", "wyprysku"],
         "Munro – łuszczyca. MF: Th, CD4+, CD8−."),
        ("Erytrodermia z twarzą lwią, uogólnionym łysieniem i komórkami chłoniaka we krwi to:",
         "zespół Sézary’ego", ["ziarniniak grzybiasty w okresie wstępnym", "łuszczyca erytrodermiczna", "AZS dorosłych", "gronkowcowy zespół oparzonej skóry"],
         "Erytrodermia bywa też powikłaniem łuszczycy lub AZS."),
    ],
}

POWTORKI = {
    'luszczyca': ("Powtórka z rozdziału 1", [
        ("Obrzęk WEWNĄTRZ komórek naskórka, typowy dla opryszczki i półpaśca, to:",
         "zwyrodnienie balonowate", ["stan gąbczasty", "akantoliza", "akantoza", "hipergranuloza"],
         "Stan gąbczasty – obrzęk między komórkami (wyprysk ostry)."),
        ("Które z wymienionych jest wykwitem pierwotnym?",
         "bąbel pokrzywkowy", ["strup", "blizna", "nadżerka", "przeczos"],
         "Pierwotne: plama, grudka, guzek/guz, pęcherzyk/pęcherz, krosta, bąbel."),
        ("Nadżerka różni się od owrzodzenia tym, że:",
         "ustępuje bez blizny (ubytek naskórka), a owrzodzenie – z blizną (ubytek skóry właściwej)", ["jest głębsza i sięga tkanki podskórnej", "powstaje tylko po urazie mechanicznym", "zawsze pokrywa ją strup", "zawsze jest linijna"],
         "Linijna nadżerka od drapania to przeczos."),
    ]),
    'bakteryjne': ("Powtórka z rozdziałów 1–2", [
        ("Parakeratoza i mikroropnie Munro są typowe dla:",
         "łuszczycy", ["pęcherzycy zwykłej", "liszaja płaskiego", "wyprysku ostrego", "rybiej łuski"],
         "Liszaj płaski – hiperkeratoza i hipergranuloza."),
        ("Lichenifikacja to:",
         "zgrubienie skóry ze wzmożonym rysunkiem linii skórnych od przewlekłego drapania", ["zmniejszenie grubości skóry", "uogólnione zaczerwienienie z łuszczeniem", "atrofia z przebarwieniami i teleangiektazjami", "zaschnięty płyn wysiękowy na powierzchni"],
         "Typowa dla AZS. Zanik – atrofia; poikilodermia – atrofia + zaburzenia barwnika; erytrodermia – uogólnione zaczerwienienie."),
        ("Łuszczyca odwrócona (inversa) zajmuje typowo:",
         "fałdy skórne i zgięcia (doły pachowe, pachwiny)", ["łokcie i kolana", "dłonie i podeszwy", "skórę owłosioną głowy", "całą skórę równomiernie"],
         "Zwykła – łokcie, kolana, owłosiona skóra głowy, okolica krzyżowa."),
    ]),
    'kila': ("Powtórka z rozdziałów 1–3", [
        ("Objaw Nikolskiego jest dodatni w:",
         "gronkowcowym zespole oparzonej skóry", ["łuszczycy", "rybiej łusce zwykłej", "obrzęku naczynioruchowym", "figówce"],
         "Toksyna rozkłada desmogleinę 1 (pęcherz podrogowy)."),
        ("Zakażenie paciorkowcowe gardła jest czynnikiem wyzwalającym łuszczycę kropelkowatą. Ten sam drobnoustrój wywołuje:",
         "różę", ["czyrak", "figówkę", "zespół oparzonej skóry", "zanokcicę gronkowcową"],
         "Streptococcus pyogenes, grupa A."),
        ("Krosta jałowa (bez bakterii) występuje w:",
         "łuszczycy krostkowej", ["liszajcu zakaźnym", "czyraku", "figówce", "niesztowicy"],
         "Krosta może też powstać z pęcherzyka po wtórnej infekcji (liszajec)."),
    ]),
    'wirusowe': ("Powtórka z rozdziałów 1–4", [
        ("Bielactwo kiłowe to przykład:",
         "leukodermii (wtórnej hipopigmentacji)", ["depigmentacji całkowitej – bielactwa nabytego", "pseudoleukodermii", "hiperpigmentacji", "plamy naczyniowej"],
         "Melanocyty niszczone przez krętki i odbarwienie pozapalne."),
        ("Rozpoznanie kiły potwierdza odczyn:",
         "krętkowy (FTA-ABS, TPHA)", ["VDRL", "USR", "RPR", "każdy odczyn niekrętkowy"],
         "VDRL/USR – przesiew i kontrola po leczeniu."),
        ("Zarówno róża, jak i kiła wymagają leczenia:",
         "penicyliną", ["gryzeofulwiną", "acyklowirem", "acytretyną", "itrakonazolem"],
         "Róża – penicylina i.v. z klindamycyną; kiła wczesna – penicylina benzatynowa."),
    ]),
    'grzybice': ("Powtórka z rozdziałów 1–5", [
        ("Zmiany pęcherzykowo-krostkowe o „obrazie gwiaździstego nieba” (różne etapy jednocześnie) to:",
         "ospa wietrzna", ["półpasiec", "mięczak zakaźny", "opryszczka wargowa", "odra"],
         "Półpasiec ogranicza się do jednego dermatomu."),
        ("Acyklowir jest lekiem z wyboru w zakażeniach:",
         "HSV i VZV", ["HPV", "wirusem odry", "wirusem mięczaka", "krętkiem bladym"],
         "Kłykciny: krioterapia, imikwimod i inne; odra: leczenie objawowe."),
        ("Kłykciny płaskie wywołuje:",
         "Treponema pallidum", ["HPV 6 i 11", "HPV 16 i 18", "wirus mięczaka zakaźnego", "HSV-2"],
         "Kłykciny kończyste to HPV 6 i 11."),
    ]),
    'alergiczne': ("Powtórka z rozdziałów 1–6", [
        ("Zanokcicę opryszczkowatą (herpetic whitlow) wywołuje:",
         "HSV-1", ["Staphylococcus aureus", "Candida albicans", "Trichophyton rubrum", "VZV"],
         "Autoinokulacja na wał paznokciowy."),
        ("Zmiany złuszczająco-rumieniowe w III i IV przestrzeni międzypalcowej to grzybica stóp w postaci:",
         "międzypalcowej", ["potnicowej", "złuszczającej", "rogowaciejącej", "dyshydrotycznej"],
         "Potnicowa – pęcherzyki na rumieniu na podeszwach."),
        ("Wykwity satelitarne na obwodzie rumienia w fałdach to cecha:",
         "kandydozy skóry", ["grzybicy pachwin dermatofitowej", "łuszczycy odwróconej", "liszajca zakaźnego", "łupieżu pstrego"],
         "Dermatofity: centralne przejaśnienie i aktywny brzeg."),
    ]),
    'nowotwory': ("Powtórka z rozdziałów 1–7", [
        ("Napięte, trwałe pęcherze, których pokrywą jest cały naskórek, to pęcherze:",
         "podnaskórkowe (pemfigoid)", ["podrogowe", "śródnaskórkowe", "dermolityczne", "wirusowe pęcherzyki"],
         "Podrogowy – liszajec; śródnaskórkowy – pęcherzyca zwykła."),
        ("Defekt bariery naskórkowej z mutacją genu filagryny jest typowy dla:",
         "AZS", ["łuszczycy", "choroby Dariera", "pokrzywki", "kontaktowego zapalenia skóry"],
         "AZS – typy I i IV nadwrażliwości."),
        ("Najczęstszą przyczyną erytrodermii jest zaostrzenie:",
         "łuszczycy lub AZS", ["kiły", "róży", "opryszczki", "kandydozy"],
         "Dalsze przyczyny: leki, procesy złośliwe (ziarniniak grzybiasty)."),
    ]),
}
