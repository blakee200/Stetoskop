/* Stetoskop – lista przedmiotów z materiałami (notatki, quizy), z podziałem na kolokwia.
   Dodanie przedmiotu = folder /<id>/ ze stroną przedmiotu (kopia /patofizjologia/index.html z innym
   data-przedmiot) + wpis tutaj. Strona główna, strona przedmiotu, kalendarz i panel admina budują się z tej listy.
   Dodanie materiałów do kolokwium = folder /<id>/kolokwium-N/ + w jego wpisie: sciezka, linki (i quiz, pytania, hist).
   Kolokwium bez „sciezka” jest pokazywane jako „materiały w przygotowaniu” (z zakresem, jeśli jest znany).
   Pola przedmiotu:
     plan       nazwa przedmiotu w harmonogramie PUM (jeśli inna niż nazwa)
     dalej      stare linki z kotwicą (/patomorfologia/#quiz) prowadzą do tej podstrony (sprzed podziału na kolokwia)
     pytania, hist, quiz   quiz przedmiotu dla kalendarza i paska postępu (= kolokwium, które ma quiz)
   Pola kolokwium:
     nr, nazwa (opcjonalnie zamiast „Kolokwium N”, np. „Egzamin”), zakres (lista tematów), sciezka, linki [[tekst, kotwica|plik|/adres od głównego katalogu]], pytania, hist, quiz
     hist: klucz localStorage z historią quizu (obiekt {idPytania: [podejścia, trafienia]}). */
