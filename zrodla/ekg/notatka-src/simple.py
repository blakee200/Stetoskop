# Treść trybu prostego („złoty środek”): sekcja -> HTML (wstawiany po <h2>/<h1>)
B = '<div class="sbadge">Tryb prosty · to samo zrozumienie, prostszymi słowami</div>'
def IT(rows):  # „widzisz → to jest”
    return '<div class="ifthen"><div class="ih">Widzisz…</div><div class="ih">…to jest</div>' + ''.join(f'<div class="iw">{a}</div><div class="ir">{b}</div>' for a, b in rows) + '</div>'
def F(k, cap):
    return f'<figure class="sch" data-sch="{k}"><figcaption>{cap}</figcaption></figure>'
def E(k, cap, l='12', more=''):
    return f'<div class="fig" data-k="{k}" data-l="{l}" data-cap="{cap}"{more}></div>'
def CH(title, steps):  # łańcuch przyczynowo-skutkowy
    return f'<div class="chain"><div class="chh">{title}</div><ol>' + ''.join(f'<li>{s}</li>' for s in steps) + '</ol></div>'
def D(rows):  # definicje
    return '<dl class="defs">' + ''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a, b in rows) + '</dl>'

S = {}
# ======================= START =======================
S['start'] = B + '''
<p class="lead">To jest cała notatka, tylko opowiedziana prościej. Zostają definicje, normy i to, <b>dlaczego</b> coś wygląda tak, a nie inaczej (łańcuchy „przyczyna → co się dzieje w sercu → co widać w EKG”). Znikają tylko szczegóły, których nie potrzebujesz do zrozumienia i rozpoznania zapisu.</p>
''' + F('cykl', 'Jedno uderzenie serca na EKG. Każdy kawałek krzywej to inny etap pracy serca.') + '''
<h3>Jak czytać każdy zapis (zawsze w tej kolejności)</h3>
<ol class="steps">
<li><div><b>Rytm:</b> czy przed każdym QRS jest P i po każdym P jest QRS? Czy odstępy R–R są równe? Jeśli tak i P jest dodatni w II, to rytm zatokowy.</div></li>
<li><div><b>Częstość:</b> 300 podzielić przez liczbę dużych kratek między dwoma R (przy niemiarowym rytmie: liczba QRS na 10 s × 6).</div></li>
<li><div><b>Oś:</b> czy QRS w I i aVF jest głównie w górę, czy w dół.</div></li>
<li><div><b>P:</b> czy jest, jaki ma kształt (garb „M” = lewy przedsionek, wysoki szpic = prawy).</div></li>
<li><div><b>PQ:</b> norma 0,12–0,20 s. Dłuższy = blok AV, krótszy = myśl o WPW.</div></li>
<li><div><b>QRS:</b> norma &lt; 0,12 s. Szeroki → szukaj przyczyny (blok odnogi, rytm z komory, stymulator, WPW, potas). Sprawdź też Q i wysokość załamków.</div></li>
<li><div><b>ST:</b> czy leży na linii? Uniesienie w grupie odprowadzeń jednej ściany = zawał, dopóki nie udowodnisz inaczej.</div></li>
<li><div><b>T:</b> czy idzie w tę samą stronę co QRS? Szpiczasty, płaski, odwrócony?</div></li>
<li><div><b>QT i fala U:</b> QT krótszy niż połowa RR = OK.</div></li>
<li><div><b>Synteza:</b> poskładaj cechy w rozpoznanie.</div></li>
</ol>
<div class="key"><p><b>Zaliczenie:</b> 10 zapisów, przy każdym w kilku kategoriach (rytm, częstość, oś, przewodzenie AV, QRS, ST-T, inne) wybierasz, co widzisz. Dlatego zawsze idź tym samym schematem, a nie „na oko”. Potem przećwicz w <a href="#zaliczenie">symulatorze</a>.</p></div>
''' + E('normal', 'Prawidłowe EKG: rytm zatokowy ok. 72/min, oś prawidłowa, PQ 0,16 s, QRS 0,09 s. Porównuj z nim każdy inny zapis.')

# ======================= FIZJOLOGIA =======================
S['fizjologia'] = B + '''
<p class="lead">Ten rozdział tłumaczy, skąd w ogóle bierze się krzywa EKG. Jak to zrozumiesz, większość patologii przestanie być listą do wkucia, bo będzie wynikać z logiki.</p>
<h3>1. Komórka w spoczynku i w akcji</h3>
''' + D([('Potencjał spoczynkowy', 'W spoczynku wnętrze komórki serca jest naładowane ujemnie (ok. −90 mV). Dzieje się tak, bo w środku jest dużo potasu (K⁺), błona przepuszcza głównie potas, a on „wycieka” na zewnątrz i zostawia ujemny ładunek w środku.'),
           ('Depolaryzacja', 'Pobudzenie: do komórki wpada sód (Na⁺), wnętrze robi się na chwilę dodatnie, komórka się kurczy.'),
           ('Repolaryzacja', 'Powrót do spoczynku: potas wypływa, komórka „ładuje się” z powrotem przed kolejnym uderzeniem.')]) + '''
<div class="tbl"><table>
<tr><th>Faza w komórce komory</th><th>Co płynie</th><th>Co widać w EKG</th><th>Co to zmienia</th></tr>
<tr><td>0 – start pobudzenia</td><td>sód wpada (Na⁺)</td><td><b>QRS</b></td><td>wolniej (np. dużo potasu, leki) → szerszy QRS</td></tr>
<tr><td>2 – „plateau”</td><td>wapń wpada (Ca²⁺)</td><td><b>odcinek ST</b></td><td>mało wapnia → dłuższy ST, dużo → krótszy</td></tr>
<tr><td>3 – powrót do spoczynku</td><td>potas wypływa (K⁺)</td><td><b>załamek T</b></td><td>wolniej (mało K⁺, leki) → dłuższy QT</td></tr>
<tr><td>4 – spoczynek</td><td>„wyciek” potasu</td><td>linia płaska</td><td>stężenie potasu we krwi</td></tr>
</table></div>
<p><b>Ważne:</b> cały czas pracy komórki komory ≈ odstęp <b>QT</b>. Co wydłuża fazę 2 lub 3, wydłuża QT. Co spowalnia fazę 0, poszerza QRS.</p>
''' + CH('Przykład logiki: hiperkaliemia', ['Dużo potasu we krwi', 'Komórka w spoczynku jest mniej ujemna', 'Część kanałów sodowych „zamyka się na kłódkę”', 'Pobudzenie rozchodzi się wolniej', 'Szeroki QRS, długi PQ, znika P']) + '''
<h3>2. Komórki rozrusznikowe</h3>
<p>Komórki węzła SA (i AV) nie mają stałego spoczynku: same powoli się „ładują”, aż dojdą do progu i odpalą impuls. Dlatego serce bije samo. W węzłach start pobudzenia zależy od <b>wapnia</b> (nie od sodu), więc przewodzenie w węźle AV jest wolne. Stąd leki blokujące wapń (werapamil, diltiazem), β-blokery, digoksyna i adenozyna zwalniają węzeł AV.</p>
''' + CH('Nerw błędny (np. sen, sportowcy)', ['Acetylocholina', 'Węzły „ładują się” wolniej', 'Wolniejszy rytm i wolniejsze przewodzenie AV', 'Bradykardia, czasem blok AV I° albo Wenckebach']) + CH('Układ współczulny (stres, wysiłek)', ['Noradrenalina (receptory β1)', 'Węzły „ładują się” szybciej', 'Szybszy rytm, szybsze przewodzenie', 'Tachykardia, krótszy PQ']) + '''
<p>Hierarchia rozruszników: <b>węzeł SA 60–100/min → łącze AV 40–60/min → komory 20–40/min</b>. Najszybszy rządzi; niższe „budzą się”, dopiero gdy wyższy zawiedzie albo impuls zostanie zablokowany (to rytmy zastępcze).</p>
<h3>3. Refrakcja</h3>
<p>Zaraz po pobudzeniu komórka przez chwilę <b>nie da się pobudzić ponownie</b> (refrakcja bezwzględna, mniej więcej do szczytu T). Potem przez chwilę da się, ale „krzywo” (refrakcja względna, ramię zstępujące T). To niebezpieczny moment:</p>
''' + CH('„R na T”', ['Dodatkowe pobudzenie trafia w ramię zstępujące T', 'Część komórek gotowa, część nie', 'Impuls zaczyna krążyć w kółko', 'VT albo migotanie komór']) + '''
<p>Dlatego kardiowersję zawsze synchronizuje się z QRS, a długi QT (dłuższe „niebezpieczne okno”) grozi torsade de pointes.</p>
<h3>4. Fala w stronę elektrody = wychylenie w górę</h3>
''' + F('kierunek', 'Każde odprowadzenie to „oko”. Prąd idzie do oka → kreska w górę; od oka → w dół; bokiem → pół na pół.') + '''
<p>Wielkość wychylenia zależy też od <b>masy mięśnia</b> (przerost → wyższe załamki) i od tego, co jest między sercem a elektrodą (płyn w osierdziu, otyłość, rozedma → niższe). Martwa blizna nie daje prądu, więc elektroda nad nią „widzi przez dziurę” przeciwną ścianę, która ucieka od niej → <b>załamek Q</b>.</p>
<h3>5. Droga impulsu: autostrada i polna droga</h3>
<p>Impuls jest najwolniejszy w węźle AV (tam czeka, żeby przedsionki zdążyły się skurczyć – to większość PQ). W pęczku Hisa i odnogach pędzi bardzo szybko, więc komory pobudzają się prawie naraz i <b>QRS jest wąski</b>.</p>
''' + CH('Skąd szeroki QRS', ['Impuls nie może iść „autostradą” (blok odnogi, start w komorze, stymulator, droga dodatkowa WPW)', 'Idzie przez zwykły mięsień', 'Komory pobudzają się wolno, jedna po drugiej', 'QRS ≥ 0,12 s']) + '''
<h3>6. Kolejność pobudzenia komór (skąd q, R i S)</h3>
<ol><li><b>Przegroda</b> pobudza się pierwsza, od lewej do prawej → mały r w V1, małe q w I i V6.</li>
<li><b>Ściany komór</b>, przewaga grubej lewej komory → prąd w lewo i w dół → wysoki R w I, II, V6, głęboki S w V1.</li>
<li><b>Podstawa</b> serca na końcu → małe s.</li></ol>
<h3>7. Dlaczego T idzie w tę samą stronę co QRS</h3>
<p>Repolaryzacja biegnie odwrotnie niż depolaryzacja i ma odwrotny ładunek – dwa „odwrotnie” się znoszą, więc T jest zgodny z QRS.</p>
''' + D([('Zmiany wtórne ST-T', 'Gdy QRS jest nieprawidłowy (blok odnogi, przerost, stymulator, WPW), repolaryzacja też idzie złą drogą → ST i T w przeciwną stronę niż QRS. To normalne dla tego zaburzenia, nie niedokrwienie.'),
           ('Zmiany pierwotne ST-T', 'QRS jest prawidłowy, a ST/T i tak są zmienione → problem jest w samej repolaryzacji: niedokrwienie, elektrolity, leki.')]) + '''
<h3>8. Skąd uniesienie i obniżenie ST</h3>
<p>Niedokrwione komórki mają inny potencjał niż zdrowe, więc między nimi płynie „prąd uszkodzenia”. Reguła: <b>ST „ciągnie” w stronę uszkodzonej warstwy</b>.</p>
''' + CH('Zamknięta tętnica (STEMI)', ['Cała grubość ściany niedokrwiona', 'Prąd uszkodzenia w stronę elektrody nad tą ścianą', 'Uniesienie ST nad zawałem', 'Obniżenie ST po przeciwnej stronie (lustro)']) + CH('Niedokrwienie od środka (NSTE-ACS, wysiłek)', ['Niedokrwiona tylko wewnętrzna warstwa', 'Prąd uszkodzenia „do środka” komory', 'Obniżenie ST w wielu odprowadzeniach', 'Uniesienie ST w aVR (patrzy do środka)']) + F('lustro', 'Ten sam zawał widziany z dwóch stron: uniesienie tam, gdzie zawał, obniżenie naprzeciwko.') + '''
<p>Obniżenie ST nie mówi, <i>gdzie</i> jest niedokrwienie; uniesienie mówi.</p>'''

