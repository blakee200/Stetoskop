def T(head, rows):
    h = ''.join(f'<th>{c}</th>' for c in head)
    b = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows)
    return f'<table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>'

B = {}
R = []  # (regex, key)

B['figo_szyjka'] = ('Stadia FIGO raka szyjki macicy (wg slajdu)', T(['Stadium', 'Opis'], [
    ['0', 'CIN III (rak in situ)'],
    ['I', 'rak ograniczony do szyjki; IA – mikroinwazyjny (tylko mikroskopowo), IB – inwazyjny, > IA2'],
    ['IA1', 'głębokość < 3,0 mm, rozległość do 7,0 mm'],
    ['IA2', 'głębokość do 5,0 mm, rozległość do 7,0 mm'],
    ['IB1 / IB2', 'zmiana < 4,0 cm / > 4,0 cm'],
    ['II', 'rak poza szyjką; IIA – nie nacieka 1/3 dolnej pochwy ani przymacicz (IIA1 < 4 cm, IIA2 > 4 cm); IIB – nacieka przymacicza, nie dochodzi do ściany miednicy'],
    ['III', 'IIIA – nacieka 1/3 dolną pochwy; IIIB – nacieka przymacicza i dochodzi do ściany miednicy'],
    ['IV', 'IVA – nacieka pęcherz / odbytnicę; IVB – przerzuty odległe'],
]) + '<p>Leczenie: 0 i IA1 – konizacja; IA2–IIA1 – histerektomia radykalna z limfadenektomią; IB2–IVA – radiochemioterapia; IVB – chemioterapia paliatywna.</p>')
R += [(r'figo.*(szyj|ia1|ia\b|ia2)|(szyj).*figo|klasyfikacji figo ia', 'figo_szyjka')]

B['figo_endo'] = ('Rak endometrium – FIGO: stopień (G) i stadium', '<p><b>Stopień zróżnicowania (grading) – odsetek utkania litego:</b></p>' + T(['G', 'Utkanie lite', 'Zróżnicowanie'], [
    ['G1', '≤ 5%', 'dobrze zróżnicowany'], ['G2', '6–50%', 'średnio'], ['G3', '> 50%', 'słabo'],
]) + '<p>Znaczna atypia jąder podnosi stopień o 1. Raki surowiczy i jasnokomórkowy są zawsze G3.</p><p><b>Stadium FIGO (2009):</b></p>' + T(['Stadium', 'Opis'], [
    ['I', 'ograniczony do trzonu; IA – naciek &lt; 1/2 mięśniówki, IB – ≥ 1/2 mięśniówki'],
    ['II', 'naciek podścieliska szyjki macicy'],
    ['III', 'poza macicą w miednicy; IIIA – surowicówka / przydatki, IIIB – pochwa / przymacicza, IIIC – węzły miedniczne / okołoaortalne'],
    ['IV', 'IVA – błona śluzowa pęcherza / jelita; IVB – przerzuty odległe'],
]))
R += [(r'endometri.*(g1|g2|g3|gradus|stadium)|(g1|g2|g3|gradus|stadium).*endometri|figo.*endometri|endometri.*figo|raka? endometrium ii', 'figo_endo')]

B['bethesda_szyjka'] = ('System Bethesda – cytologia szyjki macicy', '<p>Wynik ma 3 części: <b>A – jakość (przydatność) rozmazu</b>, <b>B – ogólna charakterystyka</b> (prawidłowy / nieprawidłowy), <b>C – interpretacja</b> (opis zmian).</p>' + T(['Kategoria', 'Znaczenie'], [
    ['NILM', 'nie stwierdza się śródnabłonkowej neoplazji ani raka (mogą być zmiany odczynowe, zakażenia)'],
    ['ASC-US', 'atypowe komórki płaskie o nieokreślonym znaczeniu'],
    ['ASC-H', 'atypowe komórki płaskie – nie można wykluczyć HSIL'],
    ['LSIL', 'zmiana małego stopnia = CIN I, efekt cytopatyczny HPV (koilocyty)'],
    ['HSIL', 'zmiana dużego stopnia = CIN II i CIN III'],
    ['Rak płaskonabłonkowy', 'komórki rogowaciejące, polimorfizm, tło zapalno-martwicze'],
    ['AGC / AIS / gruczolakorak', 'atypowe komórki gruczołowe, gruczolakorak in situ, gruczolakorak'],
]) + '<p>Skrining w Polsce: kobiety 25–64 lat co 3 lata.</p>')
R += [(r'bethesda(?!.*tarczy)|asc-|rozmazu szyjki|rozmazów cytolog', 'bethesda_szyjka')]

B['cin'] = ('CIN / SIL – śródnabłonkowa neoplazja szyjki', T(['Stopień', 'Zasięg atypii', 'Bethesda', 'Los'], [
    ['CIN I', 'dolna 1/3 nabłonka; liczne koilocyty', 'LSIL', 'regresja 60%, progresja do HSIL 10%'],
    ['CIN II', 'do 2/3 grubości', 'HSIL', 'część regresji, część progresji'],
    ['CIN III', 'cała grubość (= rak in situ)', 'HSIL', 'regresja 33%, progresja do raka &gt; 12%'],
]) + '<p>Cechy komórek: powiększone, hiperchromatyczne jądra, polimorfizm, zaburzenie dojrzewania, mitozy wyżej niż w warstwie podstawnej. p16 silnie dodatnie na całej grubości = HSIL. Zmiana dotyczy tylko nabłonka – błona podstawna nienaruszona.</p>')
R += [(r'\bcin\b|\bsil\b|lsil|hsil|neoplazj\w* (śród|wewnątrz)nabłonk|dysplazj', 'cin')]

