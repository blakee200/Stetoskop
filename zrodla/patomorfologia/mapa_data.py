# narząd -> komórka pochodzenia -> podgrupa -> guzy
# item: (nazwa, rodzaj, opis, marker, z_czego)
ORG = []

ORG.append(('mapa-szyjka', 'Szyjka macicy', 'Dwa nabłonki: płaski na tarczy i gruczołowy w kanale. Granica = strefa transformacji – tu powstaje większość zmian.', [
 ('Nabłonek płaski', 'tarcza, strefa transformacji', [
  ('Zmiany łagodne', '', [
   ('Kłykcin kończysty', 'L', 'brodawkowata zmiana, koilocyty', 'HPV 6, 11', ''),
  ]),
  ('Zmiany przedrakowe (SIL / CIN)', 'droga HPV', [
   ('LSIL = CIN I', 'P', 'atypia w dolnej 1/3, koilocyty; 60% regresja, 10% → HSIL', 'p16 ogniskowo', 'zakażenie HPV'),
   ('HSIL = CIN II', 'P', 'atypia do 2/3 grubości', 'p16 silnie (blokowo)', 'LSIL lub HPV HR'),
   ('HSIL = CIN III', 'P', 'atypia na całej grubości (rak in situ); > 12% → rak', 'p16 silnie, Ki-67 do powierzchni', 'CIN II'),
  ]),
  ('Rak', '', [
   ('Rak płaskonabłonkowy mikroinwazyjny (FIGO IA)', 'Z', 'widoczny tylko mikroskopowo, ≤ 5 mm', '', 'HSIL'),
   ('Rak płaskonabłonkowy inwazyjny', 'Z', 'ok. 85% raków szyjki; nacieka przymacicza → wodonercze → mocznica', 'p16+, p63, CK5/6', 'rak mikroinwazyjny'),
  ]),
 ]),
 ('Nabłonek gruczołowy', 'kanał szyjki', [
  ('Zmiany łagodne', '', [
   ('Polip szyjki', 'L', 'najczęstsza zmiana łagodna; krwawienia kontaktowe', '', ''),
   ('Torbiel Nabotha', 'L', 'ujście gruczołu zamknięte nabłonkiem płaskim (metaplazja)', '', ''),
  ]),
  ('Zmiany przedrakowe i rak', '', [
   ('AIS – gruczolakorak in situ', 'P', 'atypowe gruczoły bez naciekania', 'p16+', 'HPV 18'),
   ('Gruczolakorak szyjki', 'Z', 'ok. 10–15%; trudniej wykrywalny w cytologii', 'p16+, CEA', 'AIS'),
  ]),
 ]),
], [('HPV wysokiego ryzyka (16, 18)', 'HSIL, rak płaskonabłonkowy, gruczolakorak'), ('Liczni partnerzy, wczesne współżycie', 'zakażenie HPV'), ('Palenie, immunosupresja (HIV)', 'przetrwała infekcja HPV'), ('Liczne porody, długa antykoncepcja', 'rak szyjki')]))