# ======================= PODSTAWY =======================
S['podstawy'] = B + '''
<h3>Droga impulsu</h3>
''' + F('przewodzenie', 'Węzeł SA startuje → przedsionki (P) → węzeł AV przytrzymuje (PQ) → pęczek Hisa i odnogi → komory (QRS).') + '''
<div class="tbl"><table>
<tr><th>Kto nadaje rytm</th><th>Częstość</th><th>Jak wygląda w EKG</th></tr>
<tr><td>Węzeł SA (normalnie)</td><td class="num">60–100/min</td><td>rytm zatokowy: P przed każdym QRS</td></tr>
<tr><td>Łącze AV (zapas)</td><td class="num">40–60/min</td><td>wąskie QRS, brak P albo P ujemne w II, III, aVF</td></tr>
<tr><td>Komory (ostatni zapas)</td><td class="num">20–40/min</td><td>szerokie, dziwne QRS</td></tr>
</table></div>
<h3>Co jest czym</h3>
''' + F('cykl', 'Elementy jednego cyklu.') + D([
 ('Załamek P', 'pobudzenie przedsionków. Norma: krótszy niż 0,12 s i niższy niż 2,5 mm.'),
 ('Odstęp PQ', 'od początku P do początku QRS: czas przejścia impulsu z przedsionków do komór (głównie czekanie w węźle AV). Norma 0,12–0,20 s.'),
 ('Zespół QRS', 'pobudzenie komór. Norma &lt; 0,12 s. Pierwsze wychylenie w dół przed R to Q, w górę to R, w dół po R to S, drugie w górę to R′.'),
 ('Punkt J', 'miejsce, gdzie kończy się QRS i zaczyna ST. Tu mierzysz uniesienie/obniżenie ST.'),
 ('Odcinek ST', 'komory są całe pobudzone, więc normalnie leży na linii.'),
 ('Załamek T', 'powrót komór do spoczynku (repolaryzacja).'),
 ('Odstęp QT', 'od początku QRS do końca T: cała praca elektryczna komór. Zależy od częstości.'),
 ('Fala U', 'mała górka po T, czasem widoczna; duża przy niskim potasie.')]) + '''
<h3>Papier</h3>
''' + F('kratki', 'Standard: przesuw 25 mm/s i cecha 10 mm = 1 mV.') + '''
<p>Prostokąt na początku zapisu to impuls kalibracyjny – powinien mieć 10 mm (2 duże kratki). Jeśli ma 5 mm, to wszystkie załamki są „o połowę mniejsze” i trzeba je pomnożyć × 2. Przy przesuwie 50 mm/s wszystko jest dwa razy szersze (1 mm = 0,02 s).</p>
<h3>Odprowadzenia: 12 „oczu”</h3>
''' + D([('Kończynowe I, II, III', 'różnica napięć między dwiema kończynami (I: lewa ręka − prawa ręka, II: lewa noga − prawa ręka, III: lewa noga − lewa ręka). Zawsze II = I + III.'),
         ('aVR, aVL, aVF', 'jedna kończyna względem reszty. aVR patrzy z prawego barku, więc normalnie wszystko ma w dół.'),
         ('Przedsercowe V1–V6', 'elektrody na klatce, patrzą z bliska w poziomie: V1–V2 przy mostku (przegroda), V3–V4 z przodu, V5–V6 z boku po lewej.')]) + F('sciany', 'Grupy odprowadzeń patrzą na różne ściany serca. To podstawa lokalizacji zawału.') + '''
<p><b>Progresja R:</b> od V1 do V6 załamek R rośnie, a S maleje (V1 to rS, V6 to qR, „pół na pół” w V3–V4). Gdy R w V1–V3 prawie nie rośnie, myśl o przebytym zawale przednim, przeroście LK, LBBB albo źle przyklejonych elektrodach.</p>
<div class="warnbox"><p><b>Zamiana elektrod rąk:</b> I całe do góry nogami (ujemne P, QRS, T), aVR dodatnie, ale V1–V6 normalne. Zawsze sprawdź, czy zapis „ma sens”, zanim rozpoznasz chorobę.</p></div>'''

# ======================= ANALIZA =======================
S['analiza'] = B + '''
<h3>0. Najpierw jakość zapisu</h3>
<p>Sprawdź przesuw (25 mm/s), cechę (10 mm/mV), zakłócenia i czy elektrody nie są zamienione (I do góry nogami = zamienione ręce).</p>
''' + D([('Artefakty', 'zakłócenia, które nie pochodzą z serca: drżenie mięśni lub ruch pacjenta (drobna, nieregularna linia, udaje AF albo VT), „pływająca” linia podstawowa (oddech, słaby kontakt elektrody, psuje ST), zakłócenia sieciowe 50 Hz (równe, gęste „futerko”). Jak odróżnić od arytmii: artefakt nie ma związku z QRS i wygląda inaczej w różnych odprowadzeniach, a QRS przechodzą przez niego w równym rytmie; prawdziwą arytmię widać wszędzie i na pasku rytmu.')]) + '''
<h3>1. Rytm</h3>
''' + D([('Rytm zatokowy', 'każdy P ma swój QRS i każdy QRS ma swój P; P dodatni w I, II, aVF i ujemny w aVR; stały PQ.'),
         ('Bradykardia / tachykardia zatokowa', 'rytm zatokowy wolniejszy niż 60 / szybszy niż 100 na minutę.'),
         ('Niemiarowość zatokowa oddechowa', 'R–R płynnie się zmienia z oddechem (wdech szybciej, wydech wolniej), P i PQ bez zmian; u młodych to norma.'),
         ('Rytm niezatokowy', 'każdy rytm, który nie spełnia warunków zatokowego (P przed każdym QRS, dodatni w II, stały PQ): migotanie lub trzepotanie przedsionków, rytm przedsionkowy, węzłowy, komorowy, stymulowany. W odpowiedziach na zaliczeniu to po prostu „rytm inny niż zatokowy”.'),
         ('Niemiarowość ekstrasystoliczna', 'zwykły rytm zatokowy, w którym co jakiś czas wpada przedwczesne uderzenie, przez co R–R są nierówne. Między przedwczesnymi widać P i równy rytm, więc to nie AF (patrz rozdział <a href="#niemiarowosci">Niemiarowości</a>).')]) + '''
<div class="tbl"><table>
<tr><th>Rytm</th><th>Załamki P</th><th>R–R</th><th>QRS</th></tr>
<tr><td>Zatokowy</td><td>dodatnie, przed każdym QRS</td><td>równe</td><td>wąskie</td></tr>
<tr><td>Migotanie przedsionków</td><td>brak, linia „drży”</td><td>zupełnie nierówne</td><td>wąskie</td></tr>
<tr><td>Trzepotanie przedsionków</td><td>„piła” ok. 300/min</td><td>zwykle równe</td><td>wąskie</td></tr>
<tr><td>AVNRT / AVRT</td><td>niewidoczne</td><td>równe, 150–250/min</td><td>wąskie</td></tr>
<tr><td>Węzłowy</td><td>brak lub ujemne w II</td><td>równe, 40–60/min</td><td>wąskie</td></tr>
<tr><td>Komorowy</td><td>niezależne od QRS</td><td>równe</td><td>szerokie</td></tr>
</table></div>
<h3>2. Częstość</h3>
''' + F('czestosc', 'R na grubej linii → licz kolejne grube linie do następnego R.') + '''
<ul><li><b>300 / liczba dużych kratek</b> między R (szybko, przy równym rytmie).</li>
<li><b>1500 / liczba małych kratek</b> (dokładniej).</li>
<li><b>Liczba QRS na całym pasku 10 s × 6</b> – jedyny dobry sposób, gdy rytm jest nierówny (np. AF).</li></ul>
<h3>3. Oś</h3>
''' + D([('Oś serca', 'główny kierunek, w którym „płynie” pobudzenie komór, oglądany z przodu. Norma: od −30° do +90° (czyli w lewo i w dół, bo tam leży duża lewa komora).')]) + F('os', 'Wystarczą dwa odprowadzenia: I i aVF. Patrzysz, czy QRS jest głównie w górę, czy w dół.') + '''
<div class="grid2"><div class="card"><h4 style="margin-top:0">Lewogram – dlaczego?</h4><ul>
<li>blok przedniej wiązki (LAFB) – najczęściej</li><li>przerost lewej komory</li><li>stary zawał ściany dolnej (dół „ucichł”)</li><li>stymulacja z koniuszka prawej komory</li></ul></div>
<div class="card"><h4 style="margin-top:0">Prawogram – dlaczego?</h4><ul>
<li>przerost prawej komory, zatorowość płucna, POChP</li><li>blok tylnej wiązki (LPFB)</li><li>stary zawał ściany bocznej</li><li>młodzi szczupli (norma), zamiana elektrod rąk</li></ul></div></div>
<p>Dokładniej: znajdź odprowadzenie, w którym QRS jest „pół na pół” – oś jest do niego prostopadła.</p>
''' + D([('Lewogram = sinistrogram', 'odchylenie osi w lewo (poniżej −30°): I dodatnie, aVF i II ujemne. Prawogram = odchylenie osi w prawo.'),
         ('Oś pionowa / pośrednia / pozioma', 'podział w obrębie normy według kierunku: pionowa (ok. +60° do +90°), pośrednia (ok. +30° do +60°), pozioma (ok. 0° do +30°). Zakresy do potwierdzenia z wykładem, w literaturze się różnią. W pytaniach „oś pośrednia” to wariant osi prawidłowej.')]) + '''
<h3>4. Załamek P</h3>
''' + F('pzal', 'Norma: &lt; 0,12 s i &lt; 2,5 mm.') + CH('P mitrale', ['Np. zwężenie zastawki mitralnej, nadciśnienie', 'Lewy przedsionek się powiększa', 'Pobudzenie lewego przedsionka trwa dłużej', 'Szeroki (≥ 0,12 s), dwugarbny P w II („M”)']) + CH('P pulmonale', ['Choroby płuc, nadciśnienie płucne', 'Prawy przedsionek się powiększa', 'Silniejszy prąd z prawego przedsionka', 'Wysoki (&gt; 2,5 mm), szpiczasty P w II, III, aVF']) + '''
<p><b>Brak P:</b> migotanie przedsionków, rytm węzłowy, ciężka hiperkaliemia. <b>„Piła” zamiast P:</b> trzepotanie.</p>
<h3>5. Odstęp PQ</h3>
''' + F('pqrs', 'Mierz w małych kratkach: PQ 3–5, QRS mniej niż 3.') + '''
<ul><li><b>&gt; 0,20 s:</b> impuls za długo czeka w węźle AV → blok AV I° (albo II°, jeśli coś wypada).</li>
<li><b>&lt; 0,12 s:</b> impuls ma „skrót” omijający węzeł AV → WPW (z falą delta), albo rytm startuje nisko w przedsionku.</li>
<li><b>Obniżony odcinek PQ:</b> zapalenie osierdzia.</li></ul>
<h3>6. Zespół QRS</h3>
<ul><li><b>Szerokość:</b> &lt; 0,12 s norma; 0,11–0,12 s niepełny blok odnogi; ≥ 0,12 s → blok odnogi, rytm z komory, stymulator, WPW, hiperkaliemia, niektóre leki.</li>
<li><b>Nazwy:</b> małe litery = małe załamki, wielkie = duże (rS, qR, rSR′, QS).</li>
<li><b>Niski woltaż</b> (QRS &lt; 5 mm w kończynowych lub &lt; 10 mm w przedsercowych): coś tłumi prąd – płyn w osierdziu, otyłość, rozedma, niedoczynność tarczycy.</li>
<li><b>Bardzo wysokie QRS:</b> przerost (rozdział 5).</li></ul>
''' + D([('Czas zwrotu wewnętrznego (VAT)', 'czas od początku QRS do szczytu R: tyle trwa, zanim pobudzenie dojdzie do ściany pod elektrodą. Mierzy się w V5–V6 (lewa komora) albo V1–V2 (prawa). Norma w V5–V6: do ok. 40–50 ms. Dłużej przy LVH (&gt; 50 ms) i LBBB (&gt; 60 ms). Wartości do potwierdzenia z wykładem. Przy 50 mm/s 1 mm = 20 ms.')]) + F('qfala', 'Patologiczny Q: szeroki (≥ 0,04 s = 1 mała kratka) albo głęboki (≥ 1/4 wysokości R).') + CH('Skąd Q po zawale', ['Zawał niszczy kawałek ściany', 'Blizna nie wytwarza prądu', 'Elektroda „widzi przez dziurę” przeciwną ścianę, która ucieka od niej', 'Pierwsze wychylenie w dół = patologiczny Q']) + '''
<p>Małe q bywa normalne w I, aVL, V5–V6 (to przegroda), a w III i aVR nawet większy Q bywa normalny.</p>
<h3>7. Odcinek ST</h3>
''' + F('st', 'Kształt ST mówi bardzo dużo. Mierz w punkcie J względem linii PQ/TP.') + '''
<ul><li><b>Uniesienie istotne dla zawału:</b> w ≥ 2 sąsiednich odprowadzeniach ≥ 1 mm; w V2–V3 więcej: mężczyźni ≥ 2 mm (&lt; 40 r.ż. ≥ 2,5 mm), kobiety ≥ 1,5 mm.</li>
<li><b>Inne przyczyny uniesienia:</b> zapalenie osierdzia, wczesna repolaryzacja, tętniak lewej komory, LBBB, przerost LK, zespół Brugadów, hiperkaliemia.</li>
<li><b>Obniżenie</b> (poziome lub skośne w dół ≥ 0,5 mm): niedokrwienie, zmiany wtórne (przerost, blok odnogi), digoksyna („niecka”), niski potas, lustro zawału.</li></ul>
<h3>8. Załamek T</h3>
''' + F('tzal', 'Prawidłowy T jest zgodny z QRS i lekko niesymetryczny (wolniej rośnie, szybciej opada).') + '''
<ul><li>Normalnie dodatni w I, II, V3–V6; może być ujemny w aVR, III, V1 (u dzieci też V2–V3).</li>
<li><b>Wysoki, wąski, ostry, symetryczny:</b> hiperkaliemia. <b>Wysoki i szeroki:</b> pierwsze minuty zawału.</li>
<li><b>Ujemny symetryczny:</b> niedokrwienie / gojący się zawał. <b>Ujemny niesymetryczny z obniżeniem ST:</b> zmiany wtórne (przerost, blok odnogi).</li>
<li><b>Płaski:</b> niski potas, zmiany nieswoiste.</li></ul>
<h3>9. QT</h3>
''' + F('qt', 'Szybki test: koniec T przed połową drogi do następnego R.') + '''
<p>QT skraca się, gdy serce bije szybciej, więc liczy się <b>QTc</b> (poprawiony na częstość): <b>QTc = QT / √RR</b> (wzór Bazetta, RR w sekundach). Norma: mężczyźni ≤ 450 ms, kobiety ≤ 460 ms. <b>&gt; 500 ms = duże ryzyko torsade de pointes.</b> Krótki QT (&lt; ok. 350 ms): dużo wapnia, digoksyna.</p>
''' + CH('Długi QT', ['Leki (antyarytmiczne, makrolidy, neuroleptyki…) albo mało K⁺/Ca²⁺/Mg²⁺, wrodzony', 'Komórki dłużej wracają do spoczynku, każda w innym tempie', 'Długie „niebezpieczne okno” na T', 'Torsade de pointes → może przejść w VF']) + '''
<h3>10. Fala U</h3>
<p>Mała górka po T, najlepiej w V2–V3 przy wolnym rytmie, zwykle &lt; 1/4 T. <b>Duża fala U:</b> niski potas, bradykardia, leki.</p>
<h3>Wszystko razem</h3>
''' + E('avb1', 'Spróbuj sam: zmierz PQ cyrklem.') + '''
<div class="card"><p><b>Wzorcowy opis:</b> rytm zatokowy miarowy ok. 66/min, oś prawidłowa, P prawidłowe, <b>PQ ok. 0,30 s</b> stały, każdy P ma QRS, QRS wąskie, ST na linii, T zgodne z QRS, QT w normie. <b>Wniosek: blok AV I°.</b></p></div>'''