B['hpv'] = ('HPV – typy i mechanizm', T(['Grupa', 'Typy', 'Zmiany'], [
    ['niskie ryzyko', '6, 11 (oraz 1, 2, 4 – brodawki skórne)', 'kłykciny kończyste, brodawki, LSIL'],
    ['wysokie ryzyko', '16, 18 (oraz 31, 33, 45, 52, 58)', 'HSIL, rak szyjki, sromu, prącia, odbytu, gardła'],
]) + '<p><b>E6</b> wiąże i rozkłada p53 (+ aktywuje telomerazę), <b>E7</b> wiąże RB → p16 ↑. Cechy cytologiczne zakażenia: koilocyty (jasne halo wokół jądra), dwujądrzastość, parakeratoza, powiększone jądra.</p>')
R += [(r'hpv|koilocyt|kłykcin|brodawk(i|ami) (zwyk|skór)', 'hpv')]

B['endo_typy'] = ('Rak endometrium – typ I vs typ II', T(['', 'Typ I – endometrioidny', 'Typ II – surowiczy / jasnokomórkowy'], [
    ['Odsetek', 'ok. 80–85%', 'ok. 10–15%'],
    ['Pacjentka', 'okołomenopauzalna, otyła, cukrzyca, nadciśnienie', 'starsza, szczupła'],
    ['Tło', 'hiperestrogenizm → rozrost atypowy (EIN)', 'zanikowe endometrium, STIC-podobny EIC'],
    ['Genetyka', 'PTEN, PIK3CA, KRAS, MMR (Lynch)', 'TP53 (&gt; 90%)'],
    ['ER / PR', '+', '– lub słabo'],
    ['Rokowanie', 'dobre', 'złe, szerzy się po otrzewnej'],
]) + '<p>Czynniki ryzyka typu I: otyłość, cykle bezowulacyjne (PCOS), estrogeny bez progesteronu, tamoksyfen, guzy jajnika wydzielające estrogeny, nieródki, późna menopauza, cukrzyca, nadciśnienie. Ochronnie: antykoncepcja złożona, ciąże.</p>')
R += [(r'raka? endometri|adenocarcinoma endometri|rak\w* trzonu|endometrioidn|surowicz\w* endometri|hyperplasia (endometri|atypica|glandularis)|rozrost\w* (błony|endometri)', 'endo_typy')]

B['miesniak'] = ('Mięśniak vs mięśniakomięsak trzonu macicy', T(['Cecha', 'Leiomyoma', 'Leiomyosarcoma'], [
    ['Częstość', 'najczęstszy guz macicy (do 70–80% kobiet)', 'rzadki'],
    ['Makro', 'liczne, dobrze odgraniczone, białe, „wiry”', 'pojedynczy, duży, miękki, z martwicą i krwotokami'],
    ['Martwica skrzepowa (guza)', 'brak', 'obecna'],
    ['Atypia', 'brak', 'umiarkowana / znaczna'],
    ['Mitozy', 'nieliczne', '≥ 10 / 10 DPW'],
]) + '<p>Do rozpoznania mięsaka potrzeba 2 z 3 cech: martwica skrzepowa, atypia, liczne mitozy. Mięsak nie powstaje z mięśniaka (de novo).</p>')
R += [(r'leiomyo|mięśnia(k|ko)', 'miesniak')]

B['gtd'] = ('Ciążowa choroba trofoblastyczna – porównanie', T(['', 'Zaśniad całkowity', 'Zaśniad częściowy', 'Zaśniad inwazyjny', 'Kosmówczak'], [
    ['Kariotyp', '46,XX (rzadko 46,XY) – tylko DNA ojca', '69,XXY – triploidia', 'zwykle po całkowitym', 'aneuploidia'],
    ['Płód', 'brak', 'są części płodu', '–', '–'],
    ['Kosmki', 'wszystkie obrzęknięte, cysterny', 'część obrzęknięta', 'wnikają w mięśniówkę / naczynia', '<b>brak kosmków</b>'],
    ['Trofoblast', 'rozrost rozlany, atypia', 'rozrost ogniskowy', 'jak w zaśniadzie', 'atypowy cyto- i syncytiotrofoblast, krwotoki, martwica'],
    ['p57', '–', '+', '', ''],
    ['β-hCG', 'bardzo wysokie', 'umiarkowanie ↑', 'wysokie', 'bardzo wysokie'],
    ['Ryzyko / przebieg', 'przetrwała choroba 15–20%, kosmówczak 2–3%', 'przetrwała &lt; 5%', 'ogniska w płucach, pochwie (zatory)', 'przerzuty krwią: płuca, pochwa, mózg, wątroba; dobrze reaguje na chemioterapię'],
]) + '<p>Kosmówczak powstaje po zaśniadzie całkowitym (ok. 50%), poronieniu (ok. 25%), prawidłowej ciąży (ok. 22%), rzadko po ciąży pozamacicznej. Guz miejsca łożyskowego (PSTT) – trofoblast pośredni, niskie hCG, hPL+.</p>')
R += [(r'zaśniad|mola|kosmówk|choriocarc|trofoblast|placental site', 'gtd')]

B['ektopowa'] = ('Ciąża ektopowa – podstawy', '<ul><li>Ok. 1–2% ciąż; ponad 95% w jajowodzie, najczęściej w <b>bańce</b>.</li><li>Czynniki ryzyka: przewlekłe zapalenie jajowodu (Chlamydia, rzeżączka, gruźlica), zrosty po operacjach, endometrioza, wkładka, przebyta ciąża ektopowa, wady jajowodu.</li><li>W wyskrobinach z macicy: doczesna bez kosmków + objaw Ariasa-Stelli.</li><li>Powikłanie: pęknięcie jajowodu → krwotok do jamy otrzewnej.</li></ul>')
R += [(r'ektopow|pozamaciczn|jajowodow|graviditas (ectop|tubar)', 'ektopowa')]

B['endometrioza'] = ('Endometrioza i adenomioza', '<ul><li><b>Endometrioza</b> = gruczoły + podścielisko endometrium <b>poza macicą</b>: najczęściej jajnik (torbiel czekoladowa), więzadła, zatoka Douglasa, otrzewna, blizny.</li><li><b>Adenomioza</b> (endometriosis interna) = endometrium w <b>mięśniówce</b> macicy.</li><li>Mikro: gruczoły endometrialne, podścielisko (CD10+), ślady krwawień (hemosyderofagi). Torbiel czekoladowa powstaje z cyklicznych krwawień do ogniska w jajniku.</li><li>Teorie: wsteczna miesiączka, metaplazja, przerzuty naczyniowe.</li><li>Ryzyko: rak jasnokomórkowy i endometrioidny jajnika.</li></ul>')
R += [(r'endometrio[sz]|adenomyo|gruczolistość \(aden|czekolad', 'endometrioza')]

