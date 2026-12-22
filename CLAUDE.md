# Instrukcje dla Claude'a – projekt Stetoskop

Przeczytaj najpierw `README.md` – tam jest pełny opis: struktura, build, konta (Supabase), zasady pisania notatek i lista pomysłów na rozwój.

Najważniejsze w skrócie:
- Strona statyczna na Vercelu, DWIE wersje (od 2026-12-22): publiczna `stetoskop.vercel.app` (gałąź `main`) i testowa `stetoskoptest.vercel.app` (gałąź `test`). Ten sam projekt Vercel, testowa to domena przypięta do gałęzi `test`.
- Workflow: nowe zmiany najpierw na `test` (PR/merge do `test`, sprawdzenie na stetoskoptest.vercel.app, test 390 px i tryb ciemny), na `main` dopiero po OK użytkownika (merge `test` -> `main` albo PR z gałęzi roboczej do `main`). Nie pushuj nowych, niesprawdzonych rzeczy prosto na `main`. Po wypuszczeniu na `main` zsynchronizuj `test` z `main` (`test` ma nie zostawać w tyle).
- UWAGA: wersja testowa używa TEJ SAMEJ bazy Supabase co publiczna (konta, postępy, treści admina). Zapisy z testówki trafiają do prawdziwych danych; nie testuj na cudzych kontach, nie zmieniaj schematu bazy bez osobnej zgody.
- Przedmioty są podzielone na kolokwia: lista w `shared/przedmioty.js`, materiały w `/<przedmiot>/kolokwium-N/`.
- `/patomorfologia/kolokwium-2/index.html` jest GENEROWANY: edytuj źródła w `zrodla/patomorfologia/` i uruchom `python3 build.py` w tym katalogu.
- `quiz.html` i `data.json` (w `kolokwium-2/`) edytuje się bezpośrednio.
- Notatki: wartości ze slajdów są ostateczne (nie poprawiać); znaczników `[uzupełnienie]` NIE używamy (usunięte 2026-12-14 na prośbę użytkownika), przy zmianie stylu niczego merytorycznie nie usuwać ani nie dopisywać.
- Po każdej zmianie: test na szerokości 390 px i w trybie ciemnym, potem push i sprawdzenie produkcji.
- Użytkownik pisze po polsku; odpowiadaj po polsku.
