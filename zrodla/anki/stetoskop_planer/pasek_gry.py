"""Pasek pod kartą i powiadomienie o nagrodzie. Zwykłe widżety Qt, a nie strona, żeby niczego nie zmieniać w treści kart."""

from __future__ import annotations

import pathlib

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


def _postac(s: dict, pid: str) -> list:
    o = gra.opis(s, pid)
    return figurki.siatka(pid, o["forma"], o["zlota"])


class Pasek(QWidget):
    """Drużyna, demon, z którym właśnie walczy, i cel dnia. Kto użył umiejętności, podskakuje; zdarzenie na chwilę zastępuje nazwę demona. Kliknięcie otwiera okno."""

    def __init__(self, g) -> None:
        super().__init__(mw)
        self.g = g
        self.setFixedHeight(60)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip("Otwórz „Ostatni Płomień”")
        self.setAccessibleName("Pasek gry")
        self.skok: set = set()
        self.wiesci: list = []
        self.koniec_skoku, self.koniec_wiesci = QTimer(self), QTimer(self)
        for c, fn in ((self.koniec_skoku, self._opadli), (self.koniec_wiesci, self._nastepna)):
            c.setSingleShot(True)
            c.timeout.connect(fn)
        self.hide()

    def mousePressEvent(self, _z) -> None:
        self.g.otworz()

    def uderzenie(self, uzyli: set, wiesci: list) -> None:
        if uzyli:
            self.skok = uzyli
            self.koniec_skoku.start(220)
        if wiesci:
            self.wiesci = (self.wiesci[:1] + wiesci)[-3:]  # najwyżej trzy, żeby nie mówił o dawnych sprawach
            if not self.koniec_wiesci.isActive():
                self.koniec_wiesci.start(3200)
        self.update()

    def _opadli(self) -> None:
        self.skok = set()
        self.update()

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
        x = 12
        for i in s["druzyna"]:
            p.drawPixmap(x, 7 if i in self.skok else 14, obraz(_postac(s, i), 40, sk))
            x += 36
        x += 16
        pr = W - 14
        _, _, ok, jest, cel = gra.zadania(s, f, f["dzis"])[1]
        for t in ("cel dnia zrobiony" if ok else f"cel dnia {jest} z {cel}", "" if ok else f"{jest}/{cel}"):
            if t and pr - m.horizontalAdvance(t) > x + 260:
                pr -= m.horizontalAdvance(t)
                p.drawText(QRect(pr, 3, m.horizontalAdvance(t) + 4, 57), lewo, t)
                pr -= 22
                break
        w = s["walka"]
        if w and pr - x > 120:
            p.drawPixmap(pr - 40, 11, obraz(siatka_demona(rys_wroga(w["wr"]["rys"], w.get("faza", 0))), 40, sk))
            pr -= 52
            cz = max(0.0, w["hp"] / w["max"])
            n = max(8, min(40, (pr - x) // 14))
            sz = (pr - x) / n
            for i in range(n):
                a = round(x + i * sz)
                p.fillRect(a, 38, round(x + (i + 1) * sz) - a - 2, 10, QColor(k["pelny"] if i < cz * n else k["pusty"]))
            stan = f"płomień {max(0, round(w['st']))}"
            szer = m.horizontalAdvance(stan)
            if self.wiesci or pr - x < szer + 150:
                szer = -12
            else:
                p.setPen(QColor(k["dr"]))
                p.drawText(QRect(pr - szer - 4, 8, szer + 4, 26), prawo, stan)
                p.setPen(QColor(k["tx"]))
            ile = pr - x - szer - 12
            p.drawText(QRect(x, 8, ile, 26), lewo, m.elidedText(self.wiesci[0] if self.wiesci else w["wr"]["nazwa"], Qt.TextElideMode.ElideRight, ile))
        p.end()


TYTULY = {"oddzial": "Kraina ocalona!", "forma": "Nowa forma!", "koniec": "Ognisko rozpalone", "telefon": "Doliczona nauka"}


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
        if rodzaj == "forma":  # pokazuje tego, kto właśnie zmienił formę
            kto = next((i for i in s["postacie"] if i in POSTACIE and wiersze[0].endswith("→ " + gra.opis(s, i)["nazwa"])), kto)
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