B['jajnik'] = ('Nowotwory jajnika – podział WHO', T(['Grupa', 'Odsetek', 'Przykłady i cechy'], [
    ['Nabłonkowe', 'ok. 65–70%', 'surowicze (najczęstsze; HGSC z jajowodu – STIC, TP53, ciałka piaszczakowate, CA-125), śluzowe (duże, wielokomorowe; pseudomyxoma), endometrioidne i jasnokomórkowe (z endometriozą), Brenner (nabłonek przejściowy). 3 stopnie: łagodne – graniczne – złośliwe'],
    ['Germinalne', 'ok. 15–30%', 'potworniak dojrzały (torbiel skórzasta – najczęstszy), niedojrzały (neuroepitelium), rozrodczak (= nasieniak; promienioczuły), guz pęcherzyka żółtkowego (AFP, ciałka Schillera-Duvala), kosmówczak (hCG), rak zarodkowy'],
    ['Sznury płciowe i podścielisko', 'ok. 5–8%', 'ziarniszczak (Call-Exner, jądra „ziarna kawy”, estrogeny, inhibina), otoczkowiak (estrogeny), włókniak (zespół Meigsa), guz Sertolego-Leydiga (androgeny)'],
    ['Przerzutowe', 'ok. 5%', 'Krukenberg (żołądek, komórki sygnetowate, obustronne), jelito grube, pierś'],
]) + '<p>Guz graniczny: proliferacja nabłonka, atypia, brodawki, ale <b>bez naciekania podścieliska</b>. Czynniki ryzyka raka: wiek, nieródki (dużo owulacji), BRCA1/2, Lynch, endometrioza; ochronnie: ciąże, antykoncepcja.</p>')
R += [(r'jajnik|ovari|ziarniszcz|folliculoma|granulosa|otoczkowiak|thecoma|brenner|dysgerminom|rozrodcz|krukenberg|potworni|teratoma|call-exner|schiller|yolk sac|pęcherzyka żółtk|meigs|borderline|granicznej złośliw|cystadeno|torbiel skórzast|dermoid', 'jajnik')]

B['srom'] = ('Rak sromu – dwie drogi', T(['', 'Zależny od HPV', 'Niezależny od HPV'], [
    ['Wiek', 'młodsze kobiety (40–50 lat)', 'starsze (&gt; 60 lat) – częstszy'],
    ['Prekursor', 'HSIL (VIN klasyczny, „usual”)', 'dVIN (zróżnicowany), na tle liszaja twardzinowego'],
    ['Markery', 'p16+', 'p16–, mutacja TP53'],
]) + '<p>Ponad 90% raków sromu to raki płaskonabłonkowe; przerzuty do węzłów pachwinowych.</p>')
R += [(r'srom|vulv|\bvin\b|lichen', 'srom')]

B['piers_lagodne'] = ('Zmiany niezłośliwe piersi – ryzyko raka (wg slajdu)', T(['Grupa', 'Przykłady', 'Ryzyko raka'], [
    ['Nieproliferacyjne (włóknisto-torbielowate)', 'torbiele, metaplazja apokrynowa, włóknienie, gruczolistość prosta', 'nie wzrasta'],
    ['Proliferacyjne bez atypii', 'rozrost bez atypii, gruczolistość stwardniająca, gwiaździsta blizna, brodawczaki', '1,5–2×'],
    ['Proliferacyjne z atypią', 'ADH, ALH', '4–5×'],
]) + '<p>Włókniakogruczolak: najczęstszy łagodny guz kobiet &lt; 30 r.ż., 2 komponenty (nabłonek + podścielisko), wzór wewnątrz- i okołokanalikowy. Brodawczak wewnątrzprzewodowy: wydzielina surowicza / krwista z brodawki.</p>')
R += [(r'włóknisto-torbiel|fibroso-cyst|cystico-fibros|proliferac|rozplem|metaplazj\w* apokry|adenosis|gruczolistość|gwiaździst|radial scar|brodawcz|papilloma|fibroadenoma|włókniakogruczol', 'piers_lagodne')]

B['lisciasty'] = ('Guz liściasty – podział WHO', T(['Cecha', 'Łagodny', 'Graniczny', 'Złośliwy'], [
    ['Komórkowość i atypia podścieliska', 'minimalna', 'umiarkowana', 'znaczna'],
    ['Przerost podścieliska', 'brak', 'brak / ogniskowy', 'obecny'],
    ['Mitozy / 10 DPW', '0–4', '5–9', '≥ 10'],
    ['Brzegi', 'dobrze odgraniczone', 'ogniskowo naciekające', 'naciekające'],
    ['Przebieg', 'wznowy miejscowe', 'częstsze wznowy', 'przerzuty drogą krwi (płuca, kości), nie do węzłów'],
]) + '<p>Wiek 10–86 lat (szczyt ok. 45), duży (4–5 cm, nawet &gt; 20 cm), szybki wzrost. Leczenie: szerokie wycięcie z marginesem.</p>')
R += [(r'liściast|phyllodes', 'lisciasty')]