# ======================= ELEKTROLITY =======================
S['elektrolity'] = B + '''
<p class="lead">Potas zmienia głównie <b>T</b> (a w dużych ilościach też P i QRS), wapń zmienia długość <b>ST</b>, a magnez zachowuje się jak potas. Uwaga: prawidłowe EKG <b>nie wyklucza</b> groźnej hiperkaliemii.</p>
''' + F('jony', 'Wszystkie zaburzenia jonowe obok siebie.') + '''
<h3>Hiperkaliemia (K⁺ &gt; 5,5 mmol/l)</h3>
''' + CH('Dlaczego tak wygląda', ['Za dużo potasu we krwi', 'Szybszy powrót komórek do spoczynku (faza 3)', 'Wysoki, wąski, ostry T', 'Przy większym K⁺: komórka mniej ujemna, kanały sodowe „na kłódkę”', 'Wolne przewodzenie: długi PQ, znika P, szeroki QRS']) + F('kschody', '') + '''
<ol><li><b>T wysokie, wąskie, szpiczaste, symetryczne</b> („namiot”), najlepiej w V2–V4.</li>
<li><b>Dłuższy PQ, spłaszczony i znikający P.</b></li>
<li><b>Szeroki QRS</b>, wolny rytm, bloki.</li>
<li><b>„Sinusoida”</b> (QRS zlewa się z T) → migotanie komór albo asystolia.</li></ol>
''' + E('hyperk', 'Hiperkaliemia: szpiczaste T, spłaszczony P, poszerzony QRS.') + '''
<div class="key"><p><b>Jak odróżnić od zawału:</b> w hiperkaliemii T ma <b>wąską podstawę</b> i jest symetryczny, a ST nie jest uniesione i nie ma lustra. W pierwszych minutach zawału T jest wysoki, ale <b>szeroki</b>.</p></div>
<h3>Hipokaliemia (K⁺ &lt; 3,5 mmol/l)</h3>
''' + CH('Dlaczego tak wygląda', ['Za mało potasu', 'Wolniejszy, „rozlany” powrót komórek do spoczynku', 'T płaski, ST lekko obniżony', 'Pojawia się duża fala U (często wyższa niż T)', 'T zlewa się z U → wygląda jak długi QT (to tak naprawdę QU)']) + E('hypok', 'Hipokaliemia: płaskie T, wyraźna fala U.', 'strip', ' data-leads="II,V2" data-secs="6"') + '''
<p>Grozi pobudzeniami dodatkowymi i <b>torsade de pointes</b> (szczególnie z niskim magnezem i digoksyną).</p>
<h3>Wapń: hipo- i hiperkalcemia</h3>
''' + CH('Logika wapnia', ['Wapń wpływa na fazę 2 (plateau)', 'Plateau = odcinek ST', 'Mało wapnia → plateau dłuższe → długi ST → długi QT', 'Dużo wapnia → plateau krótsze → brak ST → krótki QT']) + '''
<div class="grid2"><div class="card"><h4 style="margin-top:0">Hipokalcemia (Ca²⁺ &lt; 2,1)</h4><ul><li>długi, płaski ST → <b>długi QT</b>, T normalny</li><li>przyczyny: niedoczynność przytarczyc, choroba nerek, brak wit. D, ostre zapalenie trzustki, dużo przetoczonej krwi</li></ul></div>
<div class="card"><h4 style="margin-top:0">Hiperkalcemia (Ca²⁺ &gt; 2,6)</h4><ul><li>T zaczyna się zaraz za QRS → <b>krótki QT</b></li><li>przyczyny: nadczynność przytarczyc, nowotwory (przerzuty do kości), nadmiar wit. D</li></ul></div></div>
''' + E('hypoca', 'Hipokalcemia: długi, płaski ST, T o normalnym kształcie.', 'strip', ' data-leads="II" data-secs="6"') + E('hyperca', 'Hiperkalcemia: brak odcinka ST, krótki QT.', 'strip', ' data-leads="II" data-secs="6"') + '''
<h3>Magnez</h3>
<ul><li><b>Hipomagnezemia</b> (&lt; 0,7): wygląda jak hipokaliemia (płaskie T, U, długi QT), zwykle występuje razem z nią, sprzyja torsade de pointes. W torsade zawsze dajesz <b>siarczan magnezu 2 g i.v.</b>, nawet gdy magnez jest prawidłowy.</li>
<li><b>Hipermagnezemia</b> (rzadka, np. leczenie stanu przedrzucawkowego, niewydolność nerek): zwalnia przewodzenie – długi PQ, szeroki QRS, bloki.</li></ul>
''' + IT([('T wysokie, wąskie, szpiczaste', 'hiperkaliemia'), ('T płaskie + fala U', 'hipokaliemia (albo hipomagnezemia)'), ('Długi ST, T normalny', 'hipokalcemia'), ('Brak ST, krótki QT', 'hiperkalcemia')])