ORG.append(('mapa-trzon', 'Trzon macicy', 'Trzy warstwy: endometrium (gruczoły + podścielisko), mięśniówka, surowicówka. Z każdej wychodzą inne guzy.', [
 ('Gruczoły endometrium', 'nabłonek błony śluzowej', [
  ('Zmiany łagodne', '', [
   ('Polip endometrium', 'L', 'krwawienia, często po menopauzie / tamoksyfen', '', ''),
  ]),
  ('Rozrosty (droga estrogenowa)', 'hiperestrogenizm', [
   ('Rozrost bez atypii', 'P', 'odwracalny; mały odsetek progresji', '', 'estrogeny bez progesteronu'),
   ('Rozrost atypowy (EIN)', 'P', 'zmiana przedrakowa', 'utrata PTEN', 'rozrost bez atypii'),
  ]),
  ('Rak typu I', '80–85%', [
   ('Rak endometrioidny G1–G2', 'Z', 'otyłe, cukrzyca, nadciśnienie; dobre rokowanie', 'ER+, PR+, PTEN, MMR', 'EIN'),
   ('Rak endometrioidny G3', 'Z', '> 50% utkania litego', 'ER±', 'EIN'),
  ]),
  ('Rak typu II', 'zanikowe endometrium', [
   ('Rak surowiczy', 'Z', 'starsze, szczupłe; szerzy się po otrzewnej; złe rokowanie', 'p53 nieprawidłowe, p16+', 'de novo (zanik)'),
   ('Rak jasnokomórkowy', 'Z', 'jasna cytoplazma; złe rokowanie', 'napsyna A', 'de novo'),
  ]),
 ]),
 ('Podścielisko endometrium', 'komórki podścieliska (CD10+)', [
  ('Zmiany nienowotworowe', '', [
   ('Endometrioza', 'L', 'endometrium poza macicą (jajnik, otrzewna, blizny)', 'CD10+', ''),
   ('Adenomioza', 'L', 'endometrium w mięśniówce macicy', 'CD10+', ''),
  ]),
  ('Nowotwory podścieliska', '', [
   ('Guzek podścieliskowy', 'L', 'dobrze odgraniczony', 'CD10+', ''),
   ('Mięsak podścieliskowy', 'Z', 'naciekający, „robaczkowate” pasma w mięśniówce', 'CD10+', ''),
  ]),
 ]),
 ('Mięśniówka', 'komórki mięśni gładkich', [
  ('Łagodne', '', [
   ('Mięśniak (leiomyoma)', 'L', 'najczęstszy guz macicy; wiry, bez martwicy; podśluzówkowy, śródścienny, podsurowicówkowy', 'desmina, SMA', ''),
  ]),
  ('Złośliwe', '', [
   ('Mięśniakomięsak (leiomyosarcoma)', 'Z', '2 z 3: martwica skrzepowa, atypia, ≥ 10 mitoz / 10 DPW', 'desmina, SMA, p53', 'de novo (nie z mięśniaka)'),
  ]),
 ]),
 ('Komponenta mieszana', 'nabłonek + mezenchyma', [
  ('Guzy mieszane', '', [
   ('Gruczolakomięsak (adenosarcoma)', 'G', 'łagodny nabłonek + złośliwe podścielisko', '', ''),
   ('Guz mieszany złośliwy Müllera (MMMT)', 'Z', 'rak + mięsak (np. chrzęstniakomięsak); starsze kobiety', 'CK + wimentyna', ''),
  ]),
 ]),
], [('Hiperestrogenizm: otyłość, PCOS, estrogeny bez progesteronu, tamoksyfen, guzy jajnika wydzielające estrogeny', 'rozrost → rak endometrioidny'), ('Zespół Lyncha (MMR)', 'rak endometrium i jelita'), ('Wiek, zanik endometrium, TP53', 'rak surowiczy'), ('Estrogeny, wiek rozrodczy', 'mięśniaki rosną; po menopauzie maleją')]))

ORG.append(('mapa-lozysko', 'Łożysko – choroba trofoblastyczna', 'Wszystko wychodzi z trofoblastu (cyto-, syncytio-, pośredni). Marker wspólny: β-hCG.', [
 ('Kosmki + trofoblast', 'nieprawidłowe zapłodnienie', [
  ('Zaśniady', '', [
   ('Zaśniad częściowy', 'G', '69,XXY; części płodu; ogniskowy rozrost', 'p57+', 'jajo + 2 plemniki'),
   ('Zaśniad całkowity', 'G', '46,XX (DNA ojca); wszystkie kosmki obrzęknięte', 'p57–, β-hCG ↑↑', 'puste jajo + plemnik'),
   ('Zaśniad inwazyjny', 'G', 'kosmki w mięśniówce, ogniska w płucach', 'β-hCG', 'zaśniad całkowity'),
  ]),
 ]),
 ('Sam trofoblast (bez kosmków)', '', [
  ('Cyto- i syncytiotrofoblast', '', [
   ('Kosmówczak', 'Z', 'brak kosmków, krwotoki, martwica; przerzuty krwią (płuca, pochwa, mózg); świetnie reaguje na chemię', 'β-hCG ↑↑', 'zaśniad (50%), poronienie, ciąża prawidłowa, ektopowa'),
  ]),
  ('Trofoblast pośredni', '', [
   ('Guz miejsca łożyskowego (PSTT)', 'Z', 'niskie hCG; naciek mięśniówki', 'hPL+', 'po ciąży'),
  ]),
 ]),
], [('Skrajny wiek matki (< 20, > 40 lat)', 'zaśniad'), ('Przebyty zaśniad', 'kolejny zaśniad'), ('Zaśniad całkowity', 'przetrwała choroba 15–20%, kosmówczak 2–3%')]))

