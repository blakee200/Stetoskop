/* Stetoskop – lista przedmiotów z materiałami (notatki, quizy).
   Dodanie przedmiotu = folder /<id>/ z materiałami + wpis tutaj. Strona główna buduje z tej listy karty,
   a kalendarz łączy z nią terminy (plan nauki z quizu).
   Przedmioty z planu zajęć, które nie mają jeszcze materiałów, strona główna pokazuje jako „wkrótce”.
   plan: nazwa przedmiotu w harmonogramie PUM (jeśli inna niż nazwa).
   hist: klucz localStorage z historią quizu (obiekt {idPytania: [podejścia, trafienia]}). */
window.STK_PRZEDMIOTY = [
  {
    id: 'patomorfologia',
    nazwa: 'Patomorfologia',
    sciezka: '/patomorfologia/',
    tag: 'Kolokwium 2',
    opis: 'Układ żeński, pierś, układ męski, skóra, tarczyca i nadnercza.',
    ikona: '<circle cx="13" cy="13" r="8"/><path d="M19 19l8 8"/><circle cx="11" cy="11" r="1.6" fill="currentColor" stroke="none"/><circle cx="15.5" cy="14.5" r="1.3" fill="currentColor" stroke="none"/>',
    linki: [
      ['Nowa wersja notatek', '#nw-start'],
      ['Pełne', '#spis'],
      ['80/20', '#lite-start'],
      ['Mapa', '#mapa-start'],
      ['Quiz – 603 pytania', '#quiz']
    ],
    quiz: '/patomorfologia/#quiz',
    pytania: 603,
    hist: 'patq_hist'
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