B['insitu'] = ('DCIS vs LCIS', T(['Cecha', 'DCIS', 'LCIS'], [
    ['Komórki', 'spójne, cewki, sita, lite pola; często martwica comedo', 'drobne, jednorodne, niespójne, rozpychają zrazik'],
    ['E-kadheryna', '+', '– (utrata, CDH1)'],
    ['Mikrozwapnienia', 'częste (mammografia)', 'rzadkie, przypadkowe znalezisko'],
    ['Lokalizacja', 'zwykle jedna pierś', 'często wieloogniskowo i obustronnie'],
    ['Znaczenie', 'prekursor raka w tym samym miejscu', 'marker ryzyka obu piersi i prekursor raka zrazikowego'],
    ['Mioepitelium', 'zachowane (p63+)', 'zachowane (p63+)'],
]) + '<p>DCIS dzieli się na niski, pośredni i wysoki stopień jądrowy; comedo = wysoki stopień z martwicą centralną. Leczenie DCIS ułatwia indeks Van Nuys. Choroba Pageta brodawki = komórki DCIS w naskórku brodawki.</p>')
R += [(r'\bdcis\b|\blcis\b|in situ|intraductale|lobulare in situ|neoplazja zrazik|comedo', 'insitu')]

B['van_nuys'] = ('Indeks Van Nuys (DCIS) – cała skala', T(['Cecha', '1 pkt', '2 pkt', '3 pkt'], [
    ['Średnica guza', '≤ 15 mm', '16–40 mm', '&gt; 40 mm'],
    ['Margines', '≥ 10 mm', '1–9 mm', '&lt; 1 mm'],
    ['Stopień złośliwości', 'niski / pośredni bez martwicy', 'niski / pośredni z martwicą', 'wysoki'],
    ['Wiek', '&gt; 60 lat', '40–60 lat', '&lt; 40 lat'],
]) + '<p>Suma 4–12 pkt: <b>4–6</b> – samo wycięcie; <b>7–9</b> – wycięcie + radioterapia; <b>10–12</b> – mastektomia. Indeks nie ocenia receptorów ani unaczynienia.</p>')
R += [(r'van nuys', 'van_nuys')]

B['nottingham'] = ('Stopień złośliwości raka piersi – Nottingham (Bloom-Richardson-Elston-Ellis)', T(['Cecha', '1 pkt', '2 pkt', '3 pkt'], [
    ['Tworzenie cewek', '&gt; 75% guza', '10–75%', '&lt; 10%'],
    ['Polimorfizm jąder', 'małe, jednorodne', 'umiarkowany', 'znaczny'],
    ['Mitozy', 'mało', 'umiarkowanie', 'dużo (progi zależą od pola widzenia)'],
]) + '<p>Suma: <b>3–5 = G1</b> (dobrze zróżnicowany), <b>6–7 = G2</b>, <b>8–9 = G3</b> (słabo zróżnicowany). Stopień G jest czynnikiem prognostycznym.</p>')
R += [(r'bloom|nottingham|stopie\w* złośliwości histolog', 'nottingham')]

B['her2'] = ('HER2 – ocena i znaczenie', T(['Wynik IHC', 'Interpretacja', 'Co dalej'], [
    ['0', 'ujemny', '–'],
    ['1+', 'ujemny (HER2-low)', 'możliwy trastuzumab derukstekan'],
    ['2+', 'niejednoznaczny', '<b>ISH (FISH / CISH)</b> – amplifikacja = dodatni'],
    ['3+', 'dodatni (nadekspresja)', 'trastuzumab, pertuzumab'],
]) + '<p>HER2 (ERBB2) to onkogen, receptor kinazy tyrozynowej. Nadekspresja wynika najczęściej z <b>amplifikacji genu</b>. Dotyczy ok. 15–20% raków piersi; jest czynnikiem predykcyjnym (i prognostycznym – bez leczenia gorzej).</p>')
R += [(r'her-?2|trastuzumab|amplifikac', 'her2')]

B['podtypy'] = ('Podtypy molekularne raka piersi (St. Gallen)', T(['Podtyp', 'ER / PR', 'HER2', 'Ki-67', 'Leczenie', 'Rokowanie'], [
    ['Luminalny A', '+ / + (PR wysoki)', '–', 'niski (&lt; 20%)', 'hormonoterapia', 'najlepsze; najczęstszy'],
    ['Luminalny B HER2–', '+ / niski lub –', '–', 'wysoki', 'hormonoterapia + chemioterapia', 'pośrednie'],
    ['Luminalny B HER2+', '+', '+', 'dowolny', '+ anty-HER2', 'pośrednie'],
    ['HER2-dodatni', '– / –', '+', 'wysoki', 'trastuzumab + chemioterapia', 'dawniej złe'],
    ['Potrójnie ujemny (bazalny)', '– / –', '–', 'wysoki', 'chemioterapia, immunoterapia, PARP-i przy BRCA', 'najgorsze; młode, BRCA1'],
]))
R += [(r'luminal|potrójnie|podstawnego|bazaloid|molekularn\w* raka (sutka|piersi)|klaudyn', 'podtypy')]

B['czynniki_piers'] = ('Rak piersi – czynniki ryzyka, prognostyczne i predykcyjne', T(['Czynniki ryzyka', 'Prognostyczne (przebieg)', 'Predykcyjne (odpowiedź na lek)'], [
    ['płeć żeńska, wiek, BRCA1/2, TP53, PTEN, wywiad rodzinny', '<b>stan węzłów chłonnych – najważniejszy</b>', 'ER, PR → hormonoterapia'],
    ['wczesna miesiączka, późna menopauza, nieródki / późna 1. ciąża, brak karmienia', 'wielkość guza (pT), przerzuty odległe', 'HER2 → trastuzumab'],
    ['HTZ, antykoncepcja, otyłość po menopauzie, alkohol, promieniowanie', 'stopień G, typ histologiczny, inwazja naczyń', 'BRCA → inhibitory PARP'],
    ['ADH / ALH (4–5×), LCIS, rak drugiej piersi, rak endometrium', 'Ki-67, podtyp molekularny, wiek', 'PD-L1, PIK3CA'],
]) + '<p>Ochronnie: liczne porody, wczesna pierwsza ciąża, długie karmienie piersią. Martwica guza nie jest czynnikiem predykcyjnym.</p>')
R += [(r'ryzyk\w* (raka |zachorowania na raka |wystąpienia raka )?(sutka|piersi)|(sutka|piersi).*ryzyk|prognostycz|predykcyj|rokowan\w* w raku sutka|rokowniczym w raku sutka|brca', 'czynniki_piers')]

