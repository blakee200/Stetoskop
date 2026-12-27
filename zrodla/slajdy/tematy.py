"""Przeglądarka slajdów: które slajdy należą do którego tematu.

PLIKI   klucz prezentacji -> (nazwa pokazywana na stronie, nazwa pliku PDF na Dysku)
        PDF-ów nie trzymamy w repo; build.py szuka ich w katalogu $SLAJDY_PDF jako <klucz>.pdf
TEMATY  przedmiot -> lista tematów: id, tytul, dzial (nagłówek grupy, opcjonalny),
        notatka (adres rozdziału notatek, z którego jest link „Slajdy”), prezentacje [(klucz, od, do)]
        od/do = numery stron PDF-a (włącznie); None = cała prezentacja.
        Pierwsza prezentacja w temacie to ta, z której powstała notatka."""

PLIKI = {
    # Patofizjologia (Dysk: Studia/Patofizjologia/Prezki)
    'pf-aminokwasy': ('Metabolizm aminokwasów, dna moczanowa 2026', 'Metabolizm aminokwasów_dna moczanowa 2026.pdf'),
    'pf-lipidy': ('Zaburzenia gospodarki lipidowej 2026', 'Patofizjologia zaburzeń gospodarki lipidowej 26.pdf'),
    'pf-weglowodany-1': ('Węglowodany I 2026', 'WĘGLOWODANY 01 2026.pdf'),
    'pf-weglowodany-2': ('Węglowodany II 2026', 'WĘGLOWODANY 02 2026.pdf'),
    'pf-ogtt': ('OGTT 2026', 'OGTT-2026.pdf'),
    'pf-wysilek-zm': ('Zespół metaboliczny i wysiłek fizyczny 2026', 'Wysiłek fizyczny + zespół metaboliczny 26.pdf'),
    'pf-nadcisnienie': ('Nadciśnienie tętnicze pierwotne i wtórne', 'Nadciśnienie tętnicze 25 pierwotne i wtórne z filmami N.płucne.pdf'),
    'pf-nadcisnienie-klasyfikacja': ('Klasyfikacja ciśnienia (PTNT/PTK 2024)', 'nadciśnie klasyfikacja.pdf'),
    'pf-miazdzyca-ozw': ('Miażdżyca i choroba wieńcowa 2026', 'KARDIOLOGIA_miazdzyca_OZW_2026.pdf'),
    'pf-ns-przewlekla': ('Niewydolność serca 2024', 'KARDIOLOGIA_niewydolność serca_2024 bez filmu.pptx.pdf'),
    'pf-ns-ostra': ('Ostra niewydolność serca 2024', 'KARDIOLOGIA_ostra niewydolność serca_2024.pptx.pdf'),
    'pf-wady': ('Wady serca', 'KARDIOLOGIA wady serca .pdf'),
    # Patomorfologia K2: eu_06–eu_10 (z nich jest „Notatka z prezentacji”)
    'pm-eu-trzon': ('Podstawa notatki (eu_06)', 'eu_06. Patologia układu płciowego żeńskiego cz. I'),
    'pm-eu-szyjka': ('Podstawa notatki (eu_06)', 'eu_06. Patologia układu płciowego żeńskiego cz. II'),
    'pm-eu-sutek': ('Podstawa notatki (eu_07)', 'eu_07. Patologia sutka'),
    'pm-eu-jadro': ('Podstawa notatki (eu_08)', 'eu_08. Patologia układu płciowego męskiego'),
    'pm-eu-skora': ('Podstawa notatki (eu_09)', 'eu_09. Patologia skóry'),
    'pm-eu-tarczyca': ('Podstawa notatki (eu_10)', 'eu_10. Patologia tarczycy i nadnerczy'),
    # Dysk: Studia/Patomorfologia/Prezentacje/Patomorfologia Kolokwium 2 - prezentacje i preparaty
    'pm-trzon': ('Seminarium: nowotwory złośliwe trzonu', 'Seminarium - Nowotwory złośliwe trzonu macicy - slajdy 489-529.pdf'),
    'pm-szyjka': ('Seminarium: rak szyjki macicy', 'Seminarium - Rak szyjki macicy - slajdy 351-414.pdf'),
    'pm-trofoblast': ('Wykład 12', 'Wykład 12 - Ciążowa choroba trofoblastyczna - slajdy 959-1004.pdf'),
    'pm-sutek-krotka': ('Seminarium (krótka wersja)', 'Seminarium - Zmiany niezłośliwe piersi - krótka - slajdy 748-796.pdf'),
    'pm-jadro': ('Seminarium: nowotwory jądra', 'Seminarium - Nowotwory jądra - slajdy 415-488.pdf'),
    'pm-prostata': ('Wykład 10', 'Wykład 10 - Rak prostaty - slajdy 917-958.pdf'),
    'pm-czerniak': ('Wykład 14', 'Wykład 14 - Czerniak - slajdy 1058-1118.pdf'),
    'pm-tarczyca': ('Seminarium: tarczyca i nadnercza', 'Seminarium - Patologia tarczycy i nadnerczy - slajdy 276-350.pdf'),
    'pm-tarczyca-2019': ('Seminarium 2019/2020', 'Seminarium - Patologia tarczycy i nadnerczy 2019-2020 - slajdy 851-889.pdf'),
    'pm-rak-tarczycy': ('Wykład 13', 'Wykład 13 - Rak tarczycy - slajdy 1005-1057.pdf'),
    'pm-tarczyca-nowotwory': ('Wykład: nowotwory złośliwe tarczycy', 'Wykład - Nowotwory złośliwe tarczycy - slajdy 890-916.pdf'),
    'pm-prep-zenski': ('Preparaty', 'Preparaty z tematu - Układ żeński.pdf'),
    'pm-prep-sutek': ('Preparaty', 'Preparaty z tematu - Sutek.pdf'),
    'pm-prep-meski': ('Preparaty', 'Preparaty z tematu - Układ męski.pdf'),
    'pm-prep-skora': ('Preparaty', 'Preparaty z tematu - Skóra.pdf'),
    'pm-prep-tarczyca': ('Preparaty', 'Preparaty z tematu - Tarczyca i nadnercza.pdf'),
    # Dermatologia (Dysk: Studia/Dermatologia/Prezentacje)
    'derm-semiotyka': ('Semiotyka', 'SEMIOTYKA.pdf'),
    'derm-luszczyca': ('Łuszczyca 2022/2023', 'ŁUSZCZYCA 2022.2023.pdf'),
    'derm-bakteryjne': ('Choroby bakteryjne', 'CHOROBY BAKTERYJNE.pdf'),
    'derm-kila': ('Kiła', 'Kiła.pdf'),
    'derm-wirusowe': ('Choroby wirusowe', 'Choroby wirusowe.pdf'),
    'derm-grzybice': ('Grzybice skóry', 'Grzybice skóry.pdf'),
    'derm-alergiczne': ('Choroby alergiczne', 'choroby alergiczne-lekarski.pdf'),
    'derm-nowotwory': ('Stany przednowotworowe i nowotwory', 'Choroby nowotworowe skóry i błon śluzowych lekarski.pdf'),
    'derm-nowotwory-2026': ('Nowotwory skóry 2026', 'nowotwory_lekarski_2026.pdf'),
}

