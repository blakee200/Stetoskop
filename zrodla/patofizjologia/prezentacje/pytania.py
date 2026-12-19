"""Pytania kontrolne na końcu każdego tematu notatki „z prezentacji” (jednokrotny wybór, 5 odpowiedzi, jedna poprawna).
Klucz = id tematu (komentarz <!-- id: … --> w rozdzialy/*.html). Pytanie: (treść, poprawna, [4 błędne], wyjaśnienie).
Wszystko wyłącznie z prezentacji; kolejność odpowiedzi miesza build.py. Źródła w cz/p_*.py."""
import os, sys, importlib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cz'))
PYTANIA = {}
for _m in ['p_a','p_b','p_c','p_d','p_e','p_f','p_g','p_ntp','p_nso','p_wad']:
    PYTANIA.update(importlib.import_module(_m).P)
