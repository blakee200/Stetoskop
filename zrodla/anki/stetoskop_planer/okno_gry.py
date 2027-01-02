"""Okno gry: jedna strona w widoku internetowym Anki. Wygląd jest w widok_gry.py, zasady w gra.py, a tu tylko przyjmowanie kliknięć."""

from __future__ import annotations

import json

from aqt import mw
from aqt.qt import QDialog, QGuiApplication, QVBoxLayout
from aqt.utils import askUser
from aqt.webview import AnkiWebView

from . import gra, widok_gry
from .postacie import KOLEKCJE, POSTACIE, STARTERY


class OknoGry(QDialog):
    def __init__(self, g) -> None:
        super().__init__(mw)
        self.g = g
        self.w = {"strona": "oddzial", "kol": "shonen"}
        self.setWindowTitle("Stetoskop – " + widok_gry.TYTUL)
        e = QGuiApplication.primaryScreen().availableGeometry()
        self.resize(min(1000, e.width() - 60), min(860, e.height() - 80))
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
        h = widok_gry.strona(s, self.g.f, {**self.w, "pasek": self.g.L.ust.get("gra_pasek", True), "dymki": self.g.dymki})
        self.web.eval(f"pokaz({json.dumps(h)}, {json.dumps(gora)})")

    def _schowaj_kapsuly(self) -> None:
        for k in ("kaps", "ot", "przy"):
            self.w.pop(k, None)

    def _losuj(self, ktory: str, ile: int, dzis: str) -> None:
        """Losuje i zapisuje od razu, a kapsuły otwiera się potem w oknie; dymek z nagrodami zepsułby niespodziankę."""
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

    def reject(self) -> None:  # Esc chowa okno
        self.hide()

    def _polecenie(self, c: str) -> None:
        n, *a = c.split(":")[1:] if c.startswith("gra:") else [""]
        g, s = self.g, self.g.s
        if n == "start" and not s and a[0] in STARTERY:
            g.zacznij(a[0])
        if not s:
            return
        dzis = gra.dzis_anki(mw.col)
        if n == "strona":
            self._schowaj_kapsuly()
            self.w["strona"] = a[0]
            self.odswiez(True)
        elif n == "kol" and a[0] in KOLEKCJE:
            self.w.update(kol=a[0], pid=None)
            self.odswiez()
        elif n == "postac" and a[0] in POSTACIE:
            gora = self.w["strona"] != "postacie"
            self.w.update(strona="postacie", kol=POSTACIE[a[0]]["k"], pid=a[0])
            self.odswiez(gora)
        elif n == "druzyna":
            g.akcja(lambda s: gra.ustaw_druzyne(s, a[0], int(a[1])))
        elif n == "los":
            self._losuj(a[0], int(a[1]), dzis)
        elif n == "kaps":  # strona już pokazała zawartość, tu tylko zapamiętujemy, co jest otwarte
            self.w.setdefault("ot", set()).add(int(a[0]))
        elif n == "kaps_koniec":
            self._schowaj_kapsuly()
            self.odswiez(True)
        elif n == "wybor":
            g.akcja(lambda s: gra.wybierz(s, a[0], dzis))
        elif n == "wiez":
            g.akcja(lambda s: gra.ustaw_wiez(s, ":".join(a)))
        elif n == "trop":
            g.akcja(lambda s: gra.ustaw_trop(s, a[0] or None, dzis))
        elif n == "ulepsz":
            g.akcja(lambda s: gra.ulepsz(s, a[0]))
        elif n == "pozloc":
            g.akcja(lambda s: gra.pozloc(s, a[0]))
        elif n == "wyp":  # od razu proponujemy najlepszą załogę
            of = next(o for o in gra.oferty_wypraw(s, dzis) if o["nr"] == int(a[0]))
            self.w.update(wyp=of["nr"], zal=gra.najlepsza_zaloga(s, of["typ"]))
            self.odswiez()
        elif n == "zaloga":
            zal = self.w.get("zal", [])
            self.w["zal"] = [i for i in zal if i != a[0]] if a[0] in zal else [*zal, a[0]][-gra.ZALOGA :]
            self.odswiez()
        elif n == "wyslij":
            nr, zal = self.w.pop("wyp", None), self.w.pop("zal", [])
            g.akcja(lambda s: gra.wyslij(s, nr, zal, dzis))
        elif n == "cukierek":
            g.akcja(lambda s: gra.uzyj_cukierka(s, a[0]))
        elif n == "jajko":
            g.akcja(lambda s: gra.jajko_na_poczatek(s, int(a[0])))
        elif n == "termofor":
            g.akcja(lambda s: gra.uzyj_termoforu(s, dzis))
        elif n == "kjaj":
            self.w["kjaj"] = a[0]
            self.odswiez()
        elif n == "kup" and (a[0] == "postac" or a[0] in gra.SKLEP):
            g.akcja(lambda s: gra.kup(s, a[0], dzis, a[1] if len(a) > 1 else None))
        elif n == "minbilet":
            g.akcja(lambda s: s.update(min_bilet=max(0, min(3, int(a[0])))))
        elif n in ("pasek", "dymki"):
            g.L.ust["gra_" + n] = a[0] == "1"
            g.odswiez_pasek()
        elif n == "od_nowa" and askUser("Skasować całą kolekcję i zacząć od nowa? Tego nie da się cofnąć. Karty i postępy w Anki zostają bez zmian.", parent=self, defaultno=True):
            self.w = {"strona": "oddzial", "kol": "shonen"}
            g.skasuj()