ORG.append(('mapa-jajnik', 'Jajnik', 'Cztery źródła: nabłonek powierzchni (i jajowodu), komórki rozrodcze, sznury płciowe i podścielisko, przerzuty.', [
 ('Nabłonek', 'ok. 65–70%; łagodne → graniczne → złośliwe', [
  ('Surowicze', 'najczęstsze; nabłonek jak w jajowodzie', [
   ('Gruczolakotorbielak surowiczy', 'L', 'cienkościenna torbiel z płynem surowiczym', 'PAX8, WT1', ''),
   ('Guz surowiczy graniczny', 'G', 'brodawki, atypia, bez naciekania podścieliska', '', 'gruczolakotorbielak'),
   ('Rak surowiczy niskiego stopnia', 'Z', 'wolno rosnący; KRAS, BRAF', 'WT1, PAX8, p53 dzikie', 'guz graniczny'),
   ('Rak surowiczy wysokiego stopnia', 'Z', 'najczęstszy rak jajnika; ciałka piaszczakowate; późno wykrywany', 'WT1, PAX8, p53 nieprawidłowe, CA-125', 'STIC w jajowodzie'),
  ]),
  ('Śluzowe', 'nabłonek jak w szyjce / jelicie', [
   ('Gruczolakotorbielak śluzowy', 'L', 'duży, wielokomorowy, śluz', 'CK7, CK20', ''),
   ('Guz śluzowy graniczny', 'G', 'pęknięcie → śluzak rzekomy otrzewnej', '', 'gruczolakotorbielak'),
   ('Rak śluzowy', 'Z', 'rzadki; wykluczyć przerzut z przewodu pokarmowego', 'CK7+', 'guz graniczny'),
  ]),
  ('Endometrioidne i jasnokomórkowe', 'z endometriozy', [
   ('Rak endometrioidny', 'Z', 'często współistnieje z rakiem endometrium', 'PAX8, ER', 'endometrioza'),
   ('Rak jasnokomórkowy', 'Z', 'jasne komórki, „hobnail”', 'napsyna A', 'endometrioza (torbiel czekoladowa)'),
  ]),
  ('Przejściowe', 'nabłonek jak w pęcherzu', [
   ('Guz Brennera', 'L', 'gniazda nabłonka przejściowego we włóknistym podścielisku', 'GATA3', ''),
  ]),
 ]),
 ('Komórki rozrodcze', 'ok. 15–30%; dziewczęta i młode kobiety', [
  ('Potworniaki', 'z 1–3 listków zarodkowych', [
   ('Potworniak dojrzały (torbiel skórzasta)', 'L', 'najczęstszy guz germinalny; łój, włosy, zęby', '', ''),
   ('Wole jajnikowe (struma ovarii)', 'L', 'potworniak jednolistkowy z tkanki tarczycy', 'tyreoglobulina', ''),
   ('Potworniak niedojrzały', 'Z', 'niedojrzałe neuroepitelium (rozety)', 'SOX2', ''),
  ]),
  ('Prymitywne guzy germinalne', 'niezróżnicowane komórki rozrodcze', [
   ('Rozrodczak (dysgerminoma)', 'Z', '= nasieniak; jasne komórki, limfocyty; promienioczuły', 'OCT3/4, CD117, PLAP', ''),
   ('Guz pęcherzyka żółtkowego', 'Z', 'ciałka Schillera-Duvala', 'AFP, SALL4', ''),
   ('Rak zarodkowy', 'Z', 'duży polimorfizm', 'CD30, OCT3/4', ''),
   ('Kosmówczak niezwiązany z ciążą', 'Z', 'rzadki', 'β-hCG', ''),
  ]),
 ]),
 ('Sznury płciowe i podścielisko', 'ok. 5–8%; często czynne hormonalnie', [
  ('Czysto podścieliskowe', '', [
   ('Włókniak', 'L', 'zespół Meigsa: wodobrzusze + płyn w opłucnej', '', ''),
   ('Otoczkowiak', 'L', 'lipidy w komórkach; estrogeny', 'inhibina', ''),
  ]),
  ('Czysto sznurowe', '', [
   ('Ziarniszczak typu dorosłego', 'Z', 'Call-Exner, jądra „ziarna kawy”; estrogeny → rozrost / rak endometrium', 'inhibina, kalretynina, FOXL2', ''),
   ('Ziarniszczak młodzieńczy', 'Z', 'dzieci; przedwczesne dojrzewanie', 'inhibina', ''),
  ]),
  ('Mieszane sznurowo-podścieliskowe', '', [
   ('Guz Sertolego-Leydiga', 'G', 'androgeny → maskulinizacja', 'inhibina', ''),
  ]),
 ]),
 ('Przerzuty', 'ok. 5%; zwykle obustronne', [
  ('Z przewodu pokarmowego', '', [
   ('Guz Krukenberga', 'Z', 'komórki sygnetowate, desmoplazja, obustronny', 'CK20, CDX2', 'rak żołądka'),
   ('Przerzut raka jelita grubego', 'Z', 'imituje raka endometrioidnego / śluzowego', 'CK20+, CDX2, CK7–', 'jelito grube'),
  ]),
  ('Z innych narządów', '', [
   ('Przerzut raka piersi', 'Z', 'zwłaszcza rak zrazikowy', 'GATA3, ER', 'pierś'),
  ]),
 ]),
], [('BRCA1 / BRCA2, zespół Lyncha', 'rak surowiczy HG / endometrioidny'), ('Liczba owulacji: nieródki, wczesna miesiączka, późna menopauza', 'raki nabłonkowe (ochronnie: ciąże, karmienie, antykoncepcja)'), ('Endometrioza', 'rak endometrioidny i jasnokomórkowy'), ('Wiek', 'raki nabłonkowe'), ('Dysgenezja gonad', 'guzy germinalne')]))

