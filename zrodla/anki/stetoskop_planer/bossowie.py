"""Bossowie 48×48: każdy to funkcja, która rysuje lewą połowę i jej odbicie z wielokątów. n to forma (1–3): z każdą przybywa szczegółów i blasku.

Własne projekty w klimacie mrocznego fantasy. Bez okien i bez zasad gry.
"""

from __future__ import annotations

import math
import random

try:
    from .sylwetki import KONTUR, Plotno, mix
except ImportError:
    from sylwetki import KONTUR, Plotno, mix

B = 48


class _B(Plotno):
    """Płótno, na którym wszystko, co leży po lewej, ma odbicie po prawej."""

    def __init__(self, pal: dict) -> None:
        super().__init__(pal, B)

    def w(self, k: str, *pkt) -> None:
        self.pole([(24 - x, y) for x, y in pkt], k, True)  # x to odległość od osi

    def l(self, k: str, x0: float, y0: float, x1: float, y1: float, gr: int = 1) -> None:  # noqa: E743
        for z in (-1, 1):
            n = max(1, round(max(abs(x1 - x0), abs(y1 - y0))))
            for i in range(n + 1):
                for g in range(gr):
                    self.p(23.5 + z * (x0 + (x1 - x0) * i / n + g), y0 + (y1 - y0) * i / n, k)

    def o(self, k: str, x: float, y: float) -> None:
        for z in (-1, 1):
            self.p(23.5 + z * x, y, k)

    def kolo(self, k: str, x: float, y: float, r: float) -> None:
        for a in range(-math.ceil(r), math.ceil(r) + 1):
            for b in range(-math.ceil(r), math.ceil(r) + 1):
                if a * a + b * b <= r * r + 0.3:
                    self.o(k, x + a, y + b)


def dab(t: _B, n: int) -> None:
    """Strażnik lasu: konar zamiast poroża, twarz w dziupli."""
    for x, y, a, b in ((6, 14, 14, 3), (14, 3, 13, 0), (11, 7, 20, 5), (20, 5, 22, 1), (16, 6, 18, 2), (8, 11, 21, 12), (21, 12, 23, 8)):
        t.l("3", x, y, a, b, 2)
    for x, y in ((14, 2), (20, 4), (17, 7), (22, 9), (11, 5), (9, 2)):
        t.kolo("4", x, y, 2.4 if n < 2 else 1.4)
        t.o("6" if n < 2 else "e", x - 1, y - 1)
    t.w("2", (0, 9), (6, 10), (10, 16), (13, 26), (11, 36), (14, 45), (9, 47), (6, 40), (0, 42))
    t.w("1", (0, 12), (3, 14), (4, 40), (0, 41))
    t.w("3", (7, 13), (9, 17), (11, 26), (9, 34), (8, 26), (6, 18))
    t.w("2", (11, 18), (18, 23), (20, 33), (22, 40), (18, 38), (16, 30), (11, 26))
    for a in (16, 18.5, 21):
        t.l("3", 19, 36, a, 43)
    t.w("k", (0, 15), (5, 16), (6, 22), (3, 25), (4, 30), (0, 33))
    t.kolo("e", 3, 19, 1.3)
    t.o("w", 3, 19)
    for y in range(26, 33, 2):
        t.o("3", 1 + y % 3, y)
    for x, y in ((8, 38), (10, 30), (13, 22)):
        t.o("4", x, y)
        t.o("5", x + 1, y + 1)
    if n > 1:
        for y in range(34, 42, 2):
            t.o("e", 1 + y % 4, y)
        t.l("e", 6, 12, 9, 24)
        t.l("e", 12, 21, 18, 32)
    t.l("3", 13, 45, 20, 47)


