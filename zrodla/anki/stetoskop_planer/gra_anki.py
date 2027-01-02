"""Łączy grę z Anki: kiedy doliczać naukę, kiedy zapisywać i co pokazać. Zasady są w gra.py, okno w okno_gry.py, pasek pod kartą w pasek_gry.py,
panel na liście talii w widok_gry.panel_talii.

Podczas nauki gra jest cicha: drobne zdarzenia widać tylko na pasku, a resztę zbiera jedno podsumowanie po wyjściu z powtórek.
"""

from __future__ import annotations

import html
import json
import re
from datetime import date, timedelta

from aqt import gui_hooks, mw
from aqt.qt import QAction, QTimer, qconnect
from aqt.utils import tooltip

from . import gra, rdzen

CO_ILE = 5  # co tyle odpowiedzi sprawdza w trakcie nauki, czy zrobione są powtórki i plan (punkty dolicza po każdej, zapis dopiero po wyjściu z nauki)
W_TRAKCIE = {"oddzial"}  # tylko to przerywa naukę powiadomieniem
W_PODSUMOWANIU = ("droga", "oddzial", "konsylium", "seria", "odznaka", "poziom")
WSTECZ = 30  # skończone talie starsze niż tyle dni już nie dają kroku
OD_ILU_KART = 5  # po krótszej nauce nie ma podsumowania


