"""Łączy grę z Anki: kiedy doliczać naukę, kiedy zapisywać i co pokazać w dymku. Zasady są w gra.py, okno w okno_gry.py."""

from __future__ import annotations

from aqt import gui_hooks, mw
from aqt.qt import QAction, QTimer, qconnect
from aqt.utils import tooltip

from . import gra, rdzen

CO_ILE = 5  # co tyle odpowiedzi dolicza w trakcie nauki (zapis dopiero po wyjściu z nauki)
W_DYMKU = {"nowa", "gwiazdka", "forma", "awans", "boss", "odznaka", "seria", "zadanie"}


class Gra:
    def __init__(self, lacznik) -> None:
        self.L = lacznik  # plan na dziś z planera i ustawienia w profilu
        self.s: dict | None = None
        self.f: dict | None = None
        self.zmiana = False
        self.odpowiedzi = 0
        self.okno = None

    @property
    def dymki(self) -> bool:
        return self.L.ust.get("gra_dymki", True)

    def wczytaj(self) -> None:
        self.s, self.f, self.zmiana, self.odpowiedzi = gra.wczytaj(mw.col, self.L.ust.get("gra")), None, False, 0

    def _stan_dnia(self) -> tuple:
        """(czy zrobione wszystkie powtórki, czy zrobione fiszki z planera albo None, gdy planu na dziś nie znamy)"""
        L, dz = self.L, []
        znany = L.token and L.plan and L.dzis == gra.dzis_anki(mw.col)
        if znany:
            dz = rdzen.na_dzis(L.plan, L.dzis)
        zad = [w for w in L.plan if w["d"] == L.dzis] if znany else []
        return not rdzen.karty_powtorek(mw.col, rdzen.w_zadaniach(dz)), all(w["x"] for w in zad) if zad else None

    def dolicz(self, zapis: bool = True) -> None:
        if not mw.col or not self.s:
            return
        self.odpowiedzi = 0
        czysto, plan = self._stan_dnia()
        self.f = gra.fakty(mw.col, self.s, czysto, plan)
        przed = (self.s["pkt"], self.s["licz"]["karty"])
        ev = gra.rozlicz(self.s, self.f)
        self.zmiana = self.zmiana or bool(ev) or przed != (self.s["pkt"], self.s["licz"]["karty"])
        if zapis:
            self.zapisz()
        self.pokaz(ev)

    def zapisz(self) -> None:
        if self.zmiana and self.s and mw.col:
            self.L.ust["gra"] = gra.zapisz(mw.col, self.s)
            self.zmiana = False

    def akcja(self, fn) -> None:
        """Decyzja gracza z okna: fn(stan) → zdarzenia."""
        try:
            ev = fn(self.s) or []
        except gra.NieMozna as e:
            tooltip(str(e), parent=self.okno or mw)
            return
        self.zmiana = True
        self.zapisz()
        self.pokaz(ev, zawsze=True)

    def zacznij(self, starter: str) -> None:
        self.s = gra.zacznij(mw.col, starter, self.L.ust.get("gra"))
        self.zmiana = True
        self.dolicz()

    def skasuj(self) -> None:
        self.L.ust["gra"] = gra.skasuj(mw.col, self.L.ust.get("gra"))
        self.s = self.f = None
        self.pokaz([])

    def pokaz(self, ev: list, zawsze: bool = False) -> None:
        t = [x for r, x in ev if zawsze or r in W_DYMKU]
        if t and (zawsze or self.dymki):
            tooltip("<br>".join(t[:4]) + (f"<br>i jeszcze {len(t) - 4}" if len(t) > 4 else ""), period=3000, parent=self.okno if self.okno and self.okno.isVisible() else mw)
        if self.okno:
            self.okno.odswiez()

    # ---------- zdarzenia Anki

    def po_otwarciu(self) -> None:
        self.wczytaj()
        # Przed synchronizacją z AnkiWeb nic nie zapisujemy: lokalny zapis wygrałby z nowszym stanem z drugiego komputera.
        kol = mw.col
        QTimer.singleShot(45000 if mw.can_auto_sync() else 1000, lambda: self.dolicz() if mw.col is kol and self.f is None and mw.state != "review" else None)

    def przed_sync(self) -> None:
        self.zapisz()

    def po_sync(self) -> None:
        if mw.col:
            self.wczytaj()
            self.dolicz(zapis=mw.state != "review")

    def po_odpowiedzi(self, *_a) -> None:
        self.odpowiedzi += 1
        if self.s and self.odpowiedzi >= CO_ILE:
            self._bezpiecznie(lambda: self.dolicz(zapis=False))

    def po_zmianie_ekranu(self, nowy: str, stary: str) -> None:
        if stary == "review" and nowy != "review" and mw.col and (self.odpowiedzi or self.zmiana):
            self._bezpiecznie(self.dolicz)

    def przy_zamykaniu(self) -> None:
        if self.odpowiedzi or self.zmiana:
            self._bezpiecznie(self.dolicz)
        if self.okno:
            self.okno.hide()
        self.s = self.f = None

    def _bezpiecznie(self, fn) -> None:
        """Błąd w grze nie może przerwać nauki ani zamykania Anki."""
        try:
            fn()
        except Exception as e:
            print("Stetoskop (gra):", repr(e))

    def otworz(self) -> None:
        from .okno_gry import OknoGry

        if not mw.col:
            return
        if self.okno is None:
            self.okno = OknoGry(self)
        self.dolicz(zapis=mw.state != "review")
        self.okno.odswiez()
        self.okno.show()
        self.okno.raise_()
        self.okno.activateWindow()


def podepnij(lacznik) -> Gra:
    """Wołane przed podpięciem planera, żeby zapis gry był w kolekcji, zanim planer odczyta jej wersję."""
    g = Gra(lacznik)
    gui_hooks.profile_did_open.append(lambda: g._bezpiecznie(g.po_otwarciu))
    gui_hooks.sync_will_start.append(lambda: g._bezpiecznie(g.przed_sync))
    gui_hooks.sync_did_finish.append(lambda: g._bezpiecznie(g.po_sync))
    gui_hooks.reviewer_did_answer_card.append(g.po_odpowiedzi)
    gui_hooks.state_did_change.append(g.po_zmianie_ekranu)
    gui_hooks.profile_will_close.append(g.przy_zamykaniu)
    gui_hooks.top_toolbar_did_init_links.append(lambda linki, pasek: linki.append(pasek.create_link("stetoskop_gra", "Kolekcja", g.otworz, tip="Postacie, jajka i nagrody za naukę", id="stetoskop_gra")))
    a = QAction("Stetoskop: kolekcja postaci…", mw)
    qconnect(a.triggered, g.otworz)
    mw.form.menuTools.addAction(a)
    return g