def roj(t: _B, n: int) -> None:
    """Królowa roju: kokon, kosy modliszki i korona z oczu."""
    t.w("5", (3, 16), (14, 4 - n), (22, 6), (21, 18), (12, 26), (4, 24))
    t.w("6", (6, 15), (14, 6 - n), (19, 8), (17, 16), (9, 20))
    for a in ((14, 5), (20, 8), (19, 17)):
        t.l("4", 5, 17, *a)
    t.w("2", (0, 26), (8, 27), (11, 34), (9, 42), (4, 47), (0, 47))
    for y in range(28, 46, 4):
        t.w("3", (0, y), (9 - abs(36 - y) * 0.2, y - 1), (9 - abs(36 - y) * 0.2, y + 0.6), (0, y + 1.6))
        t.o("e", 3, y + 2)
    t.w("2", (0, 17), (5, 17), (7, 22), (4, 27), (0, 28))
    t.w("1", (0, 19), (2, 20), (2, 27), (0, 27))
    for (x0, y0), (x1, y1), (x2, y2) in (((6, 20), (16, 25), (19, 41)), ((5, 24), (12, 31), (14, 44))):
        t.l("3", x0, y0, x1, y1, 2)
        t.w("9", (x1 - 1, y1), (x1 + 2, y1), (x2 + 1, y2 - 8), (x2 - 1, y2))
        t.l("8", x1, y1 + 1, x2 - 1, y2 - 4)
    t.w("2", (0, 5), (4, 6), (7, 10), (5, 15), (2, 19), (0, 19))
    t.w("3", (0, 5), (3, 6), (4, 9), (0, 9))
    t.kolo("e", 4, 11, 1.6)
    t.o("k", 4, 11)
    for x, y in ((1, 8), (3, 7), (1, 11)):
        t.o("e", x, y)
    t.l("9", 1, 16, 3, 20)
    t.l("3", 2, 5, 7, 0)
    t.l("3", 7, 0, 11, 1)
    t.o("e", 12, 1)
    if n > 1:
        r = random.Random(4)
        for _ in range(26):
            x, y = r.uniform(4, 23), r.uniform(0, 46)
            if not t.g[int(y)][int(23 - x)]:
                t.o("e", x, y)


def lewiatan(t: _B, n: int) -> None:
    """Biskup głębin: paszcza w kapturze z koralu, macki zamiast szat."""
    for i, (a, b) in enumerate(((22, 30), (21, 42), (15, 46), (8, 47))):
        for j in range(24):
            q = j / 23
            x, y = 5 + (a - 5) * q + 2 * math.sin(q * 7 + i), 26 + (b - 26) * q
            t.kolo("2" if i % 2 else "1", x, y, 2.4 * (1 - q * 0.75))
            if j % 4 == 0:
                t.o("6", x, y + 1)
    t.w("2", (0, 16), (9, 18), (12, 26), (9, 38), (4, 44), (0, 45))
    t.w("8", (0, 24), (3, 25), (4, 36), (0, 41))
    for y in range(26, 40, 3):
        t.l("7", 0, y, 3, y)
    t.w("4", (4, 9), (9, 2), (11, 6), (16, 3), (14, 10), (20, 11), (14, 15), (10, 19), (5, 17))
    t.l("5", 6, 11, 9, 3)
    t.l("5", 8, 12, 15, 4)
    t.l("5", 9, 14, 19, 11)
    t.w("2", (0, 1), (4, 4), (8, 11), (8, 19), (5, 25), (0, 27))
    t.w("3", (0, 1), (3, 4), (4, 9), (0, 11))
    t.w("k", (0, 15), (5, 14), (6, 19), (4, 24), (0, 25))
    for x in (1, 3, 5):
        t.l("9", x, 15, x - 0.4, 17.4)
        t.l("9", x - 0.6, 24, x - 0.6, 22)
    t.o("e", 1, 20)
    t.kolo("e", 5, 10, 1.3)
    t.o("w", 5, 10)
    t.l("8", 0, 0, 0, 3)
    if n > 1:
        for x, y in ((11, 6), (16, 4), (19, 11), (9, 3)):
            t.kolo("e", x, y, 1)
        t.l("e", 9, 20, 10, 34)
        for x in range(1, 22, 3):
            t.o("e", x, 45 - x % 4)


