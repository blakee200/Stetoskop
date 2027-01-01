"""Pasek pod kartą i powiadomienie o nagrodzie. Zwykłe widżety Qt, a nie strona, żeby niczego nie zmieniać w treści kart."""

from __future__ import annotations

import pathlib

from aqt import mw
from aqt.qt import QByteArray, QColor, QFont, QFontDatabase, QFontMetrics, QPainter, QPixmap, QRect, QSizePolicy, Qt, QTimer, QWidget
from aqt.theme import theme_manager

from . import figurki, gra
from .postacie import POSTACIE

_kroj: list = []
JASNY = {"tlo": "#ffd873", "tx": "#2a2140", "kontur": "#2a2140", "pusty": "#e3b95a", "pelny": "#ff6f61", "pan": "#fff6e6", "dr": "#5a4c78"}
CIEMNY = {"tlo": "#2b2346", "tx": "#fff3dc", "kontur": "#0f0a1f", "pusty": "#4d4173", "pelny": "#ff6f61", "pan": "#41356a", "dr": "#cfc3ec"}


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
    """Prowadząca postać z postępem do kolejnego poziomu, cel dnia i pierwsze jajko. Kliknięcie otwiera okno gry."""

    def __init__(self, g) -> None:
        super().__init__(mw)
        self.g = g
        self.setFixedHeight(64)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip("Otwórz „Oddział jajek”")
        self.setAccessibleName("Pasek gry")
        self.hide()

    def mousePressEvent(self, _z) -> None:
        self.g.otworz()

    def paintEvent(self, _z) -> None:
        s, f = self.g.s, self.g.f
        if not s or not f:
            return
        p, k, W, H = QPainter(self), kolory(), self.width(), self.height()
        sk = self.devicePixelRatioF()
        p.fillRect(self.rect(), QColor(k["tlo"]))
        p.fillRect(0, 0, W, 4, QColor(k["kontur"]))
        p.setFont(pismo(22))
        m = QFontMetrics(pismo(22))
        p.setPen(QColor(k["tx"]))
        lid = s["druzyna"][0]
        o = gra.opis(s, lid)
        p.drawPixmap(14, 10, obraz(_postac(s, lid), 48, sk))
        x = 72
        sr = QRect(0, 4, W, H - 4)

        def tekst(t: str, od: int) -> int:
            p.drawText(QRect(od, sr.top(), m.horizontalAdvance(t) + 4, sr.height()), int(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft), t)
            return m.horizontalAdvance(t)

        prawa = W - 14
        if s["jajka"]:
            j = s["jajka"][0]
            prawa -= 48
            p.drawPixmap(prawa, 10, obraz(figurki.siatka_jajka(j["r"], j["p"] / j["c"]), 48, sk))
            prawa -= 12
        _, _, _, jest, cel = gra.zadania(s, f, f["dzis"])[1]
        for t in (f"cel dnia {jest} z {cel}", f"{jest}/{cel}"):
            if prawa - m.horizontalAdvance(t) > x + 210:
                prawa -= m.horizontalAdvance(t)
                tekst(t, prawa)
                prawa -= 16
                break
        for t in (f"{o['nazwa']}, poz. {o['poziom']}", f"poz. {o['poziom']}"):
            if m.horizontalAdvance(t) < (prawa - x) * 0.55:
                x += tekst(t, x) + 16
                break
        if prawa - x > 60:
            baza = gra.prog_postaci(o["r"], o["poziom"])
            cz = (o["xp"] - baza) / (o["nast"] - baza) if o["nast"] else 1
            n = max(6, min(30, (prawa - x) // 16))
            sz = (prawa - x) / n
            for i in range(n):
                a = round(x + i * sz)
                p.fillRect(a, 27, round(x + (i + 1) * sz) - a - 2, 14, QColor(k["pelny"] if i < int(cz * n) else k["pusty"]))
        p.end()


class Powiadomienie(QWidget):
    """Figurka i ramka z tekstem w lewym dolnym rogu, nad paskiem. Nie zabiera klawiatury i znika sama albo po kliknięciu."""

    def __init__(self) -> None:
        super().__init__(mw)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.siatka: list | None = None
        self.tytul, self.wiersze = "", []
        self.czas = QTimer(self)
        self.czas.setSingleShot(True)
        self.czas.timeout.connect(self.hide)
        self.hide()

    def pokaz(self, siatka: list | None, tytul: str, wiersze: list, nad: int, ms: int = 4500) -> None:
        self.siatka, self.tytul = siatka, tytul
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
        szer = max([QFontMetrics(pismo(26)).horizontalAdvance(tytul), *(m.horizontalAdvance(x) for x in self.wiersze)]) + 44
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


def nowosc(przed: dict, s: dict) -> tuple:
    """Co pokazać po doliczeniu: (figurka, tytuł) z porównania {id: forma} sprzed i po. Nowa postać jest ważniejsza od ewolucji."""
    for pid in s["postacie"]:
        if pid not in przed and pid in POSTACIE:
            return _postac(s, pid), "Nowa postać!"
    for pid, forma in przed.items():
        if pid in s["postacie"] and gra.opis(s, pid)["forma"] > forma:
            return _postac(s, pid), "Ewolucja!"
    return None, "Nagroda"
