"""Samoaktualizacja ze strony Stetoskopu (od 1.5).

Przy starcie Anki i co kilka godzin czyta planer/stetoskop-anki.json (robi go build.py). Gdy wersja jest wyższa od zainstalowanej,
pobiera paczkę, sprawdza ją i instaluje tak samo jak Anki dodatki z AnkiWeb. Nowa wersja działa po ponownym uruchomieniu Anki.
Ustawienia, logowanie i gra są w profilu i w kolekcji, nie w folderze dodatku, więc podmiana plików ich nie rusza.

Ten plik nie korzysta z reszty dodatku i jest podpinany pierwszy: gdy jakaś wersja się nie uruchomi, następna i tak się pobierze.
"""

from __future__ import annotations

import hashlib
import importlib
import io
import json
import pathlib
import zipfile

import requests
from aqt import gui_hooks, mw
from aqt.operations import QueryOp
from aqt.qt import QTimer, qconnect
from aqt.utils import tooltip

PUBLICZNA = "https://stetoskop.vercel.app"
TESTOWA = "https://stetoskoptest.vercel.app"
# Zainstalowane dodatki pytają o te dwa adresy, więc plików na stronie nie wolno przenosić.
OPIS = "/planer/stetoskop-anki.json"
PACZKA = "/planer/stetoskop.ankiaddon"
CO_ILE_H = 6
PO_STARCIE_MS = 4000

FOLDER = pathlib.Path(__file__).resolve().parent


class Blad(Exception):
    pass


def numer(w: str) -> tuple:
    """1.10 jest nowsze od 1.9."""
    return tuple(int(x) for x in w.split("."))


def na_dysku() -> str:
    return json.loads((FOLDER / "manifest.json").read_text("utf-8"))["human_version"]


WERSJA = na_dysku()  # działająca teraz; po aktualizacji na dysku jest już nowsza


def _pobierz(adres: str) -> bytes:
    try:
        r = requests.get(adres, timeout=20)
    except requests.RequestException as e:
        raise Blad("Brak połączenia ze Stetoskopem.") from e
    if not r.ok:
        raise Blad(f"Nie udało się sprawdzić aktualizacji ({r.status_code}).")
    return r.content


def znajdz(strony: list, mam: str) -> tuple | None:
    """→ (wersja, paczka) najnowszej wersji z podanych stron albo None, gdy żadna nie jest wyższa od `mam`. Nigdy nie cofa."""
    opisy, blad = [], None
    for s in strony:
        try:
            o = json.loads(_pobierz(s + OPIS))
            opisy.append((numer(o["wersja"]), o["wersja"], o["sha256"], s))
        except Blad as e:
            blad = e
        except (ValueError, KeyError, TypeError, AttributeError):
            blad = Blad("Strona podała nieczytelny opis wersji.")
    if not opisy:
        raise blad or Blad("Brak stron do sprawdzenia.")
    nr, wersja, suma, s = max(opisy)
    if nr <= numer(mam):
        return None
    p = _pobierz(s + PACZKA)
    if hashlib.sha256(p).hexdigest() != suma:
        raise Blad("Pobrany plik nie zgadza się z opisem wersji. Spróbuję ponownie później.")
    return wersja, p


def sprawdz_paczke(p: bytes, wersja: str, folder: str) -> None:
    """Anki kasuje stary folder przed rozpakowaniem, więc zła paczka nie może do niego dotrzeć."""
    try:
        with zipfile.ZipFile(io.BytesIO(p)) as z:
            m = json.loads(z.read("manifest.json"))
            ok = z.testzip() is None and "__init__.py" in z.namelist() and m["package"] == folder and m["human_version"] == wersja
    except (zipfile.BadZipFile, KeyError, ValueError) as e:
        raise Blad("Pobrana aktualizacja jest uszkodzona.") from e
    if not ok:
        raise Blad("Pobrana aktualizacja jest uszkodzona.")


class Aktualizacja:
    def __init__(self) -> None:
        self.trwa = False
        self.gotowa = ""  # wersja zainstalowana w tej sesji, czeka na ponowne uruchomienie
        self.po_zmianie = None  # odświeżenie okna

    @property
    def testowe(self) -> bool:
        return bool(((mw.pm.profile or {}).get("stetoskop") or {}).get("testowe"))

    def ustaw_testowe(self, on: bool) -> None:
        mw.pm.profile.setdefault("stetoskop", {})["testowe"] = on
        mw.pm.save()
        if on:
            self.sprawdz(recznie=True)

    def sprawdz(self, recznie: bool = False) -> None:
        if self.trwa or mw.pm.profile is None:
            return
        self.trwa = True
        self._odswiez()
        strony, mam = [PUBLICZNA] + ([TESTOWA] if self.testowe else []), self.gotowa or WERSJA

        def ok(w: tuple | None) -> None:
            self.trwa = False
            try:
                if w:
                    self._instaluj(*w)
                elif recznie:
                    tooltip(self._czeka() if self.gotowa else f"Stetoskop: masz najnowszą wersję ({mam}).", parent=mw.app.activeWindow() or mw)
            except Exception as e:
                blad(e)
            self._odswiez()

        def blad(e: Exception) -> None:
            self.trwa = False
            print("Stetoskop (aktualizacja):", repr(e))
            if recznie:
                tooltip("Stetoskop: " + (str(e) if isinstance(e, Blad) else "nie udało się zaktualizować. " + str(e)), parent=mw.app.activeWindow() or mw)
            self._odswiez()

        QueryOp(parent=mw, op=lambda _c: znajdz(strony, mam), success=ok).failure(blad).without_collection().run_in_background()

    def _instaluj(self, wersja: str, p: bytes) -> None:
        sprawdz_paczke(p, wersja, FOLDER.name)
        # Okna ładują się dopiero przy otwarciu. Wczytujemy je teraz, żeby do restartu działała w całości stara wersja.
        for m in ("okno", "okno_gry"):
            try:
                importlib.import_module("." + m, __package__)
            except Exception as e:
                print("Stetoskop (aktualizacja):", repr(e))
        w = mw.addonManager.install(io.BytesIO(p))
        if hasattr(w, "errmsg"):
            raise Blad("Anki nie przyjęło aktualizacji: " + w.errmsg)
        self.gotowa = wersja
        tooltip(self._czeka(), period=6000, parent=mw.app.activeWindow() or mw)

    def _czeka(self) -> str:
        return f"Stetoskop {self.gotowa} jest pobrany i zacznie działać po ponownym uruchomieniu Anki."

    def opis(self) -> str:
        return self._czeka() if self.gotowa else f"Wersja {WERSJA}" + (" · sprawdzam aktualizacje…" if self.trwa else "")

    def _odswiez(self) -> None:
        if self.po_zmianie:
            self.po_zmianie()


A = Aktualizacja()


def podepnij() -> None:
    gui_hooks.profile_did_open.append(lambda: QTimer.singleShot(PO_STARCIE_MS, A.sprawdz))
    t = QTimer(mw)  # Anki bywa otwarte całymi dniami
    qconnect(t.timeout, lambda: A.sprawdz())
    t.start(CO_ILE_H * 3600 * 1000)