def smok(t: _B, n: int) -> None:
    """Smok burzy: skrzydła na całą szerokość i grzywa z błyskawic."""
    t.w("1", (4, 20), (12, 4), (23, 0), (23.5, 14), (21, 24), (18, 20), (17, 30), (13, 25), (11, 35), (6, 30))
    t.w("2", (6, 19), (13, 6), (21, 3), (20, 14), (16, 16), (14, 22), (9, 26))
    for a in ((23, 0), (22, 23), (17, 29), (11, 34)):
        t.l("3", 12, 4, *a)
    t.l("9", 12, 4, 13, 0)
    t.w("2", (0, 20), (7, 21), (10, 30), (8, 40), (11, 46), (5, 47), (3, 42), (0, 43))
    for y in range(23, 43, 3):
        t.w("6", (0, y), (4, y), (3.5, y + 2), (0, y + 2))
        t.l("5", 0, y + 2, 3, y + 2)
    t.w("2", (8, 30), (13, 34), (12, 42), (15, 46), (9, 46), (8, 40))
    for x in (9, 12, 15):
        t.l("9", x, 46, x + 1, 47)
    t.w("3", (3, 9), (8, 2), (12, 0), (9, 7), (7, 12))
    t.w("2", (0, 5), (4, 7), (7, 12), (6, 17), (3, 19), (4, 25), (0, 28))
    t.w("3", (0, 5), (3, 7), (3, 16), (0, 18))
    t.l("9", 4, 8, 9, 1, 2)
    t.w("e", (3.4, 12), (6.4, 10.6), (6, 13.4))
    t.o("k", 5, 12)
    t.o("k", 1, 19)
    t.w("k", (0, 22), (3.4, 21), (3, 25), (0, 26))
    for x in (0.6, 2):
        t.o("9", x, 22)
        t.o("9", x, 25)
    for i in range(3 + n):
        t.l("e", 7 + i * 2, 17 - i * 2, 9 + i * 2.4, 13 - i * 2.4)
    if n > 1:
        t.l("e", 20, 4, 17, 11)
        t.l("e", 17, 11, 20, 13)
        t.l("e", 20, 13, 16, 22)
        t.w("e", (0, 24), (2, 24), (1.6, 41), (0, 42))


def wiedzma(t: _B, n: int) -> None:
    """Wiedźma ogrodu: kołnierz z płatków, kwiat zamiast kapelusza."""
    for i in range(7):
        a = math.radians(-96 + i * 31)
        x, y = 15 * math.cos(a), 15 + 14 * math.sin(a)
        if x > -3:
            c, s = math.cos(a), math.sin(a)
            t.w("5" if i % 2 else "4", (4 * c - 3 * s, 15 + 4 * s + 3 * c), (x - 4 * s, y + 4 * c), (x * 1.3, 15 + (y - 15) * 1.3), (x + 4 * s, y - 4 * c), (4 * c + 3 * s, 15 + 4 * s - 3 * c))
            t.l("6", 5 * c, 15 + 5 * s, x * 1.2, 15 + (y - 15) * 1.2)
    t.w("2", (0, 22), (6, 23), (7, 30), (13, 42), (15, 47), (0, 47))
    t.w("1", (0, 26), (2, 27), (5, 47), (0, 47))
    t.w("3", (6, 26), (9, 34), (13, 46), (11, 46), (7, 35))
    for i in range(3 + n):
        for j in range(16):
            q = j / 15
            t.o("8" if j % 3 else "9", 7 + 13 * q + 2 * math.sin(q * 6 + i * 2), 28 + i * 5 + 6 * math.sin(q * 3 + i))
    t.w("h", (0, 6), (5, 7), (7, 13), (8, 24), (5, 28), (4, 18), (0, 12))
    t.w("s", (0, 9), (3.6, 10), (4.4, 15), (2.4, 20), (0, 21.4))
    t.w("h", (0, 7), (4, 8), (4.4, 13), (2, 11), (0, 12))
    t.l("k", 1, 14, 3, 13)
    t.o("e", 2, 15)
    t.o("e", 3, 15)
    t.o("5", 0, 19)
    t.w("5", (0, 1), (3, 0), (6, 4), (4, 7), (0, 8))
    t.w("6", (0, 3), (2, 3), (3, 6), (0, 7))
    t.kolo("9", 0, 5, 1)
    t.w("s", (6, 25), (11, 30), (10, 33), (6, 29))
    t.kolo("e", 11, 32, 1 + n * 0.5)
    if n > 1:
        for x, y in ((14, 4), (19, 14), (17, 26), (21, 35), (18, 43)):
            t.kolo("5", x, y, 1.6)
            t.o("e", x, y)


