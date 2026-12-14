# -*- coding: utf-8 -*-
"""Dane fiszek: choroby (cechy + co różnicuje) i lista zdjęć. Uruchamia build_fiszki.py.
cechy – z notatek (slajdy); rozni – krótkie porównanie (część to [uzupełnienie] spoza slajdów)."""
D = {}
def d(k, nazwa, ch, cechy, rozni): D[k] = dict(n=nazwa, ch=ch, c=cechy, r=rozni)

# --- łuszczyca i rogowacenia
d('lu_kropl','Łuszczyca kropelkowata (wysiewna)','luszczyca',['drobne, liczne grudki/blaszki rozsiane po tułowiu','srebrzyste łuski','nagły wysiew'],['od łuszczycy zwykłej: wiele drobnych zmian zamiast kilku dużych blaszek'])
d('lu_zwykla','Łuszczyca zwykła (plackowata)','luszczyca',['ostro odgraniczone rumieniowe blaszki','srebrzyste łuski','typowo łokcie, kolana, skóra głowy, okolica krzyżowa','objawy: świecy stearynowej, Auspitza, Koebnera'],['od grzybicy: brak centralnego przejaśnienia','od ŁZS: suche srebrzyste łuski (nie tłuste żółte)'])
d('lu_krostkowa','Łuszczyca krostkowa dłoni i stóp','luszczyca',['jałowe krosty na rumieniowym podłożu','dłonie i stopy'],['od wyprysku potnicowego i grzybicy: krosty jałowe, na łuszczycowym rumieniu'])
d('lu_hallopeau','Acrodermatitis continua (Hallopeau)','luszczyca',['krosty na końcach palców','dystrofia/utrata paznokcia','przewlekła'],['od zanokcicy bakteryjnej: krosty jałowe, odmiana łuszczycy'])
d('lu_paz','Łuszczyca paznokci','luszczyca',['plama olejowa','naparstkowanie (dołki)','onycholiza, hiperkeratoza podpaznokciowa'],['od grzybicy paznokci: dołki i plama olejowa są typowe dla łuszczycy'])
d('lu_lzs','Łuszczycowe zapalenie stawów (ŁZS)','luszczyca',['zapalenie stawów u chorego na łuszczycę','często DIP, palce rąk','czynnik reumatoidalny ujemny (seronegatywne)'],['od RZS: obecność łuszczycy, zajęcie DIP'])
d('lu_okal','ŁZS – postać okaleczająca','luszczyca',['najrzadsza, najcięższa postać ŁZS','destrukcja stawów, skrócenie i deformacje palców'],['wśród postaci ŁZS: ciężkie deformacje (okaleczenie)'])
d('lu_rogowiec','Rogowiec dłoni i podeszew (keratoderma)','luszczyca',['pogrubienie warstwy rogowej dłoni i podeszew','symetrycznie'],['od łuszczycy dłoni: brak typowych blaszek i krost'])
d('lu_vohwinkel','Keratoderma mutilans Vohwinkela','luszczyca',['rogowiec dłoni/stóp z pasmami zwężającymi palce','możliwe samoamputacje palców'],['od zwykłego rogowca: pierścieniowe zwężenia palców'])
d('lu_pachy','Pachyonychia congenita','luszczyca',['pogrubienie i zniekształcenie paznokci od urodzenia','rogowiec dłoni/stóp'],['od grzybicy paznokci: wrodzone, wszystkie paznokcie'])
d('lu_ryb_ad','Rybia łuska zwykła (AD)','luszczyca',['drobne, białawe łuski, suchość','dziedziczenie autosomalne dominujące'],['od rybiej łuski sprzężonej z płcią: drobne jasne łuski, dziedziczenie AD'])
d('lu_ryb_x','Rybia łuska recesywna sprzężona z płcią','luszczyca',['większe, ciemne łuski','dziedziczenie recesywne sprzężone z płcią'],['od rybiej łuski AD: większe ciemne łuski i dziedziczenie sprzężone z X'])
d('lu_collodion','Collodion baby','luszczyca',['noworodek pokryty napiętą błoną „kolodium”','błona pęka i złuszcza się płatami'],['od harlequin: błona pęka, nie ma grubego pancerza'])
d('lu_harlequin','Harlequin foetus','luszczyca',['gruby „pancerz” z płytek rogowych i głębokich szczelin','ektropion, najcięższa postać rybiej łuski'],['od collodion baby: grube płyty z głębokimi szczelinami'])
d('lu_darier','Choroba Dariera','luszczyca',['brunatne, tłuste, brodawkujące grudki','okolice łojotokowe i tułów','paznokcie: ubytki w kształcie litery V'],['od ŁZS i łojotoku: grudki brodawkujące, paznokcie V'])