# ======================= BLOKI =======================
S['bloki'] = B + '''
<p class="lead">Blok AV = problem z „bramką” między przedsionkami a komorami (węzeł AV, pęczek Hisa). Klucz: <b>znajdź wszystkie P</b> (także schowane w T) i sprawdź, które przechodzą do komór i z jakim PQ.</p>
''' + F('bloki', 'Cztery bloki AV. Niebieskie klamry to PQ.') + '''
<h3>Blok AV I°</h3>
''' + D([('Definicja', 'PQ &gt; 0,20 s, stały, <b>każdy</b> P ma swój QRS. Impuls się spóźnia, ale zawsze dochodzi.')]) + '''
<p>Przyczyny: przewaga nerwu błędnego (sportowcy, sen), leki zwalniające węzeł AV (β-blokery, werapamil, diltiazem, digoksyna, amiodaron), choroba układu przewodzącego, zawał dolny. Zwykle niegroźny.</p>
<h3>Blok AV II° Mobitz I (Wenckebach)</h3>
''' + CH('Co się dzieje', ['Węzeł AV „męczy się” z każdym impulsem', 'PQ coraz dłuższy', 'W końcu jeden P nie przechodzi (P bez QRS)', 'Węzeł odpoczywa, PQ znowu krótki – cykl od nowa']) + '''
<p>Ciekawostka do rozpoznawania: przed przerwą odstępy R–R się <b>skracają</b>, a przerwa jest krótsza niż 2 × P–P. Blok jest w węźle AV, zwykle łagodny (sen, sportowcy, zawał dolny, leki).</p>
''' + E('wenck', 'Mobitz I: PQ 0,20 → 0,29 → 0,34 s, potem P bez QRS.', 'strip', ' data-leads="II" data-secs="8"') + '''
<h3>Blok AV II° Mobitz II</h3>
''' + CH('Co się dzieje', ['Uszkodzenie poniżej węzła (pęczek Hisa, odnogi)', 'Ta część działa „wszystko albo nic”', 'PQ stały, a nagle P bez QRS – bez ostrzeżenia', 'Często szerokie QRS (bo odnogi też chore)', 'Groźne: może przejść w blok całkowity → stymulator']) + E('mobitz2', 'Mobitz II: PQ stały, co trzeci P bez QRS, QRS szerokie.', 'strip', ' data-leads="II,V1" data-secs="8"') + '''
<p><b>Blok 2:1</b> (co drugi P wypada): nie da się powiedzieć, czy to Mobitz I czy II, bo nie ma dwóch kolejnych PQ do porównania. Wąskie QRS i długi PQ → raczej węzeł (łagodniej); szerokie QRS → raczej niżej (groźniej). <b>Blok zaawansowany:</b> ≥ 2 P z rzędu nie przechodzą (3:1, 4:1).</p>
<h3>Blok AV III° (całkowity)</h3>
''' + CH('Co się dzieje', ['Żaden impuls nie przechodzi do komór', 'Przedsionki biją swoim rytmem (P równo)', 'Komory „budzi” rozrusznik zapasowy (QRS równo, wolniej)', 'P i QRS zupełnie niezależne – „rozwód”, PQ za każdym razem inny']) + '''
<div class="tbl"><table><tr><th>Rytm zastępczy</th><th>QRS</th><th>Częstość</th><th>Znaczenie</th></tr>
<tr><td>z łącza AV</td><td>wąskie</td><td class="num">40–60/min</td><td>blok w węźle, lepiej</td></tr>
<tr><td>z komory</td><td>szerokie</td><td class="num">20–40/min</td><td>blok niżej, gorzej</td></tr></table></div>
<div class="key"><p><b>AF + blok III°:</b> w AF R–R są zupełnie nierówne. Jeśli przy braku P i „drżącej” linii komory nagle biją <b>równo i wolno</b> (30–50/min), żaden impuls z przedsionków już nie przechodzi, a komory pracują rytmem zastępczym → <b>migotanie przedsionków + blok AV III°</b>. Częsta przyczyna: digoksyna. W pytaniu z zaliczenia poprawne były obie odpowiedzi.</p></div>
<p>Objawy: omdlenia (zespół Morgagniego-Adamsa-Stokesa). Leczenie: atropina (nie działa, gdy blok jest poniżej węzła), stymulacja przez skórę / czasowa, docelowo stały stymulator.</p>
''' + E('avb3', 'Blok III°: P ok. 80/min, szerokie QRS ok. 36/min, bez związku.', 'strip', ' data-leads="II,V1" data-secs="10"') + IT([
 ('PQ długi, nic nie wypada', 'blok AV I°'), ('PQ coraz dłuższy, aż P bez QRS', 'Mobitz I (Wenckebach)'), ('PQ stały, nagle P bez QRS', 'Mobitz II'), ('P i QRS niezależne, komory wolno', 'blok III°')]) + '''
<h3>Stymulator serca</h3>
''' + D([('Kod (np. VVI, DDD)', '1. litera: gdzie stymuluje (A – przedsionek, V – komora, D – oba). 2. litera: gdzie „słucha” własnego rytmu. 3. litera: co robi, gdy usłyszy (I – wstrzymuje się, T – wyzwala, D – oba). 4. litera R: przyspiesza przy wysiłku.'),
         ('VVI', 'stymuluje i słucha komorę, czeka, gdy serce samo bije. Typowo przy AF z wolnym rytmem.'),
         ('AAI', 'tylko przedsionek – gdy chory jest węzeł SA, a przewodzenie AV działa.'),
         ('DDD', 'przedsionek i komora – zachowuje naturalną kolejność (najbardziej fizjologiczny).'),
         ('CRT', 'dodatkowa elektroda do lewej komory, żeby obie komory kurczyły się razem; przy niewydolności serca z LBBB.')]) + F('stym', 'Iglica = impuls z urządzenia. Patrz, co jest zaraz po niej.') + CH('Dlaczego stymulacja z prawej komory wygląda jak LBBB', ['Elektroda w koniuszku prawej komory', 'Impuls startuje w PK i idzie przez mięsień do lewej', 'Lewa komora pobudza się z opóźnieniem', 'Szeroki QRS jak w LBBB + oś w lewo (pobudzenie idzie od dołu do góry)']) + E('ddd', 'Stymulacja DDD: iglica → P → iglica → szeroki QRS.') + '''
<h4>Gdy stymulator działa źle</h4>
<ul><li><b>Brak przechwycenia:</b> iglica, a po niej nic (próg wzrósł, elektroda się przesunęła, hiperkaliemia).</li>
<li><b>Za słabe „słuchanie” (undersensing):</b> iglice wpadają mimo własnych QRS, także w T (ryzyko „R na T”).</li>
<li><b>Za mocne „słuchanie” (oversensing):</b> urządzenie bierze zakłócenia za bicie serca i milknie → pauzy.</li></ul>
<h3>ICD (kardiowerter-defibrylator)</h3>
<p>Stale patrzy na rytm. Gdy wykryje VT/VF, działa po kolei: <b>szybka stymulacja (ATP)</b>, która „przerywa” VT → <b>kardiowersja</b> → <b>defibrylacja</b>. Umie też działać jak zwykły stymulator.</p>
<ul><li><b>Prewencja wtórna:</b> po zatrzymaniu krążenia z VF/VT bez odwracalnej przyczyny.</li>
<li><b>Prewencja pierwotna:</b> słabe serce, EF ≤ 35% mimo ≥ 3 miesięcy leczenia (po zawale co najmniej 6 tygodni).</li>
<li>Niepotrzebne wyładowania najczęściej przez szybkie AF. Magnes nad ICD wyłącza wyładowania; nad stymulatorem włącza stałą stymulację.</li></ul>'''

# ======================= ZAWAŁ =======================
S['zawal'] = B + '''
<p class="lead">W EKG zawału szukasz trzech rzeczy: <b>uniesienia ST w jednej ścianie</b>, <b>lustra po drugiej stronie</b> i <b>śladów czasu</b> (Q, odwrócone T).</p>
''' + CH('Od zatoru do EKG', ['Skrzeplina zamyka tętnicę wieńcową', 'Ściana za nią nie dostaje krwi (cała grubość)', 'Prąd uszkodzenia w stronę tej ściany', 'Uniesienie ST w odprowadzeniach, które na nią patrzą', 'Obniżenie ST naprzeciwko (lustro)']) + '''
<h3>Kryteria STEMI</h3>
<div class="key"><p>Nowe uniesienie ST w punkcie J w <b>≥ 2 sąsiednich odprowadzeniach</b>: <b>≥ 1 mm</b> wszędzie poza V2–V3; w V2–V3: mężczyźni ≥ 40 r.ż. <b>≥ 2 mm</b>, mężczyźni &lt; 40 r.ż. <b>≥ 2,5 mm</b>, kobiety <b>≥ 1,5 mm</b>. Dodatkowe odprowadzenia (V7–V9 tył, V3R–V4R prawa komora): ≥ 0,5 mm.</p></div>
<p>ST w zawale jest zwykle <b>wypukły</b> („grzbiet delfina”, „nagrobek”).</p>
<p><b>Traktujesz jak STEMI</b> (równoważniki): nowy LBBB albo rytm stymulatora z bólem i kryteriami Sgarbossy; izolowany zawał tylny; obniżenie ST w ≥ 8 odprowadzeniach z uniesieniem w aVR; T de Wintera (obniżenie ST z wysokimi T w V1–V6).</p>
<h3>Gdzie jest zawał</h3>
''' + F('sciany', 'Gdzie uniesienie, tam zawał. Kolor mówi, która tętnica.') + '''
<div class="tbl"><table>
<tr><th>Ściana</th><th>Uniesienie ST</th><th>Lustro</th><th>Tętnica</th></tr>
<tr><td>Dolna</td><td class="num">II, III, aVF</td><td class="num">I, aVL</td><td>RCA (gdy III &gt; II) albo Cx</td></tr>
<tr><td>Przednia (z przegrodą)</td><td class="num">V1–V4</td><td class="num">II, III, aVF</td><td>LAD</td></tr>
<tr><td>Rozległa przednia</td><td class="num">V1–V6, I, aVL</td><td class="num">II, III, aVF</td><td>początek LAD</td></tr>
<tr><td>Boczna</td><td class="num">I, aVL, V5–V6</td><td class="num">III, aVF</td><td>Cx</td></tr>
<tr><td>Tylna</td><td class="num">V7–V9</td><td>V1–V3: obniżenie ST, wysoki R</td><td>Cx / RCA</td></tr>
<tr><td>Prawa komora</td><td class="num">V3R–V4R</td><td>–</td><td>RCA → bez nitratów, płyny</td></tr>
</table></div>
''' + CH('Dlaczego zawał tylny widać jako obniżenie ST w V1–V3', ['Ściana tylna leży naprzeciwko V1–V3', 'V1–V3 widzą jej prąd „od tyłu”, czyli odwrotnie', 'Uniesienie ST → widać obniżenie; Q → widać wysoki R', 'Potwierdzasz uniesieniem w V7–V9']) + E('stemi_inf', 'STEMI ściany dolnej: uniesienie ST w II, III, aVF, lustro w I i aVL.') + '''
<h3>Jak zawał zmienia się w czasie</h3>
''' + F('ewolucja', 'T rośnie → ST się podnosi → pojawia się Q (blizna) → T się odwraca.') + '''
<div class="tbl"><table><tr><th>Kiedy</th><th>Co widać</th><th>Dlaczego</th></tr>
<tr><td>minuty</td><td>wysokie, szerokie T</td><td>pierwsze niedokrwienie zmienia repolaryzację</td></tr>
<tr><td>minuty–godziny</td><td>wypukłe uniesienie ST + lustro</td><td>prąd uszkodzenia całej ściany</td></tr>
<tr><td>godziny–dni</td><td>patologiczne Q, maleje R</td><td>mięsień obumiera, blizna nie daje prądu</td></tr>
<tr><td>dni–tygodnie</td><td>odwrócone T, ST wraca na linię</td><td>gojenie</td></tr>
<tr><td>na zawsze</td><td>Q zostaje</td><td>blizna</td></tr></table></div>
<p>ST uniesione <b>tygodniami</b> po zawale → <b>tętniak lewej komory</b>.</p>
<h3>Zawał bez uniesienia ST (NSTE-ACS)</h3>
''' + CH('Co się dzieje', ['Tętnica zwężona, ale nie całkiem zamknięta', 'Niedokrwiona tylko wewnętrzna warstwa ściany', 'Obniżenie ST (≥ 0,5 mm) i/lub ujemne T, albo EKG prawidłowe (do 1/3 chorych)', 'O zawale (NSTEMI) vs niestabilnej dławicy decyduje troponina, nie EKG']) + IT([('Obniżenie ST prawie wszędzie + uniesienie w aVR', 'niedokrwienie całego serca: pień lewej tętnicy albo wiele naczyń')]) + '''
<p><b>Zespół Wellensa:</b> głęboko ujemne (albo dwufazowe) symetryczne T w V2–V3 u chorego, którego już nie boli = krytyczne zwężenie początku LAD. Wygląda „spokojnie”, a grozi rozległym zawałem przednim. <b>Nie robić próby wysiłkowej</b>, tylko koronarografię.</p>
''' + E('wellens', 'Wellens: głęboko ujemne T w V2–V4, bez uniesienia ST.') + '''
<h3>Stary zawał</h3>
<p>Patologiczne Q (albo QS) w odprowadzeniach jednej ściany, słaba progresja R, często ujemne T, bez uniesienia ST. Stary zawał tylny: wysoki R w V1–V2 („lustrzane Q”).</p>
''' + E('old_ant', 'Przebyty zawał przedni: QS w V1–V3, ujemne T.') + '''
<h3>Co jeszcze unosi ST (pułapki)</h3>
''' + F('st', 'Zawał = wypukłe i w jednej ścianie z lustrem. Zapalenie osierdzia = wklęsłe, prawie wszędzie, z obniżonym PQ.') + IT([
 ('Wklęsłe uniesienie ST prawie wszędzie + obniżony PQ, brak lustra', 'zapalenie osierdzia (zapalenie „otula” całe serce, więc zmiany są wszędzie)'),
 ('Uniesienie z „haczykiem” w punkcie J u młodego, nie zmienia się w czasie', 'wczesna repolaryzacja (norma)'),
 ('Kopulaste uniesienie ST ≥ 2 mm + ujemne T w V1–V2', 'zespół Brugadów (wrodzony, grozi nagłą śmiercią)'),
 ('Uniesienie ST w V1–V3 przy szerokim QRS jak LBBB', 'zmiany wtórne w LBBB – zawał oceniasz kryteriami Sgarbossy'),
 ('Uniesienie ST tygodniami po zawale', 'tętniak lewej komory')]) + '''
<p><b>Kryteria Sgarbossy</b> (zawał przy LBBB/stymulatorze): ST uniesione ≥ 1 mm w tę samą stronę co QRS; obniżenie ST ≥ 1 mm w V1–V3; uniesienie przeciwne do QRS ≥ 1/4 głębokości S.</p>'''