def wampir(t: _B, n: int) -> None:
    """Hrabia: kołnierz jak nietoperz, długi płaszcz, krew na rękawiczkach."""
    t.w("1", (5, 14), (13, 3), (17, 8), (22, 9), (20, 18), (22, 30), (19, 44), (23, 47), (8, 47), (7, 24))
    t.w("4", (6, 16), (12, 6), (15, 10), (14, 20), (16, 32), (13, 44), (10, 46), (9, 26))
    t.l("5", 8, 18, 11, 40)
    t.w("2", (0, 20), (6, 20), (8, 28), (7, 38), (9, 47), (0, 47))
    t.w("w", (0, 20), (3, 21), (0, 28))
    t.kolo("e", 0, 23, 1)
    t.l("9", 2, 26, 2, 37)
    for y in range(27, 38, 3):
        t.o("9", 1, y)
    t.w("3", (6, 22), (10, 26), (9, 34), (4, 33), (6, 29))
    t.w("s", (3, 31), (7, 32), (6, 36), (3, 35))
    t.l("5", 3, 36, 4, 40)
    t.w("s", (0, 5), (4, 6), (5.4, 12), (3.4, 18), (0, 21))
    t.w("q", (3, 13), (5, 12), (3.4, 18), (1.6, 19))
    t.w("h", (0, 2), (4, 3), (7, 8), (6.4, 15), (5, 11), (4, 8), (1.4, 8), (0, 10.6))
    t.l("k", 1.6, 11, 4, 10)
    t.o("e", 2, 12)
    t.o("e", 3, 12)
    t.l("k", 0, 16, 2, 16)
    t.o("w", 1, 17)
    if n > 1:
        t.w("5", (12, 6), (20, 0), (23.5, 8), (21, 14), (17, 12), (14, 18))
        t.l("e", 12, 6, 21, 2)
        t.l("e", 7, 26, 6, 46)
        t.l("e", 1, 18, 1, 20)
        for x, y in ((18, 20), (20, 28), (16, 38), (21, 41)):
            t.kolo("e", x, y, 0.8)
    else:
        for x, y in ((20, 4), (22, 19)):
            t.l("1", x - 2, y - 1, x, y)
            t.l("1", x, y, x + 2, y - 1)