# --- bakteryjne
d('ba_zmw','Zapalenie mieszków włosowych','bakteryjne',['krosty okołomieszkowe z włosem w środku','powierzchowne'],['od czyraka: powierzchowne, bez głębokiego, bolesnego guza'])
d('ba_figowka','Figówka (sycosis)','bakteryjne',['krosty i guzy zapalne w zarostu (broda, szyja)','zlewają się w rozmiękające guzy'],['od grzybicy brody: ropne guzy, rozmiękanie'])
d('ba_czyrak','Czyrak','bakteryjne',['bolesny guz zapalny wokół mieszka','martwy czop ropny'],['od zapalenia mieszków: głębszy, bolesny, z czopem'])
d('ba_gromadny','Czyrak gromadny (karbunkuł)','bakteryjne',['zlewające się czyraki','kilka ujść ropy, kark'],['od czyraka: wiele sąsiadujących ognisk'])
d('ba_czyracz','Czyraczność','bakteryjne',['nawracające liczne czyraki'],['od jednego czyraka: nawrotowe, mnogie zmiany'])
d('ba_zanokcica','Zanokcica','bakteryjne',['ropne zapalenie wału paznokciowego','bolesność, obrzęk'],['od zanokcicy drożdżakowej: ostra, ropna, bolesna'])
d('ba_ssss','Zespół oparzonej skóry (SSSS)','bakteryjne',['niemowlęta, rumień i złuszczanie skóry','objaw Nikolskiego dodatni','toksyna gronkowca'],['od pęcherzycy: dzieci, powierzchowne złuszczanie'])
d('ba_roza','Róża','bakteryjne',['ostro odgraniczony, jaskrawy rumień z obrzękiem','gorączka, dreszcze','podudzie, twarz'],['od ropowicy: ostry brzeg, szybki początek (paciorkowiec)'])
d('ba_liszajec','Liszajec zakaźny','bakteryjne',['pęcherzyki → żółtomiodowe strupy','okolica ust i nosa, dzieci'],['od opryszczki: miodowe strupy'])
d('ba_niesztowica','Niesztowica (ecthyma)','bakteryjne',['wgłębne owrzodzenie pokryte strupem','zostawia bliznę'],['od liszajca: głębsze, wrzodziejące, z blizną'])