# ======================= ARYTMIE =======================
S['arytmie'] = B + '''
<h3>Zacznij od dwóch pytań</h3>
''' + F('drzewo', 'Każdy częstoskurcz trafia do jednego z czterech pudełek.') + F('afafl', 'Schematy najważniejszych arytmii. Patrz na linię między QRS-ami i na odstępy.') + '''
<h3>Pobudzenia przedwczesne (ekstrasystolie)</h3>
<div class="key"><p>Pobudzenia przedwczesne (VES, SVES), pauzy, bigeminia oraz niemiarowość ekstrasystoliczna i oddechowa mają osobny rozdział: <a href="#niemiarowosci">4b · Niemiarowości</a>.</p></div>
<h3>Migotanie przedsionków (AF)</h3>
''' + CH('Co się dzieje', ['Przedsionki pobudzają się chaotycznie, 350–600 razy/min', 'Nie ma porządnego skurczu przedsionków → brak P, linia „drży” (fale f)', 'Węzeł AV przepuszcza impulsy przypadkowo', 'R–R zupełnie nieregularne', 'Krew zalega w uszku lewego przedsionka → skrzeplina → ryzyko udaru']) + '''
<ul><li>QRS zwykle wąskie. Częstość licz z 10 s × 6: <b>&gt; 110/min</b> szybka odpowiedź komór, <b>&lt; 60/min</b> wolna.</li>
<li>AF z nagle <b>równymi i wolnymi</b> R–R → blok III° z rytmem zastępczym (np. zatrucie digoksyną).</li>
<li>Leczenie: przeciwkrzepliwe (ryzyko udaru wg CHA₂DS₂-VA), kontrola częstości (β-bloker, diltiazem/werapamil, digoksyna) albo rytmu (kardiowersja, leki, ablacja).</li></ul>
''' + E('af', 'AF: brak P, fale f, nieregularne RR.') + '''
<h3>Trzepotanie przedsionków (AFL)</h3>
''' + CH('Co się dzieje', ['Impuls krąży w kółko po dużej pętli w prawym przedsionku (wokół zastawki trójdzielnej)', 'Jedno okrążenie ≈ 0,2 s → ok. 300/min', 'Równe fale F jak „zęby piły” (ujemne w II, III, aVF)', 'Węzeł AV przepuszcza co 2. (150/min) albo co 4. falę (75/min)']) + '''
<div class="key"><p><b>Widzisz równy, wąski częstoskurcz dokładnie ok. 150/min? Pomyśl o trzepotaniu 2:1</b> – druga fala F chowa się w QRS albo T. Leczenie z wyboru: ablacja cieśni.</p></div>
''' + E('afl4', 'Trzepotanie 4:1: wyraźna piła, komory ok. 75/min.', 'strip', ' data-leads="II,V1" data-secs="8"') + '''
<h3>Częstoskurcze nadkomorowe: AVNRT i AVRT</h3>
''' + D([('AVNRT', '(najczęstszy) impuls krąży w kółko w samym węźle AV, który ma dwie drogi (wolną i szybką). Pętla jest mała, więc przedsionki i komory pobudzają się prawie razem → P schowane w QRS (czasem „pseudo-r′” w V1). Równo, wąsko, 150–250/min, zaczyna się i kończy nagle.'),
         ('AVRT', 'pętla jest duża: w dół przez węzeł AV, z powrotem drogą dodatkową (jak w WPW). P widać wyraźnie za QRS. Zwykle wąskie QRS; gdy kółko idzie odwrotnie (w dół drogą dodatkową), QRS są szerokie.')]) + CH('Leczenie stabilnego SVT – dlaczego działa', ['Manewry vagalne / adenozyna (6 mg, potem 12 mg)', 'Na chwilę blokują węzeł AV', 'Pętla, która przez niego biegnie, się przerywa', 'Rytm zatokowy wraca (niestabilny chory → kardiowersja)']) + E('svt', 'AVNRT ok. 188/min: równo, wąsko, P niewidoczne.') + '''
<h3>WPW (zespół Wolffa-Parkinsona-White'a)</h3>
<p class="hint">W pytaniach bywa skracany do „zespołu Parkinsona”; chodzi o WPW.</p>
''' + F('wpw', 'Impuls ma „skrót” (pęczek Kenta), który omija bramkę AV.') + CH('Skąd trzy cechy WPW', ['Dodatkowa droga omija węzeł AV, nie czeka', 'Komory zaczynają się pobudzać wcześniej → krótki PQ (&lt; 0,12 s)', 'Kawałek komory pobudza się wolno przez mięsień → pochyły start QRS (fala delta)', 'Reszta dochodzi normalnie, QRS jest sumą → szerszy QRS + wtórne zmiany ST-T']) + '''
<p>„Obraz WPW” = tylko te cechy w EKG; „zespół WPW” = te cechy + napady arytmii. Ujemna delta w II, III, aVF może udawać Q po zawale dolnym.</p>
<div class="warnbox"><p><b>AF u chorego z WPW:</b> bardzo szybki (często &gt; 250/min), nieregularny, szerokie QRS o różnej szerokości. <b>Nie podawaj leków blokujących węzeł AV</b> (adenozyna, werapamil, diltiazem, β-bloker, digoksyna, amiodaron i.v.): zablokujesz „bramkę”, więc wszystkie impulsy pójdą skrótem → VF. Leczenie: kardiowersja elektryczna (lub prokainamid), docelowo ablacja.</p></div>
''' + E('wpw', 'WPW: PQ ok. 0,10 s, fala delta, QRS ok. 0,12 s.') + '''
<h3>Częstoskurcz komorowy (VT)</h3>
''' + D([('VT', '≥ 3 pobudzenia z komory z rzędu, ≥ 100/min. Utrwalony: &gt; 30 s albo powoduje niestabilność.')]) + CH('Dlaczego tak wygląda', ['Impuls startuje w komorze (najczęściej z blizny po zawale)', 'Idzie przez mięsień, nie „autostradą”', 'QRS szeroki (zwykle &gt; 0,14 s) i dziwny', 'Przedsionki dalej biją po swojemu → P „przechodzą” niezależnie (dysocjacja AV)']) + '''
<p><b>Za VT przemawia:</b> dysocjacja AV, pobudzenia przechwycone/zsumowane (normalny impuls czasem „wskoczy”), oś skrajna, wszystkie QRS w V1–V6 w tę samą stronę, początkowe R w aVR. Chory po zawale + szeroki częstoskurcz = VT w &gt; 80%. <b>W wątpliwości leczysz jak VT</b>: niestabilny → kardiowersja (bez tętna → defibrylacja), stabilny → amiodaron lub kardiowersja.</p>
''' + E('vt', 'VT: szerokie QRS, drobne P „na boku” (dysocjacja AV).') + '''
<h3>Torsade de pointes i migotanie komór</h3>
<p><b>Torsade de pointes:</b> szybki VT, w którym QRS rosną i maleją, „skręcając się” wokół linii; zawsze na tle <b>długiego QT</b>. Leczenie: siarczan magnezu, wyrównanie potasu, odstawienie leków wydłużających QT, przyspieszenie rytmu; bez tętna – defibrylacja.</p>
<p><b>Migotanie komór (VF):</b> chaos bez QRS, serce nie pompuje → natychmiastowa defibrylacja.</p>
''' + IT([('Brak P + RR zupełnie nieregularne', 'AF'), ('Piła w II, III, aVF; komory 150 lub 75/min', 'AFL'), ('Wąski, równy, 150–250/min, bez P', 'AVNRT / AVRT'), ('Krótki PQ + delta', 'WPW'), ('Szeroki, równy, szybki, P niezależne', 'VT'), ('QRS „skręcają się”, tło długi QT', 'torsade de pointes'), ('Chaos bez QRS', 'VF')])

# ======================= BBB / PRZEROSTY =======================
def X(title, fig, steps, ans, trap=''):  # rozwiązany przykład: obrazek + kroki + odpowiedź
    return ('<div class="solved"><h4>' + title + '</h4>' + fig + '<details><summary>Pokaż rozwiązanie krok po kroku</summary><ol>'
            + ''.join(f'<li>{s}</li>' for s in steps) + '</ol><div class="ans">' + ans + '</div>'
            + (f'<div class="trap">{trap}</div>' if trap else '') + '</details></div>')

