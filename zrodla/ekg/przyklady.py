"""Prawdziwe zapisy EKG wstawiane do notatki: które, gdzie i z jakim podpisem.

Grupa = (id, rozdział, wstaw przed tym fragmentem HTML, tytuł, zapisy).
Zapis = (odnośnik do źródła, układ, podpis „co widać”).
  odnośnik: p123 = PTB-XL ecg_id, JS… = Chapman–Shaoxing–Ningbo, mitdb/231@3 = baza/rekord@sekunda startu,
            PMC… = ilustracja z publikacji (słownik PUBLIKACJE)
  układ:    '12' = 12 odprowadzeń + II, '12:V1' = 12 odprowadzeń + V1, 'II,V1' = same paski tych odprowadzeń (10 s)
Dane sygnałów robi pobierz_przyklady.py (wynik: ekg/notatka/przyklady/), wstawia je build.py.
"""

GRUPY = [
 # ----- zaburzenia jonowe -----
 ('hiperk', 'elektrolity', '  <h3>Hipokaliemia', 'Hiperkaliemia', [
  ('PMC9981210', 'img', 'K⁺ 9,1 mmol/l (pacjent dializowany). Wysokie, szpiczaste T w V4–V6, poszerzone QRS.'),
  ('PMC8378418', 'img', 'K⁺ 8,5 mmol/l. Wysokie, szpiczaste T w V2–V4, PQ 222 ms, QRS 174 ms o kształcie LBBB. Po wyrównaniu potasu blok zniknął.'),
  ('PMC7651772', 'img', 'K⁺ &gt; 10 mmol/l. Bardzo szeroki QRS zlewa się z T w falę sinusoidalną (czerwona linia w V3), załamków P nie widać. Stan bezpośredniego zagrożenia życia.')]),
 ('hipok', 'elektrolity', '  <h3>Hiperkalcemia i hipokalcemia', 'Hipokaliemia', [
  ('PMC13035373', 'img', 'K⁺ 1,9 mmol/l. Obniżenie ST w II, III i aVF (strzałki) oraz wyraźna fala U w V3–V5 (groty).'),
  ('PMC5358138', 'img', 'K⁺ 1,8 mmol/l. Głębokie obniżenie ST w II, III, aVF i V1–V6, udaje niedokrwienie. Troponina w normie, po uzupełnieniu potasu EKG wróciło do normy.'),
  ('PMC7877088', 'img', 'K⁺ 1,63 mmol/l. Płaskie T i fala U (najlepiej w odprowadzeniach przedsercowych).')]),
 ('hipoca', 'elektrolity', '  <div class="fig strip" data-k="hyperca"', 'Hipokalcemia', [
  ('PMC9974353', 'img', 'Ca²⁺ skorygowany 1,40 mmol/l. Długi, płaski odcinek ST i przez to długi QT (QTc 524 ms), sam T ma zwykłą szerokość.'),
  ('PMC6476131', 'img', 'Ca²⁺ skorygowany &lt; 1,25 mmol/l (niedoczynność przytarczyc). Wydłużony odcinek ST, znacznie wydłużony QTc.'),
  ('PMC10710766', 'img', 'Ciężka hipokalcemia w trakcie leczenia dazatynibem. QTc 503 ms: długi, płaski ST, T zaczyna się późno.')]),
 ('hiperca', 'elektrolity', '  <h3>Magnez', 'Hiperkalcemia', [
  ('PMC12691446', 'img', 'Ca²⁺ całkowity 3,44 mmol/l. Odcinek ST prawie znika, T zaczyna się zaraz za QRS.'),
  ('PMC7102466', 'img', 'Ca²⁺ całkowity 19,4 mg/dl (ok. 4,8 mmol/l). ST praktycznie nie ma, a szybkie wejście w T wygląda jak uniesienie ST w II, III, aVF i V3–V6. Udaje zawał.'),
  ('PMC7402551', 'img', 'Ca²⁺ 17,3 mg/dl (ok. 4,3 mmol/l) i kwasica ketonowa. Uniesienie ST w V2–V4 i aVL (strzałki) bez zmian przeciwstawnych; ustąpiło po wyrównaniu wapnia.')]),
 ('hipomg', 'elektrolity', '  <div class="draw card keepsimple" data-draw="elektrolity"', 'Niedobór magnezu (zwykle razem z innym niedoborem)', [
  ('PMC12883295', 'img', 'Mg²⁺ 0,16 mmol/l i wtórna hipokalcemia. Dzień 1: QTc 469 ms i pobudzenia przedwczesne komorowe; dzień 6, po wyrównaniu: QTc 428 ms, bez ekstrasystoli.'),
  ('PMC6682237', 'img', 'Mg²⁺ 0,8 mEq/l (0,4 mmol/l) i K⁺ 1,8 mmol/l. Obniżenie ST (czerwona strzałka), T zlane z falą U (niebieska), pozornie długi QT.')]),
 # ----- bloki AV, stymulacja -----
 ('avb1', 'bloki', '  <h3>Blok AV II stopnia typu Mobitz I (Wenckebacha)', 'Blok AV I°', [
  ('p209', '12', 'Rytm zatokowy ok. 65/min. Po każdym P jest QRS, ale PQ jest stale wydłużony.'),
  ('p218', '12', 'Rytm zatokowy ok. 85/min. P leży daleko przed QRS, PQ stały i wydłużony.'),
  ('p102', '12', 'Rytm zatokowy ok. 80/min, długi PQ. Dodatkowo obniżenie ST w odprowadzeniach bocznych.')]),
 ('wenck', 'bloki', '  <h3>Blok AV II stopnia typu Mobitz II', 'Blok AV II° Mobitz I (Wenckebach)', [
  ('p1222', '12', 'PQ rośnie z pobudzenia na pobudzenie, po czym jedno P zostaje bez QRS. Pauza krótsza niż 2 × R–R.'),
  ('p14009', '12', 'Dłuższe cykle: kilka pobudzeń z powoli rosnącym PQ, wypadnięcie QRS i znów krótszy PQ po pauzie.'),
  ('JS09577', '12', 'Zespoły QRS w grupach. Porównaj PQ przed pauzą (długi) i po pauzie (krótki).')]),
 ('mobitz2', 'bloki', '  <div class="fig strip" data-k="avb21"', 'Blok AV II° Mobitz II', [
  ('mitdb/231@3', 'II,V1', 'Po trzecim QRS jest P bez QRS. PQ przed pauzą i po niej jest taki sam. W tle okresowy RBBB (V1).'),
  ('JS12440', '12', 'PQ stały, co kilka pobudzeń P nagle nie przewodzi się do komór.')]),
 ('avb21', 'bloki', '  <h3>Blok AV III stopnia (całkowity)', 'Blok AV II° 2:1 i zaawansowany 3:1', [
  ('JS11535', '12:V1', 'Blok 2:1: co drugie P bez QRS (zablokowane P siedzi tuż za T). QRS z RBBB.'),
  ('JS04915', '12:V1', 'Blok 2:1: drugie P chowa się w T. Najlepiej widać je w V1.'),
  ('mitdb/231@118', 'II,V1', 'Blok 2:1: na każdy QRS przypadają dwa P, przewodzi się co drugie. QRS z RBBB.'),
  ('p8048', '12', 'Blok 3:1 (zaawansowany): na jeden QRS przypadają trzy P, jedno chowa się w T. Komory ok. 37/min.')]),
 ('avb3', 'bloki', '  <h3>Stymulacja serca', 'Blok AV III°', [
  ('p959', '12', 'P ok. 98/min, QRS ok. 40/min, każde w swoim tempie. PQ za każdym razem inny.'),
  ('p8911', '12', 'Pełny rozkojarzony rytm: P regularnie, QRS regularnie ok. 38/min, bez związku między nimi.'),
  ('p8620', '12', 'Rytm zastępczy z szerokim QRS ok. 37/min, P wędrują niezależnie przez cały zapis.')]),
 ('pace', 'bloki', '  <h4>Zaburzenia pracy stymulatora', 'Rytm ze stymulatora', [
  ('JS14098', '12', 'VVI: impuls („szpilka”) tuż przed każdym szerokim QRS, ok. 68/min. W tle migotanie przedsionków. Wierzchołki szpilek są przycięte.'),
  ('JS11810', '12', 'Stymulacja przedsionka: szpilka przed P, a QRS wąski, bo przewodzenie do komór jest własne.'),
  ('JS11800', '12:V1', 'Dwie szpilki: pierwsza przed P, druga przed szerokim QRS (V1). Trafiają się też własne, węższe pobudzenia.')]),
 ('noncap', 'bloki', '  <h3>ICD: kardiowerter-defibrylator', 'Nieskuteczna stymulacja', [
  ('PMC4721019', 'img', 'Szpilki (czerwone strzałki) bez QRS po nich: elektroda komorowa się przemieściła (zespół Twiddlera). QRS to własny rytm w bloku całkowitym.'),
  ('PMC6220749', 'img', 'Szpilki przedsionkowe nie wywołują P (pęknięta elektroda przedsionkowa). Własne P i QRS pojawiają się niezależnie od nich.')]),
 # ----- niedokrwienie i zawał -----
 ('stemi', 'zawal', '  <h3>Ewolucja zawału z uniesieniem ST', 'Zawał z uniesieniem ST', [
  ('p12899', '12', 'Ściana dolna: uniesienie ST w II, III, aVF, lustrzane obniżenie w I i aVL.'),
  ('p19269', '12', 'Ściana dolna: uniesienie ST w III i aVF (większe niż w II), obniżenie w I i aVL.'),
  ('p532', '12', 'Ściana dolna: uniesienie ST w II, III, aVF, są już głębokie załamki Q.'),
  ('p1063', '12', 'Ściana przednia: ogromne uniesienie ST w V1–V4, jednocześnie uniesienie w II, III, aVF.'),
  ('p19067', '12', 'Ściana przednia: uniesienie ST V1–V5 z zespołami QS w V1–V3.'),
  ('p5891', '12', 'Ściana przednia: uniesienie ST V2–V5 z zanikiem R.'),
  ('p13913', '12', 'Ściana przednia i boczna: uniesienie ST V1–V5 oraz w I, tachykardia zatokowa.'),
  ('p12509', '12', 'Ściana przednia i boczna: uniesienie ST V2–V5 oraz w I i aVL, Q w I i aVL, niski woltaż w odprowadzeniach kończynowych.')]),
 ('nste', 'zawal', '  <h3>Przebyty zawał', 'Niedokrwienie bez uniesienia ST i obraz Wellensa', [
  ('p20798', '12', 'Poziome obniżenie ST w V3–V6 i II.'),
  ('p6254', '12', 'Obniżenie ST w wielu odprowadzeniach naraz z uniesieniem w aVR.'),
  ('p14247', '12', 'Obniżenie ST i ujemne T w V3–V6 oraz w odprowadzeniach dolnych.'),
  ('p18358', '12', 'Obraz Wellensa: bardzo głębokie, symetryczne ujemne T w V2–V4.'),
  ('p6751', '12', 'Obraz Wellensa: głębokie, symetryczne ujemne T w V2–V5.'),
  ('p17242', '12', 'Ujemne, symetryczne T w V3–V6.')]),
 ('oldmi', 'zawal', '  <h3>Pułapki: co jeszcze unosi ST', 'Przebyty zawał', [
  ('p492', '12', 'Ściana przednia: QS w V1–V3, ST już na linii.'),
  ('p270', '12', 'Przegroda i ściana przednia: QS w V1–V2, brak przyrostu R do V3.'),
  ('p17924', '12', 'Ściana przednia: Q/QS w V1–V3 z utrwalonym ujemnym T.'),
  ('p627', '12', 'Ściana dolna: patologiczne Q w III i aVF, ujemne T w III.'),
  ('p1035', '12', 'Ściana dolna: Q/QS w III i aVF bez uniesienia ST.'),
  ('p1373', '12', 'Ściana dolna: Q w III i aVF z ujemnym T.')]),
 # ----- arytmie -----
 ('af', 'arytmie', '  <h3>Trzepotanie przedsionków (AFL)', 'Migotanie przedsionków', [
  ('p12542', '12', 'Wolne AF (ok. 50/min): brak P, falująca linia, R–R zupełnie nierówne.'),
  ('p8215', '12', 'AF z prawidłową częstością (ok. 80/min).'),
  ('p4117', '12', 'Szybkie AF (ok. 130/min). Przy dużej częstości nierówność R–R łatwo przeoczyć: zmierz kilka odstępów.')]),
 ('afl', 'arytmie', '  <h3>Częstoskurcze nadkomorowe (SVT)', 'Trzepotanie przedsionków', [
  ('p20', '12', 'AFL 2:1: rytm miarowy ok. 140/min, między QRS „zęby piły” w II, III, aVF.'),
  ('p16401', '12', 'AFL 4:1: wyraźna fala F w II, III, aVF, komory ok. 65/min.'),
  ('p1773', '12', 'AFL ze zmiennym przewodzeniem: fala F regularna, R–R nierówne.')]),
 ('svt', 'arytmie', '  <h3>Zespół Wolffa-Parkinsona-White', 'Częstoskurcz nadkomorowy (SVT)', [
  ('JS10189', '12', 'Miarowo ok. 180/min, wąski QRS, brak P przed QRS (w bazie opisany jako AVNRT).'),
  ('JS10332', '12', 'Miarowo ok. 230/min, wąski QRS, obniżenie ST związane z częstością (w bazie opisany jako AVRT).'),
  ('p3267', '12', 'Miarowo ok. 160/min, wąski QRS, P niewidoczne przed QRS.')]),
 ('wpw', 'arytmie', '  <h3>Częstoskurcz komorowy (VT)', 'WPW', [
  ('p9795', '12', 'Krótki PQ, fala delta, QRS w V1 głównie w dół.'),
  ('p10053', '12', 'Krótki PQ i delta; głębokie QS w III udaje przebyty zawał ściany dolnej.'),
  ('p9699', '12', 'QRS dodatni od V1 (typ A), wyraźna fala delta w wielu odprowadzeniach.')]),
 ('vt', 'arytmie', '  <h4>Polimorficzny VT', 'Częstoskurcz komorowy', [
  ('JS45502', '12', 'VT ok. 190/min: miarowo, bardzo szeroki QRS, P niewidoczne.'),
  ('JS11703', '12', 'Początek i koniec napadu: po kilku pobudzeniach zatokowych szeroki, miarowy rytm ok. 180/min.'),
  ('JS19098', '12', 'Nieutrwalony VT: salwa szerokich QRS w trakcie szybkiego rytmu z wąskimi QRS.')]),
 ('tdp', 'arytmie', '  <div class="fig strip" data-k="vf"', 'Torsade de pointes', [
  ('PMC12284911', 'img', 'Zapis z Holtera: długi QT, pobudzenie „R na T” (EAD) i start TdP. Wierzchołki QRS obracają się wokół linii.'),
  ('PMC11470488', 'img', 'Kolejne paski: długi QT, ekstrasystole i długi napad TdP. Metadon i hipokaliemia.'),
  ('PMC11223721', 'img', 'Monitor: po pauzie pobudzenie przedwczesne i napad TdP u osoby z wydłużonym QT.')]),
 ('vf', 'arytmie', '  <div class="draw card keepsimple" data-draw="arytmie"', 'Migotanie komór', [
  ('cudb/cu22@335', 'EKG', 'Pobudzenie przedwczesne trafia w T („R na T”) i od razu zaczyna się VF.'),
  ('cudb/cu25@418', 'EKG', 'Po dwóch pobudzeniach własnych przejście w VF: bezładna fala o zmiennej wysokości i kształcie.'),
  ('vfdb/426@643', 'EKG', 'Początek VF: fala najpierw wyższa, po kilku sekundach drobna.')]),
 # ----- niemiarowości -----
 ('pvc', 'niemiarowosci', '  <div class="fig strip" data-k="pac1"', 'Pobudzenia przedwczesne komorowe (VES)', [
  ('p219', '12', 'Jedno szerokie, przedwczesne pobudzenie pod koniec zapisu, po nim pauza.'),
  ('p255', '12', 'Kilka jednakowych VES (szerokie, w II w dół) na tle rytmu zatokowego.'),
  ('p425', '12', 'VES na początku i między V1–V3 a V4–V6: szeroki QRS, T w przeciwną stronę.')]),
 ('pac', 'niemiarowosci', '  <div class="fig strip" data-k="bigem"', 'Pobudzenia przedwczesne nadkomorowe (SVES)', [
  ('p4478', '12', 'Wąskie QRS pojawiające się za wcześnie, kształt jak pozostałe.'),
  ('p8945', '12', 'Co trzecie pobudzenie to SVES (trigeminia nadkomorowa): wczesne P, wąski QRS.'),
  ('p4684', '12', 'SVES w regularnym układzie, pauza po nich jest niepełna.')]),
 ('bigem', 'niemiarowosci', '  <div class="fig strip" data-k="trigem"', 'Bigeminia komorowa', [
  ('p10355', '12', 'Po każdym prawidłowym QRS szerokie VES, przez cały zapis.'),
  ('p19932', '12', 'Pary: wąski QRS i szeroki VES na przemian.'),
  ('p12644', '12', 'Bigeminia z jedną przerwą w układzie (dwa pobudzenia własne pod rząd).')]),
 ('trigem', 'niemiarowosci', '  <h3>Niemiarowość zatokowa oddechowa', 'Trigeminia komorowa', [
  ('p11861', '12', 'Dwa pobudzenia zatokowe i VES, w kółko.'),
  ('p3759', '12', 'Co trzeci QRS to szersze, wczesne VES.'),
  ('p4126', '12', 'Na początku co trzecie pobudzenie to VES, potem rzadziej.')]),
 ('rsa', 'niemiarowosci', '  <h3>Inne niemiarowości i jak je odróżnić', 'Niemiarowość oddechowa', [
  ('p98', '12', 'R–R stopniowo się skracają i wydłużają, P i PQ bez zmian.'),
  ('p725', '12', 'Falujące R–R, przed każdym QRS takie samo P.'),
  ('p1112', '12', 'Łagodna niemiarowość zatokowa, poza tym EKG prawidłowe.')]),
 ('sab', 'niemiarowosci', '  <div class="fig strip" data-k="wap"', 'Blok zatokowo-przedsionkowy', [
  ('JS12467', '12:V1', 'Nagle wypada cały cykl (P i QRS). Pauza to ok. 2 × R–R.'),
  ('JS12470', '12', 'Dwie pauzy bez P. Są krótsze niż 2 × R–R.'),
  ('JS12471', '12', 'Pobudzenia w grupach, między nimi pauzy bez P, krótsze niż 2 × R–R (układ jak w Wenckebachu zatokowo-przedsionkowym).')]),
 ('wap', 'niemiarowosci', '  <div class="fig strip" data-k="pacbl"', 'Wędrujący rozrusznik', [
  ('JS03041', '12', 'P w II najpierw ujemne, pod koniec zapisu dodatnie, a QRS cały czas ten sam.'),
  ('p1596', '12', 'Na początku P nie widać, potem pojawia się i zbliża kształtem do zatokowego.'),
  ('p1831', '12', 'Zmienny kształt P na pasku II, w środku jedno SVES.')]),
 ('pacbl', 'niemiarowosci', '  <h3>Rozwiązane przykłady: „widzisz X → to Y”', 'Zablokowane SVES', [
  ('JS11589', 'V1,II', 'Po pierwszym QRS przedwczesne P′ w końcu T (V1), bez QRS, potem długa pauza.'),
  ('JS11590', 'V1,II', 'Zniekształcony T po drugim QRS (V1): to P′, które się nie przewiodło.'),
  ('JS11599', 'V1,II', 'P′ tuż za siódmym QRS (V1) i pauza po nim.')]),
 # ----- bloki odnóg i przerosty -----
 ('rbbb', 'przewodzenie', '  <h3>Blok lewej odnogi pęczka Hisa (LBBB)', 'RBBB', [
  ('p621', '12:V1', 'rSR′ w V1, szeroki S w I i V6.'),
  ('p1328', '12:V1', 'Wysokie R′ w V1–V2 z ujemnym T, szeroki S w I i V6.'),
  ('p903', '12:V1', 'Szeroki, dodatni QRS w V1, szeroki S w I i V6, niski woltaż w kończynowych.')]),
 ('lbbb', 'przewodzenie', '  <h3>RBBB i LBBB obok siebie', 'LBBB', [
  ('p338', '12:V1', 'Głębokie S w V1–V3, zazębiony, szeroki R w I, aVL i V6.'),
  ('p286', '12:V1', 'V1–V4 w dół z wtórnym uniesieniem ST, szeroki R w I i aVL.'),
  ('p489', '12:V1', 'Szeroki QRS, V1 w dół, zazębiony R i ujemny T w I i aVL.')]),
 ('hemi', 'przewodzenie', '  <h3>Bloki dwuwiązkowe, „trójwiązkowe” i naprzemienne', 'Hemibloki: LAFB i LPFB', [
  ('p41', '12', 'LAFB: oś mocno w lewo, qR w aVL, rS w II, III i aVF.'),
  ('p226', '12', 'LAFB: dodatni QRS w I i aVL, rS w III i aVF.'),
  ('p235', '12', 'LAFB: wąski QRS, oś w lewo, bradykardia zatokowa.'),
  ('p7419', '12', 'LPFB: oś w prawo, rS w I i aVL, qR w III.'),
  ('p6938', '12', 'LPFB: rS w I i aVL, qR w II, III, aVF.'),
  ('p8007', '12', 'LPFB: S w I, wysokie R w III, wąski QRS.')]),
 ('bifasc', 'przewodzenie', '  <h3>Szeroki QRS: blok odnogi czy coś innego?', 'Bloki dwuwiązkowe', [
  ('p424', '12:V1', 'RBBB + LAFB: dodatni V1, rS w II, III, aVF.'),
  ('p1570', '12:V1', 'RBBB + LAFB: oś daleko w lewo, wysokie R w aVL.'),
  ('p1240', '12:V1', 'RBBB + LAFB z długim PQ.'),
  ('p788', '12:V1', 'RBBB + LPFB: dodatni V1, oś w prawo (aVL w dół, III wysoko).'),
  ('p7769', '12:V1', 'RBBB + LPFB: rS w I i aVL, wysokie R w III.'),
  ('p9926', '12:V1', 'RBBB + LPFB na tle migotania przedsionków, na pasku V1 jedno VES.')]),
 ('aflbbb', 'przewodzenie', '  <h3>Rozwiązane przykłady: „widzisz X → to Y”', 'Rytm + blok: AF z LBBB', [
  ('p598', '12:V1', 'Brak P, nierówne R–R, szeroki QRS w dół w V1. Jedno pobudzenie jest wąskie.'),
  ('p2066', '12:V1', 'AF ok. 70/min i LBBB: R w I, aVL i V6, głębokie S w V1–V4.'),
  ('p1500', '12:V1', 'Szybsze AF z LBBB: odstępy R–R od ok. 0,45 do 1,1 s. Duże wychylenie na początku V1 to artefakt.')]),
 ('lvh', 'przewodzenie', '  <h3>Przerost prawej komory (RVH)', 'LVH', [
  ('p767', '12', 'Bardzo wysokie R w V4–V6 i I, obniżenie ST z ujemnym T (przeciążenie).'),
  ('p1225', '12', 'Wysoki woltaż w V4–V6, skośne obniżenie ST w I, II, V5–V6.'),
  ('p273', '12', 'Głębokie S w V1–V2 i wysokie R w V5–V6 z przeciążeniem.')]),
 ('rvh', 'przewodzenie', '  <div class="draw card keepsimple" data-draw="przewodzenie"', 'RVH', [
  ('p20895', '12:V1', 'Oś w prawo, dominujące R w V1, głębokie S w V5–V6, wysokie, szpiczaste P w II.'),
  ('p4794', '12:V1', 'Dodatni QRS w V1, głębokie S w I i aż do V6, oś w prawo, dodatkowo długi PQ.'),
  ('p14173', '12:V1', 'Wysokie R w V1, oś w prawo, wysokie P, tachykardia.')]),
]