def krolowa(t: _B, n: int) -> None:
    """Królowa zimy: korona i tron z sopli."""
    for i, (x, h) in enumerate(((21, 20), (17, 9), (13, 15), (9, 3), (22, 31))):
        h -= 2 * (n - 1)
        t.w("5" if i % 2 else "4", (x - 2.4, 47), (x - 1.6, h + 6), (x, h), (x + 1.6, h + 6), (x + 2.4, 47))
        t.l("6", x - 0.6, h + 3, x - 1, 40)
    t.w("2", (0, 21), (5, 21), (7, 26), (6, 31), (11, 40), (16, 47), (0, 47))
    t.w("3", (0, 24), (2, 24), (2, 32), (5, 47), (0, 47))
    t.w("1", (6, 32), (11, 41), (15, 47), (11, 47), (7, 39))
    for y in range(34, 46, 4):
        t.o("w", 8 + (y - 34) * 0.4, y)
        t.o("e", 3, y)
    t.w("s", (5, 22), (9, 27), (8, 33), (5, 30))
    t.w("h", (0, 7), (5, 8), (7, 14), (7, 30), (5, 34), (4, 18), (0, 12))
    t.w("s", (0, 9), (4, 10), (4.4, 15), (2.4, 19.6), (0, 21))
    t.w("h", (0, 8), (4, 9), (4.6, 13), (1.6, 10.6), (0, 11))
    t.l("g", 1.6, 13, 3.6, 12)
    t.o("e", 2, 14)
    t.o("e", 3, 14)
    t.o("4", 0, 18)
    for x, y in ((0, -1 if n > 1 else 1), (3, 2), (6, 0 if n > 1 else 3)):
        t.w("9", (x - 1.2, 8), (x, y), (x + 1.2, 8))
    t.l("8", 0, 8, 6, 8)
    t.o("e", 0, 6)
    if n > 1:
        for i in range(9):
            t.o("w", 10 + (i * 7) % 13, 2 + (i * 11) % 42)
        t.l("e", 9, 28, 13, 24)
        t.kolo("e", 13, 23, 2)
        t.o("w", 13, 23)


def ksiaze(t: _B, n: int) -> None:
    """Książę luster: jedna maska z przodu, kilka odbić po bokach."""
    for i in range(4 + n):
        a = math.radians(-88 + i * 150 / (3 + n))
        x, y = 18 * math.cos(a), 19 + 17 * math.sin(a)
        t.w("9", (x - 3, y), (x, y - 5), (x + 3, y), (x, y + 5))
        t.w("e", (x - 1.8, y), (x, y - 3.4), (x + 1.8, y), (x, y + 3.4))
        t.l("w", x - 1, y, x, y - 2)
    t.w("2", (0, 20), (6, 20), (10, 25), (8, 33), (12, 47), (0, 47))
    t.w("1", (7, 32), (11, 47), (7, 47), (5, 35))
    t.w("5", (0, 22), (2, 22), (3, 34), (5, 47), (0, 47))
    for y in range(25, 46, 4):
        t.o("9", 3 + (y > 34), y)
    t.w("3", (6, 21), (11, 23), (12, 28), (8, 27))
    t.w("2", (9, 26), (13, 30), (11, 36), (8, 33))
    t.kolo("s", 11, 36, 1)
    for z in ((0, 0), (8, 4)) if n < 2 else ((0, 0), (8, 3), (13, 12)):
        x, y = z
        t.w("w", (x - 3.6 if x else 0, 5 + y), (x + 4, 5 + y), (x + 4.6, 11 + y), (x + 2, 18 + y), (x - 2 if x else 0, 19 + y)) if not x else t.w("7", (x - 3, 6 + y), (x + 3, 5 + y), (x + 3.4, 11 + y), (x + 1, 16 + y), (x - 2, 15 + y))
        t.l("k", x + 1, 11 + y, x + 3, 10 + y)
        if x:
            t.l("k", x - 2, 11 + y, x - 1, 11 + y)
    t.l("e", 2, 13, 2, 16)
    t.l("4", 0, 16, 2, 15)
    t.w("4", (0, 0), (3, 1), (7, 4), (4.4, 7), (0, 6))
    t.w("5", (5, 2), (12, 0), (9, 5), (5, 6))
    t.o("e", 0, 3)
    if n > 1:
        t.l("e", 0, 6, 0, 18)
        t.l("k", 1, 5, 2, 9)


