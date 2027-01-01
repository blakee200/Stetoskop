"""Połączenie z kontem Stetoskopu (te same funkcje RPC co shared/konto.js)."""

from __future__ import annotations

import json

import requests

SB = "https://xwbkflfzknqruccfvozm.supabase.co/rest/v1/rpc/"
KEY = "sb_publishable_qWmWbt5qHpUQDul3pSaUhQ_EvM8_RKf"  # klucz publiczny, ten sam co na stronie
ZADANIA = "stk:plan:zadania"
TERMINY = "stk:hub:terminy"  # tylko do odczytu
# Klucze „anki:” zapisuje tylko dodatek. Strona ich nie wysyła (nie mają przedrostka „stk:”), więc stara karta ich nie cofnie.
STAN = "anki:stan"
MAPA = "anki:mapa"


class BladSieci(Exception):
    pass


class BrakSesji(BladSieci):
    pass


def rpc(fn: str, dane: dict, czas: float = 20):
    try:
        r = requests.post(SB + fn, json=dane, headers={"apikey": KEY}, timeout=czas)
    except requests.RequestException as e:
        raise BladSieci("Brak połączenia ze Stetoskopem.") from e
    try:
        j = r.json() if r.content else None
    except ValueError:
        j = None
    if not r.ok:
        m = (j or {}).get("message") if isinstance(j, dict) else None
        m = m or f"Błąd serwera ({r.status_code})."
        raise (BrakSesji if "Sesja" in m else BladSieci)(m)
    return j


def zaloguj(nazwa: str, haslo: str) -> dict:
    return rpc("app_login", {"p_username": nazwa.strip().lower(), "p_password": haslo})


def wyloguj(token: str) -> None:
    rpc("app_logout", {"p_token": token}, 8)


def _json(d: dict, k: str, typ: type = dict):
    try:
        v = json.loads(d.get(k) or "null")
    except (TypeError, ValueError):
        return typ()
    return v if isinstance(v, typ) else typ()


def wczytaj(token: str, czas: float = 20) -> dict:
    """→ {zadania, stan, mapa, terminy}"""
    d = (rpc("app_load", {"p_token": token}, czas) or {}).get("data") or {}
    return {"zadania": _json(d, ZADANIA), "stan": _json(d, STAN), "mapa": _json(d, MAPA), "terminy": _json(d, TERMINY, list)}


def zapisz(token: str, klucze: dict, czas: float = 20) -> None:
    """app_save scala po kluczach, więc wysyłamy tylko to, co zmieniamy."""
    rpc("app_save", {"p_token": token, "p_data": {k: json.dumps(v, ensure_ascii=False, separators=(",", ":")) for k, v in klucze.items()}}, czas)