_PF = '/patofizjologia/kolokwium-1/prezentacje/#c-'
_PM = '/patomorfologia/kolokwium-2/prezentacje/#c-'
_DE = '/dermatologia/egzamin/#c-'


def _t(id, tytul, prezentacje, notatka='', dzial=''):
    return {'id': id, 'tytul': tytul, 'dzial': dzial, 'notatka': notatka,
            'prezentacje': [(p, None, None) if isinstance(p, str) else p for p in prezentacje]}


TEMATY = {
    'patofizjologia': {'nazwa': 'Patofizjologia', 'zakres': 'Kolokwium 1', 'tematy': [
        _t('aa', 'Wrodzone wady metabolizmu aminokwasów', [('pf-aminokwasy', 1, 35)], _PF + 'aa'),
        _t('dna', 'Dna moczanowa i kwas moczowy', [('pf-aminokwasy', 36, 55)], _PF + 'dna'),
        _t('lip', 'Lipidy i dyslipidemie', [('pf-lipidy', 1, 44)], _PF + 'lip'),
        _t('ot', 'Leptyna, otyłość i adipokiny', [('pf-lipidy', 45, 83)], _PF + 'ot'),
        _t('ins', 'Metabolizm węglowodanów, enzymopatie i insulina', [('pf-weglowodany-1', 1, 32)], _PF + 'ins'),
        _t('dm', 'Cukrzyca – klasyfikacja i insulinooporność', [('pf-weglowodany-1', 33, 68)], _PF + 'dm'),
        _t('pow', 'Powikłania cukrzycy', ['pf-weglowodany-2'], _PF + 'pow'),
        _t('ogtt', 'OGTT, rozpoznanie cukrzycy i cukrzyca w ciąży', ['pf-ogtt'], _PF + 'ogtt'),
        _t('zm', 'Zespół metaboliczny', [('pf-wysilek-zm', 1, 20)], _PF + 'zm'),
        _t('wys', 'Wysiłek fizyczny', [('pf-wysilek-zm', 21, 45)], _PF + 'wys'),
        _t('nt', 'Nadciśnienie tętnicze – rozpoznanie i postać pierwotna', [('pf-nadcisnienie', 1, 29), 'pf-nadcisnienie-klasyfikacja'], _PF + 'nt'),
        _t('ntw', 'Nadciśnienie tętnicze wtórne', [('pf-nadcisnienie', 30, 71)], _PF + 'ntw'),
        _t('ntp', 'Nadciśnienie płucne', [('pf-nadcisnienie', 72, 82)], _PF + 'ntp'),
        _t('mia', 'Miażdżyca', [('pf-miazdzyca-ozw', 1, 34)], _PF + 'mia'),
        _t('ozw', 'Choroba wieńcowa, ostry zespół wieńcowy i zawał serca', [('pf-miazdzyca-ozw', 35, 76)], _PF + 'ozw'),
        _t('nsp', 'Przewlekła niewydolność serca', ['pf-ns-przewlekla'], _PF + 'nsp'),
        _t('nso', 'Ostra niewydolność serca i wstrząs', ['pf-ns-ostra'], _PF + 'nso'),
        _t('wad', 'Wybrane wady serca', ['pf-wady'], _PF + 'wad'),
    ]},
    'patomorfologia': {'nazwa': 'Patomorfologia', 'zakres': 'Kolokwium 2', 'tematy': [
        _t('trzon', 'Nowotwory trzonu macicy', ['pm-eu-trzon', 'pm-trzon'], _PM + 'trzon', 'Układ żeński'),
        _t('szyjka', 'Rak szyjki macicy', ['pm-eu-szyjka', 'pm-szyjka'], _PM + 'szyjka', 'Układ żeński'),
        _t('trofoblast', 'Ciążowa choroba trofoblastyczna', ['pm-trofoblast'], '', 'Układ żeński'),
        _t('prep-zenski', 'Preparaty: układ żeński', ['pm-prep-zenski'], '', 'Układ żeński'),
        _t('sutek', 'Zmiany niezłośliwe piersi', ['pm-eu-sutek', 'pm-sutek-krotka'], _PM + 'sutek', 'Pierś'),
        _t('prep-sutek', 'Preparaty: pierś', ['pm-prep-sutek'], '', 'Pierś'),
        _t('jadro', 'Nowotwory jądra', ['pm-eu-jadro', 'pm-jadro'], _PM + 'jadro', 'Układ męski'),
        _t('prostata', 'Rak prostaty', ['pm-prostata'], '', 'Układ męski'),
        _t('prep-meski', 'Preparaty: układ męski', ['pm-prep-meski'], '', 'Układ męski'),
        _t('skora', 'Patologia skóry', ['pm-eu-skora'], _PM + 'skora', 'Skóra'),
        _t('czerniak', 'Czerniak', ['pm-czerniak'], '', 'Skóra'),
        _t('prep-skora', 'Preparaty: skóra', ['pm-prep-skora'], '', 'Skóra'),
        _t('tarczyca', 'Tarczyca i nadnercza', ['pm-eu-tarczyca', 'pm-tarczyca', 'pm-tarczyca-2019'], _PM + 'tarczyca', 'Tarczyca i nadnercza'),
        _t('rak-tarczycy', 'Raki tarczycy', ['pm-rak-tarczycy', 'pm-tarczyca-nowotwory'], '', 'Tarczyca i nadnercza'),
        _t('prep-tarczyca', 'Preparaty: tarczyca i nadnercza', ['pm-prep-tarczyca'], '', 'Tarczyca i nadnercza'),
    ]},
    'dermatologia': {'nazwa': 'Dermatologia', 'zakres': 'Egzamin', 'tematy': [
        _t('semiotyka', 'Semiotyka: od skóry do wykwitu', ['derm-semiotyka'], _DE + 'semiotyka'),
        _t('luszczyca', 'Łuszczyca i choroby rogowacenia', ['derm-luszczyca'], _DE + 'luszczyca'),
        _t('bakteryjne', 'Choroby bakteryjne skóry', ['derm-bakteryjne'], _DE + 'bakteryjne'),
        _t('kila', 'Kiła', ['derm-kila'], _DE + 'kila'),
        _t('wirusowe', 'Choroby wirusowe skóry', ['derm-wirusowe'], _DE + 'wirusowe'),
        _t('grzybice', 'Grzybice skóry', ['derm-grzybice'], _DE + 'grzybice'),
        _t('alergiczne', 'Choroby alergiczne skóry', ['derm-alergiczne'], _DE + 'alergiczne'),
        _t('nowotwory', 'Stany przedrakowe i nowotwory skóry', ['derm-nowotwory', 'derm-nowotwory-2026'], _DE + 'nowotwory'),
    ]},
}
