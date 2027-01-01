"""Stetoskop – planer i Anki.

Pobiera zadania „Fiszki: …” z planera Stetoskopu, znajduje do nich karty w taliach, przygotowuje talie na dziś
i odsyła na konto postęp (planer pokazuje go przy zadaniach). Opis całości: README repo, rozdział „Anki i planer”.
"""

from __future__ import annotations

import time
import traceback
import uuid

from aqt import gui_hooks, mw
from aqt.operations import CollectionOp, QueryOp
from aqt.qt import QAction, QTimer, qconnect
from aqt.utils import showWarning, tooltip

from . import aktualizacja

aktualizacja.podepnij()  # przed resztą, żeby zepsuta wersja mogła się naprawić następną

from . import gra_anki, rdzen, siec  # noqa: E402

CO_ILE_ODPOWIEDZI = 15


class Lacznik:
    """Jedna synchronizacja naraz: konto → obliczenie na kolekcji → konto → (jeśli wolno) talie na dziś."""

    def __init__(self) -> None:
        self.trwa = False
        self.jeszcze = None  # synchronizacja zamówiona w trakcie innej
        self.odpowiedzi = 0
        self.zamykanie = False
        self.plan: list = []
        self.stan: dict = {}
        self.dzis = ""
        self.blad = ""
        self.okno = None
        self.gra = None

    # ---------- ustawienia w profilu Anki (nie idą do AnkiWeb)

    @property
    def ust(self) -> dict:
        u = mw.pm.profile.setdefault("stetoskop", {})
        u.setdefault("host", uuid.uuid4().hex[:12])
        return u

    @property
    def token(self) -> str:
        return self.ust.get("token", "") if mw.pm.profile is not None else ""

    @property
    def auto_talie(self) -> bool:
        return self.ust.get("auto_talie", True)

    @property
    def auto_plan(self) -> bool:
        return self.ust.get("auto_plan", True)

    def oblicz(self, col, konto: dict) -> dict:
        w = rdzen.oblicz(col, konto["zadania"], konto["mapa"], konto["stan"], wszystkie=self.auto_talie, terminy=konto["terminy"] if self.auto_plan else None)
        w["widziane"] = konto["zadania"]
        return w

    # ---------- przebieg

    def sync(self, talie: bool = False, recznie: bool = False, potem=None) -> None:
        """talie = po synchronizacji przygotuj talie na dziś (tylko poza nauką)."""
        if not self.token or self.zamykanie or not mw.col:
            return
        if self.trwa:
            s = self.jeszcze or (False, False, None)
            self.jeszcze = (s[0] or talie, s[1] or recznie, potem or s[2])
            return
        self.trwa, token = True, self.token
        self.odpowiedzi = 0
        self.odswiez()

        def blad(e: Exception) -> None:
            self._koniec()
            self.blad = str(e) if isinstance(e, siec.BladSieci) else "Nieoczekiwany błąd: " + repr(e)
            if not isinstance(e, siec.BladSieci):
                print("".join(traceback.format_exception(type(e), e, e.__traceback__)))
            if isinstance(e, siec.BrakSesji):
                self.ust.pop("token", None)
                self.blad = "Sesja w Stetoskopie wygasła, zaloguj się ponownie."
                tooltip("Stetoskop: " + self.blad, parent=mw)
            elif recznie:
                tooltip("Stetoskop: " + self.blad, parent=mw)
            self.odswiez()

        def policz(konto: dict) -> None:
            if not mw.col or self.zamykanie:
                return self._koniec()
            QueryOp(parent=mw, op=lambda col: self.oblicz(col, konto), success=lambda w: wyslij(konto, w)).failure(blad).run_in_background()

        def wyslij(konto: dict, w: dict) -> None:
            self.plan, self.dzis, self.stan = w["plan"], w["dzis"], w["stan"]
            stary = self._nieaktualne(konto["stan"], w["stan"])

            def op(_col) -> None:
                if not stary:
                    zapisz_wynik(token, w, self.ust["host"])

            def gotowe(_r) -> None:
                self.blad = "To Anki ma starszy stan niż drugi komputer. Zsynchronizuj je z AnkiWeb." if stary else ""
                self.ust["kiedy"] = int(time.time())
                if talie and not stary:
                    self.przygotuj(lambda _t: self._koniec(potem), blad)
                else:
                    self._koniec(potem)

            QueryOp(parent=mw, op=op, success=gotowe).failure(blad).without_collection().run_in_background()

        QueryOp(parent=mw, op=lambda _c: siec.wczytaj(token), success=policz).failure(blad).without_collection().run_in_background()

    def _nieaktualne(self, zdalny: dict, nowy: dict) -> bool:
        """Drugi komputer wysłał stan z późniejszej wersji kolekcji: nie cofaj go."""
        return bool(zdalny.get("host") and zdalny["host"] != self.ust["host"] and zdalny.get("mod", 0) > nowy["mod"])

    def _koniec(self, potem=None) -> None:
        self.trwa = False
        if self.gra and mw.col and not self.zamykanie and mw.state != "review":
            self.gra._bezpiecznie(self.gra.dolicz)  # plan mógł się właśnie odhaczyć
        self.odswiez()
        if potem:
            potem()
        if self.jeszcze and not self.zamykanie:
            t, r, p = self.jeszcze
            self.jeszcze = None
            self.sync(t, r, p)

    def przygotuj(self, sukces, blad=None) -> None:
        """Talie filtrowane na dziś. W trakcie nauki nic nie zmienia, żeby nie zabrać karty spod ręki."""
        if mw.state not in ("deckBrowser", "overview") or not mw.col:
            return sukces({})
        dz = rdzen.na_dzis(self.plan, self.dzis)
        gotowe, usun, nowe = rdzen.zamiar(mw.col, dz)
        if not usun and not nowe:
            return sukces(gotowe)
        wynik: dict = {}

        def op(col):
            poz = col.add_custom_undo_entry("Stetoskop: talie na dziś")
            wynik.update(rdzen.przygotuj(col, dz))
            return col.merge_undo_entries(poz)

        def ok(_zm) -> None:
            sukces(wynik)
            # żeby talie na dziś były od razu na telefonie
            if mw.pm.sync_auth() and mw.pm.auto_syncing_enabled() and mw.state != "review":
                QTimer.singleShot(500, lambda: None if self.zamykanie or mw.state == "review" else mw.on_sync_button_clicked())

        CollectionOp(mw, op).success(ok).failure(blad or (lambda e: showWarning("Stetoskop: nie udało się przygotować talii.\n" + str(e)))).run_in_background()

    def przy_zamykaniu(self) -> None:
        self.zamykanie = True
        if self.token and self.odpowiedzi and mw.col:
            try:
                konto = siec.wczytaj(self.token, 4)
                w = self.oblicz(mw.col, konto)
                if not self._nieaktualne(konto["stan"], w["stan"]):
                    zapisz_wynik(self.token, w, self.ust["host"], 4)
            except Exception as e:  # zamykanie Anki nie może się na tym zatrzymać
                print("Stetoskop:", e)
        self.odpowiedzi = 0

    def odswiez(self) -> None:
        if self.okno:
            self.okno.odswiez()