# --- kiła
d('ki_pierw','Kiła I okresu – objaw pierwotny','kila',['pojedyncze, twarde, niebolesne owrzodzenie','zwykle w miejscu wniknięcia (narządy płciowe)','towarzyszy powiększenie węzłów'],['od wrzodu miękkiego: pojedynczy, twardy, niebolesny'])
d('ki_osutka','Kiła II okresu – osutka','kila',['symetryczna osutka plamista/grudkowa','bez świądu','zmiany na dłoniach i podeszwach'],['od osutek polekowych: obejmuje dłonie/stopy, bez świądu'])
d('ki_kondyloma','Kłykciny płaskie','kila',['wilgotne, płaskie grudki w fałdach i okolicy narządów płciowych','bardzo zakaźne'],['od kłykcin kończystych: płaskie, nie brodawkują'])
d('ki_lysienie','Łysienie kiłowe','kila',['mnogie drobne ogniska łysienia','„zjedzone przez mole” wygląd'],['od łysienia plackowatego: rozsiane drobne ogniska'])
d('ki_bielactwo','Bielactwo kiłowe','kila',['plamy odbarwione na szyi','okres II'],['od bielactwa nabytego: okolica szyi, kiła II'])
d('ki_kilak','Kiła III okresu – kilaki','kila',['guzy i kilaki, rozpad z wrzodami','miękkie → wrzody drążące'],['od nowotworów i gruźlicy skóry: dodatnia serologia kiły, ustępuje po penicylinie'])
d('ki_podniebienie','Perforacja podniebienia (kiła późna)','kila',['dziura w podniebieniu','rozpad kilaków'],['od zmian urazowych i nowotworowych: dodatnia serologia kiły, kiła późna'])
d('ki_charcot','Stawy Charcota (kiła późna)','kila',['stawy neuropatyczne, destrukcja stawu','bezbolesne'],['od zapalenia stawów: destrukcja bez bólu (neuropatia)'])
d('ki_wrod','Kiła wrodzona wczesna','kila',['osutka plamisto-pęcherzowa na stopach i dłoniach','zmiany na twarzy'],['od kiły nabytej: u noworodka, dłonie i stopy'])
d('ki_blizny','Blizny Parrota (kiła wrodzona późna)','kila',['promieniste blizny wokół ust'],['od zwykłych blizn: promieniste, wokół ust, wiek dziecięcy'])
d('ki_zeby','Zęby Hutchinsona (kiła wrodzona późna)','kila',['półksiężycowate wcięcie siekaczy'],['triada Hutchinsona: zęby + rogówka + głuchota'])
d('ki_podudzia','Szablaste podudzia (kiła wrodzona późna)','kila',['wygięte przednio golenie'],['od krzywicy: pozostałe cechy kiły wrodzonej późnej'])
d('ki_rogowka','Śródmiąższowe zapalenie rogówki (kiła wrodzona)','kila',['zmętnienie rogówki','kiła wrodzona późna'],['triada Hutchinsona'])
d('ki_jarisch','Odczyn Jarischa-Herxheimera','kila',['nasilenie osutki po pierwszej dawce penicyliny','gorączka'],['reakcja na leczenie, nie alergia'])

# --- wirusowe
d('wi_opryszczka','Opryszczka wargowa (HSV)','wirusowe',['grupowe pęcherzyki na rumieniowym podłożu','okolica warg, nawroty'],['od liszajca: pęcherzyki grupowe, nawrotowe'])
d('wi_wyprysk','Wyprysk opryszczkowaty','wirusowe',['rozległe pęcherzyki HSV na zmienionej skórze (AZS)','gorączka'],['od AZS: pęcherzyki monomorficzne, szybkie nasilenie'])
d('wi_ospa','Ospa wietrzna','wirusowe',['pęcherzyki o różnym wieku (plamka, pęcherzyk, strup)','rozsiane, świąd'],['od półpaśca: uogólniona, polimorficzna'])
d('wi_polpasiec','Półpasiec','wirusowe',['grupy pęcherzyków wzdłuż dermatomu','jednostronnie','ból neuropatyczny'],['od HSV: układ dermatomalny, jednostronny'])
d('wi_odra','Odra','wirusowe',['plamisto-grudkowa wysypka zlewająca się','gorączka, nieżyt','plamki Koplika'],['od różyczki: plamki Koplika'])
d('wi_koplik','Plamki Koplika','wirusowe',['białe plamki na rumieniowym błony śluzowej policzków'],['patognomoniczne dla odry'])
d('wi_mieczak','Mięczak zakaźny','wirusowe',['perłowe grudki z centralnym zagłębieniem','dzieci, droga kontaktowa i płciowa'],['od brodawek: pępkowate zagłębienie'])
d('wi_brodawki','Brodawki zwykłe','wirusowe',['grudki naskórkowe o szorstkiej powierzchni','palce i dłonie','HPV'],['od mięczaka: szorstkie, bez zagłębienia'])
d('wi_stopy','Brodawki stóp (mozaikowe, myrmecia)','wirusowe',['bolesne zrogowaciałe grudki na podeszwie','mozaika lub głęboka myrmecia'],['od modzela: zatarty rysunek linii skóry, czarne punkciki (zakrzepłe naczynia)'])
d('wi_plaskie','Brodawki płaskie','wirusowe',['płaskie, gładkie grudki','twarz i grzbiety rąk'],['od brodawek zwykłych: płaskie, liczne'])
d('wi_klykciny','Kłykciny kończyste','wirusowe',['miękkie, brodawkujące grudki','narządy płciowe i odbyt','HPV 6 i 11'],['od kłykcin płaskich kiły: kończyste, nie wilgotne grudki'])