B['typy_piers'] = ('Typy histologiczne raka piersi', T(['Typ', 'Częstość', 'Cechy', 'Rokowanie'], [
    ['Przewodowy NST', '70–80%', 'gruczoły, pasma, lite pola; twardy, gwiaździsty guz', 'zależne od G i podtypu'],
    ['Zrazikowy', '10–15%', 'komórki w szeregach („indian file”), „tarcza strzelnicza”, E-kadheryna –, często obustronny', 'podobne; nietypowe przerzuty (otrzewna, jajniki)'],
    ['Cewkowy', 'rzadki', 'dobrze uformowane cewki, brak mioepitelium', 'bardzo dobre'],
    ['Śluzowy', 'rzadki', 'komórki w jeziorach śluzu; okrągły, galaretowaty', 'dobre'],
    ['Rdzeniasty (z cechami rdzeniastego)', 'rzadki', 'okrągły, miękki, naciek limfocytów, potrójnie ujemny, BRCA1', 'lepsze niż oczekiwane'],
    ['Metaplastyczny', 'rzadki', 'komórki wrzecionowate, płaskie, chrzęstne', 'złe'],
    ['Zapalny (postać kliniczna)', '', 'zaczerwienienie i obrzęk &gt; 1/3 skóry, zatory w naczyniach chłonnych skóry', 'złe'],
]) + '<p>Okrągły, regularny obrys: rdzeniasty, śluzowy (mogą przypominać włókniakogruczolaka). Nieregularny (gwiaździsty): NST, cewkowy, zrazikowy. Typy specjalne: wszystkie poza NST.</p>')
R += [(r'typ\w* (histologiczn\w* )?raka (sutka|piersi)|raków specjalnych|medullare|tubulare|mucinos\w* mamm|zrazikow\w* (inwaz|sutka)|tarczy strzel|indian file|obrys|zapaln\w* (sutka|raka)|inflamator', 'typy_piers')]

B['paget'] = ('Choroba Pageta', '<ul><li><b>Brodawki sutkowej:</b> komórki raka (zwykle DCIS lub inwazyjnego pod spodem) szerzą się do naskórka brodawki → wypryskowata, sącząca zmiana. Rzadka (ok. 1–4% raków piersi). IHC: <b>CK7+, HER2+</b>, S100– (odróżnia od czerniaka).</li><li><b>Pozasutkowa:</b> srom, okolica odbytu, krocze – gruczolakorak w naskórku, często bez raka pod spodem.</li><li>Choroba Pageta kości to zupełnie inna choroba (zaburzenie przebudowy kości).</li></ul>')
R += [(r'paget', 'paget')]

B['przerzuty_piers'] = ('Szerzenie raka piersi', '<ul><li>Drogą chłonną: węzły pachowe (najpierw <b>węzeł wartowniczy</b> – pierwszy na drodze spływu), przymostkowe, nadobojczykowe.</li><li>Drogą krwi: <b>kości</b> (najczęściej; kręgosłup, miednica – przerzuty głównie osteolityczne), płuca, wątroba, mózg. HER2+ i potrójnie ujemne częściej do mózgu i trzewi.</li><li>Rak zrazikowy – nietypowo: otrzewna, przewód pokarmowy, jajniki, opony.</li><li>Objawy zaawansowania: guz nieruchomy, wciągnięcie skóry i brodawki, skórka pomarańczy, owrzodzenie, pakiet węzłów.</li></ul>')
R += [(r'przerzut\w*.*(sutk|piersi)|(sutk|piersi).*przerzut|wartownicz|zaawansowan\w* raka (inwaz|przewod)|stadium zaawansow', 'przerzuty_piers')]

B['jadro'] = ('Nowotwory jądra – podział i markery', T(['Grupa', 'Guz', 'Cechy', 'Marker'], [
    ['Germinalne (95%), z GCNIS', 'Nasieniak (seminoma) – ok. 50%', '30–40 lat; duże jasne komórki (glikogen), beleczki z limfocytami; bardzo promienioczuły; przerzuty do węzłów zaotrzewnowych', 'PLAP, OCT3/4, CD117; hCG tylko przy syncytiotrofoblaście'],
    ['', 'Rak zarodkowy', '20–30 lat; duży polimorfizm, agresywny', 'CD30, OCT3/4'],
    ['', 'Guz pęcherzyka żółtkowego', 'najczęstszy u dzieci (&lt; 3 r.ż.); ciałka Schillera-Duvala', 'AFP'],
    ['', 'Kosmówczak', 'bardzo złośliwy, wczesne przerzuty krwią', 'β-hCG (ginekomastia)'],
    ['', 'Potworniak', 'u dzieci łagodny, u dorosłych złośliwy (z 3 listków zarodkowych)', '–'],
    ['Nie z GCNIS', 'Guz spermatocytowy', '&gt; 50–65 lat, nie daje przerzutów, bez wnętrostwa', '–'],
    ['Sznury płciowe i podścielisko (5%)', 'Leydigioma', 'krystaloidy Reinkego; androgeny (± estrogeny → ginekomastia)', 'inhibina'],
    ['', 'Sertolioma', 'zwykle łagodny', 'inhibina'],
]) + '<p>Czynniki ryzyka: wnętrostwo (3–5×), dysgenezja gonad, przebyty guz drugiego jądra, krewni I stopnia, zespół Klinefeltera; i(12p) w ok. 90% guzów germinalnych.</p>')
R += [(r'jądr|seminoma|nasieniak|yolk sac|pęcherzyka żółtk|leydig|sertoli|carcinoma embryonale|zarodkow|wnętrost|ginekomast|teratoma', 'jadro')]