BBB_PART = B + '''
<p class="lead">Szeroki QRS przy rytmie zatokowym → patrz na <b>V1 i V6</b>. Blok odnogi to sytuacja, w której jedna komora dostaje impuls „autostradą” (układ przewodzący), a druga musi poczekać i pobudza się „polną drogą”, przez sam mięsień. To trwa dłużej, więc QRS jest szeroki (≥ 0,12 s). <b>Koniec</b> QRS pokazuje, która komora się spóźnia.</p>
''' + F('wiazki', 'Trzy „kable” pod pęczkiem Hisa: prawa odnoga i dwie wiązki lewej. Gdzie przerwiesz kabel, taki obraz zobaczysz.') + '''
<h3>Krok 1: algorytm</h3>
''' + F('bbbalg', 'Idź po kolei. Na zaliczeniu zwykle wystarczą kroki 2–4.') + '''
<div class="key2"><b>Trzy rzeczy do zapamiętania:</b> (1) szeroki QRS = blok odnogi albo stymulacja/WPW/VT; (2) <b>V1 w górę (rsR′) = RBBB, V1 w dół = LBBB</b>; (3) QRS wąski + oś odchylona = hemiblok.</div>
<h3>Blok prawej odnogi (RBBB)</h3>
''' + CH('Skąd taki obraz', ['Prawa odnoga nie przewodzi', 'Przegroda i lewa komora pobudzają się <b>normalnie</b> (lewą odnogą): początek QRS i oś bez zmian', 'Prawa komora pobudza się <b>na końcu, wolno</b>, przez mięsień', 'Późny prąd w prawo i do przodu', 'V1: dodatkowa górka R′ („uszy królika”, rSR′); I i V6: szeroki S']) + F('rbbbfazy', 'RBBB to trzy fazy: dwie normalne i jedna „doklejona” na końcu.') + D([
 ('RBBB: definicja i kryteria', 'QRS ≥ 120 ms (niepełny: 110–119 ms, ten sam kształt) + rsR′/rSR′ w V1–V2 + szeroki S w I, aVL, V5–V6 (S dłuższy niż R albo &gt; 40 ms). Wtórnie: obniżone ST i ujemne T w V1–V3.'),
 ('Oś w RBBB', 'bez zmian, bo początek QRS jest prawidłowy. Jeśli oś jest odchylona, to dołożony jest hemiblok (LAFB lewogram, LPFB prawogram). Zawał w RBBB widać jak zwykle.'),
 ('Przyczyny RBBB', 'bywa u zdrowych (zwłaszcza niepełny); ubytek przegrody międzyprzedsionkowej, zatorowość płucna, choroba wieńcowa, kardiomiopatie, zwyrodnienie układu przewodzącego.')]) + E('rbbb', 'RBBB: rsR′ w V1, szeroki S w I i V6.', '12', ' data-rl="V1"') + '''
<h3>Blok lewej odnogi (LBBB)</h3>
''' + CH('Skąd taki obraz', ['Lewa odnoga nie przewodzi', 'Przegroda pobudza się „na odwrót”, <b>od prawej do lewej</b> → znika małe q w I, aVL, V6', 'Duża lewa komora pobudza się <b>długo i wolno</b>, przez mięsień (szczyt R późno: VAT &gt; 60 ms)', 'Długi prąd w lewo i do tyłu', 'V1: głęboko w dół (QS/rS); I, V6: szeroki, „ścięty” lub zazębiony R, ST i T przeciwne do QRS']) + F('lbbbfazy', 'LBBB: przegroda idzie na odwrót, a potem długo pobudza się lewa komora.') + D([
 ('LBBB: definicja i kryteria', 'QRS ≥ 120 ms + QS/rS w V1–V3 + szeroki, zazębiony R w I, aVL, V5–V6 <b>bez q</b>. Wtórnie przeciwstawne ST-T: V1–V3 ST ↑, T dodatnie; I, aVL, V5–V6 ST ↓, T ujemne. Oś prawidłowa lub w lewo.'),
 ('Znaczenie LBBB', 'prawie zawsze chore serce (nadciśnienie, choroba wieńcowa, kardiomiopatia, wady aortalne). <b>Nowy LBBB + ból w klatce = traktuj jak STEMI.</b> Zawał przy LBBB oceniasz kryteriami Sgarbossy (ST zgodne z QRS ↑ ≥ 1 mm; ST ↓ ≥ 1 mm w V1–V3; uniesienie przeciwstawne ≥ 25% S).')]) + E('lbbb', 'LBBB: QS w V1, szeroki R bez q w V6.', '12', ' data-rl="V1"') + '''
<h3>RBBB i LBBB obok siebie</h3>
<div class="tbl cmpt"><table>
<tr><th></th><th>RBBB</th><th>LBBB</th></tr>
<tr><td>Co się spóźnia</td><td>prawa komora</td><td>lewa komora (i przegroda idzie na odwrót)</td></tr>
<tr><td>QRS</td><td>≥ 0,12 s</td><td>≥ 0,12 s</td></tr>
<tr><td>V1</td><td>rsR′ („M”), koniec w górę</td><td>QS/rS, głęboko w dół</td></tr>
<tr><td>I, aVL, V6</td><td>szeroki S</td><td>szeroki R bez q („wielbłąd”)</td></tr>
<tr><td>ST-T</td><td>V1–V3: ST ↓, T ujemne</td><td>V1–V3: ST ↑; V5–V6: ST ↓, T ujemne</td></tr>
<tr><td>Oś</td><td>bez zmian</td><td>prawidłowa lub w lewo</td></tr>
<tr><td>Zawał na EKG</td><td>widoczny</td><td>zamaskowany → Sgarbossy</td></tr>
<tr><td>Znaczenie</td><td>bywa u zdrowych</td><td>zwykle chore serce</td></tr></table></div>
<p class="hint">Niepełny blok to QRS 110–119 ms z tym samym kształtem. QRS &gt; 110 ms bez cech RBBB i LBBB to nieswoiste zaburzenie przewodzenia śródkomorowego (IVCD).</p>
<h3>Hemibloki (bloki wiązek lewej odnogi)</h3>
<p>Lewa odnoga dzieli się na <b>wiązkę przednią</b> (górę lewej komory) i <b>tylną</b> (dół). Gdy jedna nie działa, druga dalej przewodzi, więc <b>QRS zostaje wąski</b>. Zmienia się tylko kolejność: obszar zablokowanej wiązki pobudza się na końcu i „przeciąga” oś w swoją stronę.</p>
''' + CH('Blok przedniej wiązki (LAFB)', ['Najpierw pobudza się dół lewej komory (wiązka tylna)', 'Na końcu góra, z opóźnieniem', 'Oś ucieka w górę i w lewo (−45° do −90°)', 'qR w I i aVL, rS w II, III, aVF (S w III &gt; S w II)']) + CH('Blok tylnej wiązki (LPFB)', ['Najpierw pobudza się góra (wiązka przednia)', 'Na końcu dół, z opóźnieniem', 'Oś w prawo (+90° do +180°)', 'rS w I i aVL, qR w II, III, aVF (rzadki: rozpoznajesz po wykluczeniu przerostu PK, zatoru, zawału bocznego)']) + F('hemi', 'Hemibloki w odprowadzeniach kończynowych: lustrzane odbicie.') + E('lafb', 'LAFB: oś ok. −50°.') + E('lpfb', 'LPFB: oś ok. +110°.') + '''
<p class="hint">W pytaniach skracane też jako LAH = LAFB (hemiblok przedni) i LPH = LPFB (hemiblok tylny).</p>
<h3>Blok jednowiązkowy, dwuwiązkowy, „trójwiązkowy”</h3>
<div class="tbl"><table>
<tr><th>Rozpoznanie</th><th>Z czego się składa</th><th>Uwagi</th></tr>
<tr><td><b>Jednowiązkowy</b></td><td>RBBB, albo LAFB, albo LPFB</td><td>zwykle bez objawów</td></tr>
<tr><td><b>Dwuwiązkowy</b></td><td>RBBB + LAFB (najczęściej) lub RBBB + LPFB</td><td>zostaje jedna wiązka; ryzyko bloku AV</td></tr>
<tr><td><b>„Trójwiązkowy”</b></td><td>blok dwuwiązkowy + blok AV I° (PQ &gt; 0,20 s)</td><td>określenie kliniczne</td></tr>
<tr><td><b>Naprzemienny blok odnóg</b></td><td>raz RBBB, raz LBBB</td><td>wskazanie do stymulatora</td></tr></table></div>
''' + E('bifasc', 'RBBB + LAFB: rsR′ w V1 i oś ok. −80°.', '12', ' data-rl="V1"') + E('bbb_rlp', 'RBBB + LPFB: rsR′ w V1 i oś w prawo.', '12', ' data-rl="V1"') + '''
<h3>Szeroki QRS: blok odnogi czy coś innego?</h3>
''' + F('szeroki', 'Pięć najczęstszych przyczyn szerokiego QRS. Najpierw spójrz, co jest przed QRS.') + IT([
 ('P przed QRS, PQ zwykły, kształt RBBB lub LBBB', 'blok odnogi'),
 ('Iglica tuż przed QRS', 'stymulacja komorowa (z koniuszka PK wygląda jak LBBB)'),
 ('Krótki PQ + pochyły początek (delta)', 'WPW'),
 ('Szybko, szeroko, P niezależne od QRS', 'VT (dysocjacja AV)'),
 ('Szpiczaste T, brak P, szeroko', 'hiperkaliemia'),
 ('Wolno (20–40/min), P niezależne', 'blok AV III° z rytmem komorowym')]) + '''
<h3>Pytanie „rytm + blok”: jak złożyć rozpoznanie</h3>
<ol class="steps"><li><div><b>Rytm:</b> P przed każdym QRS? R–R równe? (zatokowy, AF, AFL, rytm z iglicą)</div></li>
<li><div><b>Szerokość QRS:</b> ≥ 0,12 s = blok odnogi (albo rytm komorowy, stymulacja, WPW).</div></li>
<li><div><b>V1:</b> w górę (rsR′) = RBBB; w dół = LBBB.</div></li>
<li><div><b>Oś:</b> przy RBBB lewogram = dołożony LAFB, prawogram = LPFB (po wykluczeniu przerostu prawej komory).</div></li>
<li><div><b>Dodatki:</b> niedokrwienie, zawał, przerost, artefakty.</div></li></ol>
''' + IT([('P przed QRS, szeroki QRS, V1 w dół, V6 szeroki R bez q', 'rytm zatokowy + LBBB'), ('Brak P, R–R zupełnie nierówne, szeroki QRS, V1 w dół', 'AF + LBBB'), ('P przed QRS, rsR′ w V1, oś w lewo', 'rytm zatokowy + RBBB + LAFB (LAH)'), ('Iglica przed każdym szerokim QRS', 'rytm stymulowany z komory (wygląda jak LBBB)'), ('Brak P, równo i wolno', 'AF + blok AV III° (rytm zastępczy)'), ('PQ coraz dłuższy do wypadnięcia QRS, rsR′ w V1, oś w lewo', 'Mobitz I + RBBB + LAFB')]) + '''
<h3>Rozwiązane przykłady: „widzisz X → to Y”</h3>
<p class="hint">Najpierw spróbuj sam, potem rozwiń rozwiązanie.</p>
''' + X('Przykład 1. Prawy „M” w V1', E('rbbb', 'Rytm zatokowy ok. 70/min.', '12', ' data-rl="V1"'),
  ['Rytm zatokowy (P przed QRS, równo).', 'QRS ok. 140 ms: blok odnogi.', 'V1: rsR′ → koniec w górę → prawa odnoga.', 'V6, I: szeroki S, oś prawidłowa.'], 'Rytm zatokowy, RBBB.') \
  + X('Przykład 2. V1 w dół, V6 „wielbłąd”', E('lbbb', 'Rytm zatokowy ok. 76/min.', '12', ' data-rl="V1"'),
  ['Rytm zatokowy, brak iglicy.', 'QRS ok. 150 ms: blok odnogi.', 'V1: QS/rS → lewa odnoga; V6: szeroki R bez q, ST ↓ i T ujemne (przeciwnie do QRS).'], 'Rytm zatokowy, LBBB.', 'Nowy LBBB + ból w klatce = jak STEMI (Sgarbossy).') \
  + X('Przykład 3. Wąski QRS, oś ucieka w lewo', E('lafb', 'Rytm zatokowy ok. 74/min.'),
  ['QRS ok. 95 ms: wąski, więc bez bloku odnogi.', 'I ↑ (qR), II i aVF ↓ (rS) → lewogram ok. −50°.', 'qR w aVL, rS w II, III, aVF → przednia wiązka.'], 'Rytm zatokowy, LAFB (hemiblok przedni).') \
  + X('Przykład 4. Prawy „M” + oś w lewo', E('bifasc', 'Rytm zatokowy ok. 72/min, PQ 170 ms.', '12', ' data-rl="V1"'),
  ['QRS 140 ms, V1 rsR′ → RBBB.', 'Oś ok. −80°: RBBB sam osi nie zmienia, więc dołożony LAFB.', 'PQ 170 ms, bez bloku AV.'], 'Rytm zatokowy, RBBB + LAFB (blok dwuwiązkowy).') \
  + X('Przykład 5. Prawy „M” + oś w prawo', E('bbb_rlp', 'Rytm zatokowy ok. 68/min.', '12', ' data-rl="V1"'),
  ['V1 rsR′ → RBBB.', 'Oś ok. +130°: I ujemne, aVF dodatnie → prawogram.', 'Wyklucz przerost PK (brak dominującego R w V1 poza R′), zator, zawał boczny → LPFB.'], 'Rytm zatokowy, RBBB + LPFB (blok dwuwiązkowy).') \
  + X('Przykład 6. Niemiarowo, szeroko, V1 w dół', E('af_lbbb', 'Pasek rytmu w II.', '12', ' data-rl="II"'),
  ['Brak P, R–R zupełnie nierówne → AF.', 'QRS szerokie, V1 QS/rS, V6 szeroki R bez q → LBBB.', 'Stały kształt QRS: nie VT, nie AF z WPW.'], 'AF + LBBB.') \
  + X('Przykład 7. Szeroki QRS z „kreską” przed nim', E('vvi', 'Częstość 60/min, miarowo.', '12', ' data-rl="V1"'),
  ['Przed każdym QRS jest iglica.', 'QRS 160 ms, V1 w dół, oś w lewo: wygląda jak LBBB.'], 'Rytm stymulowany z komory (VVI), nie LBBB.', 'Bez iglicy pomylisz to z LBBB. Iglica zawsze rozstrzyga.') \
  + X('Przykład 8. PQ rośnie, wypada QRS, szeroko', E('wenck_bbb', 'Pasek II i V1.', 'strip', ' data-leads="II,V1" data-secs="8"'),
  ['PQ coraz dłuższy, aż jedno P bez QRS → Mobitz I.', 'QRS szerokie, V1 rsR′ → RBBB.', 'Oś w lewo → LAFB.'], 'Blok AV II° Mobitz I + RBBB + LAFB.', 'Blok AV + blok dwuwiązkowy: ryzyko bloku całkowitego, rozważ stymulator.') \
  + X('Przykład 9. Krótki PQ, pochyły początek QRS', E('wpw', 'Rytm zatokowy ok. 70/min.'),
  ['PQ ok. 100 ms (&lt; 120 ms).', 'Fala delta (pochyły start), najlepiej w I, V4–V6.', 'W bloku odnogi PQ jest prawidłowy, a początek QRS ostry.'], 'WPW, nie blok odnogi.') \
  + X('Przykład 10. Szybko, szeroko, P niezależne', E('vt', 'Komory ok. 165/min.', '12', ' data-rl="V1"'),
  ['QRS ok. 170 ms, miarowo ok. 165/min.', 'P wolniejsze (ok. 82/min) i niezależne od QRS: dysocjacja AV.'], 'Częstoskurcz komorowy (VT).', 'Szeroki szybki rytm = VT, dopóki nie udowodnisz inaczej.') + '''
'''

