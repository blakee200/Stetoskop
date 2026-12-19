"""Pytania z puli (tylko jednoznacznie rozbite na stwierdzenia 1.–4.), wygenerowane z pula.html 19.12.2026. Edytuj tu, potem python3 build.py."""
from helpers import S

A = [
  # pula nr 2
  S(0, '19.12.2023 (1 termin) – pyt. 1', 'Do niedorozwoju umysłowego dochodzi w:', [
    ('fenyloketonurii', True, 'PKU: uszkodzenie OUN, upośledzenie umysłowe.'),
    ('tyrozynemii typu II', True, 'tyrozynemia typu II: łagodny niedorozwój umysłowy.'),
    ('homocystynurii', True, 'homocystynuria: niedorozwój umysłowy, napady padaczkowe.'),
    ('alkaptonurii', False, 'alkaptonuria: ochronoza i artropatia, bez niedorozwoju umysłowego (dlatego b–e są błędne).'),
  ], u=False, nr=2),
  # pula nr 3
  S(0, '19.12.2023 (1 termin) – pyt. 2', 'Fenyloketonuria matczyna:', [
    ('jest nasileniem objawów ze strony układu nerwowego u kobiety z PKU w ciąży', False, 'PKU matczyna to zespół wad u dziecka, a nie nasilenie objawów u matki.'),
    ('często występują w niej wady serca', True, 'u dziecka wady wrodzone (głównie serca i układu kostnego).'),
    ('dieta kobiety ciężarnej z PKU nie ma wpływu na jej wystąpienie', False, 'dieta (Phe 120–360 μmol/l w ciąży i przy planowaniu ciąży) chroni płód.'),
    ('jest zespołem wad u dziecka kobiety z potwierdzoną PKU', True, 'to zespół wad u dziecka kobiety z potwierdzoną PKU.'),
  ], u=False, nr=3),
  # pula nr 6
  S(1, '19.12.2023 (1 termin) – pyt. 3', 'Wzrostu stężenia kwasu moczowego w surowicy spodziewamy się u pacjenta:', [
    ('66-letniego mężczyzny z zespołem metabolicznym', True, 'zespół metaboliczny, otyłość androidalna: ↑ UA.'),
    ('z rozsianą chorobą nowotworową', True, 'choroba nowotworowa: zwiększona przemiana kwasów nukleinowych, zespół lizy guza.'),
    ('z niewydolnością nerek', True, 'niewydolność nerek: ↓ wydalanie UA.'),
    ('z nasilonymi zmianami łuszczycowymi', True, 'łuszczyca jest na slajdzie wśród przyczyn hiperurykemii.'),
  ], u=False, nr=6),
  # pula nr 11
  S(2, 'Kolokwium 1 (docx, bez daty) – pyt. 16 i 21', 'Cukrzyca typu 1:', [
    ('przeciwciała przeciw GAD', True, 'anty-GAD65, IAA, IA-2, ZnT8.'),
    ('u chorego i w rodzinie mogą występować choroby autoimmunologiczne', True, 'autoimmunizacja, rodzinne występowanie chorób autoimmunologicznych.'),
    ('ostry początek', True, 'nagły początek, skłonność do kwasicy ketonowej.'),
    ('leczona insuliną albo lekami nieinsulinowymi', False, 'bezwzględny niedobór insuliny: konieczna insulina, nie same leki nieinsulinowe.'),
  ], u=False, nr=11),
  # pula nr 13
  S(2, '19.12.2023 (1 termin) – pyt. 4', 'Dla cukrzycy typu 2 typowe jest:', [
    ('otyłość', True, 'otyłość jest typowa dla DM2.'),
    ('skłonność do kwasicy ketonowej', False, 'skłonność do kwasicy ketonowej to cecha DM1.'),
    ('często podstępny początek', True, 'początek często podstępny.'),
    ('wiele specyficznych autoprzeciwciał (anty-GAD65, IAA, IA-2)', False, 'w DM2 brak przeciwciał przeciw komórkom wysp.'),
  ], u=False, nr=13),
  # pula nr 15
  S(2, 'Kolos-1 test Moodle (bez daty) – pyt. 2', 'Do typowych objawów hiperglikemii zaliczamy:', [
    ('skąpomocz', False, 'skąpomocz; w hiperglikemii wielomocz.'),
    ('wielomocz', True, 'wielomocz.'),
    ('polidypsja', True, 'polidypsja.'),
    ('zmniejszone pragnienie', False, 'pragnienie jest zwiększone.'),
    ('utrata masy ciała', True, 'utrata masy ciała (głównie DM1).'),
  ], u=False, nr=15),
  # pula nr 18
  S(4, 'Kolokwium 1 (docx, bez daty) – pyt. 7', 'Hipercholesterolemia rodzinna:', [
    ('w homozygotycznej przedwczesna miażdżyca – niedokrwienie serca w 2–3 dekadzie życia', True, 'homozygota: bardzo wczesna miażdżyca, ChNS w 2.–3. dekadzie życia.'),
    ('w badaniu podmiotowym brak objawów', False, 'są żółtaki ścięgien (Achillesa, prostowników palców) i rąbek starczy rogówki.'),
    ('wzrost LDL najczęściej związany z zaburzeniem receptora lub liganda', True, 'defekt receptora LDL lub ligandu (apoB-100) – wzrost LDL.'),
    ('najrzadsza choroba monogenowa w populacji polskiej', False, 'heterozygotyczna FH ok. 1/250, czyli jedna z częstszych chorób monogenowych.'),
  ], u=False, nr=18),
  # pula nr 19
  S(4, 'Kolokwium 1 (docx, bez daty) – pyt. 13', 'Dyslipidemia aterogenna:', [
    ('hipertriglicerydemia', True, 'hipertriglicerydemia.'),
    ('najczęstsza dyslipidemia', False, '2. Niepewne – slajd: w praktyce klinicznej najczęściej: hipercholesterolemia, dyslipidemia aterogenna, HTG, Lp(a); wprost „najczęstsza” nie pada.'),
    ('niskie HDL', True, 'niskie HDL (triada: ↑ TG, ↓ HDL, małe gęste LDL).'),
    ('charakterystyczne objawy: żółtaki powiek, ścięgien, rąbek rogówki', False, 'żółtaki i rąbek rogówki są w FH; w dyslipidemii aterogennej brak charakterystycznych objawów.'),
  ], u=True, nr=19),
  # pula nr 20
  S(4, '19.12.2023 (1 termin) – pyt. 7', 'Wskaż POPRAWNE dopasowania defektu apolipoproteiny do zaburzenia:', [
    ('ApoCII – rodzinny zespół chylomikronemii', True, 'defekt apoCII (lub LPL) → chylomikronemia.'),
    ('ApoE – rodzinna dysbetalipoproteinemia', True, 'defekt apoE → rodzinna dysbetalipoproteinemia.'),
    ('ApoB-100 – hipercholesterolemia rodzinna', True, 'apoB-100: zmniejszone powinowactwo do receptora LDL → FH.'),
    ('ApoE – choroba remnantów', True, 'choroba remnantów = dysbetalipoproteinemia (apoE).'),
  ], u=False, nr=20),
  # pula nr 23
  S(3, 'Kolokwium 1 (docx, bez daty) – pyt. 3', 'Hipoglikemia w przebiegu cukrzycy – wskaż stwierdzenia prawdziwe:', [
    ('częściej występuje w cukrzycy typu 1', True, 'częściej w DM1 (insulina).'),
    ('objawy są spowodowane nadmiernym wydzielaniem amin katecholowych i działaniem hipoglikemii na OUN', True, 'objawy adrenergiczne (tachykardia, drżenie, pot, lęk, głód) + neuroglikopenia.'),
    ('objawy (pocenie itp.) nie występują u osób długo chorych', False, 'zbyt kategoryczne (slajd nie podaje takiej zasady); u długo chorych objawy mogą być jedynie osłabione.'),
    ('występuje u osób leczonych zbyt niskimi dawkami insuliny/leków', False, 'hipoglikemia wynika z zbyt wysokich dawek insuliny/leków względem posiłku i wysiłku.'),
  ], u=True, nr=23),
  # pula nr 24
  S(3, '19.12.2023 (1 termin) – pyt. 5', 'Do objawów neuropatii cukrzycowej zaliczamy:', [
    ('parestezje', True, 'parestezje (polineuropatia czuciowo-ruchowa).'),
    ('biegunki i zaparcia', True, 'biegunki i zaparcia (neuropatia autonomiczna przewodu pokarmowego).'),
    ('niedowłady mięśni', True, 'niedowłady mięśni.'),
    ('zaburzenia zmysłu smaku', True, 'zaburzenia/osłabienie zmysłu smaku (neuropatia układu wegetatywnego).'),
  ], u=False, nr=24),
  # pula nr 27
  S(3, 'Kolos-1 test Moodle (bez daty) – pyt. 17', 'Do stanów przedcukrzycowych zaliczamy:', [
    ('nieprawidłowa glikemia 2 h po posiłku', False, '1. Niejednoznaczne – „glikemia po posiłku” nie jest kryterium (IGT mierzy się w 120 min OGTT).'),
    ('nieprawidłowa tolerancja glukozy', True, 'IGT 140–199 mg/dl w 120 min.'),
    ('nieprawidłowa glikemia na czczo', True, 'IFG 100–125 mg/dl.'),
    ('insulinooporność', False, 'insulinooporność nie jest kryterium.'),
    ('glukoza w moczu', False, 'glukozuria nie jest kryterium.'),
  ], u=False, nr=27),
  # pula nr 29
  S(3, 'Kolos-1 test Moodle (bez daty) – pyt. 7', 'Czynniki ryzyka cukrzycy ciążowej to:', [
    ('pierwsza ciąża', False, 'pierwsza ciąża nie jest czynnikiem.'),
    ('uprzednie urodzenie dziecka > 3,5 kg', False, 'próg to dziecko > 4000 g, nie 3,5 kg.'),
    ('nadciśnienie tętnicze', True, 'nadciśnienie tętnicze.'),
    ('urodzenie noworodka z wadą rozwojową', True, 'urodzenie noworodka z wadą rozwojową.'),
    ('urodzenie uprzednio wcześniaka', False, 'wcześniak nie jest na liście.'),
  ], u=False, nr=29),
  # pula nr 32
  S(6, '19.12.2023 (1 termin) – pyt. 24', 'Wysiłek fizyczny:', [
    ('przy umiarkowanym tętno 75–100', False, '75–100/min to mała intensywność; umiarkowana 100–125.'),
    ('jest głównym czynnikiem ryzyka zespołu metabolicznego', False, 'głównym czynnikiem ryzyka jest brak aktywności.'),
    ('powoduje wzrost przepływu krwi przez nerki', False, 'podczas wysiłku przepływ przez nerki maleje.'),
    ('zapobiega osteoporozie', True, 'poprawa uwapnienia kości, ↓ ryzyka osteoporozy.'),
  ], u=False, nr=32),
  # pula nr 33
  S(7, '19.12.2023 (1 termin) – pyt. 8', 'Zaznacz działanie angiotensyny II na układ sercowo-naczyniowy:', [
    ('wzrost uwalniania wazopresyny', True, '↑ uwalnianie wazopresyny.'),
    ('wzrost syntezy NO w śródbłonku', False, 'AngII hamuje syntezę NO.'),
    ('działanie arytmogenne', True, 'działanie inotropowo dodatnie i arytmogenne.'),
    ('wzrost aktywności fibrynolitycznej', False, 'hamuje aktywność fibrynolityczną.'),
  ], u=False, nr=33),
  # pula nr 34
  S(7, '19.12.2023 (1 termin) – pyt. 10', 'Przełom nadciśnieniowy może doprowadzić do ciężkich powikłań narządowych. Zaliczamy do nich:', [
    ('udar krwotoczny', True, 'udar krwotoczny jest typowym powikłaniem narządowym przełomu.'),
    ('rozwarstwienie aorty', True, 'rozwarstwienie aorty – typowe powikłanie przełomu.'),
    ('ostry zespół wieńcowy', True, 'ostry zespół wieńcowy – typowe powikłanie przełomu.'),
    ('encefalopatię nadciśnieniową', True, 'encefalopatia nadciśnieniowa – typowe powikłanie (także rzucawka, obrzęk płuc).'),
  ], u=False, nr=34),
  # pula nr 35
  S(7, '19.12.2023 (1 termin) – pyt. 9', 'Nadciśnienie tętnicze naczyniowo-nerkowe:', [
    ('przyczyną może być miażdżyca tętnic nerkowych', True, 'miażdżyca tętnic nerkowych.'),
    ('towarzyszy mu hiperkaliemia', False, 'typowa hipokaliemia.'),
    ('przy dysplazji włóknisto-mięśniowej podobne zmiany mogą dotyczyć tętnic innych narządów', True, 'dysplazja włóknisto-mięśniowa może współistnieć w innym obszarze naczyniowym.'),
    ('łatwo się leczy, zwłaszcza inhibitorami RAA', False, 'NT ciężkie i oporne; po ACE-I/ARB może dojść do pogorszenia czynności nerek.'),
  ], u=False, nr=35),
  # pula nr 36
  S(8, '19.12.2023 (1 termin) – pyt. 11', 'Ostry zespół wieńcowy może być wywołany:', [
    ('zakrzepem na blaszce miażdżycowej z nadżerką', True, 'zakrzep na blaszce z nadżerką (ok. 1/3).'),
    ('zapaleniem ściany tętnicy wieńcowej', True, 'zapalenie ściany tętnicy (zakażenie).'),
    ('zakrzepem na pękniętej blaszce', True, 'zakrzep na pękniętej blaszce (ok. 2/3).'),
    ('postępującym dużym zwężeniem tętnicy wieńcowej', True, 'postępujące duże zwężenie bez zakrzepu (np. restenoza).'),
  ], u=False, nr=36),
  # pula nr 41
  S(9, '19.12.2023 (1 termin) – pyt. 16', 'Rozkurczowa niewydolność serca częściej związana jest z fenotypem pacjenta:', [
    ('płeć żeńska', True, 'kobiety.'),
    ('płeć męska', False, 'płeć męska częstsza w skurczowej NS.'),
    ('otyłość', True, 'otyłość.'),
    ('wada serca', False, 'wada serca nie jest typowa; częściej nadciśnienie i migotanie przedsionków.'),
  ], u=False, nr=41),
  # pula nr 42
  S(9, '19.12.2023 (1 termin) – pyt. 14', 'Występujące u pacjentów z przewlekłą niewydolnością serca upośledzenie kurczliwości może być związane z:', [
    ('zwiększonym obciążeniem następczym', True, 'zwiększone obciążenie następcze.'),
    ('zwłóknieniem mięśnia sercowego', True, 'zwłóknienie mięśnia.'),
    ('blizną po zawale', True, 'blizna po zawale.'),
    ('płodowymi postaciami miozyny', True, 'płodowy fenotyp: postacie płodowe miozyny, zmiana powinowactwa troponiny do wapnia.'),
  ], u=False, nr=42),
  # pula nr 44
  S(10, 'Kolokwium 1 (docx, bez daty) – pyt. 5', 'Makrofagi:', [
    ('ekspresja MHC I i II', True, 'MHC I i II.'),
    ('prezentacja tylko MHC II', False, 'prezentują też MHC I.'),
    ('wysoka zdolność do ruchu i fagocytozy', True, 'ruchliwe, fagocytują.'),
    ('we krwi występują jako megalocyty', False, 'krążąca forma to monocyty.'),
  ], u=False, nr=44),
  # pula nr 55
  S(10, '19.12.2023 (1 termin) – pyt. 20', 'Choroby autoimmunologiczne:', [
    ('najczęściej nieustalona etiologia', True, 'etiologia najczęściej nieustalona.'),
    ('narządowo nieswoiste – zwykle nadwrażliwość typu II', False, 'narządowo nieswoiste: typ III.'),
    ('uszkodzenie tkanek w przewlekłym zapaleniu', True, 'przewlekłe zapalenie.'),
    ('najczęściej niewłaściwe formowanie limfocytów w szpiku', False, 'defekt selekcji w grasicy i obwodzie.'),
  ], u=True, nr=55),
]