def zapisz_wynik(token: str, w: dict, host: str, czas: float = 20) -> None:
    klucze = {siec.STAN: {**w["stan"], "host": host}}
    if w["odhacz"] or w["zmien"]:
        # świeży plan tuż przed zapisem, żeby nie cofnąć tego, co właśnie odhaczono na telefonie
        swieze = rdzen.zmienione(siec.wczytaj(token, czas)["zadania"], w["widziane"], w["zmien"])
        klucze[siec.ZADANIA] = rdzen.odhaczone(swieze, w["odhacz"])
    siec.zapisz(token, klucze, czas)


L = Lacznik()


def otworz() -> None:
    from .okno import Okno

    if L.okno is None:
        L.okno = Okno(L)
    L.okno.show()
    L.okno.raise_()
    L.okno.activateWindow()
    if L.token:
        L.sync()


# ---------------------------------------------------------------- podpięcie do Anki


def auto(talie: bool = True) -> None:
    L.sync(talie=talie and L.auto_talie)


def po_otwarciu() -> None:
    L.zamykanie, L.plan, L.stan, L.odpowiedzi, L.trwa, L.jeszcze = False, [], {}, 0, False, None
    if not L.token:
        return
    # z włączoną synchronizacją AnkiWeb czekamy na nią (sync_did_finish), a to jest tylko zapas
    QTimer.singleShot(45000 if mw.can_auto_sync() else 1500, lambda: None if L.plan or L.trwa else auto())


def po_sync_ankiweb() -> None:
    if not L.zamykanie:
        QTimer.singleShot(300, auto)


def po_odpowiedzi(*_a) -> None:
    L.odpowiedzi += 1
    if L.odpowiedzi >= CO_ILE_ODPOWIEDZI:
        L.sync()


def po_zmianie_ekranu(nowy: str, stary: str) -> None:
    if stary == "review" and nowy != "review" and L.odpowiedzi and not L.zamykanie:
        L.sync()


def link_w_pasku(linki: list, pasek) -> None:
    linki.append(pasek.create_link("stetoskop", "Stetoskop", otworz, tip="Fiszki na dziś z planera Stetoskopu", id="stetoskop"))


L.gra = gra_anki.podepnij(L)
gui_hooks.profile_did_open.append(po_otwarciu)
gui_hooks.sync_did_finish.append(po_sync_ankiweb)
gui_hooks.reviewer_did_answer_card.append(po_odpowiedzi)
gui_hooks.state_did_change.append(po_zmianie_ekranu)
gui_hooks.profile_will_close.append(L.przy_zamykaniu)
gui_hooks.top_toolbar_did_init_links.append(link_w_pasku)

_a = QAction("Stetoskop: fiszki na dziś…", mw)
qconnect(_a.triggered, otworz)
mw.form.menuTools.addAction(_a)
mw.addonManager.setConfigAction(__name__, otworz)
