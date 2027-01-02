# Stetoskop – hub do nauki medycyny

Strona: **https://stetoskop.vercel.app** (stary adres patomorfa.vercel.app też działa).
Repo: `blakee200/Stetoskop`. Vercel: projekt `stetoskop` w zespole `kluski`, auto-deploy przy każdym pushu na `main` (publiczna, stetoskop.vercel.app) i na `test` (testowa, stetoskoptest.vercel.app; ta sama baza Supabase).

Ten plik jest dla kolejnego Claude'a (i dla mnie). Opisuje, jak projekt jest zbudowany, jakie zasady pisania notatek się sprawdziły i co warto dodać dalej.

---

## 1. Struktura repo

```
/index.html                  hub „Stetoskop” (strona główna, logowanie, lista przedmiotów)
/favicon.svg                 logo (stetoskop)
/shared/przedmioty.js        LISTA PRZEDMIOTÓW I KOLOKWIÓW (hub, strona przedmiotu, kalendarz, panel admina)
/shared/przedmiot.js, .css   strona przedmiotu: karty kolokwiów (zakres, linki, postęp quizu, najbliższe terminy)
/patomorfologia/             przedmiot: 4 kolokwia
   index.html                strona przedmiotu (lista kolokwiów); stare linki z kotwicą (#quiz, #nw07) -> kolokwium-2/
   kolokwium-2/              Kolokwium 2 (WYGENEROWANE, nie edytuj ręcznie index.html)
      index.html             notatki: tryby Pełne / Nowa wersja – pełne / 80/20 / Mapa / Quiz
      quiz.html, data.json   quiz (603 pytania) – edytowane bezpośrednio, nie przez build
      img/                   zdjęcia ze slajdów (<id>.jpg)
      przyklad.html          pierwszy szkic nowego stylu (rozdział szyjka) – archiwum
   immunohistochemia/     sekcja ogólna „IHC – zrozum, nie zakuwaj” (RĘCZNIE pisany index.html, bez buildu; link na stronie przedmiotu). Treść spoza slajdów, na prośbę użytkownika BEZ znaczników [uzupełnienie] (informacja tylko w ramce na górze)
/patofizjologia/             przedmiot: 3 kolokwia
   index.html                strona przedmiotu
   kolokwium-1/prezentacje/  notatka z prezentacji (patrz niżej); starsze notatki (14 tematów) usunięte 2026-12-19 na prośbę użytkownika
   kolokwium-1/quiz.html + data.json  quiz (88 pytań: 63 ze starej puli + 25 z „Kolokwium1_termin2” z Dysku), styl jak patomorfologia, klucze stk:patofizjologia:k1:q_*. Źródło pytań: zrodla/patofizjologia/quiz/ (dane_a/b/c.py, `python3 build.py` → data.json; quiz.html edytuje się bezpośrednio)
   kolokwium-1/pula.html     stara pula 65 pytań (widok tabelaryczny; zastąpiona quizem, nie jest już linkowana)
/choroby-wewnetrzne/         przedmiot: poradnik badania fizykalnego (GENEROWANY z zrodla/choroby-wewnetrzne/)
/ekg/                        przedmiot: EKG; notatka/ GENEROWANA z zrodla/ekg/ (patrz niżej)
/patomorfologia/kolokwium-2/prezentacje/   „Notatka z prezentacji” (GENEROWANA z zrodla/patomorfologia/prezentacje/: python3 build.py; treść wyłącznie ze slajdów eu_06–eu_10, rozdzialy/*.html; pytania kontrolne (10–15 na temat, jednokrotny wybór) w pytania.py)
/patomorfologia/kolokwium-2/szkielka.html + szkielka.json + img/szk-*.jpg   fiszki ze szkiełek (11 typowych preparatów: 8 z kolokwiów z atlasu preparatów + 3 ze slajdów eu_07–eu_09; co widać / po czym rozpoznajemy / co różnicuje; powtórki jak w dermatologii, klucz stk:patomorfologia:szkielka). Źródło: zrodla/patomorfologia/szkielka/dane.py, `python3 build.py` (zdjęcia z `pdfimages -all -p`, katalog w SZK_IMG). Dodanie fiszki = wpis w dane.py + build; strona szkielka.html jest edytowana ręcznie. W quizie (quiz.html) jest trzecia zakładka „Szkiełka” (iframe szkielka.html?embed=1, wysokość przez postMessage `szk-h`); link `/patomorfologia/kolokwium-2/#szkielka` otwiera ją od razu (template.html przekazuje hash do iframe quizu)
/zrodla/patomorfologia/      ŹRÓDŁA i build patomorfologii
   build.py                  python3 build.py  ->  nadpisuje /patomorfologia/index.html
   template.html             szkielet strony: CSS wszystkich trybów, przełącznik trybów, wyszukiwarka, logowanie
   docs-xml/*.xml            eksport notatek z Claude Docs (tryb „Pełne” + pula pytań)
   lite.html                 treść trybu 80/20
   mapa.py, mapa_data.py     tryb Mapa (piramida narząd → komórka → podgrupa → guzy)
   blocks.py                 bloki „Szerzej” do quizu (pełne skale i tabele) – już wpięte w data.json
   nowa/                     tryb „Nowa wersja – pełne”
      n06_c1..c5.html, n07..n10.html   treść (fragmenty HTML)
      assemble.py, notes_more.py       składanie notatek + metadane (tytuł, wstęp, źródła)
      nowa.css                          styl trybu
      src_n06..10.txt                   tekst starych notatek – wzorzec do kontroli kompletności
      check.py, linecheck.py            skrypty kontroli kompletności (patrz sekcja 4)
/zrodla/anki/                dodatek do Anki (planer/stetoskop.ankiaddon jest z niego GENEROWANY)
/backup/                     kopie starej notatki i szablonu z 2026-12-13
/slajdy/                     przeglądarka slajdów (dane.js i pliki/ GENEROWANE z zrodla/slajdy/; obrazy tylko po zalogowaniu)
/middleware.js               Vercel Routing Middleware: sprawdza sesję przy /slajdy/pliki/*
/vercel.json                 nagłówki + przekierowanie /patomorfologia -> /patomorfologia/
```

Strona jest w 100% statyczna (HTML/CSS/JS, bez frameworka, bez kroku budowania na Vercelu). Build robi się lokalnie i commituje wynik.

### Przedmioty i kolokwia
Każdy przedmiot ma stronę `/<przedmiot>/` z kartami kolokwiów, a materiały kolokwium leżą w `/<przedmiot>/kolokwium-N/`. Wszystko opisuje `shared/przedmioty.js` (pole `kolokwia`: `nr`, `zakres`, a gdy są materiały: `sciezka`, `linki`, opcjonalnie `quiz`/`pytania`/`hist`). Kolokwium bez `sciezka` wyświetla się jako „w przygotowaniu”.
- Zakres kolokwiów patomorfologii (1, 3, 4) jest odtworzony z `Zagadnienia.pdf` (Dysk: Studia/Patomorfologia) – kolejność tematów, kolokwium 2 potwierdzone treścią notatek. Do poprawy, jeśli zakład poda inny podział.
- Wzorzec stylu quizu: `patomorfologia/kolokwium-2/quiz.html` (checkboxy, wyjaśnienie każdej opcji `w`, zapis na konto). `dermatologia/egzamin/quiz.html` jest z nim zsynchronizowany (2026-12-19); nowa pula = kopia wzorca + `data.json` (sections, qs). Pediatria CSM 1: `quiz.html` + `data.json` generuje `zrodla/pediatria/build.py` (z szablonu dermatologii, te same 48 pytań co w notatce).
- Zakładka „Moje błędy” w każdym quizie (2026-12-22): `shared/bledy.js` (lista pytań od największej liczby pomyłek, filtr działu, „Ćwicz”; adres `quiz.html#bledy`). Liczy z istniejącego klucza `…q_hist` ([podejścia, trafienia]) i `…q_wrong`, nie zapisuje nic nowego. Szablon quizu ma w sobie tylko podpięcie (`const B=StkBledy.init(…)`), więc kopia wzorca dostaje ją za darmo.
- Nowe kolokwium z quizem: skopiować `quiz.html` z kolokwium 2 i zmienić prefiks kluczy `patq_` (np. na `stk:<przedmiot>:kN:q_`, żeby szło na konto), inaczej statystyki pomieszają się z kolokwium 2.
- Poprawki admina (`app_content.subject`): `tresc.js` bierze `<meta name="stk-subject">`, a bez niej ścieżkę: `/<przedmiot>/kolokwium-N/` -> `<przedmiot>-kN`. Kolokwium 2 patomorfologii ma meta `patomorfologia`, żeby działały poprawki sprzed podziału.
- Kalendarz: przerwy, ferie i dni rektorskie są w stałej `WOLNE` w `shared/plan.js` (z zarządzenia Rektora na dany rok akademicki; plan z PDF ich nie uwzględnia). `occurrences()` pomija te dni, więc zajęcia znikają w kalendarzu, na stronie głównej i w eksporcie .ics. Co roku dopisać nowe daty.
- Kalendarz: termin z numerem w opisie („Kolokwium 3”, „kol. 2”) liczy plan quizu tylko dla tego kolokwium.

Wszystkie ścieżki w podstronie są **względne** (`img/…`, `quiz.html`, `data.json`), dlatego przedmiot musi być pod adresem z ukośnikiem na końcu (`/patomorfologia/`) – stąd przekierowanie w `vercel.json`.

### Patofizjologia K1 – „Notatka z prezentacji” (`/patofizjologia/kolokwium-1/prezentacje/`, 2026-12-19)

Schematy do active recall: `zrodla/patofizjologia/prezentacje/schematy.py` (98 łańcuchów przyczynowo-skutkowych i tabel; `C()` łańcuch, `T()` tabela). `build.py` wstawia je przed pytaniami każdego tematu; kliknięcie pola zasłania/odsłania je (CSS/JS w `szablon.html`). Zajęcia 9 (choroby naczyniowe mózgu) celowo bez rozdziału.
Zakres: tylko seminaria i ćwiczenia (bez wykładów), kolejność tematów jak w programie 26/27 (zajęcia 2–11). Treść wyłącznie ze slajdów z Drive (Studia/Patofizjologia/Prezki); bez obrazków (PDF-ów nie da się stąd rozpakować); brak slajdów do „chorób naczyniowych mózgu” (zajęcia 9).
Źródła: `zrodla/patofizjologia/prezentacje/` (`rozdzialy/*.html` – 18 tematów, `cz/p_*.py` – 253 pytania kontrolne, `pytania.py` je scala, `python3 build.py` składa stronę). Pula 65 pytań (`pula.html`) jest poprawiana skryptem `zrodla/patofizjologia/pula_popraw.py` + `pula/d1.py`, `d2.py` (idempotentny; wyjaśnienie każdej opcji, baner „Weryfikacja”, poprawione klucze 21 i 24).

### Jak przebudować patomorfologię
```
cd zrodla/patomorfologia && python3 build.py
```
Wynik idzie wprost do `/patomorfologia/kolokwium-2/index.html` (z tytułem „Patomorfologia – Kolokwium 2 – Stetoskop”, faviconą, `<meta name="stk-subject" content="patomorfologia">` i przyciskami „← Patomorfologia” / „Stetoskop”). Sprawdzone: build daje plik identyczny bajt w bajt z wersją na produkcji.

Uwaga historyczna: `build.py` nadal zamienia ewentualne `[uzupełnienie]` na `<span class="uz">…` (w treści ich już nie ma). Treść „Nowej wersji” jest wstawiana PO tej zamianie (ma już własne spany) – nie przenoś tego kroku, bo wyjdą podwójne znaczniki.

### Planer (`/planer/`, 2026-12-27)
Zadania do odhaczenia i bloki nauki na konkretny dzień (adres `?d=2027-01-14` otwiera dany dzień); obok zajęcia i terminy z kalendarza, z ostrzeżeniem, gdy blok nachodzi na zajęcia. Niezrobione zadania z poprzednich dni pokazują się dziś jako zaległe. Lista na dziś jest też na stronie głównej, a kalendarz pokazuje licznik „Plan nauki: 2/4” i eksportuje bloki do .ics.
- `shared/planer.js` (`StkPlaner`) – dane i wiersz zadania, `shared/planer.css` – wygląd wiersza. Format wpisów jest opisany na początku `planer.js`.
- Klucz `stk:plan:zadania` jest **scalany wpis po wpisie** (`LACZONE` w `shared/konto.js`, wygrywa nowsze `z`), żeby odhaczenia z telefonu i komputera się nie nadpisywały. Dlatego zmieniaj go tylko przez `StkPlaner.change()` (usunięcie = ślad `u:1`), a przy wpisywaniu planu wprost do bazy ustaw `z` = bieżący czas w ms. Szablon patomorfologii ma własną synchronizację i celowo pomija ten klucz.
- Kolory rodzajów (2026-12-28): zadanie zaczynające się od „Prezentacja / Fiszki / Pytania (Pula)” dostaje kolorowy pasek i etykietę z ikoną, każdy rodzaj w innym stylu (`RODZAJE` w `planer.js`, kolory `--r-*` w `planer.css`, w paletach z kolorów palety). Powtórki i inne zadania są bez koloru.
- Odnośniki przy zadaniu (2026-12-28): `shared/planer-linki.js` rozpoznaje temat po treści zadania i przedmiocie i daje „Slajdy”, „Notatki” i „Pytania” (albo „Moje błędy”) prosto do właściwego miejsca. Nic nie zapisuje się w zadaniu; nowy temat = wiersz w tabeli `TEMATY`. „Prezentacja: …” ma slajdy i notatki, „Pytania: …” tylko link do quizu, „Fiszki: …” nic. Fiszek nie linkujemy (użytkownik ma je w Anki).
- Quizy patomorfologii, patofizjologii i dermatologii przyjmują adres `quiz.html#dzialy=4,11` (numery działów z `data.json`) albo `#dzialy=wszystkie`; w patomorfologii z ramką: `/patomorfologia/kolokwium-2/#quiz=4,11` (też `#quiz=bledy`). Zaczęta sesja z tych samych działów trwa dalej, z innych zaczyna się nowa. Zmiana kolejności działów w `data.json` wymaga poprawki w `TEMATY`.

### Anki i planer (dodatek do Anki, 2026-12-29)
Dodatek na komputer pobiera z konta zadania „Fiszki: …”, znajduje do nich talie, tworzy talie filtrowane „! Stetoskop 0 · Powtórki” i „! Stetoskop 1 · …” z dokładnie tymi kartami i odsyła postęp. Planer i strona główna pokazują przy zadaniu „poznane 20 z 37” i listę fiszek, a karta „Anki” w planerze podsumowanie dnia.
- Źródła: `zrodla/anki/stetoskop_planer/` (`rdzen.py` – dopasowanie, stan i talie, bez okien i sieci; `siec.py` – konto; `okno.py` – okno; `__init__.py` – kiedy synchronizuje). Po zmianie `python3 zrodla/anki/build.py` → `planer/stetoskop.ankiaddon`; numer wersji jest w `rdzen.py`, `manifest.json` i `shared/planer-anki.js` (build pilnuje, żeby był ten sam).
- Samoaktualizacja (od 1.5, `aktualizacja.py`): przy starcie Anki i co 6 godzin dodatek czyta `planer/stetoskop-anki.json` (numer i suma SHA-256, zapisuje go `build.py`) ze strony publicznej, a po zaznaczeniu „Pobieraj też wersje testowe” także z testowej, i instaluje paczkę z wyższym numerem. Działa ona po ponownym uruchomieniu Anki. **Każda zmiana w dodatku musi dostać wyższy numer wersji**, inaczej nikt jej nie pobierze; nigdy nie cofa do niższego. Nie przenoś obu plików z `/planer/` i nie zmieniaj nazwy pakietu, bo pytają o nie zainstalowane dodatki. Ten moduł nie importuje reszty dodatku i jest podpinany pierwszy, żeby wersja z błędem przy starcie naprawiła się następną. Ustawienia trzymaj w profilu albo kolekcji, nigdy w folderze dodatku (aktualizacja go kasuje). Test w prawdziwym Anki bez ekranu: `pip install "aqt[qt6]"`, `python zrodla/anki/testy_aktualizacja.py`.
- Testy na prawdziwej bibliotece Anki: `pip install anki`, `python zrodla/anki/testy.py` (układ talii odtworzony ze zrzutów użytkownika, zadania z planu na sesję). Sprawdzone w Anki 24.06.3 i 26.11.
- Klucze konta: `anki:stan` (stan fiszek, format na początku `planer-anki.js`) i `anki:mapa` (talie wskazane ręcznie). Zapisuje je tylko dodatek; celowo nie mają przedrostka `stk:`, więc strona ich nie wysyła i stara karta nie cofnie stanu. Strona pobiera `anki:stan` przez `ODCZYT` w `konto.js`.
- Dopasowanie: numery działów („4.1–4.5 i 4.7”), nazwa, przedmiot i liczba fiszek z notatki zadania („37 fiszek”). Dlatego w nowych planach trzymaj format „Fiszki: <numery z Anki> <nazwa>” i liczbę w notatce; „część N” dzieli każdą podtalię na równe części. Niepewne dopasowanie nie dostaje talii i nie jest odhaczane.
- „Poznana” = pokazana i już nie w nauce na dziś. Gdy wszystkie są poznane, dodatek odhacza zadanie (jeden raz: cofniętego odhaczenia nie powtarza), a „Powtórki Anki”, gdy nie zostały powtórki. Nauka na telefonie dolicza się po synchronizacji Anki na komputerze z AnkiWeb.
- Powtórki są podzielone (od 1.2): „! Stetoskop 0 · Powtórki::przedmiot::temat”, liczone z położenia talii (`przedmiot_i_temat` w `rdzen.py`: pomija człony typu „III Rok”, „Kolokwium 1”, „Teoria”, więc teoria i zdjęcia to jeden temat). Tematy to talie filtrowane, a powtórki i przedmioty to zwykłe talie bez limitu; dodatek usuwa je tylko, gdy są puste, bo Anki kasuje karty razem ze zwykłą talią. Planer pokazuje ten podział z pola `powt`.
- Codzienne dopasowanie planu (od 1.3, `dopasowanie.py`, zasady na początku pliku): przy pierwszej synchronizacji w danym dniu Anki dodatek liczy czas powtórek (tempo z ostatnich dni, prognoza z terminów kart) i zadań, zaległe przenosi na najbliższy dzień z miejscem, a nadmiar na następne. Czas na naukę bierze z bloków nauki, terminy z `stk:hub:terminy`. Zmienia tylko `d`, `o` i `z` zadań; lista zmian jest w `anki:stan.dop`, planer pokazuje ją nad listą z „Cofnij przesunięcia”. Gdy na dziś są powtórki, a w planie nie ma zadania „Powtórki Anki”, dodatek je dodaje (id `pa-<dzień>`); własne odhaczenie cofa, gdy dojdą karty. Wyłącznik jest w oknie dodatku.
- „Powtórki” (od 1.1) = wszystkie karty z terminem na dziś i karty w trakcie nauki (od 1.3, kolumna „Uczone”; bez tych z talii dzisiejszych zadań), także zaległe, bez dziennego limitu powtórek z ustawień talii. Wykrzyknik w nazwach ustawia talie na początku listy (Anki sortuje po nazwie).

### Gra w dodatku do Anki: „Ostatni Płomień” (stan z 2.2, 2027-01-02)
Mroczne fantasy w pikselach. Działa TYLKO w Anki: na stronę, konto i do Supabase nic nie idzie. Pętla: nauka → energia → drużyna walczy z demonami → łupy i kryształy → przyzwania i awanse → boss krainy. Skończona talia na dany dzień przesuwa fabułę o krok. Nie ma kar, prawdziwych pieniędzy ani czekania w godzinach.
- **Wersja 2.2 zaczyna od zera** na prośbę użytkownika („wyrzuć wszystkie postacie i stwórz sztampową ekipę fantasy z nazwami własnymi”, „zresetuj cały progres”). Dotyczy tylko gry: karty, powtórki i planer zostają. Dawne zapisy (`stetoskop:gra`, `stetoskop:gra2`) leżą nietknięte i nic ich nie czyta.
- **Świat:** Diabeł Nihael zgasił Wielki Płomień, który wszystko pamiętał, a Iskra prowadzi drużynę przez 10 krain do Tronu Piekieł. Historia, nazwy, moce i rysunki są własne; serie, które lubi użytkownik (Bleach, Naruto, Black Clover, Final Fantasy, Genshin Impact, a w wyglądzie Elden Ring, Bloodborne, Black Myth: Wukong), to tylko inspiracja, bez cudzych nazw i grafik. Szpitala w grze ma nie być (pilnuje tego `test_fabula`).
- **Fabuła po taliach** (`gra._partie`, `krok`): kraina to 8 kroków, a krok daje każda partia skończona na dany dzień: talia z planera (`gra_anki._skonczone`: odhaczona albo bez kart nowych i w trakcie nauki), wszystkie powtórki, a w dniu bez planera albo z samym telefonem cel dnia. Każda partia liczy się raz (`s["cz"]`). Krok daje krótki fragment (`krainy.DROGA`, po Diable `OTCHLAN`), duże sceny (`SCENY`) zostają w Kronice. Ósmy krok to boss; dopóki jest za silny, każda skończona talia go osłabia (`OSLABIENIE`), więc nikt nie utknie.
- **Bohaterowie** (`postacie.py`): 24, po 8 na rzadkość i typ, po 4 na żywioł. Każdy ma trzy formy, trzy odmiany ataku, przebudzenie, kwestię i historię. Awanse (`AWANSE`, `CO_DAJE_AWANS`): 1. druga forma, 2. przebudzenie, 3. trzecia forma, 4. mocniejsze reakcje, 5. pełne przebudzenie. Po awansie jest ekran ewolucji z liczbami przed i po (`widok_gry.ewolucja`), a „Zobacz ataki” pokazuje wszystkie trzy odmiany (`widok_gry.pokaz`).
- **Walka** (`walka.py`): jednostka energii to jedno uderzenie (`tyk`), bez losowania, więc `prognoza` zna wynik i boss zaczyna się tylko wtedy, gdy się uda. Umiejętność zostawia znak żywiołu, a inny żywioł wywołuje reakcję (`REAKCJE`, 15 par). Przebudzenie przychodzi po dużej stracie płomienia. Bossowie mają formy i popisowy cios.
- **Energia:** punkty z historii odpowiedzi (`revlog`), więc także z telefonu: nowa karta 3, powtórka 2, inna 1, kolejne odpowiedzi tego dnia po 1 (najwyżej 2); ocena nie ma znaczenia, odpowiedzi poniżej 0,8 s się nie liczą. `mnoznik` daje więcej z karty temu, kto robi mniej kart.
- **Przyzwania** (`BRAMY`): Brama Tygodnia, Odwieczna Brama (lista życzeń, codziennie jedno za darmo) i Kuźnia ze sprzętem za monety. Wspólne gwarancje, szanse zawsze pokazane. Powtórki dają gwiazdki i odłamki, a odłamki wymienia się na dowolną postać. Wynik zapisuje się od razu, rozbijanie kryształów to tylko pokaz.
- **Reszta:** sprzęt z zestawami, ekipy, zlecenia gildii, arcydemon tygodnia, zadania dnia, seria, odznaki; otwierają się z poziomem (`OTWARCIA`). `uloz_druzyne`, `rozwin_druzyne`, `zaloz_najlepsze` i `obsadz` robią wszystko jednym kliknięciem.
- **Rysunki:** `sylwetki.py` (bohaterowie 32×32 składani z ciała, głowy, broni i dodatków; formy w `WYGLAD` po `|`), `bossowie.py` (48×48 i ich odmiany), `demony.py` (demony 16×16, tła krain), `figurki.py` (poświata, portrety, PNG). **Animacje ataków:** `animacje.py` (JS na `<canvas>`, osobny ruch dla każdego rodzaju umiejętności, barwa z żywiołu, rozmach z formy) i krótka wersja w `pasek_gry.py`. Szanują `prefers-reduced-motion`, a pod kartą można je wyłączyć.
- **Wplecenie w Anki:** panel na liście talii w kolorach motywu Anki (`panel_talii`), cichy pasek pod kartą i jedno podsumowanie po nauce z fragmentem historii i tym, kto urósł. Naukę przerywa tylko ocalona kraina (`W_TRAKCIE`). Wszystko wyłącza się w ustawieniach gry.
- **Pliki:** zasady i liczby w `gra.py` (bez okien), `gra_anki.py` (kiedy dolicza, zapisuje i co pokazuje), `okno_gry.py` (polecenia `gra:…`), `widok_gry.py` (HTML i CSS). Nazwy w kodzie są z dawnych wersji: `zetony` = kryształy, `notatki` = zwoje, `skrypty` = runy, `prep` = esencje, `dyz` = zlecenia, `tyg` = arcydemon, `kamp` = krok na szlaku, strony `dyzur`/`automat`/`oddzialy` = Wyprawa/Przyzwania/Mapa.
- **Zapis:** konfiguracja kolekcji `stetoskop:gra3` i kopia w profilu (`gra3`); wygrywa wyższy `rev`, bo telefon ze starszą konfiguracją potrafi ją cofnąć. W trakcie nauki nic nie zapisujemy, a przed synchronizacją przy starcie Anki też nie. Nowe pola dokłada `uzupelnij`.
- Nowa postać = wpis w `LISTA`, wygląd w `WYGLAD` i miejsce w co najmniej jednej ekipie. Identyfikatorów wydanych postaci nie zmieniamy. Nowa zasada = dopisz ją w `widok_gry.jak`; liczby biorą się tam ze stałych.
- Okno nie ładuje stylów Anki (`default_css=False`), bo zaokrąglają przyciski. Kod musi działać w Pythonie 3.9 (Anki 24.06), więc w f-stringach bez zagnieżdżonych takich samych cudzysłowów.
- Testy: `python zrodla/anki/testy_gra.py`, a `testy_gra.py tempo` pokazuje symulację 120 dni (przy ok. 230 kartach i dwóch taliach dziennie kampania trwa ok. miesiąca, a komplet postaci 3–4 tygodnie, potem Otchłań bez końca). Podgląd okna bez Anki: `python3 podglad_gry.py FOLDER`.
- Talie filtrowane są osobno na najwyższym poziomie, bo pod wspólną talią nadrzędną obowiązywałby jej dzienny limit nowych kart.

### Ustawienia (`/ustawienia/`)
Osobna zakładka: motyw (auto / jasny / ciemny), rozmiar tekstu (90 / 100 / 112 / 125 %, przez CSS `zoom` na `<html>`) i paleta barw (domyślna + Nord, Catppuccin, Gruvbox, Rosé Pine, Everforest). Całość obsługuje `shared/motyw.js` (ładowany w `<head>` każdej strony): klucze `stk:ust:motyw|rozmiar|paleta` synchronizują się z kontem. Paleta nadpisuje zmienne CSS (`:root:root` i `body.nv2`, razem z aliasami quizu `--h`, `--e`, `--mut` …), więc nowa podstrona dostaje ją za darmo, o ile ładuje `motyw.js`. Wartości palet mają kontrast min. 4,5:1 (sprawdzone skryptem). Dodanie palety = jeden wpis w `PALETTES`.

### Dermatologia (`/dermatologia/egzamin/`)
Jeden „egzamin” zamiast kolokwiów (`nazwa` w `shared/przedmioty.js`). Źródła w `zrodla/dermatologia/`:
- `rozdzialy/*.html` – 8 rozdziałów notatek (styl nowej patomorfologii; makra `[[fig wykład-idx|podpis]]` i `[[miniquiz Dział]]`). `python3 build.py` składa `egzamin/index.html` z `szablon_notatek.html` i kopiuje zdjęcia (z `$DERM_IMG`, domyślnie `/tmp/derm/img`; już skopiowane zdjęcia w `egzamin/img/` są pomijane).
- `parse_pula.py` → `pula_raw.json` (pula z PDF-a, 498 pytań) → `build_data.py` → `egzamin/data.json` (477 pytań w 16 działach; pytania bez klucza w źródle pominięte, 5 z kluczem uzupełnionym oznaczone „klucz uzupełniony”).
- **Redakcja puli (2026-12-22): `pula/*.txt`** – przepisana treść wszystkich pytań, wyjaśnienie do każdej opcji (`w`) i poprawione klucze. Tu się edytuje pulę (nie w `data.json`), potem `python3 build_data.py`. Format opisany w `popraw_pule.py`, który pilnuje liczby wyjaśnień, powtórzonych opcji i odwołań do liter („A i B”, „powyższe”), bo quiz miesza odpowiedzi. Id pytań są stałe (postępy, „Moje błędy”): pytań nie przestawiamy, a usunięty duplikat (`## 446 =254`) zostawia lukę w numeracji i trafia do `dup` w `data.json`, skąd quiz przenosi jego postępy do pytania, które zostało. Zmieniony klucz dostaje tag „klucz poprawiony” i notkę, co zaznaczono w źródle; wątpliwy klucz, zostawiony jak w źródle, ma `u` („niepewne w źródle”).
- `fiszki_dane.py` (choroby: cechy + co różnicuje; lista zdjęć) → `build_fiszki.py` → `egzamin/fiszki.json`. Fiszki (`fiszki.html`): zdjęcie kliniczne, odkrycie odpowiedzi, umiem / nie umiem, powtórki Leitnera zapisane w `stk:dermatologia:fiszki`.
- Quiz (`quiz.html`) to kopia quizu patomorfologii z kluczami `stk:dermatologia:q_*`; notatki zapisują pozycję czytania w `stk:dermatologia:pozycja`.
- Active recall w notatkach: `zrodla/dermatologia/recall.py` (`KROKI` – pytania po każdym kroku, `POWTORKI` – mieszane pytania z wcześniejszych rozdziałów na początku rozdziału). Format jak w puli: 5 odpowiedzi, jedna poprawna, kliknięcie pokazuje wyjaśnienie (JS w `shared/notatki.js`, styl `.ar` w `shared/notatki.css`). Kolejność odpowiedzi miesza `build.py` deterministycznie; wiedza tylko z notatek/slajdów.
- Nie ma jeszcze wykładów o kolagenozach, chorobach pęcherzowych, HIV, STD, trądziku i pasożytach – te działy są tylko w quizie.

### Styl notatek v2 (czytelność) – Dermatologia i tryb „Nowa” patomorfologii (od 2026-12-15)
Pliki wielokrotnego użytku: `shared/notatki.css` (cały styl, włączany klasą `nv2` na `<body>`), `shared/notatki.js` (chowanie spisu treści zapamiętywane w `stk:notatki:spis`, pasek postępu czytania), `zrodla/wspolne/czytelnosc.py` (przekształcenie HTML w buildzie).
- `czytelnosc.przetworz(html)` owija każdą porcję (`<p class="q">` albo `<h4>` + treść) w kartę `.blok data-k="CO|JAK|DLACZEGO|…"`, dzieli długie punkty „etykieta: a; b; c” na podpunkty (`ul.podp`) i długie akapity na krótkie punkty (`ul.zd`). **Treść się nie zmienia**: funkcja porównuje ciąg słów przed i po i przerywa build, jeśli się różni.
- Zasady (research: NN/g o skanowaniu tekstu, Mayer – segmenting i signaling, zalecenia Baymard/Bringhurst co do długości wiersza): jedna myśl na kartę, wyraźna hierarchia (rozdział → krok → porcja → punkt → podpunkt), kolorowa etykieta typu porcji, pogrubione terminy, wiersz do ok. 68 znaków, interlinia 1.7, ramki Prosto / Zapamiętaj / Pułapka, „Sprawdź się” z pytaniem i odpowiedzią do odkrycia (aktywne przypominanie).
- Paleta bez pomarańczu: morski (główny), indygo, fiolet, zieleń, róż (ostrzeżenia); jasny i ciemny tryb przez `light-dark()`.
- Patomorfologia: `<body class="nv2">` w `template.html` (paleta i pasek postępu w każdym trybie), a `nowa/assemble.py` przepuszcza każdą notatkę przez `czytelnosc.przetworz`. Pasek postępu (`.prog`) tworzy `notatki.js` na każdej stronie z `.bar`.
- Przeniesienie na inny przedmiot: w szablonie notatek `<body class="nv2">`, `<link href="/shared/notatki.css">` po `nowa.css`, `<script src="/shared/notatki.js">`, `<button id="tocbtn">` w pasku, a w `build.py` `t = czytelnosc.przetworz(t)` po rozwinięciu makr (patrz `zrodla/dermatologia/build.py`). Uwaga: zmiana struktury akapitów zmienia klucze poprawek admina (`tresc.js` kluczuje po tekście), więc wprowadzaj przed ewentualnymi poprawkami.

**Wybór tematu (2026-12-19):** `shared/notatki.js` + `notatki.css` – gdy `#main-nowa` ma ≥2 rozdziały `.chap` (patofizjologia K1, pato K2 „Notatka z prezentacji”, dermatologia, pediatria, choroby wewnętrzne), strona pokazuje listę tematów zamiast jednej długiej notatki. Stan w adresie: `#c-id` = temat, `#wszystko` = całość, brak = lista. Działa bez zmian w buildzie; nowy przedmiot z `.chap` dostaje to za darmo. `curHead()` w szablonach pomija ukryte rozdziały (`offsetParent`). Hub pato K2 (tryby Pełne i Nowa) ma osobny kontroler w tym samym pliku (adresy `#spis`/`#nw-start` = lista, `#wszystko-full`/`#nw-wszystko` = całość, `#n06`/`#nw06` = notatka); haki `stkTopic.reveal` w `template.html` (wyszukiwarka i „wróć tam, gdzie skończyłeś”).

### Pediatria (`/pediatria/csm-1/`)
Przedmiot z kolokwiami-symulacjami (wpis w `shared/przedmioty.js`; CSM 1 = BLS u dziecka wg sylabusa, CSM 2 = wstrząsy – jeszcze bez materiałów). Źródła w `zrodla/pediatria/`: `rozdzialy/*.html` (ABCDE, SAMPLE, BLS, pytania; styl v2 jak dermatologia), `pytania.py` (48 pytań sprawdzających, 5 odpowiedzi, wstawiane makrem `[[pytania abcde|sample|bls]]`), `fiszki.py` (82 fiszki Anki). `python3 build.py` składa `pediatria/csm-1/index.html` i `fiszki-anki.txt` (talia `III Rok::Claude::Stetoskop::Pediatria::CSM1`; kopia trafia też do `/mnt/project-files/fiszki/`). Treść: slajdy „Stany zagrożenia życia u dzieci” (Dysk: Studia/Pediatria) + wytyczne ERC/PRC 2021 i APLS; fragmenty spoza slajdów są oznaczone w tekście („spoza slajdów”), bez znaczników `[uzupełnienie]`.

### Slajdy z prezentacji (`/slajdy/`, 2026-12-27)
Przeglądarka slajdów po kolei w każdym temacie: patofizjologia K1 (18 tematów), patomorfologia K2 (15), dermatologia (8). Adres `#/<przedmiot>/<temat>/<prezentacja>/<nr strony w PDF>`; pozycja w `stk:slajdy:poz`.
- `zrodla/slajdy/tematy.py` – które strony których PDF-ów należą do tematu i do którego rozdziału notatek; `build.py` renderuje PDF-y (`$SLAJDY_PDF/<klucz>.pdf`, nie ma ich w repo) do `slajdy/pliki/<klucz>/NNN.webp` i zapisuje `slajdy/dane.js`. Build przerywa się, gdy jakiś slajd nie trafił do żadnego tematu. Nowa prezentacja = wpis w `PLIKI` i `TEMATY`, build i poprawiona liczba tematów w `shared/przedmioty.js`.
- Obrazy wydaje dopiero `middleware.js` po sprawdzeniu sesji (`app_me`), bo to materiały prowadzących, a strona i konta są publiczne. Token idzie w ciasteczku `stk_slajdy` ograniczonym do `/slajdy/pliki`. Lokalnie (`python3 -m http.server`) middleware nie działa, więc obrazy widać bez logowania na serwerze.
- Link „Slajdy z prezentacji” w pasku tematu notatek dodaje `shared/notatki.js` na podstawie pola `nt` w `dane.js` (bez przebudowy notatek).
- Pad (Gamepad API, kabel i Bluetooth, `slajdy.js`): A, RB, RT, krzyżak lub lewa gałka w prawo = następny slajd; B, LB, LT, krzyżak lub gałka w lewo = poprzedni. Jedno naciśnięcie = jeden slajd. Układy bez `mapping: "standard"` (częste przez Bluetooth na Macu) mają osobną obsługę, a dowolny inny pad ustawia się przyciskiem „Ustaw przyciski” pod slajdem (wiersz widać, gdy przeglądarka wykryje pad; zapis tylko lokalnie, klucz `pad-uklad`).
- Bez slajdów, bo pliki na Dysku mają ponad 10 MB (limit konektora): seminarium o piersi w długiej wersji, dwie wersje seminarium o skórze, wykład 15 (neuroblastoma, Wilms, Ewing).

### Choroby wewnętrzne (`/choroby-wewnetrzne/badanie-fizykalne/`)
Poradnik podstawowego badania fizykalnego (6 rozdziałów: ogólne, serce, płuca, brzuch, głowa/szyja/neurologia, zapis i czerwone flagi). Treść z wiedzy podręcznikowej, NIE ze slajdów (na końcu jest o tym uwaga). Źródła w `zrodla/choroby-wewnetrzne/`:
- `rozdzialy/*.html` – rozdziały (styl jak dermatologia; makra `[[svg nazwa|podpis]]` i `[[audio id|podpis]]`), `schematy.py` → `svg/schemat-*.svg` – schematy generowane skryptem (kolory przez zmienne CSS strony, więc działają w trybie ciemnym; po zmianie uruchom `python3 schematy.py`, potem `build.py`),
- `dzwieki.py` – generuje SYNTETYCZNE nagrania (tony serca, szmery, dźwięki płucne, perystaltyka; numpy + ffmpeg) do `badanie-fizykalne/audio/*.mp3` oraz wykresy fal `svg/fala-*.svg`. To modele, nie nagrania pacjentów (sandbox nie ma dostępu do Wikimedia Commons),
- `build.py` – składa `badanie-fizykalne/index.html` (`python3 dzwieki.py` raz, potem `python3 build.py`). Na stronie jest znacznik postępu odtwarzania na wykresie fali.

### EKG (`/ekg/notatka/`, 2026-12-22)
Kopia strony z repo `blakee200/EKG` (17 rozdziałów, tryb prosty, trening, dwa symulatory zaliczenia) w szacie Stetoskopu, uzupełniona o prawdziwe zapisy. `index.html` jest GENEROWANY: `cd zrodla/ekg && python3 build.py` (potrzebny Pillow). Źródła w `zrodla/ekg/`:
- `notatka-src/` – źródła skopiowane z repo EKG (jedyna zmiana: usunięte nazwiska prowadzących w `kryteria.html`; opis w `HANDOFF.md` tamtego repo). Resztę zmian treści robi `build.py` podmianami z asercją, np. usuwa odwołania do talii Anki.
- `szablon.html`, `stetoskop.css`, `stetoskop.js` – pasek, spis, kolory (aliasy palety nv2; na rysunkach czerwony/niebieski zostają stałe, bo opisy się do nich odwołują), rysowanie prawdziwych zapisów, synchronizacja z kontem (klucze `stk:ekg:*`).
- Wygląd jak w innych notatkach: szeryf (`--f-serif`) tylko w tytułach rozdziałów i podrozdziałów, reszta Atkinson; `build.py` (`naglowek()`) składa etykietę, tytuł i wstęp rozdziału w kartę `.chead`, a tytuł strony startowej jest w `.hero` w `szablon.html`.
- `przyklady.py` – lista prawdziwych zapisów: grupa, miejsce w notatce, źródło, podpis. `pobierz_przyklady.py` pobiera sygnały (PTB-XL, ECG-arrhythmia, MIT-BIH, CUDB, VFDB) i ilustracje z publikacji CC BY do `ekg/notatka/przyklady/`. Nowy zapis = wpis w `przyklady.py`, `python3 pobierz_przyklady.py`, `python3 build.py`, a potem obejrzenie zapisu i sprawdzenie, czy podpis się zgadza. Autor, licencja i link do źródła muszą zostać pod każdym zapisem.
- `warianty.js` – „Losuj EKG”: każde losowanie rysuje nowy wariant patologii tym samym silnikiem (`WAR.losuj(klucz)` → `{spec, d}`). `mk()` losuje parametry, `ok()` sprawdza kryteria na zmierzonym zapisie, `d()` pisze wyjaśnienie z jego wartości. Nowa patologia w `DRAW` bez szablonu tutaj pokaże stały zapis ze `SPECS`. Ryciny w rozdziałach i zwykły symulator nadal używają `SPECS`.
- `bledy.js` – zakładka „Moje błędy” (`#bledy`): jeden klucz `stk:ekg:bledy`, liczy osobno losowanie (na patologię, nie na zapis), symulator, tryb trudny, pytania „Sprawdź się” i trening. Zapis wyników podpina `build.py` podmianami z asercją. Quizy z puli mają własną wersję w `shared/bledy.js`.
- Rozdziały to `section.view` przełączane adresem (`#bloki`), a nie `.chap`, więc wybór tematu z `notatki.js` i poprawki admina tu nie działają.

### Artefakt w claude.ai
Ta sama strona istnieje też jako artefakt claude.ai (slug `6a214ad4-2857-4b04-863a-56433760236b`). Wersja artefaktu nie ma przycisku do huba i ma tytuł „Patomorfologia – Kolokwium 2 – notatki”. Przy publikacji: wziąć wynik builda, cofnąć te dwie zmiany, `publish_files` (najpierw `list_files`).

---

## 2. Konta i zapis postępu (Supabase)

Projekt Supabase `xwbkflfzknqruccfvozm` (nazwa do zmiany na „stetoskop” w panelu). Logowanie: **nazwa + hasło, bez e-maila**.

- Tabele: `app_users` (hasło bcrypt przez pgcrypto), `app_sessions` (token 180 dni), `app_progress` (jeden jsonb na użytkownika), `app_login_attempts` (limit 10 prób / 15 min).
- RLS włączone, brak polityk, uprawnienia odebrane `anon`/`authenticated` – dostęp TYLKO przez funkcje RPC `SECURITY DEFINER`: `app_register`, `app_login`, `app_load`, `app_save`, `app_logout`.
- Reguły: nazwa `^[a-z0-9_.-]{3,30}$` (zamieniana na małe litery), hasło min. 6 znaków. Hasła nie da się odzyskać.
- Frontend woła `https://xwbkflfzknqruccfvozm.supabase.co/rest/v1/rpc/<fn>` z kluczem publishable (jest w kodzie – to klucz publiczny, OK).
- Synchronizowane klucze localStorage: wszystko `patq_*` (quiz: `patq_wrong`, `patq_hist`, `patq_opt`) i `pato-mode`. Token: `pato-token`, `pato-user`; tryb gościa: `pato-guest`.
- Quiz działa w iframe; po każdej odpowiedzi wysyła `postMessage({t:'pato-save'})` do strony, a ta zapisuje na koncie z opóźnieniem 1,5 s (+ zapis `keepalive` przy zamknięciu karty).
- Hub (`/index.html`) ma własne okno logowania korzystające z tych samych RPC i kluczy, więc logowanie działa raz dla całego hubu (ta sama domena = ten sam localStorage).
- Uwaga: localStorage jest per domena – po zmianie adresu trzeba się raz zalogować ponownie (dane są na koncie, nic nie ginie).

### Admin i poprawki treści
- `app_users.is_admin` – admin (na razie tylko `kluska`). Nadanie: `update app_users set is_admin = true where username = '…';`
- Poprawki leżą w tabeli `app_content` (dziennik: `app_content_log`) i są nakładane na statyczne pliki przy wczytaniu strony przez `/shared/tresc.js` – widzi je każdy, także gość. SQL: `zrodla/supabase/2026-12-13_admin_content.sql`.
- Notatki: admin widzi w prawym dolnym rogu „✎ Edytuj notatki” i „Poprawki”. Klucz bloku = id `main` + hash tagu i tekstu oryginału + nr powtórzenia, więc po przebudowie notatki poprawka bloku, którego tekst się zmienił, przestaje się nakładać (panel pokazuje ją jako nieaktywną).
- Quiz: przycisk „✎ Edytuj pytanie” (quiz i Przeglądaj) – treść, odpowiedzi, poprawne, wyjaśnienie, „niepewne”. Poprawka działa tylko, dopóki treść pytania o tym id w `data.json` się nie zmieni (pole `src`).
- Tryb admina: przyciski edycji są ukryte, dopóki admin nie włączy pigułki „Tryb admina” (prawy dolny róg albo `#stk-admin-slot`, jeśli strona go ma). Stan w `localStorage['stk-admin-tryb']` – celowo bez prefiksu `stk:`, więc nie idzie na konto. `tresc.js` jest wczytywany na wszystkich stronach (hub, kalendarz, oceny, przedmiot, quiz).
- Panel admina: `/admin/` – statystyki z RPC `app_admin_stats` (tylko admin) + liczby notatek i pytań liczone z plików przedmiotów (`STK_PRZEDMIOTY`). Licznik odwiedzin: `app_hit` (anonimowy identyfikator `stk-vid` w localStorage). SQL: `zrodla/supabase/2026-12-13_admin_stats.sql`.
- Przy przebudowie notatek / zmianie `data.json` warto najpierw przenieść poprawki z bazy do źródeł i je usunąć z `app_content`.

---

## 3. Wnioski: jak pisać notatki (to, co się sprawdziło)

### Zasady nienaruszalne
1. **Wartości ze slajdów są ostateczne.** Liczby, odsetki, wieki, skale – przepisywać dokładnie, nawet jeśli wyglądają dziwnie. Nie „poprawiać”.
2. **Znaczników `[uzupełnienie]` już nie ma** (usunięte z całej strony 2026-12-14 na prośbę użytkownika) – nie dodawać ich z powrotem. Treść spoza slajdów wolno dopisywać, ale ostrożnie i zgodnie z wiedzą podręcznikową.
3. **Przy przerabianiu stylu nic nie usuwać merytorycznie.** Użytkownik wyraźnie zwrócił uwagę, gdy zniknęły rzeczy typu „killer error” czy porównania markerów. Porównania, tabele IHC, skale i pułapki są najcenniejsze.
4. **Nie dopisywać faktów „od siebie” przy zmianie stylu** – zmiana stylu ≠ nowa treść. Jeśli coś nowego jest potrzebne, to świadomie i krótko.
5. Źródła dodatków spoza slajdów podawać na końcu notatki (artykuły PMC/PubMed, PathologyOutlines, WHO).

### Struktura, która działa („Nowa wersja – pełne”)
- **Notatka → rozdziały → kroki.** Kolejność według logiki, nie według kolejności slajdów:
  - narząd po narządzie wzdłuż drogi (np. jądro → najądrze → prostata → prącie),
  - zmiany według rosnącego ryzyka (pierś: włóknisto-torbielowate 0 → bez atypii 1,5–2× → z atypią 4–5× → rak in situ → rak),
  - od przyczyny do skutku (UV → zmiany przedrakowe → raki → melanocyty).
- Na początku notatki: nagłówek, 1 zdanie „historia całości”, **mapa rozdziałów** (klikalne karty). Na początku rozdziału: mapa kroków.
- **Przejścia między krokami i rozdziałami** – osobna, wyraźnie oznaczona ramka „PRZEJŚCIE DO KROKU X” z 1–2 zdaniami *dlaczego* teraz to. To była główna prośba użytkownika.
- W kroku:
  - etykiety pytań `CO / KTO / DLACZEGO / JAK / MIKRO / IHC / ILE…` – każdy akapit odpowiada na jedno pytanie,
  - ramka **Logika** (dlaczego tak jest – mechanizm, nie lista),
  - **łańcuch** przyczyna → skutek jako „pigułki ze strzałkami”,
  - zielona ramka **Zapamiętaj** z mnemotechniką (np. „0 – 2 – 5”, „Breslow = Bardzo ważne milimetry”),
  - różowa ramka **Pułapka** – fałszywe stwierdzenia z puli pytań („liczne porody zwiększają ryzyko” – fałsz),
  - tabele porównawcze zamiast list, gdy porównujemy ≥2 jednostki,
  - zdjęcia ze slajdów z podpisem, co na nich widać.
- Koniec rozdziału: **cały rozdział w jednym łańcuchu** (recap).
- Koniec notatki: **ściąga IHC w formie „pytanie diagnostyczne → marker → odpowiedź”** (np. „Przewodowy czy zrazikowy? → E-kadheryna → – = zrazikowy”). Dużo lepiej się tego uczy niż z listy markerów.
- Treści „dopisane z puli pytań” **wplatać w miejsce, do którego należą**, a nie zostawiać jako osobną listę na końcu.

### Tryb 80/20
Tylko to, o co pytano w puli, + krótkie ramki „Podstawy” z teorią potrzebną, żeby odpowiedzieć na pytanie zadane inaczej, ale o tej samej szczegółowości. Rozszerzona tabela IHC. Więcej schematów (np. podział raków endometrium).

### Mapa pojęć
Piramida z góry na dół: narząd → komórka/tkanka → podgrupa → konkretne guzy (+ krótki opis i czynniki wywołujące). Małe kroki, drobne grupy. Uwaga na łączenie linii w CSS (`.pitems` z segmentami kręgosłupa) i na nadpisywanie przez `.note ul` (użyć `.note .pitems`).

### Quiz
- Każde pytanie oznaczone **jednokrotny / wielokrotny wybór** (+ podana liczba poprawnych).
- Pytania muszą być w **dobrym dziale** (było np. LCIS/DCIS w „macicy” zamiast „pierś”) – przy dodawaniu pytań sprawdzać przypisanie.
- Wyjaśnienia rozbudowane: jeśli pytanie dotyczy skali/klasyfikacji, blok „Szerzej” pokazuje **całą skalę/tabelę**, nie tylko stopień, o który pytano.
- Pola w `data.json`: `q` treść, `o` opcje, `c` indeksy poprawnych, `e` wyjaśnienie, `n` notatka/źródło, `s` dział, `p` strona w źródle, `u` niepewne w źródle, `f` klucz uzupełniony, `x` klucze bloków „Szerzej”, `on` wyjaśnienia per opcja; na górze `sections` i `blocks`.

### Fiszki Anki (preferencje użytkownika)
- Wystarczy zwykły plik `.txt` do importu (nie trzeba `.apkg`).
- Jedna informacja na kartę, pytania w stylu aktywnego przypominania; gdy karta każe coś wymienić – podać **ile** jest elementów.
- Nazwy talii: `III Rok::Claude::<przedmiot>::<temat>`, np. `III Rok::Claude::Patomorfologia::Kolokwium 2::80-20`.

### Jak sprawdzać kompletność po przeróbce
`nowa/linecheck.py 06 07 …` porównuje każdą linię starej notatki (`src_n0X.txt`) z nową wersją i wypisuje linie, których słowa w >20% nie występują w nowej. Zostają zwykle tylko nagłówki i parafrazy – resztę trzeba przejrzeć ręcznie. Tak znaleziono np. brakujące „E7 → uwolnienie E2F → faza S”.

### Wygląd (aktualny styl)
- Stonowana paleta (zmienne CSS z `light-dark()`): tło `#f7f6f3`, tekst `#2b2d31`, akcent główny szaroniebieski `#3f5566`, akcent ciepły „cegła” `#9a6450`, zieleń `#4f7a63`. Tryb ciemny dopasowany.
- Fonty: **Atkinson Hyperlegible** (tekst – zaprojektowany pod czytelność), **Source Serif 4** (nagłówki). Tekst 17 px, interlinia ~1,65.
- Zawsze testować na telefonie (390 px): długie słowa w kartach (`hyphens:auto`), tabele w przewijanym `.tw`, żadnych elementów `white-space:nowrap` z długim tekstem.

---

## 4. Testowanie

- Playwright (Python) z podmienionymi odpowiedziami Supabase (`page.route('**/rpc/*', …)`) – testy logowania/zapisu bez prawdziwego serwera. Środowisko Claude'a często nie ma dostępu do supabase.co, za to GitHub działa.
- Strona z `file://` nie wczyta `data.json` (fetch) – testować przez `python3 -m http.server` z katalogu repo.
- Przy screenshotach po przewinięciu: `scrollIntoView({behavior:'instant'})` (strona ma płynne przewijanie).
- Po pushu odczekać ~40 s i sprawdzić produkcję (`web_fetch_vercel_url`).
- Push przez proxy: `git -c push.negotiate=true push origin main`; tagi przez proxy nie przechodzą.

---

## 5. Pomysły na rozwój huba (żeby całość była spójna i fajna)

### Najpierw porządki (przed dodaniem 2. przedmiotu)
1. **Lista przedmiotów z danych** – `subjects.json` (nazwa, ścieżka, opis, liczba pytań, tag np. „Kolokwium 2”, data zaliczenia), a hub renderuje karty z tego pliku. Dodanie przedmiotu = folder + wpis.
2. **Wspólny szablon przedmiotu** – wydzielić z `template.html` część ogólną (pasek, tryby, logowanie, motyw) do `/shared/` (CSS + JS), żeby każdy przedmiot wyglądał i działał tak samo.
3. **Klucze localStorage z przestrzenią nazw per przedmiot** – teraz quiz zapisuje `patq_*`. Dla kolejnych: `stk:<przedmiot>:…` + migracja starych kluczy; ogólne `stk-token/stk-user` (z odczytem starych `pato-*`).
4. **Jeden generator** – build wszystkich przedmiotów jednym poleceniem, ewentualnie GitHub Action, która buduje przy pushu.

### Nauka
5. **Powtórki rozłożone w czasie (SRS) w quizie** – błędne pytania wracają po 1, 3, 7 dniach; licznik „na dziś do powtórki” na stronie głównej.
6. **Tryb „próbne kolokwium”** – losowe N pytań z wybranych działów, limit czasu, wynik na koniec jak na prawdziwym zaliczeniu.
7. **Fiszki na stronie** – karty z notatek/80-20 z odwracaniem, oraz przycisk „eksportuj do Anki (.txt)” z poprawną nazwą talii.
8. **Słabe tematy** – statystyka per dział/temat („najwięcej błędów: nowotwory jajnika”) z linkiem prosto do odpowiedniego rozdziału notatki.
9. **Link z pytania do notatki** – w wyjaśnieniu quizu przycisk „przeczytaj w notatce” (kotwica do kroku `#nw07-c4-k5`).
10. **Zaznaczanie i własne notatki** – podkreślanie fragmentów i dopiski użytkownika, zapisywane na koncie.
11. **Zgłoś błąd w pytaniu** – prosty przycisk zapisujący zgłoszenie (tabela w Supabase), żeby poprawiać klucz.

### Hub / panel
12. **Pulpit postępu** na stronie głównej: postęp każdego przedmiotu (pasek), seria dni nauki, ostatnio otwierana notatka („wróć tam, gdzie skończyłeś”).
13. **Kalendarz zaliczeń** – daty kolokwiów/egzaminów z odliczaniem, plan „ile pytań dziennie, żeby zdążyć”. Z możliwością wpisania, w które dni jest czas na naukę.
14. **Globalna wyszukiwarka** po wszystkich przedmiotach (notatki + pytania).
15. **Przełącznik motywu** (jasny/ciemny/auto) i rozmiaru tekstu, zapamiętywany na koncie.

### Konto i technika
16. **Zmiana hasła** (RPC `app_change_password`) i ewentualnie usunięcie konta.
17. **Rozdzielenie postępu per przedmiot w bazie** (`app_progress` jako wiersz na przedmiot zamiast jednego dużego jsonb) – mniejsze zapisy, brak nadpisywania.
18. **PWA / offline** – manifest + service worker: hub jako „aplikacja” na telefonie, notatki dostępne bez internetu.
19. **Druk / PDF** – czysty widok do druku dla każdej notatki.
20. **Powiększanie zdjęć** (lightbox) i lepsze podpisy obrazów.
21. **Dostępność** – kontrasty sprawdzone w obu motywach, nawigacja klawiaturą w quizie (już jest: 1–8, Enter, strzałki), etykiety ARIA.
22. Opcjonalnie: **grupy/znajomi** – wspólne zestawy pytań albo tablica wyników dla grupy z roku.