BAZY = {
 'ptbxl': ('PTB-XL 1.0.3', 'https://doi.org/10.13026/kfzx-aw45', 'CC BY 4.0', 'https://creativecommons.org/licenses/by/4.0/', 'Wagner P., Strodthoff N., Bousseljot R. i in.'),
 'chapman': ('ECG-arrhythmia 1.0.0 (Chapman, Shaoxing, Ningbo)', 'https://doi.org/10.13026/wgex-er52', 'CC BY 4.0', 'https://creativecommons.org/licenses/by/4.0/', 'Zheng J., Guo H., Chu H.'),
 'mitdb': ('MIT-BIH Arrhythmia Database', 'https://doi.org/10.13026/C2F305', 'ODC-BY 1.0', 'https://opendatacommons.org/licenses/by/1-0/', 'Moody G. B., Mark R. G.'),
 'cudb': ('CU Ventricular Tachyarrhythmia Database', 'https://doi.org/10.13026/C2X59M', 'ODC-BY 1.0', 'https://opendatacommons.org/licenses/by/1-0/', 'Nolle F. M. i in.'),
 'vfdb': ('MIT-BIH Malignant Ventricular Ectopy Database', 'https://doi.org/10.13026/C22P44', 'ODC-BY 1.0', 'https://opendatacommons.org/licenses/by/1-0/', 'Greenwald S. D.'),
}

