"""Pasek pod kartą i powiadomienie o nagrodzie. Zwykłe widżety Qt, a nie strona, żeby niczego nie zmieniać w treści kart."""

from __future__ import annotations

import math
import pathlib
import random
import time

from aqt import mw
from aqt.qt import QByteArray, QColor, QFont, QFontDatabase, QFontMetrics, QPainter, QPixmap, QRect, QSizePolicy, Qt, QTimer, QWidget
from aqt.theme import theme_manager

from . import figurki, gra
from .demony import siatka_demona
from .postacie import POSTACIE
from .widok_gry import rys_wroga

_kroj: list = []
JASNY = {"tlo": "#b9bfe8", "tx": "#1c1a3c", "kontur": "#1c1a3c", "pusty": "#8e95c8", "pelny": "#e0344c", "pan": "#f3f2ff", "dr": "#4a4a80"}
CIEMNY = {"tlo": "#15122b", "tx": "#f4f0ff", "kontur": "#05040f", "pusty": "#3c376a", "pelny": "#f0405a", "pan": "#292450", "dr": "#b9b4e4"}


def kolory() -> dict:
    return CIEMNY if theme_manager.night_mode else JASNY


def pismo(px: int) -> QFont:
    if not _kroj:
        n = QFontDatabase.addApplicationFontFromData(QByteArray((pathlib.Path(__file__).parent / "jersey15.ttf").read_bytes()))  # z pamięci: na Windows otwarty plik zablokowałby samoaktualizację
        _kroj.append((QFontDatabase.applicationFontFamilies(n) or ["sans-serif"])[0])
    f = QFont(_kroj[0])
    f.setPixelSize(px)
    return f


def obraz(siatka: list, w: int, skala: float) -> QPixmap:
    """Powiększenie bez wygładzania, ostre także na ekranach o dużej gęstości."""
    p = QPixmap()
    p.loadFromData(figurki.png(siatka))
    p = p.scaled(round(w * skala), round(w * skala), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.FastTransformation)
    p.setDevicePixelRatio(skala)
    return p


def _postac(s: dict, pid: str, rys=figurki.siatka) -> list:
    o = gra.opis(s, pid)
    return rys(pid, o["forma"], o["zlota"])


ATAK_MS = 520  # tyle trwa animacja po odpowiedzi, zwykle krócej niż przeczytanie następnej karty
BARWY = {"ogien": ("#fff0a0", "#ff8a2e", "#c8321e"), "mroz": ("#ffffff", "#8fe4ff", "#3c7ad0"), "grom": ("#ffffff", "#ffe34d", "#9a6cff"), "wicher": ("#f4fff0", "#8ff0c0", "#2f9a7a"), "blask": ("#ffffff", "#ffe68a", "#e0a030"), "mrok": ("#ecd0ff", "#9a5cf0", "#3a1a68")}