S['przewodzenie'] = BBB_PART + '''
<h3>Przerost lewej komory (LVH)</h3>
''' + CH('Skąd taki obraz', ['Nadciśnienie, zwężenie zastawki aortalnej, kardiomiopatia przerostowa', 'Lewa komora musi pchać mocniej → mięsień grubieje', 'Więcej mięśnia = większy prąd w lewo i do tyłu', 'Bardzo wysokie R w V5–V6 i bardzo głębokie S w V1–V2', 'Gruby mięsień jest gorzej ukrwiony → „strain”: obniżenie ST i ujemne T w I, aVL, V5–V6']) + F('przerost', 'Przerost = większy mięsień = większe załamki.') + '''
<ul><li><b>Sokolow-Lyon:</b> S w V1 + R w V5 lub V6 <b>&gt; 35 mm</b>.</li>
<li><b>Cornell:</b> R w aVL + S w V3 &gt; 28 mm (mężczyźni) / &gt; 20 mm (kobiety). Też: R w aVL &gt; 11 mm.</li>
<li>Kryteria są pewne, gdy wyjdą (wysoka swoistość), ale często ich nie widać mimo przerostu (niska czułość). U młodych, szczupłych i sportowców same wysokie załamki bywają normą.</li>
<li>Często też: oś w lewo, P mitrale.</li></ul>
''' + E('lvh', 'LVH: SV1 + RV6 ok. 39 mm, strain w I, aVL, V6.') + '''
<h3>Przerost prawej komory (RVH)</h3>
''' + CH('Skąd taki obraz', ['Nadciśnienie płucne, POChP, zator, wady wrodzone', 'Prawa komora grubieje', 'Prąd przesuwa się w prawo i do przodu', 'Prawogram (≥ +110°), wysoki R w V1 (R &gt; S), głęboki S w V6', 'Strain w V1–V3, często P pulmonale']) + E('rvh', 'RVH: prawogram, wysoki R w V1, ujemne T w V1–V3.', '12', ' data-rl="V1"') + IT([
 ('Wysoki R w V1 + wąski QRS + prawogram', 'przerost prawej komory'),
 ('Wysoki R w V1 + wąski QRS + obniżenie ST w V1–V3', 'zawał ściany tylnej'),
 ('Wysoki R w V1 + szeroki QRS (rSR′)', 'RBBB'),
 ('Wysoki R w V1 + krótki PQ i delta', 'WPW (droga lewostronna)')])