ORG.append(('mapa-srom', 'Srom i jajowód', 'Srom: nabłonek płaski jak skóra. Jajowód: miejsce ciąży ektopowej i źródło raka surowiczego.', [
 ('Srom', 'nabłonek płaski', [
  ('Droga zależna od HPV', 'młodsze kobiety', [
   ('HSIL sromu (VIN klasyczny)', 'P', 'zmiana przedrakowa', 'p16+', 'HPV 16'),
   ('Rak płaskonabłonkowy HPV+', 'Z', 'przerzuty do węzłów pachwinowych', 'p16+', 'HSIL sromu'),
  ]),
  ('Droga niezależna od HPV', 'starsze kobiety, częstsza', [
   ('Liszaj twardzinowy', 'P', 'zanik, włóknienie, świąd', '', 'autoimmunologiczny'),
   ('dVIN (zróżnicowany)', 'P', 'atypia w warstwie podstawnej', 'p53 nieprawidłowe, p16–', 'liszaj twardzinowy'),
   ('Rak płaskonabłonkowy HPV–', 'Z', '> 60 lat; częstszy typ', 'p53 nieprawidłowe', 'dVIN'),
  ]),
  ('Gruczołowe', '', [
   ('Choroba Pageta sromu', 'Z', 'gruczolakorak w naskórku, często bez raka pod spodem', 'CK7+', ''),
  ]),
 ]),
 ('Jajowód', '', [
  ('Zapalenia', '', [
   ('Zapalenie jajowodu', 'L', 'Chlamydia, rzeżączka, gruźlica → zrosty, ropniak, ciąża ektopowa', '', ''),
  ]),
  ('Nowotwory', '', [
   ('STIC', 'P', 'rak surowiczy in situ w strzępkach', 'p53 nieprawidłowe', ''),
   ('Rak surowiczy jajowodu', 'Z', 'źródło większości raków „jajnika”', 'WT1, PAX8', 'STIC'),
  ]),
 ]),
], [('HPV 16', 'HSIL i rak sromu u młodszych'), ('Liszaj twardzinowy, wiek', 'dVIN i rak sromu u starszych'), ('Zapalenie jajowodu, zrosty', 'ciąża ektopowa')]))

