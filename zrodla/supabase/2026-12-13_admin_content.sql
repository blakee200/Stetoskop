-- Zastosowane w Supabase (xwbkflfzknqruccfvozm) 2026-12-13 jako migracja "admin_content_edits".
-- Rola admina + poprawki treści (notatki, klucz quizu) widoczne dla wszystkich.
-- Nadanie admina komuś innemu:  update app_users set is_admin = true where username = '...';
alter table app_users add column if not exists is_admin boolean not null default false;
update app_users set is_admin = true where username = 'kluska';
create table if not exists app_content (subject text not null, kind text not null check (kind in ('quiz','note')), item text not null,
  data jsonb not null, updated_at timestamptz not null default now(), updated_by uuid references app_users(id) on delete set null,
  primary key (subject, kind, item));
create table if not exists app_content_log (id bigserial primary key, subject text not null, kind text not null, item text not null,
  old_data jsonb, new_data jsonb, by_user uuid references app_users(id) on delete set null, at timestamptz not null default now());
-- RLS włączone, brak polityk, uprawnienia anon/authenticated odebrane; dostęp tylko przez RPC:
--   app_me(token) -> {username, admin}
--   app_content_get(subject)                          publiczne
--   app_content_set(token, subject, kind, item, data) tylko admin; data = null usuwa poprawkę; każda zmiana trafia do app_content_log
--   app_content_history(token, subject, limit)        tylko admin
--   app_require_admin(token)                          pomocnicza, niewykonywalna z zewnątrz
-- Pełne definicje: select pg_get_functiondef('app_content_set'::regproc); itd.