# --- grzybice
d('gr_glowa','Grzybica skóry głowy (drobnozarodnikowa)','grzybice',['złamane włosy przy skórze','okrągłe ogniska złuszczania','fluorescencja w lampie Wooda'],['od łysienia plackowatego: złamane włosy i łuska'])
d('gr_kerion','Kerion Celsi','grzybice',['bolesny, zapalny guz na skórze głowy','ropa i włosy wypadają'],['od ropnia: grzybica zoofilna z odczynem zapalnym'])
d('gr_broda','Grzybica brody','grzybice',['guzy zapalne w zarostu'],['od figówki: grzybicza etiologia (badanie mikologiczne)'])
d('gr_stopy','Grzybica stóp (międzypalcowa, złuszczająca)','grzybice',['maceracja i szczeliny między palcami','złuszczanie podeszwy'],['od wyprysku: jednostronna, często z paznokciami'])
d('gr_stopy_potn','Grzybica stóp potnicowa','grzybice',['pęcherzyki na sklepieniu stopy','świąd'],['od wyprysku potnicowego: dodatnie badanie mikologiczne'])
d('gr_dlonie','Grzybica dłoni','grzybice',['złuszczanie, rogowacenie dłoni','często jednostronna'],['od wyprysku: jednostronna'])
d('gr_gladka','Grzybica skóry gładkiej','grzybice',['okrągłe ognisko z wyniosłym brzegiem','centralne przejaśnienie','świąd'],['od łuszczycy: centralne przejaśnienie i brzeg'])
d('gr_pachwin','Grzybica pachwin','grzybice',['rumieniowa, ostro odgraniczona zmiana w pachwinie','świąd'],['od drożdżycy: wyniosły brzeg bez satelitów'])
d('gr_paznokci','Grzybica paznokci','grzybice',['zmętnienie, pogrubienie, żółte przebarwienie','rozpad płytki'],['od łuszczycy paznokci: dodatni posiew/KOH'])
d('gr_zanokcica','Drożdżyca wałów paznokciowych','grzybice',['obrzęk wału paznokciowego','brak skórek, wydzielina'],['od ostrej zanokcicy: przewlekła, drożdżaki'])
d('gr_kandydoza','Kandydoza jamy ustnej','grzybice',['białe, zmywalne naloty','płytki zdrapywalne'],['od leukoplakii: zmywalne naloty'])
d('gr_fald','Drożdżyca wyprzeniowa fałdów','grzybice',['rumień w fałdach','wykwity satelitarne'],['od grzybicy pachwin: satelity, brak wyniosłego brzegu'])
d('gr_pstry','Łupież pstry','grzybice',['odbarwione lub brunatne plamy na plecach','Malassezia'],['od bielactwa: drobne łuski, plamy mogą być brunatne'])

# --- alergiczne
d('al_azs','Atopowe zapalenie skóry (AZS)','alergiczne',['świąd, przewlekły nawrotowy przebieg','wywiad atopowy','typowa lokalizacja zależna od wieku (policzki → zgięcia)'],['od łojotokowego: świąd i atopia'])
d('al_azs_lich','AZS – lichenizacja','alergiczne',['pogrubiała skóra z rysunkiem','przeczosy','zgięcia (podkolana, łokcie)'],['od łuszczycy: świąd i atopia, lichenizacja'])
d('al_pokrzywka','Pokrzywka','alergiczne',['bąble (przemijające)','świąd','< 6 tyg. ostra / ≥ 6 przewlekła'],['od obrzęku naczynioruchowego: powierzchowne bąble ze świądem'])
d('al_dermografizm','Dermografizm pokrzywkowy','alergiczne',['linijne bąble po otarciu','po ok. 10 min'],['najczęstsza pokrzywka fizykalna'])
d('al_cholin','Pokrzywka cholinergiczna','alergiczne',['drobne bąble po wysiłku, cieple'],['od pokrzywki zwykłej: drobne bąble, wysiłek'])
d('al_obrzek','Obrzęk naczynioruchowy','alergiczne',['głęboki obrzęk (wargi, powieki), skóra niezmieniona','często bez świądu','postać dziedziczna: niedobór inhibitora C1, bradykinina'],['od pokrzywki: głębszy, bez bąbli'])
d('al_kontakt','Alergiczne kontaktowe zapalenie skóry','alergiczne',['wyprysk w miejscu kontaktu','typ IV, po ok. 48 h','testy płatkowe'],['od drażniącego: alergia, testy płatkowe'])
d('al_nikiel','Alergia na nikiel','alergiczne',['zmiany pod klamrą paska, uszy, zegarek','kontakt z metalem'],['od innych wyprysków: zmiana dokładnie w miejscu kontaktu z metalem (klamra, ucho, zegarek)'])
d('al_pien','Wyprysk pieniążkowaty','alergiczne',['okrągłe, wysiękowe ogniska','nogi i ręce'],['od grzybicy: brak centralnego przejaśnienia'])
d('al_potn','Wyprysk potnicowy dłoni','alergiczne',['pęcherzyki na bocznych częściach palców','świąd'],['od grzybicy dłoni: obustronny'])