ORG.append(('mapa-piers', 'Pierś', 'Wszystko wychodzi z TDLU (przewód końcowy + zrazik). Dwie warstwy: nabłonkowa (ER+) i mioepitelialna (p63+). Zachowane mioepitelium = zmiana łagodna / in situ.', [
 ('Nabłonek – zmiany łagodne', 'ryzyko raka wg slajdu', [
  ('Nieproliferacyjne', 'ryzyko nie wzrasta', [
   ('Torbiele', 'L', 'płyn surowiczy / mętny', '', ''),
   ('Metaplazja apokrynowa', 'L', 'komórki z obfitą różową cytoplazmą', '', ''),
   ('Włóknienie, gruczolistość prosta', 'L', 'część zmian włóknisto-torbielowatych', '', ''),
  ]),
  ('Proliferacyjne bez atypii', 'ryzyko 1,5–2×', [
   ('Rozrost przewodowy zwykły', 'L', 'mieszane komórki', 'CK5/6 mozaika', ''),
   ('Gruczolistość stwardniająca', 'L', 'imituje raka; mioepitelium zachowane', 'p63+', ''),
   ('Blizna gwiaździsta', 'L', '40–60 lat; imituje raka w mammografii', 'p63+', ''),
   ('Brodawczak wewnątrzprzewodowy', 'L', 'wydzielina surowicza / krwista z brodawki', 'p63+', ''),
  ]),
  ('Proliferacyjne z atypią', 'ryzyko 4–5×', [
   ('ADH', 'P', 'atypowy rozrost przewodowy, ≤ 2 mm', 'CK5/6–', 'rozrost zwykły'),
   ('ALH', 'P', 'atypowy rozrost zrazikowy, < 50% zrazika', 'E-kadheryna–', ''),
  ]),
 ]),
 ('Nabłonek – raki', '', [
  ('Raki in situ', 'mioepitelium zachowane', [
   ('DCIS', 'P', 'mikrozwapnienia; comedo = wysoki stopień', 'E-kadheryna+, p63 wokół', 'ADH'),
   ('LCIS', 'P', 'niespójne komórki w zrazikach; marker ryzyka obu piersi', 'E-kadheryna–', 'ALH'),
  ]),
  ('Raki inwazyjne – główne', '', [
   ('Rak przewodowy NST', 'Z', '70–80%; twardy, gwiaździsty', 'ER, PR, HER2, Ki-67', 'DCIS'),
   ('Rak zrazikowy inwazyjny', 'Z', 'szeregi komórek, „tarcza strzelnicza”', 'E-kadheryna–', 'LCIS'),
  ]),
  ('Raki inwazyjne – typy specjalne', '', [
   ('Rak cewkowy', 'Z', 'dobrze uformowane cewki; bardzo dobre rokowanie', 'ER+', ''),
   ('Rak śluzowy', 'Z', 'jeziora śluzu; dobre rokowanie', 'ER+', ''),
   ('Rak z cechami rdzeniastego', 'Z', 'okrągły, naciek limfocytów; BRCA1', 'potrójnie ujemny', ''),
   ('Rak metaplastyczny', 'Z', 'komórki wrzecionowate / płaskie; złe rokowanie', 'potrójnie ujemny', ''),
  ]),
  ('Postacie szczególne', '', [
   ('Choroba Pageta brodawki', 'Z', 'komórki raka w naskórku brodawki', 'CK7+, HER2+', 'DCIS pod spodem'),
   ('Rak zapalny', 'Z', 'rumień i obrzęk > 1/3 skóry; zatory w naczyniach chłonnych', '', ''),
  ]),
 ]),
 ('Podścielisko wewnątrzzrazikowe', 'guzy włóknisto-nabłonkowe', [
  ('Łagodne', '', [
   ('Włókniakogruczolak', 'L', 'najczęstszy łagodny guz < 30 lat; ruchomy', '', ''),
  ]),
  ('Guz liściasty', 'ok. 45 lat, duży, szybki wzrost', [
   ('Guz liściasty łagodny', 'L', '0–4 mitoz / 10 DPW; wznowy', 'CD34+', ''),
   ('Guz liściasty graniczny', 'G', '5–9 mitoz / 10 DPW', '', ''),
   ('Guz liściasty złośliwy', 'Z', '≥ 10 mitoz; przerost podścieliska; przerzuty krwią', '', ''),
  ]),
 ]),
], [('Estrogeny: wczesna miesiączka, późna menopauza, nieródki, późna 1. ciąża, HTZ, otyłość po menopauzie', 'raki luminalne'), ('BRCA1', 'rak potrójnie ujemny (rdzeniasty)'), ('BRCA2, TP53 (Li-Fraumeni), PTEN (Cowden)', 'rak piersi'), ('ADH / ALH, LCIS, rak drugiej piersi, rak endometrium', 'rak piersi'), ('Alkohol, promieniowanie', 'rak piersi'), ('Ochronnie: liczne porody, karmienie', '↓ ryzyko')]))