def lisz(t: _B, n: int) -> None:
    """Król lisz: czaszka w koronie, kościane dłonie i dusze w żebrach."""
    t.w("1", (4, 18), (13, 17), (18, 25), (17, 36), (22, 47), (0, 47), (0, 20))
    t.w("2", (6, 19), (13, 19), (16, 26), (14, 36), (17, 46), (10, 46), (9, 30))
    t.l("4", 8, 21, 12, 44)
    t.l("8", 5, 19, 14, 18, 1)
    t.l("9", 5, 18, 13, 17)
    t.w("k", (0, 21), (6, 22), (7, 32), (4, 39), (0, 40))
    for y in range(23, 37, 3):
        t.l("w", 1, y, 5.4 - abs(28 - y) * 0.15, y + 1)
    t.l("w", 0, 21, 0, 38)
    t.kolo("e", 2, 30, 1 + n * 0.5)
    t.w("w", (0, 4), (5, 5), (7, 10), (6, 15), (3, 17), (3, 21), (0, 21.6))
    t.w("s", (4, 6), (7, 10), (6, 15), (4.4, 15), (5, 10))
    t.w("k", (1.2, 10), (5, 9.4), (4.6, 13.6), (1.6, 14))
    t.kolo("e", 3, 12, 0.9)
    t.l("k", 0, 15, 0.6, 16)
    for x in (0.5, 2):
        t.l("k", x, 18.6, x, 21)
    for x, y in ((0, -1), (4, 0), (8, -2)):
        t.w("8", (x - 1.6, 6), (x, y), (x + 1.6, 6))
    t.l("9", 0, 6, 8, 6)
    t.o("e", 0, 4)
    t.l("w", 15, 27, 18, 34)
    for a in (16, 18, 20, 22):
        t.l("w", 18, 34, a, 40 - abs(a - 19) * 0.4)
    if n > 1:
        for i in range(12):
            x, y = 9 + (i * 5) % 15, 2 + (i * 9) % 38
            t.w("e", (x - 1, y + 2), (x, y - 2), (x + 1, y + 2))
        t.w("e", (0, 23), (4, 24), (4, 34), (0, 38))
        for y in range(23, 37, 3):
            t.l("w", 0, y, 5, y + 1)


def diabel(t: _B, n: int) -> None:
    """Nihael: rogi jak korona, w piersi miejsce po zgaszonym Płomieniu."""
    t.w("1", (4, 20), (11, 6), (17, 9), (23.5, 3), (23, 18), (20, 21), (21, 31), (16, 28), (14, 38), (8, 33))
    t.w("4", (6, 20), (12, 9), (17, 12), (21, 8), (20, 17), (16, 19), (15, 27), (10, 28))
    for a in ((23, 4), (20, 21), (21, 30), (14, 37)):
        t.l("5" if n < 3 else "e", 11, 7, *a)
    t.w("2", (0, 19), (8, 19), (13, 23), (12, 31), (8, 33), (9, 39), (12, 47), (0, 47))
    t.w("3", (2, 20), (8, 20), (11, 24), (7, 26), (3, 25))
    t.w("1", (0, 34), (5, 36), (8, 47), (0, 47))
    t.w("4", (0, 35), (3, 36), (4, 47), (0, 47))
    for y in (37, 41, 45):
        t.l("8", 5, y, 8 + (y - 37) * 0.3, y)
    t.w("8", (7, 17), (13, 16), (16, 22), (12, 24), (8, 21))
    t.l("9", 7, 17, 13, 16)
    t.l("9", 13, 16, 17, 12)
    t.w("2", (12, 24), (16, 28), (15, 36), (11, 32))
    for a in (13, 15, 17):
        t.l("9", 15, 36, a, 40)
    t.w("k", (0, 23), (4, 24), (4.4, 29), (2, 33), (0, 34))
    t.w("e", (0, 30 - 4 * n), (1.4 + 0.5 * n, 30), (0, 33))
    t.l("e", 4, 26, 7, 24)
    t.l("e", 4, 30, 7, 33)
    t.w("2", (0, 5), (5, 6), (6.6, 11), (5, 16), (2, 21), (0, 22))
    t.w("1", (4, 8), (6.6, 11), (5, 16), (3, 18), (4, 13))
    t.w("k", (1, 11), (5, 9.4), (5, 12.6), (1.6, 13.6))
    t.l("e", 2, 12, 4, 11)
    t.l("w", 1, 17, 1, 18) if n > 1 else t.l("k", 0, 17, 2, 16)
    for i in range(18):  # rogi: łuk na zewnątrz i do góry
        a = i / 17
        x, y = 4 + 11 * math.sin(a * 2.0), 7 - 8 * a - 1.5 * math.sin(a * 3)
        t.kolo("8" if a < 0.75 else "9", x, y, 1.9 * (1 - a * 0.75))
        if i % 4 == 0:
            t.o("7", x, y)
    t.w("9", (0, 7), (1.4, 5), (0, 1 - n))
    if n > 1:
        for i in range(8):
            x, y = 6 + (i * 5) % 17, 44 - (i * 9) % 30
            t.w("e", (x - 1, y + 2), (x, y - 1.5), (x + 1, y + 2)) if not t.g[y][23 - x] else None
    if n > 2:
        for i in range(5):
            a = math.radians(-90 + i * 24)
            t.l("e", 15 * math.cos(a), 11 + 12 * math.sin(a), 20 * math.cos(a), 11 + 15 * math.sin(a))