def trafienie(p: QPainter, zy: str, f: int, q: float, x: int, y: int, los: random.Random) -> None:
    """Mały pikselowy efekt żywiołu na demonie 48×48, którego lewy górny róg to (x, y). q biegnie od 0 do 1, f to forma bohatera."""
    a, b, c = (QColor(k) for k in BARWY[zy])

    def kw(dx: float, dy: float, k: QColor, w: int = 3, h: int = 3) -> None:
        p.fillRect(x + round(dx / 3) * 3, y + round(dy / 3) * 3, w, h, k)

    if zy == "ogien":
        for i in range(5 + 2 * f):
            h = (14 + 6 * f + los.random() * 12) * math.sin(3.14 * q)
            dx = 3 + i * 42 / (4 + 2 * f)
            kw(dx, 48 - h, c, 6, round(h))
            kw(dx, 48 - h * 0.7, b, 3, round(h * 0.7))
            kw(dx + 3, 48 - h * 0.35, a, 3, round(h * 0.35))
    elif zy == "mroz":
        for i in range(4 + f):
            h = (16 + 5 * f + los.random() * 10) * min(1, q * 4) * (1 if q < 0.8 else (1 - q) * 5)
            dx = 4 + i * 38 / (3 + f)
            kw(dx, 48 - h, b, 6, round(h))
            kw(dx, 48 - h, a, 3, round(h * 0.5))
    elif zy == "grom":
        for n in range(1 + f):
            dx = 12 + los.random() * 24
            for i in range(16):
                kw(dx, i * 3, b if i % 3 else a, 6 if i % 5 == 0 else 3)
                dx += los.choice((-3, 0, 3)) if q < 0.75 else 0
    elif zy == "wicher":
        for n in range(3 + f):
            for i in range(7):
                k = 9 * q + n * 1.3 + i * 0.3
                kw(22 + math.cos(k) * (8 + n * 4), 42 - n * 8 + math.sin(k) * 4, a if i > 4 else b)
    elif zy == "blask":
        for i in range(8 + 2 * f):
            k = i * 6.283 / (8 + 2 * f)
            for r in range(3):
                d = (8 + 22 * q) + r * 4
                kw(22 + math.cos(k) * d, 22 + math.sin(k) * d, a if r == 1 else b)
    else:
        for i in range(12 + 5 * f):
            k = i * 6.283 / (12 + 5 * f) + 5 * q
            d = 26 * (1 - q) + 3
            kw(22 + math.cos(k) * d, 22 + math.sin(k) * d, c if i % 3 else a, 6, 6)
            kw(22 + math.cos(k) * d, 22 + math.sin(k) * d, b)
    if zy in ("blask", "wicher", "mrok") or f:  # cięcie przez środek
        for i in range(round(16 * min(1, q * 2.5))):
            if q < 0.7:
                kw(45 - i * 3, i * 3, a, 6)