# ======================= NIEMIAROWOŚCI (2026-12-08) =======================
S['niemiarowosci'] = B + '''
<p class="lead"><b>Niemiarowość</b> = odstępy R–R są nierówne. To nie jest jeszcze rozpoznanie. Zawsze pytasz: <b>dlaczego</b>? Albo coś przychodzi <b>za wcześnie</b>, albo coś <b>wypada</b>, albo rozrusznik <b>płynnie zmienia tempo</b>, albo w przedsionkach jest <b>chaos</b>.</p>
''' + F('rralgo', 'Cztery pytania po kolei. Zwykle odpowiedź masz po pierwszym albo drugim.') + '''
<h3>1. Słowa, które musisz znać</h3>
''' + D([('Rytm podstawowy', 'zwykły rytm serca (najczęściej zatokowy), do którego „wtrącają się” dodatkowe pobudzenia. Zmierz kilka równych R–R między zwykłymi pobudzeniami: to RR podstawowe.'),
         ('Pobudzenie przedwczesne (ekstrasystolia)', 'uderzenie, które przychodzi wcześniej, niż wypadałoby następne zwykłe. Bez „za wcześnie” nie ma ekstrasystolii.'),
         ('Odstęp sprzężenia', 'czas od zwykłego QRS do przedwczesnego pobudzenia. Im krótszy, tym bliżej T (ryzyko „R na T”).'),
         ('Pauza pełna (wyrównawcza)', 'sprzężenie + przerwa po ekstrasystolii = dokładnie 2 × RR. Typowa dla VES.'),
         ('Pauza niepełna', 'sprzężenie + przerwa &lt; 2 × RR. Typowa dla SVES.'),
         ('Pobudzenie wtrącone', 'VES „wciśnięte” między dwa zwykłe uderzenia, bez żadnej przerwy (częściej przy wolnym rytmie).'),
         ('Aberracja', 'SVES z szerokim QRS (zwykle jak RBBB), bo jedna odnoga jeszcze odpoczywała. Ma P′ przed sobą, więc to nadal nadkomorowe.')]) + '''
<h3>2. Niemiarowość ekstrasystoliczna</h3>
''' + D([('Niemiarowość ekstrasystoliczna', 'nierówne R–R z powodu pobudzeń przedwczesnych wtrąconych w rytm podstawowy. Jeśli w myślach „wytniesz” ekstrasystole z ich przerwami, reszta jest równa.'),
         ('VES / PVC (komorowe)', 'start w mięśniu komory: QRS za wcześnie, szeroki (≥ 0,12 s), dziwny, bez P przed nim, T w przeciwną stronę. Pauza pełna.'),
         ('SVES / PAC (nadkomorowe)', 'start w przedsionku: za wcześnie P′ o innym kształcie, potem zwykły wąski QRS. Pauza niepełna.'),
         ('Ekstrasystolia z łącza AV', 'wąski QRS za wcześnie, a P′ ujemny w II, III, aVF tuż przed QRS (PQ &lt; 0,12 s), w nim albo za nim.')]) + F('ves', 'Komorowa: szeroka, dziwna, bez P. Nadkomorowa: wąska, z P′. Bigeminia: co druga.') + '''
<p><b>Jak to rozpoznać na zapisie (zawsze ta sama kolejność):</b> 1) znajdź rytm podstawowy i RR; 2) wskaż QRS, który jest <b>za wcześnie</b>; 3) wąski czy szeroki? 4) czy przed nim jest P′ (także garb na T)? 5) zmierz pauzę; 6) nazwij wzorzec.</p>
''' + F('pauza', 'Pauzę mierzysz od QRS przed ekstrasystolą do QRS po niej i porównujesz z 2 × RR.') + CH('Dlaczego po VES pauza jest pełna', ['Ognisko w komorze odpala za wcześnie', 'Impuls zwykle nie dochodzi wstecz do węzła SA', 'Węzeł SA odpala o czasie, ale to P trafia na odpoczywające komory i przepada', 'Następne P przychodzi o czasie', 'Przerwa = dokładnie 2 × RR']) + CH('Dlaczego po SVES pauza jest niepełna', ['Ognisko w przedsionku odpala za wcześnie (P′)', 'Fala wchodzi do węzła SA i go „zeruje”', 'Węzeł SA zaczyna odliczać od nowa od P′', 'Następne P przychodzi po ok. 1 cyklu od P′', 'Przerwa &lt; 2 × RR']) + F('drabina', 'Diagram drabinkowy: piętra to węzeł SA, przedsionki (A), węzeł AV i komory (V). Kreski to droga impulsu.') + '''
<div class="tbl"><table>
<tr><th>Wzorzec</th><th>Co widać</th></tr>
<tr><td>Bigeminia</td><td>co drugie pobudzenie przedwczesne (zwykłe, dodatkowe, zwykłe, dodatkowe)</td></tr>
<tr><td>Trigeminia</td><td>co trzecie pobudzenie przedwczesne</td></tr>
<tr><td>Para</td><td>dwa przedwczesne z rzędu</td></tr>
<tr><td>Salwa (nsVT)</td><td>trzy lub więcej z rzędu, ≥ 100/min, krócej niż 30 s</td></tr>
<tr><td>Wielokształtne</td><td>przedwczesne o różnych kształtach = kilka ognisk</td></tr>
</table></div>
''' + F('wzorce', 'N = zwykłe pobudzenie, V = komorowe. Liczysz, co które jest „dodatkowe”.') + CH('Skąd się biorą ekstrasystolie', ['Kofeina, alkohol, stres, niewyspanie, mało potasu lub magnezu, digoksyna, chore serce', 'Komórki poza węzłem SA stają się „nadpobudliwe” (ognisko)', 'Ognisko odpala, zanim przyjdzie zwykły impuls', 'Pobudzenie przedwczesne na EKG']) + '''
<p><b>Znaczenie:</b> pojedyncze u zdrowych są częste i niegroźne. Uważaj na: bardzo liczne, różne kształty, pary i salwy, „R na T”, chore serce. <b>Deficyt tętna:</b> wczesne VES słabo napełnia komorę, więc tętno na nadgarstku bywa wolniejsze niż na EKG (w bigeminii nawet o połowę).</p>
''' + E('pvc1', 'Rytm zatokowy + VES: szeroko, za wcześnie, bez P, pauza pełna.', 'strip', ' data-leads="II,V1" data-secs="10"') + E('pac1', 'Rytm zatokowy + SVES: P′, wąsko, pauza niepełna.', 'strip', ' data-leads="II,V1" data-secs="10"') + E('bigem', 'Bigeminia komorowa.', 'strip', ' data-leads="II" data-secs="10"') + '''
<h3>3. Niemiarowość zatokowa oddechowa</h3>
''' + D([('Niemiarowość zatokowa oddechowa', 'rytm zatokowy, w którym R–R płynnie się zmieniają z oddechem: na wdechu krótsze (szybciej), na wydechu dłuższe (wolniej). U młodych i sportowców to norma.'),
         ('Kryteria', 'P zawsze ten sam i przed każdym QRS, PQ stały, różnica najdłuższego i najkrótszego P–P &gt; 0,12 s (3 małe kratki; inne źródła &gt; 0,16 s – do potwierdzenia z wykładem), zmiana stopniowa, bez pobudzeń przedwczesnych i bez pauz.'),
         ('Test wstrzymania oddechu', 'przy bezdechu niemiarowość oddechowa znika; ekstrasystoliczna, AF i bloki zostają.')]) + F('oddech', 'Na wdechu odstępy coraz krótsze, na wydechu coraz dłuższe. P i PQ się nie zmieniają.') + F('oddmech', 'Oddech „steruje” sercem przez nerw błędny.') + CH('Wdech', ['Ośrodek oddechowy hamuje nerw błędny; do serca wraca więcej krwi', 'Mniej acetylocholiny na węźle SA', 'Węzeł SA „ładuje się” szybciej', 'R–R krótsze']) + CH('Wydech', ['Nerw błędny znowu działa', 'Więcej acetylocholiny na węźle SA', 'Węzeł SA „ładuje się” wolniej', 'R–R dłuższe']) + '''
<p><b>Kiedy jej nie ma:</b> wysiłek, szybki rytm, starszy wiek, cukrzyca z neuropatią, niewydolność serca, po atropinie. Brak tej zmienności bywa gorszym znakiem niż jej obecność. Zmienność rytmu <b>bez związku z oddechem</b> u starszych (choroba węzła SA) to już nie norma.</p>
''' + E('rsa', 'Niemiarowość zatokowa oddechowa: R–R „falują”, P takie same.', 'strip', ' data-leads="II" data-secs="10"') + '''
<h3>4. Inne niemiarowości: jak nie pomylić</h3>
<div class="key"><p><b>Najpierw zmierz P–P, potem R–R.</b> P–P równe, a brakuje QRS → kłopot z przewodzeniem AV (blok AV). P–P też nierówne → węzeł SA, ekstrasystolie, oddech albo wędrujący rozrusznik.</p></div>
''' + F('porown', 'Najczęściej mylone niemiarowości obok siebie.') + '''
<div class="tbl"><table>
<tr><th>Niemiarowość</th><th>Załamki P</th><th>Najważniejsza cecha</th></tr>
<tr><td>Ekstrasystoliczna</td><td>są (przed SVES inny P′, przed VES brak)</td><td>coś przychodzi za wcześnie, potem pauza</td></tr>
<tr><td>Zatokowa oddechowa</td><td>takie same, PQ stały</td><td>R–R zmieniają się płynnie z oddechem</td></tr>
<tr><td>Migotanie przedsionków</td><td>brak, linia drży</td><td>każdy R–R inny, nie da się znaleźć rytmu podstawowego</td></tr>
<tr><td>Blok SA II°</td><td>w pauzie brak P</td><td>pauza = 2 × P–P</td></tr>
<tr><td>Zatrzymanie zatokowe</td><td>w pauzie brak P</td><td>pauza nie jest wielokrotnością P–P</td></tr>
<tr><td>Wędrujący rozrusznik</td><td>co najmniej 3 różne kształty</td><td>zmienny PQ, &lt; 100/min (≥ 100 = MAT)</td></tr>
<tr><td>Blok AV II° Mobitz I</td><td>równe P–P</td><td>PQ rośnie, aż P bez QRS</td></tr>
<tr><td>Blok AV II° Mobitz II</td><td>równe P–P</td><td>PQ stały, nagle P bez QRS</td></tr>
<tr><td>Zablokowany SVES</td><td>P′ za wcześnie, w T</td><td>T przed pauzą z garbem, pauza &lt; 2 × P–P</td></tr>
</table></div>
''' + IT([('Wąski QRS za wcześnie, przed nim inny P′, pauza krótsza niż 2 × RR', 'SVES (niemiarowość ekstrasystoliczna nadkomorowa)'),
          ('Szeroki, dziwny QRS za wcześnie, bez P, pauza = 2 × RR', 'VES (niemiarowość ekstrasystoliczna komorowa)'),
          ('Co drugi QRS szeroki i za wcześnie', 'bigeminia komorowa'),
          ('R–R płynnie krótsze i dłuższe, P i PQ takie same', 'niemiarowość zatokowa oddechowa'),
          ('Brak P, każdy R–R inny', 'migotanie przedsionków'),
          ('Pauza bez P równa 2 × P–P', 'blok SA II°'),
          ('Garb na T, potem pauza bez QRS', 'zablokowany SVES (nie blok AV)'),
          ('P–P równe, PQ rośnie, P bez QRS', 'blok AV II° Mobitz I'),
          ('P zmienia kształt co kilka uderzeń, PQ zmienny', 'wędrujący rozrusznik'),
          ('RBBB + prawogram + przedwczesne QRS takie jak reszta, z P′', 'RBBB + LPFB + niemiarowość ekstrasystoliczna (SVES)')]) + '''
<h3>5. Rozwiązane przykłady</h3>
''' + X('Przykład 1. Szeroki „intruz”', E('pvc1', 'Pasek rytmu w II.'),
  ['Między szerokimi QRS: P przed każdym QRS, równe R–R → rytm zatokowy.', 'Szerokie QRS przychodzą za wcześnie, bez P, T w drugą stronę → VES.', 'Przerwa wokół VES = 2 × RR → pauza pełna.'], 'Rytm zatokowy z VES: niemiarowość ekstrasystoliczna komorowa.', 'To nie AF: są P i równy rytm między VES.') \
  + X('Przykład 2. R–R „falują”', E('rsa', 'II, zdrowy 20-latek.', 'strip', ' data-leads="II" data-secs="10"'),
  ['P zawsze taki sam, PQ stały → rytm zatokowy.', 'Odstępy kolejno coraz krótsze, potem coraz dłuższe.', 'Nic nie przychodzi „za wcześnie”, nic nie wypada.'], 'Niemiarowość zatokowa oddechowa (norma).') \
  + X('Przykład 3. Pauza z garbem na T', E('pacbl', 'II i V1.', 'strip', ' data-leads="II,V1" data-secs="10"'),
  ['Rytm zatokowy i nagła przerwa bez QRS.', 'T tuż przed przerwą ma dodatkowy garb → schowany P′.', 'P′ przyszedł za wcześnie, więc to nie blok AV.'], 'Zablokowane pobudzenie przedwczesne nadkomorowe.', 'Częsty błąd: Mobitz II. W Mobitz II P–P są równe.') \
  + X('Przykład 4. Pauza bez P', E('sab2', 'II.', 'strip', ' data-leads="II" data-secs="10"'),
  ['P–P równe aż do przerwy.', 'W przerwie nie ma ani P, ani QRS.', 'Przerwa = 2 × P–P.'], 'Blok zatokowo-przedsionkowy II°.') \
  + X('Przykład 5 (z zaliczenia). Prawy „M”, oś w prawo, przedwczesne', E('rlp_pac', 'Pasek rytmu w V1.', '12', ' data-rl="V1"'),
  ['Dwa pobudzenia przychodzą za wcześnie, mają P′ i taki sam kształt jak reszta → SVES.', 'Szeroki QRS z rsR′ w V1 → RBBB.', 'Oś w prawo (I w dół, aVF w górę) → LPFB.'], 'RBBB + LPFB + niemiarowość ekstrasystoliczna (nadkomorowa).', 'Przy bloku odnogi wszystkie QRS są szerokie: pochodzenie ekstrasystolii oceniasz po kształcie (taki sam = nadkomorowa) i po P′.')

# ======================= ŚCIĄGA =======================
S['sciaga'] = B + '''
<div class="tbl"><table>
<tr><th>Co</th><th>Norma</th><th>Poza normą znaczy</th></tr>
<tr><td>Częstość</td><td class="num">60–100/min</td><td>&lt; 60 bradykardia, &gt; 100 tachykardia</td></tr>
<tr><td>Oś</td><td class="num">−30° do +90°</td><td>lewogram / prawogram / skrajna</td></tr>
<tr><td>P</td><td class="num">&lt; 0,12 s, &lt; 2,5 mm</td><td>szeroki „M” = lewy przedsionek, wysoki = prawy</td></tr>
<tr><td>PQ</td><td class="num">0,12–0,20 s</td><td>dłuższy = blok AV, krótszy = WPW</td></tr>
<tr><td>QRS</td><td class="num">&lt; 0,12 s</td><td>szeroki: blok odnogi, rytm z komory, stymulator, WPW, ↑K⁺</td></tr>
<tr><td>Q patologiczny</td><td>–</td><td>≥ 0,04 s lub ≥ 1/4 R → stary zawał</td></tr>
<tr><td>ST</td><td>na linii</td><td>STEMI: ≥ 1 mm (V2–V3: 2 / 2,5 / 1,5 mm); obniżenie ≥ 0,5 mm</td></tr>
<tr><td>T</td><td>zgodny z QRS</td><td>ujemny normalnie tylko w aVR, III, V1</td></tr>
<tr><td>QTc</td><td class="num">♂ ≤ 450, ♀ ≤ 460 ms</td><td>&gt; 500 ms ryzyko torsade</td></tr>
<tr><td>LVH (Sokolow)</td><td class="num">≤ 35 mm</td><td>S V1 + R V5/V6 &gt; 35 mm</td></tr>
</table></div>
''' + IT([
 ('Każdy P ma QRS, 60–100/min', 'rytm zatokowy'), ('Brak P, nieregularnie', 'AF'), ('Piła, 150 albo 75/min', 'AFL'),
 ('Wąski, równy, 150–250, bez P', 'AVNRT/AVRT'), ('Krótki PQ + delta', 'WPW'), ('Szeroki, równy, szybki, dysocjacja', 'VT'),
 ('PQ długi stały', 'blok I°'), ('PQ rośnie → wypada', 'Mobitz I'), ('PQ stały → nagle wypada', 'Mobitz II'), ('P i QRS niezależne', 'blok III°'),
 ('Iglice + szeroki QRS jak LBBB', 'stymulacja z prawej komory'),
 ('V1 w górę rSR′, szeroki S w I/V6', 'RBBB'), ('V1 w dół, szeroki R bez q w V6', 'LBBB'), ('Lewogram, wąski QRS', 'LAFB'),
 ('Ogromne QRS + strain V5–V6', 'LVH'), ('Prawogram + wysoki R w V1', 'RVH'),
 ('Uniesienie ST II, III, aVF + lustro', 'STEMI dolny'), ('Uniesienie ST V1–V4', 'STEMI przedni'),
 ('Obniżenie ST wszędzie + ↑ aVR', 'pień / wiele naczyń'), ('Wklęsłe ST wszędzie + ↓PQ', 'zapalenie osierdzia'),
 ('T szpiczaste', 'hiperkaliemia'), ('T płaskie + U', 'hipokaliemia'), ('Długi ST', 'hipokalcemia'), ('Brak ST', 'hiperkalcemia')]) + '''
<div class="key"><p><b>Liczby:</b> mała kratka 0,04 s · duża 0,2 s · częstość = 300 / duże kratki · PQ 0,12–0,20 s · QRS &lt; 0,12 s · QT &lt; połowy RR.</p></div>'''