PALETY = {
    "dab": "1#5a3f2c 2#55783a 3#a89060 e#ffb43c", "roj": "1#6a8a34 2#c8b878 3#d8cca0 e#ff5a3c", "lewiatan": "1#26688a 2#d8604c 3#d8c48c e#aaffea", "smok": "1#3c3f78 2#a8a0d0 3#d0c8b0 e#ffe860",
    "wiedzma": "1#4a2a66 2#c8386c 3#5c9a4c h#2c1c3c s#e8d4dc e#b8ff5a", "wampir": "1#3a2c44 2#7c1428 3#c8a050 h#e4e0ea s#dcd4e0 e#ff2c44", "krolowa": "1#5c94c8 2#8cc8ec 3#e4f4ff h#f0f6ff s#d4e4f4 e#6afcff",
    "ksiaze": "1#36407c 2#b0488c 3#c8b070 s#ecdce8 e#a8ecff", "lisz": "1#2c3c40 2#6a3c70 3#c89c3c s#c8c0a4 e#5affa4", "diabel": "1#7c1c28 2#40142c 3#a89880 e#ff8a2c",
}  # fmt: skip
RYSUNKI = {"dab": dab, "roj": roj, "lewiatan": lewiatan, "smok": smok, "wiedzma": wiedzma, "wampir": wampir, "krolowa": krolowa, "ksiaze": ksiaze, "lisz": lisz, "diabel": diabel}
# kolejne formy i arcydemony mają te same kształty w innych barwach: (ku czemu przesunąć strój, o ile, blask albo nic)
ODMIANY = {"2": ("#3a0c1c", 0.28, ""), "3": ("#08060e", 0.55, "#fff0b0"), "noc": ("#1a1040", 0.5, "#b47aff"), "zlo": ("#c8901c", 0.45, "#ff5a2c")}


def rysuj(n: str, odm: str = "") -> list:
    from_ = {x[0]: x[1:] for x in PALETY[n].split()}
    if odm:
        ku, ile, blask = ODMIANY[odm]
        from_ = {k: (blask or v) if k == "e" else mix(v, ku, ile * (0.4 if k in "sh3" else 1)) for k, v in from_.items()}
    try:
        from .sylwetki import paleta
    except ImportError:
        from sylwetki import paleta
    t = _B(paleta(from_))
    RYSUNKI[n](t, int(odm) if odm.isdigit() else 2 if odm else 1)
    g = t.g
    out = [list(w) for w in g]
    for y in range(B):
        for x in range(B):
            if not g[y][x] and any(0 <= y + a < B and 0 <= x + b < B and g[y + a][x + b] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                out[y][x] = KONTUR
            elif g[y][x] and y > 38:
                out[y][x] = mix(g[y][x], KONTUR, 0.05 * (y - 38))
    return out
