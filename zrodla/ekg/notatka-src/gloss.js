/* --- słowniczek skrótów --- */
// [skrót, rozwinięcie, wyjaśnienie po ludzku, kategoria, tokeny do podpowiedzi (domyślnie sam skrót)]
const GLOSS = [
  // Krzywa i odprowadzenia
  ['EKG / ECG', 'elektrokardiogram (pol. EKG, ang. ECG)', 'Zapis prądu elektrycznego serca z powierzchni ciała.', 'k', ['EKG', 'ECG']],
  ['P', 'załamek P', 'Pobudzenie (depolaryzacja) przedsionków.', 'k', []],
  ['QRS', 'zespół QRS', 'Pobudzenie komór. Q = pierwsze wychylenie w dół, R = w górę, S = w dół po R. Norma < 0,12 s.', 'k'],
  ['T', 'załamek T', 'Powrót komór do spoczynku (repolaryzacja).', 'k', []],
  ['U', 'fala (załamek) U', 'Mała górka po T. Duża przy niskim potasie.', 'k', []],
  ['PQ / PR', 'odstęp PQ (w literaturze ang. PR)', 'Od początku P do początku QRS: czas przejścia impulsu z przedsionków do komór. Norma 0,12–0,20 s.', 'k', ['PQ', 'PR']],
  ['ST', 'odcinek ST', 'Od końca QRS do początku T. Normalnie na linii; uniesiony lub obniżony = szukaj niedokrwienia.', 'k'],
  ['ST-T', 'odcinek ST i załamek T razem', 'Cała repolaryzacja komór. „Zmiany ST-T” = zmiany ST i/lub T.', 'k'],
  ['J', 'punkt J (ang. junction, połączenie)', 'Miejsce, gdzie kończy się QRS i zaczyna ST. Tu mierzysz uniesienie/obniżenie ST.', 'k', []],
  ['QT', 'odstęp QT', 'Od początku QRS do końca T: cała praca elektryczna komór (pobudzenie + powrót).', 'k'],
  ['QTc', 'skorygowany odstęp QT (ang. corrected)', 'QT przeliczony na częstość 60/min, żeby dało się porównywać. Wzór Bazetta: QT / √RR. Za długi: > 450 ms (M), > 460 ms (K).', 'k'],
  ['QU', 'odstęp QU', 'Od początku QRS do końca fali U. W hipokaliemii mylony z długim QT.', 'k'],
  ['RR', 'odstęp RR', 'Odległość między kolejnymi R. Z niej liczysz częstość i oceniasz miarowość.', 'k'],
  ['PP', 'odstęp PP (albo: prawy przedsionek)', 'Odległość między kolejnymi P (rytm przedsionków). W tabeli o załamku P „PP” znaczy prawy przedsionek.', 'k'],
  ['RP', 'odstęp RP', 'Od R do następnego P (wstecznego). Krótki (< 70 ms) w AVNRT, dłuższy w AVRT.', 'k'],
  ['TP', 'odcinek TP', 'Od końca T do następnego P: linia odniesienia (izoelektryczna), od której mierzysz ST.', 'k'],
  ['QS', 'zespół QS', 'QRS złożony tylko z wychylenia w dół (brak R). W V1–V3 może oznaczać przebyty zawał przedni.', 'k'],
  ['qR, rS, rSR′…', 'zapis kształtu zespołu QRS', 'Wielka litera = duże wychylenie, mała = małe; prim (′) = drugi taki sam załamek. Np. rSR′ w V1 = „uszy królika” w RBBB.', 'k', ['qR', 'rS', 'rSR', 'rsR', 'RSR', 'rSr']],
  ['I, II, III', 'odprowadzenia kończynowe dwubiegunowe (Einthovena)', 'Różnica napięć: I = LA − RA, II = LL − RA, III = LL − LA. Patrzą na serce z płaszczyzny czołowej.', 'k', []],
  ['aVR, aVL, aVF', 'odprowadzenia kończynowe wzmocnione (ang. augmented Voltage Right / Left / Foot)', 'Jednobiegunowe odprowadzenia z prawej ręki, lewej ręki i lewej nogi. aVF patrzy od dołu, aVL z lewej-góry, aVR z prawej-góry (zwykle wszystko ujemne).', 'k', ['aVR', 'aVL', 'aVF']],
  ['V1–V6', 'odprowadzenia przedsercowe (V od ang. voltage)', 'Elektrody na klatce piersiowej, patrzą w płaszczyźnie poziomej: V1–V2 przegroda, V3–V4 przednia ściana, V5–V6 boczna.', 'k', ['V1', 'V2', 'V3', 'V4', 'V5', 'V6', 'SV1', 'SV3', 'RV5', 'RaVL']],
  ['V3R, V4R', 'odprowadzenia prawokomorowe (R = right)', 'V3 i V4 przyklejone lustrzanie po prawej stronie klatki. Uniesienie ST w V4R = zawał prawej komory.', 'k', ['V3R', 'V4R']],
  ['V7–V9', 'odprowadzenia tylne', 'Elektrody na plecach pod lewą łopatką. Uniesienie ST tutaj = zawał ściany tylnej.', 'k', ['V7', 'V8', 'V9']],
  ['RA, LA, LL', 'elektrody kończynowe (ang. right arm, left arm, left leg)', 'Prawa ręka, lewa ręka, lewa noga. Prawa noga to uziemienie.', 'k', ['RA', 'LA', 'LL']],
  // Anatomia
  ['SA', 'węzeł zatokowo-przedsionkowy (lat. nodus sinuatrialis)', 'Naturalny rozrusznik serca w prawym przedsionku. Normalnie 60–100/min.', 'a'],
  ['AV', 'węzeł przedsionkowo-komorowy (łac./ang. atrioventricular)', 'Jedyna normalna „bramka” z przedsionków do komór. Celowo opóźnia impuls (stąd odstęp PQ).', 'a'],
  ['PP / LP', 'prawy / lewy przedsionek', 'Powiększenie PP = wysokie, szpiczaste P (P pulmonale); powiększenie LP = szerokie, dwugarbne P (P mitrale).', 'a', ['LP']],
  ['PK / LK', 'prawa / lewa komora', 'Przerost LK = LVH, przerost PK = RVH.', 'a', ['PK', 'LK']],
  ['RCA', 'prawa tętnica wieńcowa (ang. right coronary artery)', 'Zaopatruje zwykle ścianę dolną, prawą komorę i węzły SA/AV. Zamknięta → zawał dolny (II, III, aVF), często bradykardia/bloki.', 'a'],
  ['LCA', 'lewa tętnica wieńcowa (ang. left coronary artery)', 'Pień, który dzieli się na LAD i Cx.', 'a'],
  ['LAD', 'gałąź przednia zstępująca lewej tętnicy wieńcowej (ang. left anterior descending)', 'Zaopatruje przednią ścianę i przegrodę. Zamknięta → zawał przedni (V1–V4). Uwaga: ten sam skrót bywa używany na „left axis deviation”, ale w tej notatce to tętnica.', 'a'],
  ['Cx', 'gałąź okalająca lewej tętnicy wieńcowej (ang. circumflex)', 'Zaopatruje ścianę boczną (i czasem tylną). Zamknięta → zawał boczny (I, aVL, V5–V6) lub tylny.', 'a'],
  ['D1', 'pierwsza gałąź diagonalna (od LAD)', 'Odchodzi od LAD na ścianę boczną-wysoką. Zamknięta → zmiany w I i aVL.', 'a'],
  ['His-Purkinje', 'pęczek Hisa i włókna Purkinjego', 'Szybka „autostrada” przewodzenia w komorach. Dlatego zdrowy QRS jest wąski.', 'a', ['His-Purkinje']],
  // Fizjologia
  ['K⁺, Na⁺, Ca²⁺, Mg²⁺', 'potas, sód, wapń, magnez', 'Jony, których przepływ przez kanały tworzy potencjał czynnościowy, a więc i krzywą EKG.', 'f', []],
  ['I_Na', 'szybki prąd sodowy', 'Gwałtowny napływ Na⁺ do komórki = faza 0 = zespół QRS.', 'f', []],
  ['I_Ca,L', 'prąd wapniowy typu L (ang. long-lasting)', 'Napływ Ca²⁺ podtrzymuje fazę plateau (faza 2) = odcinek ST. W węzłach SA/AV to on robi pobudzenie.', 'f', []],
  ['I_to', 'przejściowy prąd potasowy na zewnątrz (ang. transient outward)', 'Krótki wypływ K⁺ na początku repolaryzacji (faza 1), mocny w nasierdziu PK → punkt J, zespół Brugadów.', 'f', ['I_to']],
  ['I_Kr, I_Ks', 'opóźnione prostownicze prądy potasowe (ang. rapid / slow)', 'Wypływ K⁺ w fazie 3 = załamek T. Leki blokujące I_Kr wydłużają QT.', 'f', ['I_Kr', 'I_Ks']],
  ['I_K1', 'prąd potasowy prostowniczy do wewnątrz (ang. inward rectifier)', 'Trzyma spoczynkowy potencjał ok. −90 mV (faza 4). Zależy od stężenia K⁺ we krwi.', 'f', ['I_K1']],
  ['I_f', 'prąd „funny” (dosł. „dziwny”)', 'Wolny napływ Na⁺ przez kanały HCN w komórkach rozrusznikowych: samoistna depolaryzacja = automatyzm węzła SA.', 'f', []],
  ['I_K,ACh', 'prąd potasowy aktywowany acetylocholiną', 'Nerw błędny (ACh) otwiera ten kanał → węzeł SA zwalnia.', 'f', []],
  ['HCN', 'kanały aktywowane hiperpolaryzacją, bramkowane cyklicznymi nukleotydami (ang. hyperpolarization-activated cyclic nucleotide-gated)', 'Kanały, przez które płynie prąd I_f w komórkach rozrusznikowych.', 'f'],
  ['ACh', 'acetylocholina', 'Przekaźnik nerwu błędnego. Zwalnia rytm i przewodzenie w węźle AV.', 'f'],
  ['M2', 'receptor muskarynowy typu 2', 'Receptor dla acetylocholiny w sercu.', 'f', []],
  ['mV', 'miliwolt', 'Jednostka napięcia. W EKG 10 mm (2 duże kratki w pionie) = 1 mV.', 'f'],
  // Rytmy i arytmie
  ['AF', 'migotanie przedsionków (ang. atrial fibrillation)', 'Przedsionki pobudzają się chaotycznie: brak P, linia „drży”, QRS całkowicie niemiarowe.', 'r'],
  ['AFL', 'trzepotanie przedsionków (ang. atrial flutter)', 'Jedna duża „pętla” w prawym przedsionku ok. 300/min: równe „zęby piły” (fale F), zwykle co druga przechodzi (ok. 150/min).', 'r'],
  ['SVT', 'częstoskurcz nadkomorowy (ang. supraventricular tachycardia)', 'Szybki rytm z „góry” serca (przedsionki/węzeł AV), zwykle wąskie QRS. Najczęściej AVNRT albo AVRT.', 'r'],
  ['AVNRT', 'nawrotny częstoskurcz węzłowy (ang. AV nodal reentrant tachycardia)', 'Impuls krąży w pętli wewnątrz węzła AV (drogą szybką i wolną). P schowane w QRS albo tuż za nim.', 'r'],
  ['AVRT', 'nawrotny częstoskurcz przedsionkowo-komorowy (ang. AV reentrant tachycardia)', 'Pętla przez węzeł AV i dodatkową drogę (jak w WPW). P wyraźnie za QRS (RP > 70 ms).', 'r'],
  ['WPW', 'zespół Wolffa-Parkinsona-White’a', 'Dodatkowa droga (pęczek Kenta) omija węzeł AV: krótkie PQ, fala delta, szeroki QRS + napady częstoskurczu.', 'r'],
  ['LGL', 'zespół Lowna-Ganonga-Levine’a', 'Krótkie PQ bez fali delta (szybkie przejście przez węzeł AV), QRS wąski.', 'r'],
  ['VT', 'częstoskurcz komorowy (ang. ventricular tachycardia)', 'Szybki rytm z komór: szerokie QRS, zwykle miarowo. Stan zagrożenia życia.', 'r'],
  ['VF', 'migotanie komór (ang. ventricular fibrillation)', 'Chaos w komorach, serce nie pompuje = zatrzymanie krążenia. Tylko defibrylacja.', 'r'],
  ['TdP', 'torsade de pointes (fr. „skręcanie się szczytów”)', 'Wielokształtny VT, w którym QRS „skręcają się” wokół linii jak wstążka. Tło: długi QT. Leczenie: magnez.', 'r'],
  ['CHA₂DS₂-VA', 'skala ryzyka udaru w AF', 'Punkty za: niewydolność serca, nadciśnienie, wiek ≥ 75 (2 pkt), cukrzycę, udar/TIA (2 pkt), choroby naczyń, wiek 65–74. Decyduje o antykoagulacji.', 'r', ['CHA₂DS₂-VA']],
  ['NZK', 'nagłe zatrzymanie krążenia', 'Serce przestaje skutecznie pompować (VF, VT bez tętna, asystolia, PEA). Resuscytacja według algorytmu.', 'r'],
  ['β-bloker', 'lek blokujący receptory β-adrenergiczne', 'Zwalnia rytm i przewodzenie w węźle AV. Używany m.in. do kontroli częstości w AF.', 'r', []],
  // Bloki i przewodzenie
  ['I°, II°, III°', 'stopnie bloku AV', 'I° = wszystkie P przechodzą, ale wolno (PQ > 0,20 s); II° = część P nie przechodzi; III° = żadne nie przechodzi (przedsionki i komory biją niezależnie).', 'b', []],
  ['BBB', 'blok odnogi pęczka Hisa (ang. bundle branch block)', 'Jedna odnoga nie przewodzi, więc ta komora pobudza się „okrężną drogą” przez mięsień: QRS ≥ 0,12 s.', 'b'],
  ['RBBB', 'blok prawej odnogi pęczka Hisa (ang. right bundle branch block)', 'rSR′ („uszy królika”) w V1, szerokie S w I i V6.', 'b'],
  ['LBBB', 'blok lewej odnogi pęczka Hisa (ang. left bundle branch block)', 'Szerokie, ujemne QS/rS w V1, szerokie „zębate” R w I, aVL, V6, ST-T przeciwne do QRS.', 'b'],
  ['LAFB', 'blok przedniej wiązki lewej odnogi (ang. left anterior fascicular block)', 'Hemiblok przedni: oś w lewo (< −45°), qR w aVL, rS w II, III, aVF; QRS wąski.', 'b'],
  ['LPFB', 'blok tylnej wiązki lewej odnogi (ang. left posterior fascicular block)', 'Hemiblok tylny: oś w prawo (> +90°), rS w I, qR w III; najpierw wyklucz przerost PK.', 'b'],
  // Przerosty
  ['LVH', 'przerost lewej komory (ang. left ventricular hypertrophy)', 'Gruba lewa komora = wyższe napięcia: Sokolow-Lyon SV1 + RV5/V6 ≥ 35 mm, Cornell, często „przeciążeniowe” ST-T.', 'p'],
  ['RVH', 'przerost prawej komory (ang. right ventricular hypertrophy)', 'Wysokie R w V1 (R ≥ S), oś w prawo, głębokie S w V5–V6.', 'p'],
  ['Sokolow-Lyon', 'wskaźnik Sokolowa-Lyona', 'SV1 + RV5 (lub RV6) ≥ 35 mm = LVH. SV1 = głębokość S w V1, RV5 = wysokość R w V5.', 'p', ['Sokolow-Lyon', 'Sokolowa-Lyona']],
  ['Cornell', 'kryterium Cornell', 'RaVL + SV3 > 28 mm (mężczyźni) / > 20 mm (kobiety) = LVH. RaVL = wysokość R w aVL.', 'p', []],
  ['Romhilt-Estes', 'skala Romhilta-Estesa', 'Punkty za: napięcie, ST-T, powiększenie LP, oś w lewo, czas QRS i czas do szczytu R. ≥ 5 pkt = LVH.', 'p', ['Romhilta-Estesa']],
  ['HCM', 'kardiomiopatia przerostowa (ang. hypertrophic cardiomyopathy)', 'Genetycznie pogrubiony mięsień lewej komory; ryzyko nagłej śmierci.', 'p'],
  ['POChP', 'przewlekła obturacyjna choroba płuc', 'Zwykle u palaczy. Obciąża prawe serce → przerost PK, P pulmonale, oś w prawo, niskie napięcia.', 'p'],
  // Zawał
  ['OZW / ACS', 'ostry zespół wieńcowy (ang. acute coronary syndrome)', 'Nagłe niedokrwienie z pękniętej blaszki/zakrzepu: STEMI, NSTEMI albo niestabilna dławica.', 'z', ['OZW', 'ACS']],
  ['STEMI', 'zawał z uniesieniem ST (ang. ST-elevation myocardial infarction)', 'Tętnica zamknięta całkiem, martwica całej grubości ściany. Uniesienie ST w ≥ 2 sąsiednich odprowadzeniach. Wymaga natychmiastowej PCI.', 'z'],
  ['NSTEMI', 'zawał bez uniesienia ST (ang. non-ST-elevation myocardial infarction)', 'Niedokrwienie głównie pod wsierdziem: obniżenie ST / odwrócone T i podwyższona troponina.', 'z'],
  ['NSTE-ACS', 'OZW bez uniesienia ST', 'Wspólna nazwa na NSTEMI i niestabilną dławicę (różnią się troponiną).', 'z', ['NSTE-ACS', 'NSTE']],
  ['UDMI', 'uniwersalna definicja zawału serca (ang. universal definition of myocardial infarction)', 'Wspólne kryteria zawału ESC/ACC/AHA; w notatce czwarta wersja (2018).', 'z'],
  ['Wellens', 'zespół Wellensa', 'Głęboko odwrócone lub dwufazowe T w V2–V3 bez bólu = ciasne zwężenie LAD, grozi zawałem.', 'z', []],
  ['Sgarbossa', 'kryteria Sgarbossy', 'Jak rozpoznać zawał mimo LBBB: ST w tę samą stronę co QRS (zgodne) albo bardzo przeciwne.', 'z', []],
  // Stymulacja i ICD
  ['ICD', 'wszczepialny kardiowerter-defibrylator (ang. implantable cardioverter-defibrillator)', 'Urządzenie, które wykrywa VT/VF i przerywa je szybką stymulacją (ATP) albo wyładowaniem.', 's'],
  ['S-ICD', 'podskórny ICD (ang. subcutaneous)', 'ICD z elektrodą pod skórą, nie w sercu. Defibryluje, ale nie stymuluje na stałe.', 's', ['S-ICD']],
  ['CRT', 'terapia resynchronizująca (ang. cardiac resynchronization therapy)', 'Stymulator z dodatkową elektrodą do lewej komory, żeby obie komory kurczyły się razem (np. LBBB + słabe serce).', 's'],
  ['ATP', 'stymulacja antyarytmiczna (ang. anti-tachycardia pacing)', 'Seria szybkich impulsów z ICD, która „przerywa” VT bez bolesnego wyładowania. Nie mylić z adenozynotrójfosforanem.', 's'],
  ['NBG', 'kod stymulatorów NASPE/BPEG (ang. NBG code)', 'Litery opisują: 1. gdzie stymuluje, 2. gdzie wyczuwa, 3. jak reaguje (A = przedsionek, V = komora, D = oba, I = hamuje, T = wyzwala, O = nic), 4. R = dostosowuje częstość.', 's'],
  ['AAI', 'stymulacja przedsionkowa z hamowaniem', 'Stymuluje i wyczuwa przedsionek; własne P hamuje impuls. Dla chorego węzła SA przy sprawnym AV.', 's'],
  ['VVI', 'stymulacja komorowa z hamowaniem', 'Stymuluje i wyczuwa komorę; własne QRS hamuje impuls. Prosty tryb, np. w utrwalonym AF z bradykardią.', 's'],
  ['DDD', 'stymulacja dwujamowa', 'Stymuluje i wyczuwa przedsionek i komorę, zachowuje kolejność przedsionki → komory. Najbardziej fizjologiczna.', 's'],
  ['VOO / DOO', 'stymulacja asynchroniczna', 'Stymuluje ze stałą częstością, nic nie wyczuwa (np. po przyłożeniu magnesu).', 's', ['VOO', 'DOO']],
  ['MAS', 'zespół Morgagniego-Adamsa-Stokesa', 'Nagła utrata przytomności z powodu bardzo wolnego rytmu lub pauzy (np. blok III°).', 's', ['Morgagniego-Adamsa-Stokesa']],
  // Kliniczne / inne
  ['EF', 'frakcja wyrzutowa (ang. ejection fraction)', 'Jaki procent krwi lewa komora wyrzuca przy skurczu. Norma ≥ 50%; ≤ 35% = bardzo słabe serce.', 'i'],
  ['HFrEF', 'niewydolność serca z obniżoną frakcją wyrzutową (ang. heart failure with reduced EF)', 'Słabo kurcząca się lewa komora (EF ≤ 40%).', 'i'],
  ['NYHA', 'klasyfikacja nowojorska (ang. New York Heart Association)', 'Ile objawów daje niewydolność serca: I = brak, II = przy zwykłym wysiłku, III = przy małym, IV = w spoczynku.', 'i'],
  ['LQTS', 'zespół długiego QT (ang. long QT syndrome)', 'Wrodzona choroba kanałów jonowych: długi QT, ryzyko TdP i nagłej śmierci.', 'i'],
  ['ESC', 'Europejskie Towarzystwo Kardiologiczne (ang. European Society of Cardiology)', 'Wydaje wytyczne, na których opiera się ta notatka.', 'i'],
  ['PCI', 'przezskórna interwencja wieńcowa (ang. percutaneous coronary intervention)', 'Udrożnienie tętnicy cewnikiem (balon + stent). W STEMI jak najszybciej.', 'i'],
  ['PTHrP', 'białko podobne do parathormonu (ang. PTH-related peptide)', 'Wydzielane przez niektóre nowotwory, podnosi wapń (hiperkalcemia).', 'i'],
  ['IA, IC, III (leki)', 'klasy leków antyarytmicznych wg Vaughana Williamsa', 'I = blokery sodu (IA wydłużają QT, IC poszerzają QRS), II = β-blokery, III = blokery potasu (wydłużają QT, np. amiodaron), IV = blokery wapnia.', 'i', ['IA', 'IC']],
  // Jednostki
  ['ms / s', 'milisekunda / sekunda', '1 mała kratka (1 mm) = 0,04 s = 40 ms przy przesuwie 25 mm/s.', 'j', []],
  ['mm/s', 'milimetry na sekundę', 'Przesuw papieru. Standard 25 mm/s (czasem 50 mm/s – wtedy wszystko wydaje się 2× szersze).', 'j', ['mm/s']],
  ['mm/mV', 'milimetry na miliwolt (cecha)', 'Wzmocnienie: standard 10 mm/mV. Przy 5 mm/mV załamki są o połowę niższe niż naprawdę.', 'j', ['mm/mV']],
  ['/min', 'na minutę', 'Częstość rytmu (uderzenia na minutę, ang. bpm).', 'j', []],
  ['mmol/l', 'milimole na litr', 'Stężenie jonów we krwi, np. potas norma 3,5–5,0 mmol/l.', 'j', []],
  ['VES / PVC', 'pobudzenie przedwczesne komorowe (ang. premature ventricular contraction)', 'Dodatkowe uderzenie z komory, za wcześnie: szerokie, dziwne QRS bez P; potem pauza wyrównawcza.', 'r', ['VES', 'PVC']],
  ['SVES / PAC', 'pobudzenie przedwczesne nadkomorowe (ang. premature atrial contraction)', 'Za wcześnie z przedsionka: przedwczesny P′, QRS zwykle wąskie; pauza niepełna.', 'r', ['SVES', 'PAC']],
  ['VAT', 'czas zwrotu wewnętrznego (ang. ventricular activation time)', 'Od początku QRS do szczytu R w V5–V6. Dłuższy przy LVH (> 50 ms) i LBBB (> 60 ms).', 'k', []],
  ['IVCD', 'nieswoiste zaburzenie przewodzenia śródkomorowego (ang. intraventricular conduction delay)', 'QRS > 110 ms bez cech RBBB ani LBBB (np. kardiomiopatia, hiperkaliemia, leki klasy IC).', 'b'],
  ['LAH / LPH', 'hemiblok przedni / tylny lewej odnogi (ang. left anterior / posterior hemiblock)', 'To samo co LAFB / LPFB.', 'b', ['LAH', 'LPH']],
  ['RSA', 'niemiarowość zatokowa oddechowa (ang. respiratory sinus arrhythmia)', 'Rytm zatokowy, który przyspiesza na wdechu i zwalnia na wydechu. U młodych norma.', 'r'],
  ['HRV', 'zmienność rytmu serca (ang. heart rate variability)', 'Jak bardzo różnią się kolejne odstępy R–R. Duża u zdrowych i młodych (nerw błędny działa), mała w cukrzycy, niewydolności serca, z wiekiem.', 'r'],
  ['nsVT', 'nieutrwalony częstoskurcz komorowy (ang. non-sustained VT)', '≥ 3 pobudzenia komorowe z rzędu, ≥ 100/min, trwające krócej niż 30 s (salwa).', 'r', ['nsVT', 'NSVT']],
  ['MAT', 'wieloogniskowy częstoskurcz przedsionkowy (ang. multifocal atrial tachycardia)', '≥ 3 kształty P, zmienny PQ, ≥ 100/min, niemiarowo. Typowo w POChP. Wolniejszy odpowiednik: wędrujący rozrusznik.', 'r'],
];
const GCAT = {k:'Krzywa i odprowadzenia', a:'Anatomia serca i tętnice', f:'Jony i elektrofizjologia', r:'Rytmy i arytmie', b:'Bloki przewodzenia', p:'Przerosty', z:'Niedokrwienie i zawał', s:'Stymulatory i ICD', i:'Klinika i inne', j:'Jednostki'};

