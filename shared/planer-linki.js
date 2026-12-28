/* Stetoskop – odnośniki przy zadaniach planera: z treści zadania i przedmiotu wybiera slajdy, notatki i dział quizu.
   Nic nie jest zapisane w zadaniu, więc działa też dla zadań wpisanych ręcznie i przestaje działać dopiero, gdy zmieni się adres tematu.
   Nowy temat = wiersz w TEMATY: [wzorzec, krótka nazwa, slajdy (część adresu po #/<przedmiot>/), notatki, [działy quizu], slajd startowy „części 2”].
   „Prezentacja: …” dostaje slajdy i notatki, „Pytania: …” sam quiz, „Fiszki: …” nic (użytkownik ma je w Anki), reszta wszystko. */
(function () {
  'use strict';
  const PF = '/patofizjologia/kolokwium-1/prezentacje/#c-', PM = '/patomorfologia/kolokwium-2/prezentacje/#c-', PN = '/patomorfologia/kolokwium-2/#', DE = '/dermatologia/egzamin/#c-';
  const TEMATY = {
    patofizjologia: [
      [/aminokwas|fenyloketon|homocyst/, 'Aminokwasy', 'aa', PF + 'aa', [0]],
      [/\bdna\b|moczan|kwas\S* moczow/, 'Dna', 'dna', PF + 'dna', [1]],
      [/węglowodan|insulin[aąęy]\b|inkretyn/, 'Węglowodany', 'ins', PF + 'ins', [2]],
      [/cukrzyca(?! w ciąży| ciąż)|insulinooporn/, 'Cukrzyca', 'dm', PF + 'dm', [2]],
      [/powikłania(?! nt| nad| oty| zaw)|hipoglikemi|kwasica keton/, 'Powikłania cukrzycy', 'pow', PF + 'pow', [3]],
      [/ogtt|diagnostyka cukrz|ciąż/, 'OGTT', 'ogtt', PF + 'ogtt', [3]],
      [/lipid/, 'Lipidy', 'lip', PF + 'lip', [4]],
      [/otyło|leptyn/, 'Otyłość', 'ot', PF + 'ot', [5]],
      [/zesp\S+ metabol/, 'Zespół metaboliczny', 'zm', PF + 'zm', [5]],
      [/wysił/, 'Wysiłek', 'wys', PF + 'wys', [6]],
      [/nadciśnieni/, 'Nadciśnienie', 'nt', PF + 'nt', [7]],
      [/nadciśnieni/, 'Nadciśnienie wtórne', 'ntw', PF + 'ntw', [7]],
      [/nadciśnieni/, 'Nadciśnienie płucne', 'ntp', PF + 'ntp', [7]],
      [/miażdży/, 'Miażdżyca', 'mia', PF + 'mia', [8]],
      [/miażdży|wieńcow|zawał/, 'Choroba wieńcowa', 'ozw', PF + 'ozw', [8]],
      [/niewydolnoś\S+ serca/, 'Przewlekła NS', 'nsp', PF + 'nsp', [9]],
      [/niewydolnoś\S+ serca/, 'Ostra NS', 'nso', PF + 'nso', [9]],
      [/wad\S* serca|, wady\b/, 'Wady serca', 'wad', PF + 'wad', [9]],
      [/zapaleni|odpornoś/, 'Zapalenie', '', '', [10]]
    ],
    patomorfologia: [
      [/szyjk|hpv|układ\S* (płciow\S+ )?żeńsk/, 'Szyjka macicy', 'szyjka/pm-szyjka/1', PM + 'szyjka', [2]],
      [/trzon|endometrium|układ\S* (płciow\S+ )?żeńsk/, 'Trzon macicy', 'trzon/pm-trzon/1', PM + 'trzon', [2]],
      [/trofoblast|ciąż|układ\S* (płciow\S+ )?żeńsk/, 'Trofoblast', 'trofoblast', PN + 'nw06-c3', [1]],
      [/jajnik|jajow[oó]d|układ\S* (płciow\S+ )?żeńsk/, 'Jajnik', '', PN + 'nw06-c4', [3]],
      [/sutk|pierś|piersi\b/, 'Pierś', 'sutek/pm-sutek-krotka/1', PM + 'sutek', [0]],
      [/jądr|układ\S* (płciow\S+ )?męsk/, 'Jądro', 'jadro/pm-jadro/1', PM + 'jadro', [4]],
      [/prostat|układ\S* (płciow\S+ )?męsk/, 'Prostata', 'prostata', PN + 'nw08-c3', [4]],
      [/skór/, 'Skóra', 'skora', PM + 'skora', [5]],
      [/skór|czerniak/, 'Czerniak', 'czerniak', PN + 'nw09-c3', [5]],
      [/tarczyc/, 'Tarczyca', 'tarczyca/pm-tarczyca/1', PM + 'tarczyca', [7]],
      [/tarczyc/, 'Raki tarczycy', 'rak-tarczycy', PN + 'nw10-c2', [7]],
      [/nadnercz/, 'Nadnercza', 'tarczyca/pm-tarczyca/1', PN + 'nw10-c3', [6]],
      [/zdjęci|preparat/, 'Układ żeński', 'prep-zenski', '', []],
      [/zdjęci|preparat/, 'Pierś', 'prep-sutek', '', []],
      [/zdjęci|preparat/, 'Układ męski', 'prep-meski', '', []],
      [/zdjęci|preparat/, 'Skóra', 'prep-skora', '', []],
      [/zdjęci|preparat/, 'Tarczyca i nadnercza', 'prep-tarczyca', '', []]
    ],
    dermatologia: [
      [/semiotyk|wykwit/, 'Semiotyka', 'semiotyka', DE + 'semiotyka', [0], 'derm-semiotyka/39'],
      [/łuszczyc/, 'Łuszczyca', 'luszczyca', DE + 'luszczyca', [4]],
      [/bakteryjn/, 'Bakteryjne', 'bakteryjne', DE + 'bakteryjne', [1]],
      [/wirusow/, 'Wirusowe', 'wirusowe', DE + 'wirusowe', [13]],
      [/grzybic/, 'Grzybice', 'grzybice', DE + 'grzybice', [10], 'derm-grzybice/36'],
      [/kił[aąęy]/, 'Kiła', 'kila', DE + 'kila', [6], 'derm-kila/42'],
      [/alergiczn|\bazs\b/, 'Alergiczne', 'alergiczne', DE + 'alergiczne', [9]],
      [/nowotwor\S* skóry, drugi/, 'Nowotwory', 'nowotwory/derm-nowotwory-2026/1', DE + 'nowotwory', [8]],
      [/nowotwor(?!\S* skóry, drugi)|przednowotw/, 'Nowotwory', 'nowotwory', DE + 'nowotwory', [8]],
      [/trądzik/, 'Trądzik', '', '', [2]],
      [/boreli/, 'Borelioza', '', '', [3]],
      [/pęcherzow/, 'Pęcherzowe', '', '', [5]],
      [/\bhiv\b/, 'HIV', '', '', [7]],
      [/\bstd\b/, 'STD', '', '', [11]],
      [/kolagenoz/, 'Kolagenozy', '', '', [12]],
      [/pasoży/, 'Pasożyty', '', '', [14]],
      [/reszta/, 'Reszta', '', '', [15]]
    ]
  };
  /* adres quizu: co = numery działów z data.json, 'wszystkie' albo 'bledy' (zakładka Moje błędy). Patomorfologia ma quiz w ramce, stąd inny zapis. */
  function adresQuizu(p, co) {
    if (!p.quiz) return '';
    if (!co) return p.quiz;
    if (p.id === 'patomorfologia') return p.quiz + '=' + co;
    return p.quiz + '#' + (co === 'bledy' ? co : 'dzialy=' + co);
  }
  /* → [{ n:'Slajdy', l:[[krótka nazwa, adres], …] }, …]; pusta tablica = brak odnośników */
  function linki(w) {
    if (/^fiszki:/i.test(w.t || '')) return []; /* fiszki są w Anki */
    const p = w.p && window.STK_PRZEDMIOTY && window.STK_PRZEDMIOTY.znajdz(w.p); if (!p) return [];
    const t = String(w.t || '').toLowerCase(), pytania = /^pula|^pytania|quiz/.test(t), bledy = /błęd/.test(t), out = [];
    const tab = TEMATY[p.id], sl = [], no = [], dz = new Set();
    const dodaj = (l, n, a) => { if (a && !l.some(x => x[1] === a)) l.push([n, a]); };
    if (tab) for (const [wz, n, s, nt, d, cz2] of tab) if (wz.test(t)) {
      dodaj(sl, n, s && '/slajdy/#/' + p.id + '/' + s + (cz2 && /część 2|cz\. ?2/.test(t) ? '/' + cz2 : '')); dodaj(no, n, nt); d.forEach(x => dz.add(x));
    }
    if (!tab) { const k = window.STK_PRZEDMIOTY.gotowe(p)[0]; if (k) dodaj(no, p.nazwa, k.sciezka); }
    if (!pytania && sl.length) out.push({ n: 'Slajdy', l: sl });
    if (!pytania && no.length) out.push({ n: 'Notatki', l: no });
    const q = /^prezentacja:/.test(t) ? '' : bledy ? adresQuizu(p, 'bledy') : dz.size ? adresQuizu(p, [...dz].sort((a, b) => a - b).join(',')) : pytania || /pyta[nń]/.test(t) || !tab ? adresQuizu(p, tab ? 'wszystkie' : '') : '';
    if (q) out.push({ n: bledy ? 'Moje błędy' : 'Pytania', l: [['', q]] });
    return out;
  }
  window.StkPlanerLinki = linki;
})();