B['gleason'] = ('Skala Gleasona i grupy ISUP – cała skala', T(['Wzór', 'Obraz gruczołów'], [
    ['1–2', 'duże, jednakowe, dobrze odgraniczone gruczoły (dziś praktycznie nie rozpoznawane w biopsji)'],
    ['3', 'pojedyncze, dobrze wykształcone gruczoły naciekające między prawidłowymi'],
    ['4', 'zlane, źle wykształcone, sitowate gruczoły'],
    ['5', 'brak gruczołów: lite pola, pojedyncze komórki, martwica comedo'],
]) + T(['Grupa ISUP', 'Suma Gleasona', 'Rokowanie'], [
    ['1', '≤ 6 (3+3)', 'najlepsze'], ['2', '7 (3+4)', ''], ['3', '7 (4+3)', 'gorsze niż 3+4'], ['4', '8 (4+4, 3+5, 5+3)', ''], ['5', '9–10', 'najgorsze'],
]) + '<p>Ocenia się <b>architekturę</b> (nie cytologię): suma = wzór najczęstszy + drugi co do częstości (w biopsji – najczęstszy + najwyższy). 1 = najlepiej zróżnicowany, 5 = najgorzej. Pierwsza liczba w nawiasie to wzór dominujący.</p>')
R += [(r'gleason|isup', 'gleason')]

B['prostata'] = ('Prostata – BPH, PIN i rak', T(['', 'BPH', 'Rak'], [
    ['Strefa', 'przejściowa (okołocewkowa)', 'obwodowa (ok. 70%), tylno-boczna'],
    ['Przyczyna', 'DHT (5α-reduktaza) → rozrost gruczołów i podścieliska', 'wiek, rasa, rodzinnie, BRCA2; zależny od androgenów'],
    ['Komórki podstawne', 'zachowane (p63+, CK 34βE12+)', 'brak; AMACR+'],
    ['Objawy', 'LUTS: częstomocz, nykturia, słaby strumień; zaleganie, zakażenia, kamica', 'późno; twardy guzek per rectum'],
    ['Związek z rakiem', 'nie jest stanem przedrakowym', 'prekursor: HG-PIN'],
]) + '<p>PSA wytwarza prawidłowy i nowotworowy nabłonek – rośnie też w BPH, zapaleniu, po zabiegach (górna granica ok. 4 ng/ml). Rak: najczęściej gruczolakorak zrazikowy (acinar); fuzja TMPRSS2-ERG; przerzuty do węzłów miednicznych i kości (kręgosłup lędźwiowy, miednica – osteoblastyczne).</p>')
R += [(r'prostat|stercz|\bpsa\b|\bpin\b|amacr|bph', 'prostata')]

B['pracie'] = ('Zmiany prącia', T(['Zmiana', 'Cechy'], [
    ['Choroba Bowena', 'rak in situ (HSIL) na trzonie prącia / mosznie, starsi; szara, łuszcząca się blaszka'],
    ['Erytroplazja Queyrata', 'rak in situ na żołędzi / napletku; czerwona, aksamitna plamka'],
    ['Grudkowatość bowenoidalna (papulosis bowenoides)', 'młodzi, aktywni seksualnie; liczne grudki; HPV 16; często samoistna regresja'],
    ['Kłykciny kończyste', 'HPV 6, 11; akantoza, koilocyty'],
    ['Rak płaskonabłonkowy', '&gt; 60 lat; czynniki: brak obrzezania, stulejka (phimosis), HPV, palenie; przerzuty do węzłów pachwinowych'],
]))
R += [(r'prąci|penis|bowen|queyrat|phimosis|stulejk', 'pracie')]

B['znamiona'] = ('Znamiona barwnikowe', T(['Znamię', 'Cechy'], [
    ['Łączące (junctional)', 'gniazda na granicy skórno-naskórkowej'],
    ['Złożone (compound)', 'gniazda w naskórku i skórze właściwej'],
    ['Skórne (intradermal)', 'gniazda tylko w skórze właściwej; dojrzewanie w głąb'],
    ['Błękitne', 'dendrytyczne melanocyty głęboko w skórze właściwej, sinoniebieski kolor'],
    ['Spitz', 'dzieci i młodzi, twarz i kończyny; duże komórki epitelioidne i wrzecionowate; ciałka Kamino; znamię Reeda = barwnikowa odmiana Spitz'],
    ['Halo (Suttona)', 'biała obwódka, naciek limfocytów'],
    ['Dysplastyczne', '&gt; 6 mm, nieregularne; liczne → zwiększone ryzyko czerniaka'],
]))
R += [(r'znami|naevus|nevus|kamino|spitz|reed', 'znamiona')]

B['czerniak'] = ('Czerniak – typy, ABCDE, rokowanie', T(['Typ', 'Cechy'], [
    ['Szerzący się powierzchownie', 'najczęstszy; długa faza horyzontalna; tułów, kończyny'],
    ['Guzkowy', 'od razu faza wertykalna; szybki wzrost; najgorsze rokowanie; często nie spełnia A, B, C'],
    ['Lentigo maligna', 'twarz starszych osób, lata rośnie in situ'],
    ['Akralny', 'dłonie, podeszwy, pod paznokciami; ludzie ciemnoskórzy'],
]) + '<p><b>ABCDE:</b> asymetria, nieregularne brzegi, różne kolory, średnica &gt; 6 mm, ewolucja. <b>IHC:</b> S100, SOX10, Melan-A, HMB-45, wimentyna +; cytokeratyna, LCA –. <b>Rokowanie:</b> grubość Breslowa (najważniejsza), owrzodzenie, mitozy, węzeł wartowniczy; gorzej: mężczyźni, starsi, lokalizacja na tułowiu, głowie, szyi i akralna. Mutacja BRAF V600E – kwalifikacja do leczenia celowanego.</p>')
R += [(r'czerniak|melanom|abcde|lentigo', 'czerniak')]

B['clark'] = ('Skala Clarka – cała skala', T(['Poziom', 'Głębokość nacieku'], [
    ['I', 'naskórek (in situ)'],
    ['II', 'warstwa brodawkowata skóry właściwej – nacieka, ale jej nie wypełnia'],
    ['III', 'wypełnia warstwę brodawkowatą do granicy z siateczkowatą'],
    ['IV', 'warstwa siateczkowata'],
    ['V', 'tkanka podskórna'],
]) + '<p>Clark ocenia anatomiczną głębokość (dziś mniej ważny niż Breslow).</p>')
R += [(r'clark|głębokości nacieku', 'clark')]