function glossHTML(){
  const esc = s => s.replace(/&/g,'&amp;').replace(/</g,'&lt;');
  return Object.entries(GCAT).map(([c, name]) => {
    const rows = GLOSS.filter(g => g[3] === c).map(g => `<div class="gl-row" data-s="${esc((g[0]+' '+g[1]+' '+g[2]).toLowerCase())}"><b class="gl-a">${esc(g[0])}</b><div><div class="gl-f">${esc(g[1])}</div><div class="gl-e">${esc(g[2])}</div></div></div>`).join('');
    return `<div class="gl-grp"><h3>${name}</h3>${rows}</div>`;
  }).join('');
}
function initGloss(){
  const box = $('#gl-list'); if (!box) return;
  box.innerHTML = glossHTML();
  const inp = $('#gl-q'), cnt = $('#gl-n');
  const f = () => {
    const q = inp.value.trim().toLowerCase(); let n = 0;
    $$('.gl-row', box).forEach(r => { const ok = !q || r.dataset.s.includes(q); r.hidden = !ok; n += ok; });
    $$('.gl-grp', box).forEach(g => g.hidden = !$$('.gl-row', g).some(r => !r.hidden));
    cnt.textContent = q ? `${n} pasujących` : `${GLOSS.length} skrótów`;
  };
  inp.oninput = f; f();
}