# --- nowotwory
d('no_ak','Rogowacenie słoneczne','nowotwory',['szorstka, złuszczająca zmiana na skórze eksponowanej na słońce','często lepiej wyczuwalna niż widoczna','10–20% → SCC'],['od brodawki i łuszczycy: skóra przewlekle eksponowana na UV, lepiej wyczuwalna palpacyjnie'])
d('no_rog','Róg skórny','nowotwory',['stożkowaty twór rogowy'],['od brodawki: twór rogowy na podłożu rogowacenia słonecznego'])
d('no_wargi','Zapalenie czerwieni wargowej (AK warg)','nowotwory',['szorstka, złuszczająca warga dolna'],['od zwykłego rogowacenia słonecznego: warga, większe ryzyko transformacji w SCC'])
d('no_leuko','Leukoplakia','nowotwory',['białe plamy na błonach śluzowych'],['od kandydozy: białego nalotu nie można zetrzeć'])
d('no_xp','Xeroderma pigmentosum','nowotwory',['nadwrażliwość na światło od dzieciństwa','mnogie raki skóry i czerniaki'],['od zwykłej nadwrażliwości na słońce: rogowacenia i raki już w pierwszych latach życia'])
d('no_bowen','Choroba Bowena','nowotwory',['ostro odgraniczona rumieniowa plama ze strupkiem','HPV 16/18, arsen','CIS skóry'],['od łuszczycy: pojedyncza, nie schodzi'])
d('no_queyrat','Erytroplazja Queyrata','nowotwory',['aksamitna, lśniąca czerwona plama','błona śluzowa prącia'],['od Bowena: błona śluzowa (prącie, srom, odbyt), aksamitna powierzchnia, gorsze rokowanie'])
d('no_bcc_g','BCC guzkowy','nowotwory',['perełkowaty wał, teleangiektazje','łatwo krwawi','głowa i szyja'],['od znamienia: perełkowaty wał i teleangiektazje'])
d('no_bcc_w','BCC wrzodziejący','nowotwory',['owrzodzenie o poszarpanych brzegach z wałem perełkowatym','fałdy nosowo-wargowe, kąt oka'],['od SCC: wał perełkowaty, wolny wzrost'])
d('no_bcc_b','BCC barwnikowy','nowotwory',['ciemna pigmentacja','rzadko u rasy białej'],['od czerniaka: perełkowaty wał'])
d('no_bcc_t','BCC torbielowaty','nowotwory',['przezroczyste, niebieskawe guzki','powieki'],['od torbieli: niebieskawe guzki na powiece'])
d('no_nablon','Nabłoniaki mnogie powierzchowne (BCC)','nowotwory',['rumieniowe plamy ze strupami na tułowiu','powolny wzrost','u pacjentów z łuszczycą po UV/arsenie'],['od łuszczycy: nie schodzą, powolny wzrost'])
d('no_scc','SCC (rak kolczystokomórkowy)','nowotwory',['twardy, egzofityczny guzek','owrzodzenie, krwawienie','szybki wzrost'],['od BCC: twardy, szybszy wzrost, możliwe przerzuty, brak perełkowatego wału'])
d('no_scc_w','SCC wargi dolnej','nowotwory',['owrzodzenie lub twardy naciek wargi dolnej','palacze, mężczyźni'],['od SCC skóry gładkiej: lokalizacja wargi dolnej – gorsze rokowanie, przerzuty do węzłów'])
d('no_scc_j','SCC języka','nowotwory',['niegojące się owrzodzenie języka'],['od aft/urazu: niegojące się owrzodzenie, możliwe na tle leukoplakii'])
d('no_rogowiak','Rogowiak kolczystokomórkowy','nowotwory',['szybko rosnący guz z centralnym zagłębieniem z masami rogowymi','samoistna regresja po miesiącach'],['od SCC: kopulasty, centralny rogowy czop'])
d('no_czerniak','Czerniak','nowotwory',['asymetria, nieregularny brzeg, wielobarwność','objaw brzydkiego kaczątka','rośnie'],['od znamienia: ABCDE'])
d('no_mf','Ziarniniak grzybiasty – okres wstępny','nowotwory',['czerwonofioletowe plamy z wyraźnymi brzegami','świąd','tułów i pośladki'],['od łuszczycy/wyprysku: plamy, świąd'])
d('no_mf_twarz','Ziarniniak grzybiasty – facies leonina','nowotwory',['guzy skóry twarzy, pogrubienie rysów'],['zaawansowane stadium'])
d('no_mf_guz','Ziarniniak grzybiasty – okres guzowaty','nowotwory',['guzy czerwonobrązowe, sączące','możliwa choroba układowa'],['od nacieków: guzy w ziarniniaku'])
d('no_sezary','Zespół Sézary’ego','nowotwory',['erytrodermia','świąd','łysienie, hiperkeratoza dłoni i podeszew'],['od ziarniniaka grzybiastego: erytrodermia z leukemią'])