B['breslow'] = ('Grubość wg Breslowa – cała skala', '<p>Mierzona w mm od warstwy ziarnistej naskórka do najgłębszego punktu nacieku; najważniejszy czynnik rokowniczy czerniaka.</p>' + T(['Klasyczne progi Breslowa', 'Ryzyko przerzutów'], [
    ['≤ 0,75 mm', 'niskie'], ['0,76–1,5 mm', 'pośrednie'], ['1,51–4,0 mm', 'duże'], ['&gt; 4,0 mm', 'bardzo duże'],
]) + T(['Obecna klasyfikacja pT (AJCC)', 'Grubość'], [
    ['pTis', 'in situ'], ['pT1', '≤ 1,0 mm'], ['pT2', '1,01–2,0 mm'], ['pT3', '2,01–4,0 mm'], ['pT4', '&gt; 4,0 mm'],
]) + '<p>Każde pT dzieli się na a (bez owrzodzenia) i b (z owrzodzeniem).</p>')
R += [(r'breslow|głębokości nacieku', 'breslow')]

B['raki_skory'] = ('Raki skóry – porównanie', T(['', 'Podstawnokomórkowy (BCC)', 'Płaskonabłonkowy (SCC)', 'Z komórek Merkla'], [
    ['Częstość', 'najczęstszy nowotwór skóry', 'drugi', 'rzadki'],
    ['Wiek / miejsce', 'starsi; twarz nad linią kącik ust–ucho', 'starsi; twarz, uszy, grzbiety rąk', '&gt; 70 lat; głowa i szyja, kończyny'],
    ['Przyczyny', 'UV, Gorlin (PTCH1, szlak Hedgehog), arsen, promieniowanie', 'UV, rogowacenie słoneczne, Bowen, immunosupresja, blizny, przewlekłe owrzodzenia, XP', 'poliomawirus MCPyV, UV, immunosupresja'],
    ['Mikro', 'gniazda komórek jak podstawne, palisada, szczeliny', 'perły rogowe, mostki międzykomórkowe', 'małe okrągłe komórki, CK20 kropkowo przy jądrze'],
    ['Przerzuty', 'bardzo rzadko; rośnie miejscowo niszcząco', 'rzadko (częściej z blizn i owrzodzeń)', 'często, wcześnie do węzłów'],
]) + '<p>Stany przedrakowe skóry: rogowacenie słoneczne, choroba Bowena, xeroderma pigmentosum. Keratoacanthoma – szybko rosnący, kraterowaty, często samoistnie się cofa.</p>')
R += [(r'podstawnokom|basocell|płaskonabłonkow\w* skóry|planoepitheliale cut|merkl|neuroendokryn\w* skóry|keratoacanth|rogowiak|keratosis solaris|rogowacen\w* słon|pinkus|arning|gorlin|xeroderma', 'raki_skory')]

B['tarczyca_raki'] = ('Raki tarczycy – porównanie', T(['', 'Brodawkowaty', 'Pęcherzykowy', 'Rdzeniasty', 'Anaplastyczny'], [
    ['Odsetek', 'ok. 80%, najczęstszy', 'ok. 10–15%', 'ok. 5%', '&lt; 5%'],
    ['Komórka', 'pęcherzykowa', 'pęcherzykowa', 'komórki C', 'pęcherzykowa (odróżnicowanie)'],
    ['Wiek', '20–50 lat (też dzieci)', '40–60 lat', 'sporadyczny 50–60; w MEN2 młodzi', '&gt; 60 lat'],
    ['Rozpoznanie', 'jądra: puste, rowki, wtręty; brodawki; ciałka piaszczakowate', 'naciek torebki i / lub naczyń', 'gniazda, amyloid w podścielisku', 'olbrzymie, wrzecionowate komórki, martwica'],
    ['Szerzenie', 'chłonką (węzły szyi)', 'krwią (kości, płuca)', 'węzły i krew', 'szybki naciek szyi'],
    ['Ryzyko / genetyka', 'promieniowanie; BRAF V600E, RET/PTC', 'niedobór jodu; RAS, PAX8-PPARγ', 'RET (MEN2A, MEN2B)', 'TP53'],
    ['Marker', 'tyreoglobulina, TTF-1', 'tyreoglobulina, TTF-1', 'kalcytonina, CEA, chromogranina; Tg –', 'często wszystkie –'],
    ['Rokowanie', 'bardzo dobre', 'dobre', 'pośrednie', 'bardzo złe (miesiące)'],
]) + '<p>Mikrorak brodawkowaty: ≤ 1 cm. NIFTP: otorbiony guz o jądrach jak w raku brodawkowatym, bez inwazji – praktycznie łagodny. Gruczolak pęcherzykowy vs rak: tylko naciek torebki / naczyń (nie cytologia) – dlatego BAC nie rozróżnia.</p>')
R += [(r'tarczy|thyre|thyro|papillare|folliculare|medullare(?!.*mamm)|anaplast|kalcyton|tyreoglob|niftp|\bttf', 'tarczyca_raki')]

B['bethesda_tarczyca'] = ('System Bethesda – cytologia (BAC) tarczycy, cała skala', T(['Kategoria', 'Rozpoznanie', 'Ryzyko raka'], [
    ['I', 'niediagnostyczne / niezadowalające', '–'],
    ['II', 'łagodne (np. guzek koloidowy, zapalenie)', 'bardzo niskie'],
    ['III', 'atypia o nieokreślonym znaczeniu (AUS / FLUS)', 'niskie–pośrednie'],
    ['IV', 'nowotwór pęcherzykowy / podejrzenie nowotworu pęcherzykowego', 'pośrednie'],
    ['V', 'podejrzenie nowotworu złośliwego', 'wysokie'],
    ['VI', 'nowotwór złośliwy', 'bardzo wysokie'],
]) + '<p>BAC rozpozna raka brodawkowatego (jądra), rdzeniastego i anaplastycznego, ale nie odróżni gruczolaka od raka pęcherzykowego (kategoria IV).</p>')
R += [(r'bethesda.*tarczy|tarczy.*(bethesda|bac)|bac.*tarczy|biopsj\w* bac', 'bethesda_tarczyca')]