ORG.append(('mapa-jadro', 'Jądro', 'Większość guzów (95%) wychodzi z komórek rozrodczych przez prekursor GCNIS; reszta ze sznurów płciowych.', [
 ('Komórki rozrodcze z GCNIS', '95%; młodzi mężczyźni', [
  ('Prekursor', '', [
   ('GCNIS', 'P', 'atypowe komórki w kanalikach nasiennych', 'OCT3/4, PLAP', 'wnętrostwo, dysgenezja'),
  ]),
  ('Nasieniaki', 'ok. 50%', [
   ('Nasieniak', 'Z', '30–40 lat; jasne komórki, limfocyty; promienioczuły', 'OCT3/4, CD117, PLAP', 'GCNIS'),
  ]),
  ('Nienasieniaki', 'często mieszane', [
   ('Rak zarodkowy', 'Z', '20–30 lat; duży polimorfizm', 'CD30, OCT3/4', 'GCNIS'),
   ('Guz pęcherzyka żółtkowego (postpubertalny)', 'Z', 'w guzach mieszanych dorosłych', 'AFP', 'GCNIS'),
   ('Kosmówczak', 'Z', 'bardzo złośliwy; ginekomastia', 'β-hCG', 'GCNIS'),
   ('Potworniak postpubertalny', 'Z', 'u dorosłych złośliwy', '', 'GCNIS'),
  ]),
 ]),
 ('Komórki rozrodcze bez GCNIS', '', [
  ('Dzieci (przed pokwitaniem)', '', [
   ('Guz pęcherzyka żółtkowego dziecięcy', 'Z', 'najczęstszy guz jądra u dzieci < 3 r.ż.', 'AFP', ''),
   ('Potworniak dziecięcy', 'L', 'łagodny', '', ''),
  ]),
  ('Starsi mężczyźni', '', [
   ('Guz spermatocytowy', 'G', '> 50–65 lat; nie daje przerzutów', '', ''),
  ]),
 ]),
 ('Sznury płciowe i podścielisko', '5%', [
  ('Komórki Leydiga', '', [
   ('Leydigioma', 'L', 'krystaloidy Reinkego; androgeny / estrogeny → ginekomastia', 'inhibina', ''),
  ]),
  ('Komórki Sertolego', '', [
   ('Sertolioma', 'L', 'zwykle łagodny', 'inhibina', ''),
  ]),
 ]),
], [('Wnętrostwo (3–5×)', 'nasieniak i nienasieniaki'), ('Dysgenezja gonad, zespół Klinefeltera', 'guzy germinalne'), ('Guz drugiego jądra, krewni I stopnia', 'guzy germinalne'), ('i(12p)', 'zmiana genetyczna w ok. 90%')]))

ORG.append(('mapa-prostata', 'Prostata i prącie', 'Gruczoły prostaty mają 2 warstwy (podstawną p63+ i wydzielniczą). Strefa przejściowa → BPH, obwodowa → rak.', [
 ('Prostata', '', [
  ('Strefa przejściowa', '', [
   ('BPH', 'L', 'DHT; objawy z dróg moczowych; nie jest przedrakowy', 'p63+ (warstwa podstawna)', 'DHT (5α-reduktaza)'),
  ]),
  ('Strefa obwodowa', '', [
   ('HG-PIN', 'P', 'atypowe komórki, warstwa podstawna zachowana', 'p63+ wokół', ''),
   ('Gruczolakorak', 'Z', 'brak komórek podstawnych; Gleason / ISUP; przerzuty osteoblastyczne', 'PSA, AMACR+, p63–', 'HG-PIN'),
  ]),
 ]),
 ('Prącie', 'nabłonek płaski', [
  ('Łagodne', '', [
   ('Kłykcin kończysty', 'L', 'HPV 6, 11', '', ''),
  ]),
  ('Raki in situ', '', [
   ('Grudkowatość bowenoidalna', 'P', 'młodzi; HPV 16; często regresja', 'p16+', 'HPV'),
   ('Choroba Bowena', 'P', 'rak in situ na trzonie, starsi', 'p16±', 'HPV'),
   ('Erytroplazja Queyrata', 'P', 'rak in situ na żołędzi / napletku', 'p16±', 'HPV'),
  ]),
  ('Rak', '', [
   ('Rak płaskonabłonkowy prącia', 'Z', '> 60 lat; przerzuty do węzłów pachwinowych', 'p16±', 'rak in situ'),
  ]),
 ]),
], [('Wiek, rasa, krewni, BRCA2', 'rak prostaty'), ('Androgeny (DHT)', 'BPH i wzrost raka'), ('Brak obrzezania, stulejka, HPV, palenie', 'rak prącia')]))