class Pasek(QWidget):
    """Drużyna, demon, z którym właśnie walczy, i cel dnia. Po odpowiedzi kto użył umiejętności, doskakuje i uderza swoim żywiołem; zdarzenie na chwilę
    zastępuje nazwę demona. Kliknięcie otwiera okno."""

    def __init__(self, g) -> None:
        super().__init__(mw)
        self.g = g
        self.setFixedHeight(64)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip("Otwórz „Ostatni Płomień”")
        self.setAccessibleName("Pasek gry")
        self.atak: dict | None = None  # {od: kiedy, kto: [id], zy, f, obr}
        self.wiesci: list = []
        self._obrazy: dict = {}
        self.klatki, self.koniec_wiesci = QTimer(self), QTimer(self)
        self.klatki.setInterval(33)
        self.klatki.timeout.connect(self._klatka)
        self.koniec_wiesci.setSingleShot(True)
        self.koniec_wiesci.timeout.connect(self._nastepna)
        self.hide()

    def mousePressEvent(self, _z) -> None:
        self.g.otworz()

    def uderzenie(self, slad: dict, wiesci: list) -> None:
        """Pokazuje skutek jednej odpowiedzi. slad z gra.rozlicz: zd (co się stało w walce) i obr (obrażenia)."""
        zd = slad.get("zd") or []
        kto = list(dict.fromkeys(x[1] for x in zd if x[0] == "um"))
        for x in reversed(zd):  # przebudzenie i reakcja to najciekawsze, co mogło się stać, więc idą przed resztę wieści
            if x[0] == "przeb":
                wiesci = [f"{POSTACIE[x[1]]['prz']}!", *(w for w in wiesci if POSTACIE[x[1]]["prz"] not in w)]
                break
            if x[0] == "reakcja" and not wiesci:
                wiesci = [f"{x[2]}!"]
                break
        if kto and self.g.L.ust.get("gra_ruch", True):
            o = gra.opis(self.g.s, kto[-1])
            self.atak = {"od": time.monotonic(), "kto": kto, "zy": o["zy"], "f": o["forma"], "obr": round(slad.get("obr") or 0)}
            self.klatki.start()
        if wiesci:
            self.wiesci = (self.wiesci[:1] + wiesci)[-3:]  # najwyżej trzy, żeby nie mówił o dawnych sprawach
            if not self.koniec_wiesci.isActive():
                self.koniec_wiesci.start(3200)
        self.update()

    def _klatka(self) -> None:
        if not self.atak or time.monotonic() - self.atak["od"] > ATAK_MS / 1000 or not self.isVisible():
            self.atak = None
            self.klatki.stop()
        self.update()

    def _obraz(self, klucz: tuple, siatka, sk: float) -> QPixmap:
        """Animacja rysuje pasek kilkanaście razy, więc gotowe obrazki zostają w pamięci."""
        k = (*klucz, sk)
        if k not in self._obrazy:
            if len(self._obrazy) > 60:
                self._obrazy.clear()
            self._obrazy[k] = obraz(siatka(), 48, sk)
        return self._obrazy[k]

    def _nastepna(self) -> None:
        self.wiesci = self.wiesci[1:]
        if self.wiesci:
            self.koniec_wiesci.start(3200)
        self.update()

    def paintEvent(self, _z) -> None:
        s, f = self.g.s, self.g.f
        if not s or not f:
            return
        p, k, W = QPainter(self), kolory(), self.width()
        sk, m = self.devicePixelRatioF(), QFontMetrics(pismo(20))
        lewo, prawo = int(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft), int(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight)
        p.fillRect(self.rect(), QColor(k["tlo"]))
        p.fillRect(0, 0, W, 3, QColor(k["kontur"]))
        p.setFont(pismo(20))
        p.setPen(QColor(k["tx"]))
        x, a = 12, self.atak
        q = min(1.0, (time.monotonic() - a["od"]) * 1000 / ATAK_MS) if a else 1.0
        for n, i in enumerate(s["druzyna"]):
            o, skok = gra.opis(s, i), 0.0
            if a and i in a["kto"]:
                skok = math.sin(3.14 * min(1, q * 2.2)) if q < 0.46 else 0
            p.drawPixmap(x + round(8 * skok), 13 - round(7 * skok), self._obraz(("p", i, o["forma"], o["zlota"]), lambda i=i: _postac(s, i, figurki.portret), sk))
            x += 44
        x += 16
        pr = W - 14
        _, _, ok, jest, cel = gra.zadania(s, f, f["dzis"])[1]
        for t in ("cel dnia zrobiony" if ok else f"cel dnia {jest} z {cel}", "" if ok else f"{jest}/{cel}"):
            if t and pr - m.horizontalAdvance(t) > x + 260:
                pr -= m.horizontalAdvance(t)
                p.drawText(QRect(pr, 3, m.horizontalAdvance(t) + 4, 61), lewo, t)
                pr -= 22
                break
        w = s["walka"]
        if w and pr - x > 120:
            rys = rys_wroga(w["wr"]["rys"], w.get("faza", 0))
            dx, dq = pr - 48, (q - 0.25) / 0.75  # trafienie zaczyna się, gdy bohater doskoczy
            trwa = a is not None and 0 <= dq < 1
            bialy = trwa and dq < 0.22
            p.drawPixmap(dx + (round(4 * math.sin(dq * 25) * (1 - dq)) if trwa else 0), 12, self._obraz(("d", rys, bialy), lambda: figurki.cien_figurki(siatka_demona(rys), "#ffffff") if bialy else siatka_demona(rys), sk))
            if trwa:
                trafienie(p, a["zy"], a["f"], dq, dx, 12, random.Random(int(dq * 12)))
            pr -= 60
            cz = max(0.0, w["hp"] / w["max"])
            n = max(8, min(40, (pr - x) // 14))
            sz = (pr - x) / n
            for i in range(n):
                l = round(x + i * sz)
                p.fillRect(l, 41, round(x + (i + 1) * sz) - l - 2, 10, QColor(k["pelny"] if i < cz * n else k["pusty"]))
            if trwa and a["obr"]:  # obrażenia wyskakują tuż przed demonem i wędrują w górę
                n_obr = f"-{a['obr']}"
                p.setFont(pismo(26))
                sz_o = QFontMetrics(pismo(26)).horizontalAdvance(n_obr)
                p.fillRect(QRect(pr - sz_o - 10, round(20 - 8 * dq), sz_o + 10, 28), QColor(k["tlo"]))
                p.drawText(QRect(pr - sz_o - 6, round(20 - 8 * dq), sz_o + 6, 28), prawo, n_obr)
                p.setFont(pismo(20))
            stan = f"płomień {max(0, round(w['st']))}"
            szer = m.horizontalAdvance(stan)
            if self.wiesci or pr - x < szer + 150:
                szer = -12
            else:
                p.setPen(QColor(k["dr"]))
                p.drawText(QRect(pr - szer - 4, 10, szer + 4, 26), prawo, stan)
                p.setPen(QColor(k["tx"]))
            ile = pr - x - szer - 12
            p.drawText(QRect(x, 10, ile, 26), lewo, m.elidedText(self.wiesci[0] if self.wiesci else w["wr"]["nazwa"], Qt.TextElideMode.ElideRight, ile))
        p.end()


TYTULY = {"oddzial": "Kraina ocalona!", "krok": "Krok naprzód", "koniec": "Ognisko rozpalone", "telefon": "Doliczona nauka"}


class Powiadomienie(QWidget):
    """Figurka i ramka z tekstem w lewym dolnym rogu, nad paskiem. Nie zabiera klawiatury i znika sama albo po kliknięciu."""

    def __init__(self, g) -> None:
        super().__init__(mw)
        self.g = g
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.siatka: list | None = None
        self.tytul, self.wiersze = "", []
        self.czas = QTimer(self)
        self.czas.setSingleShot(True)
        self.czas.timeout.connect(self.hide)
        self.hide()

    def pokaz(self, rodzaj: str, wiersze: list, nad: int, ms: int) -> None:
        s = self.g.s
        kto = s["druzyna"][0]
        siatka, self.tytul = _postac(s, kto), TYTULY[rodzaj]
        self.siatka = siatka
        c = mw.centralWidget()
        maks = max(160, min(460, c.width() - 190))
        m = QFontMetrics(pismo(20))
        self.wiersze = []
        for w in wiersze:
            lin = ""
            for sl in w.split():
                if lin and m.horizontalAdvance(f"{lin} {sl}") > maks:
                    self.wiersze.append(lin)
                    lin = sl
                else:
                    lin = f"{lin} {sl}".strip()
            self.wiersze.append(lin)
        szer = max([QFontMetrics(pismo(26)).horizontalAdvance(self.tytul), *(m.horizontalAdvance(x) for x in self.wiersze)]) + 44
        wys = 50 + 23 * len(self.wiersze)
        self.lewo = 140 if siatka else 0
        self.resize(self.lewo + szer + 4, max(132 if siatka else 0, wys + 20))
        self.ramka = QRect(self.lewo + 4, self.height() - wys - 16, szer - 4, wys)
        p = c.mapTo(mw, c.rect().bottomLeft())
        self.move(p.x() + 16, max(0, p.y() - nad - self.height()))
        self.show()
        self.raise_()
        self.update()
        self.czas.start(ms)

    def mousePressEvent(self, _z) -> None:
        self.hide()
        if mw.state != "review":
            self.g.otworz()

    def paintEvent(self, _z) -> None:
        p, k, r = QPainter(self), kolory(), self.ramka
        if self.siatka:
            p.drawPixmap(0, self.height() - 128, obraz(self.siatka, 128, self.devicePixelRatioF()))
        for d in (r.adjusted(0, -4, 0, 4), r.adjusted(-4, 0, 4, 0)):
            p.fillRect(d, QColor(k["kontur"]))
        p.fillRect(r, QColor(k["pan"]))
        p.setPen(QColor(k["tx"]))
        p.setFont(pismo(26))
        p.drawText(r.x() + 18, r.y() + 31, self.tytul)
        p.setPen(QColor(k["dr"]))
        p.setFont(pismo(20))
        for i, x in enumerate(self.wiersze):
            p.drawText(r.x() + 18, r.y() + 56 + 23 * i, x)
        p.end()