B['zapalenia_tarczycy'] = ('Zapalenia tarczycy – porównanie', T(['', 'Hashimoto', 'De Quervain', 'Riedel', 'Podostre limfocytowe'], [
    ['Przyczyna', 'autoimmunologiczna (anty-TPO, anty-Tg); HLA-DR3/DR5', 'wirusowa, po infekcji dróg oddechowych', 'włóknienie (IgG4)', 'autoimmunologiczna, często poporodowo'],
    ['Tarczyca', 'rozlana, niebolesna', '<b>bolesna</b>, tkliwa', 'twarda „jak drewno”, nieruchoma', 'niebolesna'],
    ['Mikro', 'naciek limfocytów z grudkami chłonnymi, <b>komórki oksyfilne (Hürthle)</b>, włóknienie', 'ziarniniaki z komórkami olbrzymimi, mikroropnie', 'włóknienie poza torebkę', 'naciek limfocytów bez grudek i onkocytów'],
    ['Czynność', 'niedoczynność (najczęstsza przyczyna)', 'nadczynność → niedoczynność → norma', 'niedoczynność', 'przejściowa nadczynność'],
    ['Ryzyko', 'chłoniak B-komórkowy (MALT), rak brodawkowaty', '–', '–', '–'],
]))
R += [(r'hashimoto|quervain|riedl|zapaleni\w* tarczy|oksyfil|onkocyt|hürthle|niedoczynn', 'zapalenia_tarczycy')]

B['guzek'] = ('Guzek tarczycy – kiedy podejrzany', T(['Podejrzany o raka', 'Raczej łagodny'], [
    ['pojedynczy', 'mnogie (wole guzowate)'], ['„zimny” w scyntygrafii', '„gorący”'], ['mężczyzna', 'kobieta'], ['&lt; 20 lub &gt; 70 lat', 'wiek średni'], ['napromienianie szyi', 'brak ekspozycji'], ['twardy, szybko rośnie, węzły, chrypka', 'miękki, ruchomy'],
]))
R += [(r'guzk\w* tarczy|podejrzane', 'guzek')]

B['men'] = ('Zespoły MEN', T(['Zespół', 'Gen', 'Składowe'], [
    ['MEN1', 'MEN1 (menina)', 'przytarczyce (nadczynność), przysadka, trzustka (guzy neuroendokrynne)'],
    ['MEN2A', 'RET', '<b>rak rdzeniasty tarczycy</b>, guz chromochłonny, nadczynność przytarczyc'],
    ['MEN2B', 'RET', '<b>rak rdzeniasty tarczycy</b>, guz chromochłonny, nerwiaki śluzówkowe, sylwetka marfanoidalna (bez nadczynności przytarczyc)'],
]) + '<p>Wspólne dla MEN2A i MEN2B: rak rdzeniasty (prawie 100%), guz chromochłonny, mutacja RET. Profilaktyczna tyreoidektomia u nosicieli.</p>')
R += [(r'\bmen\s?(1|2|ii)|men2|men iia|zespoł\w* rodzinn', 'men')]

B['pheo'] = ('Guz chromochłonny (pheochromocytoma)', '<ul><li>Z komórek chromochłonnych <b>rdzenia nadnerczy</b>; pozanadnerczowy = przyzwojak.</li><li><b>Reguła 10%:</b> 10% obustronnych, 10% pozanadnerczowych, 10% złośliwych, 10% u dzieci, 10% rodzinnych (dziś wiadomo, że uwarunkowań genetycznych jest więcej – MEN2, VHL, NF1, SDH).</li><li>Wydziela katecholaminy → <b>nadciśnienie napadowe</b> lub stałe, bóle głowy, poty, kołatanie serca, bladość; rzadko VIP (biegunki).</li><li>Diagnostyka: metoksykatecholaminy, VMA i HVA w moczu / surowicy.</li><li>Mikro: gniazda komórek („Zellballen”); IHC: <b>chromogranina, synaptofizyna</b> (komórki główne), <b>S100</b> (komórki podporowe), GATA3.</li><li>Jedyny pewny dowód złośliwości: <b>przerzuty</b>.</li></ul>')
R += [(r'chromochłon|pheochrom|koszyczk|katecholamin|vma|wanilinomigdał|przyzwoj', 'pheo')]

B['nadnercza_kora'] = ('Kora nadnerczy – gruczolak vs rak', T(['', 'Gruczolak', 'Rak'], [
    ['Częstość', 'częsty, często przypadkowo wykryty (incydentaloma)', 'rzadki'],
    ['Wielkość', 'zwykle &lt; 5 cm', 'duży (&gt; 5–6 cm, kilkaset g)'],
    ['Czynność', 'zwykle nieczynny; może dawać zespół Cushinga lub Conna', 'często czynny (kortyzol, androgeny – wirylizacja)'],
    ['Mikro', 'żółty, otorebkowany, komórki jak w korze', 'martwica, mitozy, naciek naczyń i torebki'],
]) + '<p>Zespół Cushinga: najczęściej jatrogenny (sterydy), z endogennych – gruczolak przysadki (choroba Cushinga), dalej guzy nadnerczy i ektopowe ACTH (rak drobnokomórkowy płuca).</p>')
R += [(r'kory nadnercz|gruczolak\w* nadnercz|cushing|conn|aldoster', 'nadnercza_kora')]

B['ki67'] = ('Ki-67 i proliferacja', '<p>Ki-67 to białko jądrowe obecne w komórkach w aktywnych fazach cyklu (G1, S, G2, M), brak w G0. Odsetek dodatnich jąder (indeks Ki-67) ocenia się immunohistochemicznie – to najpowszechniejsza metoda oceny proliferacji. W raku piersi: &lt; 20% – luminalny A, ≥ 20% – luminalny B. Inne metody: liczba mitoz, faza S w cytometrii.</p>')
R += [(r'ki-?67|proliferacji komórek rakowych', 'ki67')]