ORG.append(('mapa-skora', 'Skóra', 'Każda warstwa daje inne guzy: naskórek (keratynocyty), melanocyty, przydatki, skóra właściwa.', [
 ('Keratynocyty naskórka', '', [
  ('Łagodne', '', [
   ('Rogowacenie łojotokowe', 'L', '„przyklejona” zmiana, torbiele rogowe', '', ''),
  ]),
  ('Droga raka płaskonabłonkowego', 'UV', [
   ('Rogowacenie słoneczne', 'P', 'atypia w dolnej części naskórka; starsi', '', 'UV'),
   ('Choroba Bowena', 'P', 'rak płaskonabłonkowy in situ', '', 'UV, arsen, HPV'),
   ('Rak płaskonabłonkowy', 'Z', 'perły rogowe; przerzuty rzadko (częściej z blizn)', 'CK5/6, p63', 'rogowacenie słoneczne, Bowen'),
   ('Rogowiak kolczystokomórkowy', 'G', 'szybki wzrost, krater, samoistna regresja', '', ''),
  ]),
  ('Komórki podstawne', '', [
   ('Rak podstawnokomórkowy', 'Z', 'najczęstszy; palisada, szczeliny; bardzo rzadko przerzuty', 'BerEP4', 'UV, PTCH1 (Gorlin)'),
  ]),
 ]),
 ('Melanocyty', '', [
  ('Znamiona zwykłe', 'dojrzewanie w głąb', [
   ('Znamię łączące', 'L', 'gniazda na granicy skórno-naskórkowej', 'Melan-A', ''),
   ('Znamię złożone', 'L', 'gniazda w naskórku i skórze właściwej', 'Melan-A', 'znamię łączące'),
   ('Znamię skórne', 'L', 'gniazda tylko w skórze właściwej', 'S100', 'znamię złożone'),
  ]),
  ('Znamiona szczególne', '', [
   ('Znamię Spitz', 'L', 'dzieci, twarz; ciałka Kamino', 'S100', ''),
   ('Znamię błękitne', 'L', 'dendrytyczne melanocyty głęboko w skórze', 'HMB-45', ''),
   ('Znamię dysplastyczne', 'P', '> 6 mm, nieregularne; liczne → ryzyko czerniaka', '', ''),
  ]),
  ('Czerniak', 'ABCDE, Breslow', [
   ('Czerniak szerzący się powierzchownie', 'Z', 'najczęstszy; długa faza horyzontalna', 'S100, SOX10, Melan-A, HMB-45', 'de novo lub znamię'),
   ('Czerniak guzkowy', 'Z', 'od razu wzrost w głąb; najgorsze rokowanie', 'jw.', ''),
   ('Lentigo maligna', 'Z', 'twarz starszych osób', 'jw.', 'plama soczewicowata złośliwa'),
   ('Czerniak akralny', 'Z', 'dłonie, podeszwy, pod paznokciami', 'jw.', ''),
  ]),
 ]),
 ('Przydatki, komórki Merkla, skóra właściwa', 'pozostałe komórki skóry', [
  ('Torbiele (przydatki)', '', [
   ('Torbiel naskórkowa', 'L', 'z warstwą ziarnistą, blaszkowata keratyna', '', ''),
   ('Torbiel tricholemmalna', 'L', 'skóra głowy; bez warstwy ziarnistej; niezależna od UV', '', ''),
  ]),
  ('Komórki Merkla (neuroendokrynne)', '', [
   ('Rak z komórek Merkla', 'Z', '> 70 lat; agresywny, wczesne przerzuty do węzłów', 'CK20 kropkowo, chromogranina', 'MCPyV, UV, immunosupresja'),
  ]),
  ('Fibroblasty skóry właściwej', 'utkanie wiatraczkowate', [
   ('Włókniak skóry', 'L', 'kończyny dolne, młode kobiety', 'FXIIIa', ''),
   ('DFSP', 'G', 'tułów; wznowy, rzadko przerzuty', 'CD34+', ''),
  ]),
 ]),
], [('Promieniowanie UV (UVB)', 'rogowacenie słoneczne, SCC, BCC, czerniak'), ('Jasna karnacja, oparzenia w dzieciństwie, liczne znamiona', 'czerniak'), ('Xeroderma pigmentosum (naprawa DNA)', 'wszystkie raki skóry, czerniak'), ('Immunosupresja (przeszczepy)', 'SCC, rak Merkla'), ('Arsen, promieniowanie jonizujące, blizny, przewlekłe owrzodzenia', 'SCC, BCC'), ('Zespół Gorlina (PTCH1)', 'liczne BCC')]))