class Gra:
    def __init__(self, lacznik) -> None:
        self.L = lacznik  # plan na dziś z planera i ustawienia w profilu
        self.s: dict | None = None
        self.f: dict | None = None
        self.zmiana = False
        self.odpowiedzi = 0
        self.okno = self.pasek = self.dymek = None
        self.sesja: dict | None = None  # stan z początku nauki, do podsumowania
        self.ostatnia = ""
        self.stan_dnia: tuple = (None, None, [])

    @property
    def dymki(self) -> bool:
        return self.L.ust.get("gra_dymki", True)

    def wczytaj(self) -> None:
        self.s, self.f, self.zmiana, self.odpowiedzi = gra.wczytaj(mw.col, self.L.ust.get("gra3")), None, False, 0

    def _stan_dnia(self) -> tuple:
        """(czy zrobione wszystkie powtórki, czy zrobione fiszki z planera albo None, gdy planu na dziś nie znamy, [(id, nazwa)] skończonych talii)"""
        L, dz = self.L, []
        znany = L.token and L.plan and L.dzis == gra.dzis_anki(mw.col)
        if znany:
            dz = rdzen.na_dzis(L.plan, L.dzis)
        zad = [w for w in L.plan if w["d"] == L.dzis] if znany else []
        gotowe = self._skonczone(dz, L.dzis) if znany and self.s else {}
        return not rdzen.karty_powtorek(mw.col, rdzen.w_zadaniach(dz)), all(w["x"] or w["id"] in gotowe for w in zad) if zad else None, list(gotowe.items())

    def _skonczone(self, dz: list, dzis: str) -> dict:
        """Talie z planera skończone od początku gry: odhaczone albo takie, w których właśnie nie została żadna karta do poznania."""
        od = max(self.s["start"], (date.fromisoformat(dzis) - timedelta(days=WSTECZ)).isoformat())
        ids = {w["id"] for w in self.L.plan if w["x"] and od <= w["d"] <= dzis}
        ids |= {w["id"] for w in dz if not mw.col.db.scalar(f"select count() from cards where queue in (0, 1) and id in ({','.join(map(str, w['cidy']))})")}
        return {w["id"]: re.sub(r"^\s*(fiszki|talia)\b\s*:?\s*", "", w["t"], flags=re.I).strip() or "Talia" for w in self.L.plan if w["id"] in ids}

    def dolicz(self, zapis: bool = True) -> None:
        if not mw.col or not self.s:
            return
        if zapis or self.odpowiedzi % CO_ILE == 0 or self.f is None:
            self.stan_dnia = self._stan_dnia()
        if zapis:
            self.odpowiedzi = 0
        self.f = gra.fakty(mw.col, self.s, *self.stan_dnia)
        nauka = mw.state == "review"
        if self.sesja is None:
            self.sesja = self._migawka()
        przed, slad = (self.s["en"], self.s["ul"], self.s["licz"]["karty"]), {}
        ev = gra.rozlicz(self.s, self.f, slad=slad)
        self.sesja["ev"] += ev
        self.zmiana = self.zmiana or bool(ev) or not self.s["rev"] or przed != (self.s["en"], self.s["ul"], self.s["licz"]["karty"])
        if zapis:
            self.zapisz()
        if nauka:
            self._w_trakcie(ev, slad)
        else:
            self._podsumuj()
        self.odswiez_okno()

    def _migawka(self) -> dict:
        s = self.s
        return {"karty": s["licz"]["karty"], "wyl": s["wyl"], "zetony": s["zetony"], "ev": [], "nauka": mw.state == "review", "dr": {i: (gra.opis(s, i)["poziom"], gra.moc_postaci(s, i)) for i in s["druzyna"]}}

    def _w_trakcie(self, ev: list, slad: dict) -> None:
        self.odswiez_pasek()
        if self.pasek and self.pasek.isVisible():
            self.pasek.uderzenie(slad, [x for r, x in ev if r not in W_TRAKCIE])
        wazne = [x for r, x in ev if r in W_TRAKCIE]
        if wazne and self.dymki:
            self._powiadom("oddzial", wazne)

    def _podsumuj(self) -> None:
        """Jedno powiadomienie po nauce albo po doliczeniu kart z telefonu."""
        a, s = self.sesja, self.s
        self.sesja = None
        karty, wyl, zet = s["licz"]["karty"] - a["karty"], s["wyl"] - a["wyl"], s["zetony"] - a["zetony"]
        kroki = sum(r == "krok" for r, _ in a["ev"])
        if karty < OD_ILU_KART and not kroki:
            return
        cz = [f"{karty} {gra.odmiana(karty, 'karta', 'karty', 'kart')}"]
        if kroki:
            cz.append(f"{kroki} {gra.odmiana(kroki, 'krok', 'kroki', 'kroków')} naprzód" if any(r == "droga" for r, _ in a["ev"]) else "boss słabnie")
        if wyl > 0:
            cz.append(f"{wyl} {gra.odmiana(wyl, 'wygrana walka', 'wygrane walki', 'wygranych walk')}")
        if zet > 0:
            cz.append(gra.ile_czego("zetony", zet))
        rosl = []  # kto urósł: to jedyne miejsce, w którym po nauce widać rozwój drużyny
        for i, (poz, moc) in a["dr"].items():
            if i in s["druzyna"] and (o := gra.opis(s, i))["poziom"] > poz:
                rosl.append(f"{o['nazwa'].split(',')[0]}: poziom {o['poziom']} (+{o['poziom'] - poz}), moc +{gra.moc_postaci(s, i) - moc}")
        self.ostatnia = "Ostatnia nauka: " + ", ".join(cz)
        if not self.dymki or (self.okno and self.okno.isVisible()):
            return
        wazne = sorted((x for x in a["ev"] if x[0] in W_PODSUMOWANIU), key=lambda x: W_PODSUMOWANIU.index(x[0]))
        droga = [x for r, x in wazne if r == "droga"][-1:]  # kilka kroków naraz to jeden, ostatni fragment historii
        wazne = [x for r, x in wazne if r not in ("droga", "krok")]
        t = [*droga, ", ".join(cz), *rosl, *wazne[:2]]
        if len(wazne) > 2:
            t.append(f"i jeszcze {len(wazne) - 2}, wszystko jest w oknie gry")
        self._powiadom("krok" if kroki else "koniec" if a["nauka"] else "telefon", t, 14000 if droga else 9000)

    def zapisz(self) -> None:
        if self.zmiana and self.s and mw.col:
            self.L.ust["gra3"] = gra.zapisz(mw.col, self.s)
            self.zmiana = False

    def akcja(self, fn) -> None:
        """Decyzja gracza z okna: fn(stan) → zdarzenia."""
        try:
            ev = fn(self.s) or []
        except gra.NieMozna as e:
            tooltip(html.escape(str(e)), parent=self.okno or mw)
            return
        self.zmiana = True
        self.zapisz()
        if ev:
            tooltip("<br>".join(html.escape(x) for _, x in ev[:5]), period=3000, parent=self.okno or mw)
        self.odswiez_okno()

    def zacznij(self, starter: str) -> None:
        self.s = gra.zacznij(mw.col, starter, self.L.ust.get("gra3"))
        self.zmiana = True
        self.dolicz()

    def skasuj(self) -> None:
        self.L.ust["gra3"] = gra.skasuj(mw.col, self.L.ust.get("gra3"))
        self.s = self.f = self.sesja = None
        self.ostatnia = ""
        self.odswiez_okno()

    def odswiez_okno(self) -> None:
        if self.okno and self.okno.isVisible():
            self.okno.odswiez()
        self.odswiez_pasek()
        self.odswiez_panel()

    def _powiadom(self, rodzaj: str, t: list, ms: int = 5000) -> None:
        from .pasek_gry import Powiadomienie

        if self.dymek is None:
            self.dymek = Powiadomienie(self)
        dol = (mw.bottomWeb.height() if mw.bottomWeb.isVisible() else 0) + (self.pasek.height() if self.pasek and self.pasek.isVisible() else 0)
        self.dymek.pokaz(rodzaj, t, dol, ms)

    # ---------- panel na liście talii

    def panel(self) -> str:
        if not (self.s and mw.col and self.L.ust.get("gra_panel", True)):
            return ""
        from . import widok_gry

        return widok_gry.panel_talii(self.s, self.f or gra.fakty(mw.col, self.s), self.ostatnia)

    def na_liscie(self, _db, tresc) -> None:
        def dodaj() -> None:
            tresc.stats += f'<div id="stetoskop-dyzur">{self.panel()}</div>'

        self._bezpiecznie(dodaj)

    def odswiez_panel(self) -> None:
        if mw.state == "deckBrowser":
            mw.deckBrowser.web.eval(f"(function(d){{if(d)d.innerHTML={json.dumps(self.panel())}}})(document.getElementById('stetoskop-dyzur'))")

    def wiadomosc(self, obsluzone: tuple, tekst: str, _kto) -> tuple:
        if not tekst.startswith("stetoskop_gra:"):
            return obsluzone
        strona = tekst.split(":", 1)[1]
        QTimer.singleShot(0, lambda: self.otworz(strona))
        return True, None

    def odswiez_pasek(self) -> None:
        """Pasek widać tylko podczas powtórek, gdy gra jest zaczęta i nie wyłączono go w ustawieniach."""
        ma = bool(self.s and self.f and mw.state == "review" and self.L.ust.get("gra_pasek", True))
        if ma and self.pasek is None:
            from .pasek_gry import Pasek

            self.pasek = Pasek(self)
            mw.mainLayout.insertWidget(mw.mainLayout.indexOf(mw.bottomWeb), self.pasek)
        if self.pasek:
            self.pasek.setVisible(ma)
            self.pasek.update()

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
        if self.s:
            self._bezpiecznie(lambda: self.dolicz(zapis=False))

    def po_zmianie_ekranu(self, nowy: str, stary: str) -> None:
        if nowy == "review" and stary != "review" and self.s:
            self.sesja = self._migawka()
        if stary == "review" and nowy != "review" and mw.col and (self.odpowiedzi or self.zmiana):
            self._bezpiecznie(self.dolicz)
        elif nowy == "review" and self.s and self.f is None:
            self._bezpiecznie(lambda: self.dolicz(zapis=False))
        self._bezpiecznie(self.odswiez_pasek)

    def przy_zamykaniu(self) -> None:
        if self.odpowiedzi or self.zmiana:
            self._bezpiecznie(self.dolicz)
        if self.okno:
            self.okno.hide()
        if self.dymek:
            self.dymek.hide()
        self.s = self.f = self.sesja = None
        self.ostatnia = ""
        self._bezpiecznie(self.odswiez_pasek)

    def _bezpiecznie(self, fn) -> None:
        """Błąd w grze nie może przerwać nauki ani zamykania Anki."""
        try:
            fn()
        except Exception as e:
            print("Stetoskop (gra):", repr(e))

    def otworz(self, strona: str = "") -> None:
        from .okno_gry import OknoGry

        if not mw.col:
            return
        if self.okno is None:
            self.okno = OknoGry(self)
        self.dolicz(zapis=mw.state != "review")
        if strona.startswith("scena-"):
            self.okno.w["scena"] = int(strona[6:])
        elif strona:
            for k in ("scena", "ewo", "pokaz"):
                self.okno.w.pop(k, None)
            strona, _, pid = strona.partition("-")
            self.okno.w["strona"] = "postacie" if pid else strona
            if pid:
                self.okno.w.update(pid=pid, filtr="")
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
    gui_hooks.deck_browser_will_render_content.append(g.na_liscie)
    gui_hooks.webview_did_receive_js_message.append(g.wiadomosc)
    gui_hooks.top_toolbar_did_init_links.append(lambda linki, pasek: linki.append(pasek.create_link("stetoskop_gra", "Wyprawa", g.otworz, tip="Gra „Ostatni Płomień”: walka z Diabłem za naukę", id="stetoskop_gra")))
    a = QAction("Stetoskop: Ostatni Płomień (gra)…", mw)
    qconnect(a.triggered, lambda: g.otworz())
    mw.form.menuTools.addAction(a)
    return g