# --- semiotyka i inne choroby (z wykładu semiotyki)
d('se_vitiligo','Vitiligo (bielactwo nabyte)','semiotyka',['depigmentacja – odbarwione, mleczne plamy','symetryczne'],['od łupieżu pstrego: brak łuski'])
d('se_brodawki','Brodawki zwykłe','semiotyka',['grudki naskórkowe'],['od mięczaka: szorstka powierzchnia bez zagłębienia'])
d('se_facies','Facies leontina','semiotyka',['zlewne guzy twarzy, pogrubienie rysów'],['od zwykłych guzów: dotyczy twarzy, pogrubienie rysów (np. ziarniniak grzybiasty)'])
d('se_pemfigoid','Pemfigoid pęcherzowy','semiotyka',['dobrze napięte pęcherze','drobne nadżerki','starsi chorzy'],['od pęcherzycy: napięte pęcherze, Nikolski ujemny'])
d('se_pemfigus','Pęcherzyca zwykła','semiotyka',['wiotkie pęcherze, rozległe nadżerki','objaw Nikolskiego dodatni'],['od pemfigoidu: wiotkie, Nikolski +'])
d('se_trądzik','Trądzik pospolity','semiotyka',['zaskórniki, grudki i krosty'],['od zapalenia mieszków włosowych: zaskórniki, dojrzały nastolatek'])
d('se_wyprysk','Wyprysk dłoni','semiotyka',['pęknięcia, pęcherzyki'],['od grzybicy dłoni: obustronny'])
d('se_zylny','Owrzodzenie żylne','semiotyka',['owrzodzenie podudzia','przewlekła niewydolność żylna'],['od tętniczego: obrzęk i przebarwienia'])
d('se_erytroderm','Erytrodermia','semiotyka',['rumień i złuszczanie > 90% skóry'],['od zwykłego rumienia: obejmuje prawie całą skórę (np. chłoniak T, łuszczyca, AZS)'])
d('se_sarkoidoza','Sarkoidoza','semiotyka',['blaszki obrączkowate','kark'],['od grzybicy: obrączkowata, bez łuski'])
d('se_rumien','Rumień wielopostaciowy','semiotyka',['zmiany tarczowate (target)','kończyny'],['od pokrzywki: tarczowate, utrzymują się'])
d('se_lichenif','Lichenifikacja','semiotyka',['pogrubienie skóry','rysunek'],['od zwykłego zaczerwienienia: pogrubienie z wyraźnym rysunkiem skóry po przewlekłym drapaniu'])