CC3, CC4, CC2 = (('CC BY %s' % v, 'https://creativecommons.org/licenses/by/%s/' % v) for v in ('3.0', '4.0', '2.0'))
# PMCID: (plik w zbiorze PMC OA, autorzy i rok, doi, licencja, kadr (x0, y0, x1, y1) w ułamkach obrazu albo None)
PUBLIKACJE = {
 'PMC9981210': ('PMC9981210.1/cureus-0015-00000034437-i01.jpg', 'Biladeau i in. 2023', '10.7759/cureus.34437', CC3, None),
 'PMC8378418': ('PMC8378418.1/cureus-0013-00000016602-i01.jpg', 'Naz i in. 2021', '10.7759/cureus.16602', CC3, (0, .03, 1, 1)),
 'PMC7651772': ('PMC7651772.1/cureus-0012-00000011358-i01.jpg', 'Elmoheen i in. 2020', '10.7759/cureus.11358', CC3, (0, .25, 1, 1)),
 'PMC13035373': ('PMC13035373.1/cureus-0018-00000104451-i01.jpg', 'Iwasaki i in. 2026', '10.7759/cureus.104451', CC4, (.06, .08, .93, .92)),
 'PMC5358138': ('PMC5358138.1/cr-03-236-g001.jpg', 'Petrov i in. 2012', '10.4021/cr222w', CC2, None),
 'PMC7877088': ('PMC7877088.1/13256_2020_2644_Fig1_HTML.jpg', 'Cao i in. 2021', '10.1186/s13256-020-02644-x', CC4, None),
 'PMC9974353': ('PMC9974353.1/cureus-0015-00000034352-i01.jpg', 'Miyao i in. 2023', '10.7759/cureus.34352', CC3, (0, 0, 1, .5)),
 'PMC6476131': ('PMC6476131.1/CRIC2019-4851073.001.jpg', 'Ashwin Reddy 2019', '10.1155/2019/4851073', CC4, None),
 'PMC10710766': ('PMC10710766.1/cureus-0015-00000048555-i03.jpg', 'Shiroshita i in. 2023', '10.7759/cureus.48555', CC4, None),
 'PMC12691446': ('PMC12691446.1/diagnostics-15-03034-g003.jpg', 'Zhai i in. 2025', '10.3390/diagnostics15233034', CC4, None),
 'PMC7102466': ('PMC7102466.1/CRIEM2020-4159526.002.jpg', 'Abugroun i in. 2020', '10.1155/2020/4159526', CC4, None),
 'PMC7402551': ('PMC7402551.1/cureus-0012-00000009001-i01.jpg', 'Ahmed i in. 2020', '10.7759/cureus.9001', CC3, None),
 'PMC12883295': ('PMC12883295.1/luag007f1.jpg', 'Aotani i in. 2026', '10.1210/jcemcr/luag007', CC4, None),
 'PMC6682237': ('PMC6682237.1/cpcem-3-211-g001.jpg', 'Schell i in. 2019', '10.5811/cpcem.2019.3.42062', CC4, None),
 'PMC4721019': ('PMC4721019.1/13104_2015_1818_Fig2_HTML.jpg', 'Salahuddin i in. 2016', '10.1186/s13104-015-1818-0', CC4, None),
 'PMC6220749': ('PMC6220749.1/CRIC2018-4192964.001.jpg', 'Khattak i in. 2018', '10.1155/2018/4192964', CC4, None),
 'PMC12284911': ('PMC12284911.1/cureus-0017-00000086577-i01.jpg', 'Dzebu i in. 2025', '10.7759/cureus.86577', CC4, None),
 'PMC11470488': ('PMC11470488.1/10.1177_23247096241286373-fig6.jpg', 'Lopez i in. 2024', '10.1177/23247096241286373', CC4, None),
 'PMC11223721': ('PMC11223721.1/cureus-0016-00000061640-i02.jpg', 'Yamashita i in. 2024', '10.7759/cureus.61640', CC4, None),
}