/* podpowiedzi: pierwsze wystąpienie skrótu w każdej części rozdziału */
const GMAP = new Map();
GLOSS.forEach((g, i) => (g[4] || [g[0]]).forEach(t => GMAP.set(t, i)));
const GRX = new RegExp('(?<![A-Za-z0-9ĄĆĘŁŃÓŚŹŻąćęłńóśźż₀-₉_-])(' + [...GMAP.keys()].sort((a, b) => b.length - a.length).map(t => t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|') + ')(?![A-Za-z0-9ĄĆĘŁŃÓŚŹŻąćęłńóśźż₀-₉_])', 'g');
const GSKIP = 'svg,script,style,button,select,option,input,textarea,label,abbr,a,h1,h2,.eyebrow,.gl,.sbadge,.opt,.fig,.tbl th';
function annotateAbbr(root){
  const parts = [root, ...$$('.simple-only', root)];
  parts.forEach(part => {
    const seen = new Set();
    const w = document.createTreeWalker(part, NodeFilter.SHOW_TEXT, {acceptNode: n => {
      const p = n.parentElement; if (!p || p.closest(GSKIP)) return NodeFilter.FILTER_REJECT;
      if (part === root && p.closest('.simple-only')) return NodeFilter.FILTER_REJECT;
      return GRX.test(n.data) ? (GRX.lastIndex = 0, NodeFilter.FILTER_ACCEPT) : NodeFilter.FILTER_REJECT;
    }});
    const nodes = []; while (w.nextNode()) nodes.push(w.currentNode);
    nodes.forEach(n => {
      const s = n.data; let last = 0, m, frag = null; GRX.lastIndex = 0;
      while ((m = GRX.exec(s))) {
        const i = GMAP.get(m[1]); if (seen.has(i)) continue; seen.add(i);
        frag = frag || document.createDocumentFragment();
        frag.append(s.slice(last, m.index));
        const a = document.createElement('abbr'); a.className = 'ab'; a.dataset.g = i; a.textContent = m[1]; a.tabIndex = 0;
        frag.append(a); last = m.index + m[1].length;
      }
      if (frag) { frag.append(s.slice(last)); n.replaceWith(frag); }
    });
  });
}
function initAbbrTips(){
  const tip = document.createElement('div'); tip.id = 'abtip'; tip.setAttribute('role', 'tooltip'); tip.hidden = true; document.body.append(tip);
  let cur = null;
  const show = a => {
    const g = GLOSS[+a.dataset.g]; cur = a;
    tip.innerHTML = `<b>${g[0]}</b> · ${g[1]}<div>${g[2]}</div><a href="#skroty">Wszystkie skróty →</a>`;
    tip.hidden = false;
    const r = a.getBoundingClientRect(), tw = Math.min(320, innerWidth - 24);
    tip.style.width = tw + 'px';
    let x = Math.max(12, Math.min(r.left + r.width / 2 - tw / 2, innerWidth - tw - 12));
    let y = r.bottom + 8; const th = tip.offsetHeight;
    if (y + th > innerHeight - 8 && r.top - th - 8 > 8) y = r.top - th - 8;
    tip.style.left = x + 'px'; tip.style.top = y + 'px';
  };
  const hide = () => { tip.hidden = true; cur = null; };
  document.addEventListener('mouseover', e => { const a = e.target.closest?.('abbr.ab'); if (a && a !== cur) show(a); else if (!a && cur && !e.target.closest?.('#abtip')) hide(); });
  document.addEventListener('click', e => { const a = e.target.closest('abbr.ab'); if (a) { e.preventDefault(); show(a); } else if (!e.target.closest('#abtip') || e.target.closest('#abtip a')) hide(); });
  document.addEventListener('focusin', e => { if (e.target.matches?.('abbr.ab')) show(e.target); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') hide(); });
  addEventListener('hashchange', hide);
  addEventListener('scroll', hide, {passive: true, capture: true});
}
initAbbrTips();