window.STK_PRZEDMIOTY = [
  {
    id: 'patomorfologia',
    nazwa: 'Patomorfologia',
    sciezka: '/patomorfologia/',
    dalej: '/patomorfologia/kolokwium-2/',
    opis: 'Cały rok w 4 kolokwiach. Teraz: kolokwium 2 – układ żeński, pierś, układ męski, skóra, tarczyca i nadnercza.',
    ikona: '<circle cx="13" cy="13" r="8"/><path d="M19 19l8 8"/><circle cx="11" cy="11" r="1.6" fill="currentColor" stroke="none"/><circle cx="15.5" cy="14.5" r="1.3" fill="currentColor" stroke="none"/>',
    kolokwia: [
      { nr: 1, zakres: ['Zaburzenia w krążeniu', 'Zmiany wsteczne i rozplemowe', 'Zapalenia', 'Nowotwory 1 – rak żołądka i jelita grubego', 'Nowotwory 2 – rak płuca, rak nerki, międzybłoniak'] },
      {
        nr: 2,
        zakres: ['Układ płciowy żeński', 'Pierś', 'Układ płciowy męski', 'Skóra', 'Tarczyca i nadnercza'],
        sciezka: '/patomorfologia/kolokwium-2/',
        linki: [
          ['Notatki – wybierz wersję', 'notatki.html'],
          ['Quiz – pula pytań (603)', '#quiz'],
          ['Szkiełka – fiszki (11)', '#szkielka'],
          ['Slajdy z prezentacji – 15 tematów', '/slajdy/#/patomorfologia']
        ],
        quiz: '/patomorfologia/kolokwium-2/#quiz',
        pytania: 603,
        hist: 'patq_hist'
      },
      { nr: 3, zakres: ['Choroby dzieci', 'Przewód pokarmowy 1 – żołądek, przełyk, pęcherzyk żółciowy', 'Przewód pokarmowy 2 – wątroba, jelito grube, trzustka, MEN, GIST', 'Układ krążenia i układ oddechowy'] },
      { nr: 4, zakres: ['Układ ruchu', 'Głowa i szyja, układ nerwowy', 'Układ chłonny', 'Układ moczowy'] }
    ],
    quiz: '/patomorfologia/kolokwium-2/#quiz',
    pytania: 603,
    hist: 'patq_hist'
  },
  {
    id: 'patofizjologia',
    nazwa: 'Patofizjologia',
    sciezka: '/patofizjologia/',
    opis: 'Cały rok w 3 kolokwiach. Kolokwium 1 – metabolizm, cukrzyca, lipidy, otyłość, nadciśnienie, miażdżyca i niewydolność serca.',
    ikona: '<path d="M4 17h6l3-7 4 14 3-9 2 2h6"/>',
    kolokwia: [
      {
        nr: 1,
        zakres: ['Wrodzone wady metabolizmu aminokwasów', 'Dna moczanowa', 'Węglowodany, insulina i cukrzyca (typy, powikłania, diagnostyka)', 'Lipidy i dyslipidemie', 'Leptyna i otyłość, zespół metaboliczny', 'Wysiłek fizyczny', 'Nadciśnienie tętnicze', 'Miażdżyca i ryzyko sercowo-naczyniowe', 'Niewydolność serca', 'Wybrane wady serca'],
        sciezka: '/patofizjologia/kolokwium-1/prezentacje/',
        linki: [
          ['Notatka z prezentacji – 18 tematów + 253 pytania kontrolne', ''],
          ['Quiz – 88 pytań z puli (wyjaśnienie każdej opcji)', '../quiz.html'],
          ['Slajdy z prezentacji – 18 tematów', '/slajdy/#/patofizjologia']
        ],
        quiz: '/patofizjologia/kolokwium-1/quiz.html',
        pytania: 88,
        hist: 'stk:patofizjologia:k1:q_hist'
      },
      { nr: 2 },
      { nr: 3 }
    ],
    quiz: '/patofizjologia/kolokwium-1/quiz.html',
    pytania: 88,
    hist: 'stk:patofizjologia:k1:q_hist'
  },
  {
    id: 'dermatologia',
    nazwa: 'Dermatologia',
    sciezka: '/dermatologia/',
    opis: 'Notatki z prezentacji, pula pytań przypisana do tematów i fiszki ze zdjęć klinicznych (umiem / nie umiem).',
    ikona: '<path d="M16 4c5 6 8 9.5 8 13.5a8 8 0 0 1-16 0C8 13.5 11 10 16 4z"/><path d="M12 19a4 4 0 0 0 4 4" />',
    kolokwia: [
      {
        nr: 1,
        nazwa: 'Egzamin',
        zakres: ['Semiotyka, łuszczyca i rogowacenia', 'Choroby bakteryjne, wirusowe i grzybice', 'Kiła', 'Choroby alergiczne i AZS', 'Nowotwory skóry i chłoniaki', 'Pula pytań: 477 pytań w 16 działach (m.in. HIV, STD, kolagenozy, pęcherzowe)'],
        sciezka: '/dermatologia/egzamin/',
        linki: [
          ['Notatki – 8 rozdziałów', ''],
          ['Quiz – 477 pytań', 'quiz.html'],
          ['Fiszki ze zdjęć – 169', 'fiszki.html'],
          ['Slajdy z prezentacji – 8 tematów', '/slajdy/#/dermatologia']
        ],
        quiz: '/dermatologia/egzamin/quiz.html',
        pytania: 477,
        hist: 'stk:dermatologia:q_hist'
      }
    ],
    quiz: '/dermatologia/egzamin/quiz.html',
    pytania: 477,
    hist: 'stk:dermatologia:q_hist'
  },
  {
    id: 'pediatria',
    nazwa: 'Pediatria',
    sciezka: '/pediatria/',
    opis: 'Propedeutyka pediatrii: symulacje CSM, badanie dziecka i stany zagrożenia życia. Teraz: CSM 1 – BLS, ABCDE i SAMPLE.',
    ikona: '<circle cx="16" cy="9" r="4.5"/><path d="M8 27v-5a8 8 0 0 1 16 0v5"/><path d="M13 9.5h.01M19 9.5h.01"/><path d="M14 12.2c1.2.9 2.8.9 4 0"/>',
    kolokwia: [
      {
        nr: 1,
        nazwa: 'CSM 1 – BLS u dziecka',
        zakres: ['Ocena ABCDE dziecka (AVPU, skala Glasgow, normy wg wieku)', 'Wywiad SAMPLE', 'BLS u dziecka: 5 oddechów, 15:2, uciśnięcia, AED, zadławienie', 'Pytania sprawdzające na wejściówkę (48) i fiszki Anki (82)'],
        sciezka: '/pediatria/csm-1/',
        linki: [
          ['Notatka – 4 rozdziały', ''],
          ['ABCDE', '#c-abcde'],
          ['SAMPLE', '#c-sample'],
          ['BLS', '#c-bls'],
          ['Quiz – 48 pytań', 'quiz.html'],
          ['Pytania – 48', '#c-pytania'],
          ['Fiszki do Anki – 82 (.txt)', 'fiszki-anki.txt']
        ],
        quiz: '/pediatria/csm-1/quiz.html',
        pytania: 48,
        hist: 'stk:pediatria:csm1:q_hist'
      },
      { nr: 2, nazwa: 'CSM 2 – wstrząs anafilaktyczny i hipowolemiczny', zakres: ['Wstrząs anafilaktyczny – zasady postępowania', 'Wstrząs hipowolemiczny – zasady postępowania'] }
    ],
    quiz: '/pediatria/csm-1/quiz.html',
    pytania: 48,
    hist: 'stk:pediatria:csm1:q_hist'
  },
  {
    id: 'choroby-wewnetrzne',
    nazwa: 'Choroby wewnętrzne',
    sciezka: '/choroby-wewnetrzne/',
    opis: 'Poradnik podstawowego badania fizykalnego od A do Z: serce, płuca, brzuch, głowa i szyja. Ze schematami i nagraniami tonów serca, szmerów i dźwięków płucnych.',
    ikona: '<path d="M10 4v8a6 6 0 0 0 12 0V4"/><path d="M16 18v3a5 5 0 0 0 10 0v-2"/><circle cx="26" cy="16" r="3"/><circle cx="10" cy="4" r="1.4" fill="currentColor" stroke="none"/><circle cx="22" cy="4" r="1.4" fill="currentColor" stroke="none"/>',
    kolokwia: [
      {
        nr: 1,
        nazwa: 'Poradnik badania fizykalnego',
        zakres: ['Przygotowanie i badanie ogólne (parametry życiowe, skóra, obrzęki, węzły chłonne)', 'Serce: punkty osłuchiwania, tony S1–S4, szmery', 'Płuca: opukiwanie, szmery prawidłowe, rzężenia, świsty, stridor, tarcie', 'Brzuch: perystaltyka, palpacja narządów, objawy otrzewnowe', 'Głowa, szyja, kończyny i badanie neurologiczne w skrócie', 'Zapis badania i czerwone flagi'],
        sciezka: '/choroby-wewnetrzne/badanie-fizykalne/',
        linki: [
          ['Poradnik – 6 rozdziałów', ''],
          ['Serce i szmery – nagrania', '#c-serce'],
          ['Płuca – nagrania', '#c-pluca']
        ]
      }
    ]
  },
  {
    id: 'ekg',
    nazwa: 'EKG',
    sciezka: '/ekg/',
    opis: 'EKG od A do Z: podstawy, analiza krok po kroku i patologie z zajęć, prawdziwe zapisy do każdej patologii, trening pomiarów i symulator zaliczenia.',
    ikona: '<path d="M3 17h6l2-4 3 9 4-17 4 20 2-8h5"/>',
    kolokwia: [
      {
        nr: 1,
        nazwa: 'Zaliczenie z EKG',
        zakres: ['Podstawy: elektrofizjologia, krzywa EKG, odprowadzenia, analiza krok po kroku', 'Zaburzenia jonowe: potas, wapń, magnez', 'Bloki AV, stymulacja serca, ICD', 'Choroba niedokrwienna i zawał', 'Arytmie: AF, AFL, SVT, WPW, VT, VF, niemiarowości', 'Bloki odnóg, hemibloki, przerosty komór'],
        sciezka: '/ekg/notatka/',
        linki: [
          ['Notatka – od podstaw', '#start'],
          ['Trening podstaw', '#trening'],
          ['Symulator zaliczenia', '#zaliczenie'],
          ['Symulator: tryb trudny', '#trudne'],
          ['Moje błędy', '#bledy'],
          ['Ściąga: normy i kryteria', '#sciaga']
        ]
      }
    ]
  }
];
window.STK_PRZEDMIOTY.przerobione = function (p) {
  if (!p.hist) return 0;
  try { return Object.keys(JSON.parse(localStorage.getItem(p.hist) || '{}') || {}).length; } catch (e) { return 0; }
};
window.STK_PRZEDMIOTY.znajdz = function (nazwa) {
  const n = String(nazwa || '').toLowerCase().trim(); if (!n) return null;
  return window.STK_PRZEDMIOTY.find(p => [p.nazwa, p.plan].filter(Boolean).some(x => x.toLowerCase() === n || n.includes(x.toLowerCase()))) || null;
};
/* kolokwia z materiałami (do panelu admina i strony głównej) */
window.STK_PRZEDMIOTY.gotowe = function (p) { return (p.kolokwia || []).filter(k => k.sciezka); };