# --- zdjęcia: (wykład, idx, klucz choroby, opcjonalny dopisek)
IMG = [
('luszczyca',0,'lu_kropl'),('semiotyka',812,'lu_kropl'),('luszczyca',1,'lu_zwykla'),('luszczyca',2,'lu_zwykla'),
('luszczyca',10,'lu_krostkowa'),('semiotyka',1076,'lu_krostkowa'),('luszczyca',9,'lu_hallopeau'),('luszczyca',11,'lu_paz'),('luszczyca',19,'lu_paz'),
('luszczyca',12,'lu_lzs'),('luszczyca',21,'lu_okal'),('luszczyca',33,'lu_rogowiec'),('luszczyca',34,'lu_rogowiec'),
('luszczyca',35,'lu_vohwinkel'),('luszczyca',36,'lu_pachy'),('luszczyca',37,'lu_ryb_ad'),('luszczyca',38,'lu_ryb_x'),
('luszczyca',39,'lu_collodion'),('luszczyca',40,'lu_harlequin'),('luszczyca',43,'lu_darier'),('luszczyca',44,'lu_darier'),('luszczyca',46,'lu_darier'),
('bakteryjne',4,'ba_zmw'),('bakteryjne',6,'ba_figowka'),('semiotyka',888,'ba_figowka'),('bakteryjne',8,'ba_czyrak'),('bakteryjne',9,'ba_czyrak'),
('bakteryjne',18,'ba_gromadny'),('bakteryjne',22,'ba_czyracz'),('bakteryjne',24,'ba_zanokcica'),('bakteryjne',35,'ba_ssss'),('bakteryjne',36,'ba_ssss'),
('bakteryjne',39,'ba_roza'),('bakteryjne',40,'ba_roza'),('bakteryjne',45,'ba_liszajec'),('bakteryjne',47,'ba_liszajec'),('semiotyka',1028,'ba_liszajec'),
('bakteryjne',55,'ba_niesztowica'),('bakteryjne',57,'ba_niesztowica'),('semiotyka',1219,'ba_niesztowica'),
('kila',156,'ki_pierw'),('kila',167,'ki_pierw'),('kila',177,'ki_pierw'),('kila',178,'ki_pierw'),('kila',179,'ki_pierw'),
('kila',190,'ki_osutka'),('kila',192,'ki_osutka'),('kila',193,'ki_osutka'),('kila',194,'ki_osutka'),('kila',204,'ki_osutka'),
('kila',199,'ki_kondyloma'),('kila',200,'ki_kondyloma'),('kila',202,'ki_lysienie'),('kila',203,'ki_lysienie'),('kila',201,'ki_bielactwo'),
('kila',248,'ki_kilak'),('kila',249,'ki_kilak'),('kila',252,'ki_podniebienie'),('kila',253,'ki_charcot'),('kila',343,'ki_wrod'),('kila',344,'ki_wrod'),
('kila',345,'ki_blizny'),('kila',350,'ki_podudzia'),('kila',351,'ki_rogowka'),('kila',352,'ki_zeby'),('kila',374,'ki_jarisch'),
('wirusowe',0,'wi_opryszczka'),('wirusowe',5,'wi_opryszczka'),('wirusowe',6,'wi_opryszczka'),('wirusowe',12,'wi_wyprysk'),
('wirusowe',1,'wi_ospa'),('wirusowe',15,'wi_ospa'),('wirusowe',16,'wi_ospa'),('wirusowe',18,'wi_polpasiec'),('wirusowe',19,'wi_polpasiec'),('wirusowe',2,'wi_polpasiec'),
('wirusowe',21,'wi_odra'),('wirusowe',23,'wi_odra'),('wirusowe',24,'wi_koplik'),('wirusowe',26,'wi_mieczak'),('wirusowe',27,'wi_mieczak'),('wirusowe',29,'wi_mieczak'),
('wirusowe',32,'wi_brodawki'),('wirusowe',33,'wi_brodawki'),('wirusowe',34,'wi_stopy'),('wirusowe',36,'wi_stopy'),('wirusowe',39,'wi_plaskie'),
('wirusowe',40,'wi_klykciny'),('wirusowe',41,'wi_klykciny'),('wirusowe',42,'wi_klykciny'),
('grzybice',31,'gr_glowa'),('grzybice',49,'gr_kerion'),('grzybice',64,'gr_broda'),('grzybice',71,'gr_stopy'),('grzybice',72,'gr_stopy'),('grzybice',73,'gr_stopy_potn'),
('grzybice',83,'gr_dlonie'),('grzybice',84,'gr_dlonie'),('grzybice',95,'gr_gladka'),('grzybice',96,'gr_gladka'),('grzybice',99,'gr_gladka'),
('grzybice',113,'gr_pachwin'),('grzybice',139,'gr_paznokci'),('grzybice',142,'gr_paznokci'),('grzybice',164,'gr_paznokci'),
('grzybice',186,'gr_zanokcica'),('grzybice',214,'gr_kandydoza'),('grzybice',217,'gr_kandydoza'),('grzybice',235,'gr_fald'),('grzybice',246,'gr_pstry'),('grzybice',247,'gr_pstry'),
('alergiczne',21,'al_azs'),('alergiczne',35,'al_azs'),('alergiczne',39,'al_azs'),('alergiczne',41,'al_azs'),('alergiczne',45,'al_azs_lich'),('alergiczne',47,'al_azs_lich'),
('alergiczne',49,'al_pokrzywka'),('alergiczne',50,'al_pokrzywka'),('alergiczne',54,'al_dermografizm'),('alergiczne',55,'al_cholin'),('alergiczne',56,'al_obrzek'),
('alergiczne',57,'al_kontakt'),('alergiczne',63,'al_kontakt'),('alergiczne',65,'al_kontakt'),('alergiczne',60,'al_nikiel'),('alergiczne',61,'al_nikiel'),
('alergiczne',66,'al_pien'),('alergiczne',67,'al_potn'),
('nowotwory_bl',6,'no_ak'),('nowotwory_bl',12,'no_ak'),('nowotwory_bl',17,'no_rog'),('nowotwory_bl',18,'no_wargi'),('nowotwory_bl',24,'no_leuko'),('nowotwory_bl',30,'no_xp'),
('nowotwory_bl',60,'no_bowen'),('nowotwory_bl',61,'no_queyrat'),('nowotwory_bl',33,'no_bcc_g'),('nowotwory_bl',51,'no_bcc_g'),('nowotwory_bl',34,'no_bcc_w'),
('nowotwory_bl',36,'no_bcc_b'),('nowotwory_bl',42,'no_bcc_t'),('nowotwory_bl',44,'no_nablon'),('nowotwory_bl',66,'no_scc'),('nowotwory_bl',68,'no_scc'),
('nowotwory_bl',65,'no_scc_w'),('nowotwory_bl',71,'no_scc_j'),('nowotwory_bl',76,'no_rogowiak'),('nowotwory_bl',77,'no_rogowiak'),
('nowotwory_bl',79,'no_czerniak'),('nowotwory_bl',81,'no_czerniak'),('nowotwory_bl',88,'no_mf'),('nowotwory_bl',89,'no_mf'),('nowotwory_bl',92,'no_mf_twarz'),('nowotwory_bl',93,'no_mf_guz'),
('nowotwory_bl',95,'no_sezary'),('nowotwory_bl',96,'no_sezary'),
('semiotyka',670,'se_vitiligo'),('semiotyka',827,'se_brodawki'),('semiotyka',879,'se_facies'),('semiotyka',1040,'se_pemfigoid'),('semiotyka',1242,'se_pemfigus'),
('semiotyka',1071,'se_trądzik'),('semiotyka',1300,'se_wyprysk'),('semiotyka',1393,'se_zylny'),('semiotyka',1634,'se_erytroderm'),('semiotyka',1737,'se_sarkoidoza'),
('semiotyka',1748,'se_rumien'),('semiotyka',1583,'se_lichenif'),
]
