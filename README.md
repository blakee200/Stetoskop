# Patomorfologia – Kolokwium 2

Statyczna strona z notatkami (tryby: Pełne, 80/20, Mapa, Quiz) hostowana na Vercelu.

## Konta i postęp
- Konta: sama nazwa + hasło (bez e-maila). Backend: Supabase, projekt `patomorfologia-kolokwium` (`xwbkflfzknqruccfvozm`, eu-central-1).
- Tabele: `app_users` (hasło jako bcrypt), `app_sessions` (losowy token, ważny 180 dni od ostatniego użycia), `app_progress` (jsonb z postępem), `app_login_attempts` (limit 10 błędnych prób / 15 min).
- Bezpośredni dostęp do tabel jest zablokowany (RLS bez polityk). Strona używa tylko funkcji RPC: `app_register`, `app_login`, `app_load`, `app_save`, `app_logout`.
- Synchronizowane są klucze localStorage `patq_*` (quiz: błędne, historia, ustawienia) i `pato-mode`.

## Aktualizacja
Każdy push na gałąź `main` wdraża nową wersję produkcyjną.
