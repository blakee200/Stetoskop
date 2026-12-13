/* Stetoskop – lista przedmiotów dla huba, kalendarza i ocen.
   Nowy przedmiot = folder /<id>/ + wpis tutaj.
   hist: klucz localStorage z historią quizu (obiekt {idPytania: [podejścia, trafienia]}). */
window.STK_PRZEDMIOTY = [
  {
    id: 'patomorfologia',
    nazwa: 'Patomorfologia',
    sciezka: '/patomorfologia/',
    quiz: '/patomorfologia/#quiz',
    pytania: 603,
    hist: 'patq_hist'
  }
];
window.STK_PRZEDMIOTY.przerobione = function (p) {
  try { return Object.keys(JSON.parse(localStorage.getItem(p.hist) || '{}') || {}).length; } catch (e) { return 0; }
};