ORG.append(('mapa-tarczyca', 'Tarczyca', 'Dwa typy komórek: pęcherzykowe (T3/T4, tyreoglobulina) i komórki C (kalcytonina). Do tego limfocyty w zapaleniach.', [
 ('Komórki pęcherzykowe', '', [
  ('Zmiany łagodne', '', [
   ('Wole guzowate', 'L', 'najczęstsza przyczyna guzków; mnogie guzki', '', 'niedobór jodu'),
   ('Gruczolak pęcherzykowy', 'L', 'otorebkowany, bez inwazji', 'Tg, TTF-1', ''),
  ]),
  ('Zmiany niepewne', '', [
   ('NIFTP', 'G', 'otorebkowany, jądra jak w raku brodawkowatym, bez inwazji', 'Tg', ''),
  ]),
  ('Raki zróżnicowane', 'dobre rokowanie', [
   ('Rak brodawkowaty', 'Z', 'ok. 80%; jądra puste z rowkami, ciałka piaszczakowate; szerzy się chłonką', 'Tg, TTF-1; BRAF V600E', 'promieniowanie'),
   ('Rak pęcherzykowy', 'Z', 'naciek torebki / naczyń; krwią do kości', 'Tg, TTF-1; RAS', 'niedobór jodu'),
   ('Rak onkocytarny (Hürthle)', 'Z', 'komórki oksyfilne; naciek torebki / naczyń', 'Tg', ''),
  ]),
  ('Rak niezróżnicowany', '', [
   ('Rak anaplastyczny', 'Z', '> 60 lat; bardzo złe rokowanie', 'często wszystko –, TP53', 'z raka zróżnicowanego lub de novo'),
  ]),
 ]),
 ('Komórki C', 'kalcytonina', [
  ('Droga raka rdzeniastego', '', [
   ('Rozrost komórek C', 'P', 'w MEN2', 'kalcytonina', 'RET'),
   ('Rak rdzeniasty', 'Z', 'gniazda, amyloid; 70% sporadyczny, 30% MEN2', 'kalcytonina, CEA, chromogranina; Tg–', 'rozrost komórek C'),
  ]),
 ]),
 ('Limfocyty', '', [
  ('Zapalenia', '', [
   ('Zapalenie Hashimoto', 'L', 'grudki chłonne, onkocyty; niedoczynność', 'anty-TPO', 'autoimmunologia'),
   ('Zapalenie de Quervaina', 'L', 'ziarniniaki, bolesna tarczyca; po wirusie', '', 'infekcja wirusowa'),
   ('Zapalenie Riedla', 'L', 'włóknienie poza torebkę, tarczyca „drewniana”', 'IgG4', ''),
  ]),
  ('Nowotwór', '', [
   ('Chłoniak tarczycy (MALT)', 'Z', 'na tle Hashimoto', 'CD20, LCA', 'Hashimoto'),
  ]),
 ]),
], [('Promieniowanie jonizujące (zwłaszcza w dzieciństwie)', 'rak brodawkowaty'), ('Niedobór jodu', 'wole, rak pęcherzykowy'), ('Mutacja RET (MEN2A, MEN2B)', 'rak rdzeniasty'), ('Hashimoto', 'chłoniak MALT, rak brodawkowaty'), ('Kobiety (2–3×)', 'raki zróżnicowane')]))

ORG.append(('mapa-nadnercza', 'Nadnercza', 'Kora (z mezodermy – sterydy) i rdzeń (z grzebienia nerwowego – katecholaminy).', [
 ('Kora', 'mineralo-, gliko- i androgeny', [
  ('Łagodne', '', [
   ('Gruczolak kory', 'L', 'często przypadkowy (incydentaloma); może dawać Cushinga lub Conna', 'SF-1', ''),
  ]),
  ('Złośliwe', '', [
   ('Rak kory', 'Z', 'duży, martwica, mitozy, naciek naczyń; często czynny', 'SF-1', ''),
  ]),
 ]),
 ('Rdzeń', 'komórki chromochłonne', [
  ('Dorośli', '', [
   ('Guz chromochłonny', 'G', 'reguła 10%; napadowe nadciśnienie; złośliwość tylko przy przerzutach', 'chromogranina, synaptofizyna; S100 (podporowe)', ''),
  ]),
  ('Dzieci', '', [
   ('Nerwiak zarodkowy (neuroblastoma)', 'Z', 'poza zakresem kolokwium', '', ''),
  ]),
 ]),
], [('MEN2A, MEN2B (RET), VHL, NF1, SDH', 'guz chromochłonny'), ('Li-Fraumeni (TP53), Beckwith-Wiedemann', 'rak kory'), ('Sterydy (jatrogennie)', 'zespół Cushinga – nie guz')]))
