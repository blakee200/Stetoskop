"""Okno gry: jedna strona w widoku internetowym Anki. Wygląd jest w widok_gry.py, zasady w gra.py, a tu tylko przyjmowanie kliknięć."""

from __future__ import annotations

import json

from aqt import mw
from aqt.qt import QDialog, QGuiApplication, QVBoxLayout
from aqt.utils import askUser
from aqt.webview import AnkiWebView

from . import gra, widok_gry
from .postacie import POSTACIE, STARTERY, TYPY


class OknoGry(QDialog):
    def __init__(self, g) -> None:
        super().__init__(mw)
        self.g = g
        self.w = {"strona": "dyzur"}
        self.setWindowTitle("Stetoskop – " + widok_gry.TYTUL)
        e = QGuiApplication.primaryScreen().availableGeometry()
        self.resize(min(1040, e.width() - 60), min(880, e.height() - 80))
        self.setMinimumSize(620, 480)
        self.web = AnkiWebView(self)
        self.web.set_bridge_command(self._polecenie, self)
        u = QVBoxLayout(self)
        u.setContentsMargins(0, 0, 0, 0)
        u.addWidget(self.web)
        self.web.stdHtml(f"<style>{widok_gry.styl()}</style><div id='app'></div><script>{widok_gry.JS}</script>", context=self, default_css=False)  # bez stylów Anki: zaokrąglają przyciski i zdejmują im ramki
        self.odswiez()

    def odswiez(self, gora: bool = False) -> None:
        s = self.g.s
        if not s:  # kto grał w dawną wersję, dowie się, że to nowa gra
            self.w["stara"] = bool(mw.col and (mw.col.get_config("stetoskop:gra2") or mw.col.get_config("stetoskop:gra")))
        h = widok_gry.strona(s, self.g.f, {**self.w, **{k: self.g.L.ust.get("gra_" + k, True) for k in ("pasek", "ruch", "dymki", "panel")}})
        self.web.eval(f"pokaz({json.dumps(h)}, {json.dumps(gora)})")

    def idz(self, strona: str) -> None:
        self._schowaj_kapsuly()
        for k in ("scena", "ewo", "pokaz"):
            self.w.pop(k, None)
        self.w.update(strona=strona, miejsce=None)
        self.odswiez(True)

    def _schowaj_kapsuly(self) -> None:
        for k in ("kaps", "ot", "przy"):
            self.w.pop(k, None)

    def _losuj(self, ktory: str, ile: int, dzis: str) -> None:
        """Losuje i zapisuje od razu, a kryształy rozbija się potem w oknie; dymek z nagrodami zepsułby niespodziankę."""
        kaps: list = []

        def los(s: dict) -> list:
            k, ev = gra.losuj(s, ktory, ile, dzis)
            self._schowaj_kapsuly()
            self.w.update(kaps=k, ot=set(), przy=[x for _, x in ev])
            kaps.extend(k)
            return []

        self.g.akcja(los)
        if kaps:
            self.web.eval("window.scrollTo(0,0);swieze()")

    def _rozwoj(self, fn) -> None:
        """Ulepszenie, po którym ktoś mógł awansować: każdy awans dostaje własny ekran z tym, co urosło."""
        przed = {i: widok_gry.migawka(self.g.s, i) for i in self.g.s["postacie"] if i in POSTACIE}

        def zrob(s: dict) -> list:
            ev = fn(s)
            self.w["ewo"] = [(i, p) for i, p in przed.items() if s["postacie"][i]["a"] > p["a"]]
            return [] if self.w["ewo"] else ev

        self.g.akcja(zrob)
        if self.w.get("ewo"):
            self._odslon()

    def _odslon(self) -> None:
        self.web.eval("window.scrollTo(0,0);rusz()")

    def reject(self) -> None:  # Esc chowa okno
        self.hide()

    def _polecenie(self, c: str) -> None:
        n, *a = c.split(":")[1:] if c.startswith("gra:") else [""]
        g, s = self.g, self.g.s
        if n == "start" and not s and a[0] in STARTERY:
            g.zacznij(a[0])
            self.w["scena"] = 0  # fabuła od razu, zanim gracz trafi do okna z drużyną
            self.odswiez(True)
        if not s:
            return
        dzis = gra.dzis_anki(mw.col)
        if n == "strona" and a[0] in dict(widok_gry.STRONY):
            self.idz(a[0])
        elif n == "scena" and a[0].isdigit() and int(a[0]) < gra.sceny(s):
            self.w["scena"] = int(a[0])
            self.odswiez(True)
        elif n == "scena_koniec" and a[0].isdigit():
            nr = int(a[0])
            self.w.pop("scena", None)
            if nr >= s["scena"]:
                g.akcja(lambda s: s.update(scena=min(nr + 1, gra.sceny(s))))
            self.odswiez(True)
        elif n == "pokaz" and a[0] in POSTACIE and a[1] in ("0", "1", "2"):
            self.w["pokaz"] = (a[0], int(a[1]))
            self.odswiez(True)
        elif n == "pokaz_koniec":
            self.w.pop("pokaz", None)
            self.odswiez(True)
        elif n == "ewo_koniec":
            self.w["ewo"] = (self.w.get("ewo") or [])[1:]
            self.odswiez(True)
            if self.w["ewo"]:
                self._odslon()
        elif n == "filtr" and a[0] in ("", *TYPY):
            self.w["filtr"] = a[0]
            self.odswiez()
        elif n == "postac" and a[0] in POSTACIE:
            gora = self.w["strona"] != "postacie"
            self._schowaj_kapsuly()
            self.w.update(strona="postacie", pid=a[0], filtr="" if gora else self.w.get("filtr", ""))
            self.odswiez(gora)
        elif n == "miejsce":
            self.w["miejsce"] = int(a[0]) if a[0] else None
            self.odswiez()
        elif n == "druzyna":
            self.w["miejsce"] = None
            g.akcja(lambda s: gra.ustaw_druzyne(s, a[0], int(a[1])))
        elif n == "uloz":
            g.akcja(gra.uloz_druzyne)
        elif n == "rozwin":
            self._rozwoj(gra.rozwin_druzyne)
        elif n == "los":
            self.w["strona"] = "automat"
            self._losuj(a[0], int(a[1]), dzis)
        elif n == "kaps":  # strona już pokazała zawartość, tu tylko zapamiętujemy, co jest otwarte
            self.w.setdefault("ot", set()).add(int(a[0]))
        elif n == "kaps_koniec":
            self._schowaj_kapsuly()
            self.odswiez(True)
        elif n == "awans":
            self._rozwoj(lambda s: gra.awansuj(s, a[0]))
        elif n == "um":
            g.akcja(lambda s: gra.ulepsz_um(s, a[0]))
        elif n == "notatka":
            g.akcja(lambda s: gra.daj_notatke(s, a[0]))
        elif n == "zyczenie":
            g.akcja(lambda s: gra.zyczenie(s, a[0]))
        elif n == "wymien":
            g.akcja(lambda s: gra.wymien(s, a[0], dzis))
        elif n == "obsadz":
            g.akcja(lambda s: gra.obsadz(s, dzis))
        elif n == "wyslij":
            g.akcja(lambda s: gra.wyslij(s, int(a[0]), dzis))
        elif n == "rzecz":
            self._schowaj_kapsuly()
            self.w.update(strona="sprzet", rzecz=a[0])
            self.odswiez()
        elif n == "ulepsz":
            g.akcja(lambda s: gra.ulepsz_sprzet(s, a[0]))
        elif n == "zaloz":
            g.akcja(lambda s: gra.zaloz(s, a[1], a[0]))
        elif n == "zdejmij":
            g.akcja(lambda s: gra.zdejmij(s, a[0], a[1]))
        elif n == "najlepszy":
            g.akcja(gra.zaloz_najlepsze)
        elif n == "slabe":
            g.akcja(gra.rozloz_slabe)
        elif n in ("pasek", "ruch", "dymki", "panel"):
            g.L.ust["gra_" + n] = a[0] == "1"
            g.odswiez_pasek()
            g.odswiez_panel()
        elif n == "od_nowa" and askUser("Skasować wszystkie postacie i zacząć od nowa? Tego nie da się cofnąć. Karty i postępy w Anki zostają bez zmian.", parent=self, defaultno=True):
            self.w = {"strona": "dyzur"}
            g.skasuj()
