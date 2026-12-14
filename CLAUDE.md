# Instrukcje dla Claude'a – projekt Stetoskop

Przeczytaj najpierw `README.md` – tam jest pełny opis: struktura, build, konta (Supabase), zasady pisania notatek i lista pomysłów na rozwój.

Najważniejsze w skrócie:
- Strona statyczna na Vercelu (`stetoskop.vercel.app`), deploy = push na `main`.
- Przedmioty są podzielone na kolokwia: lista w `shared/przedmioty.js`, materiały w `/<przedmiot>/kolokwium-N/`.
- `/patomorfologia/kolokwium-2/index.html` jest GENEROWANY: edytuj źródła w `zrodla/patomorfologia/` i uruchom `python3 build.py` w tym katalogu.
- `quiz.html` i `data.json` (w `kolokwium-2/`) edytuje się bezpośrednio.
- Notatki: wartości ze slajdów są ostateczne (nie poprawiać); znaczników `[uzupełnienie]` NIE używamy (usunięte 2026-12-14 na prośbę użytkownika), przy zmianie stylu niczego merytorycznie nie usuwać ani nie dopisywać.
- Po każdej zmianie: test na szerokości 390 px i w trybie ciemnym, potem push i sprawdzenie produkcji.
- Użytkownik pisze po polsku; odpowiadaj po polsku.
