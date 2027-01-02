"""Sylwetki bohaterów 32×32: ciało, głowa, broń i to, co za plecami, składane z części. Własne rysunki, bez okien i bez zasad gry.

Ciała i głowy to lewe połówki (prawa jest lustrzanym odbiciem, ostatni znak wiersza leży przy osi). Broń i dodatki rysują krótkie funkcje.
Wygląd postaci (WYGLAD): pierwsza forma w całości, a po „|” zmiany w kolejnych:
  1#kolor 2#kolor 3#kolor (strój, dodatek, metal), h#włosy, s#skóra, e#blask;  b:ciało  g:głowa,nakładki  t:rzeczy za plecami  p:rzeczy z przodu
  „t+skrzydla” dokłada, „t-peleryna” zdejmuje, a liczba po kropce (miecz.2) to wielkość.
"""

from __future__ import annotations

import math
import random

KONTUR = "#120c1e"
BOK = 32


def mix(a: str, b: str, ile: float) -> str:
    x, y = (tuple(int(k[i : i + 2], 16) for i in (1, 3, 5)) for k in (a, b))
    return "#" + "".join(f"{round(p + (q - p) * ile):02x}" for p, q in zip(x, y))


def _w(t: str) -> list:
    return t.split()


CIALA = {k: (y, _w(v)) for k, (y, v) in {
"plyta": (15, """
...87722 ..998772 .9988732 .9877223 .88.7223 .22.7223 .22.5555 .88.1229 .ss.1221 ....2211 ....221. ....887. ....221. ....221. ...8877. ...7777."""),
"plaszcz": (15, """
...32225 ..322255 .3222146 .3222145 .22.2145 .22.2147 .22.1888 .11.2214 .ss.2214 ..322214 ..322144 ..32214. .322214. .322114. .221.77. .11.777."""),
"szata": (15, """
...32225 ..322225 .3222285 .3222285 33222285 32212285 32212888 21.12285 ss.22285 ...22285 ..322285 ..322285 ..322185 .3222185 .3221185 .8888888"""),
"suknia": (15, """
....3222 ...s3225 ...s2225 ..ss1225 ..s.1288 ..s.1225 ..s.2225 ..s32225 ...32225 ..322225 ..322225 .3222125 .3222125 32221225 32211225 .8888888"""),
"lekki": (15, """
...82222 ..332223 ..322228 ..322282 ..ss2822 ..ss8222 ..s.7777 ..s.2221 ....3221 ....5544 ....554. ....554. ....554. ....887. ....887. ...8877."""),
"mnich": (15, """
...sssss ..sssssq .sssqssq .ssqssqs .ss.ssqs .qs.qsss .ss.5555 .77.4555 .77.3222 ...32221 ...3221. ...3221. ...2211. ....775. ....775. ...7777."""),
"futro": (15, """
..323232 .3232323 .2323232 .s123212 ss.17771 ss.s5555 qs.85558 77.88888 77.12322 ...12321 ...5512. ....554. ....554. ...3232. ...2323. ...7777."""),
"krepy": (20, """
..322228 .3222288 .3222282 ss227777 ss.12228 77.12221 ...12221 ...5544. ...5544. ...8877. ..88777."""),
}.items()}  # fmt: skip

GLOWY = {k: (y, _w(v)) for k, (y, v) in {
"twarz": (6, "..ssss .sssss .sssss .sggss .swess .swess .sssss .qsssm ..qsss ....qq"),
"ostra": (6, "..ssss .sssss .sssss .ggsss .sggss .swess .qssss .qsssm ..qsss ....qq"),
"krotkie": (3, "...hhhh ..hhhhh .hhhhhh .hghhhh .hghhgh .hg.hg. .hg.... .h....."),
"kolce": (1, "...h..h h.hh.hh hhhhhhh .hhhhhh hhhghhh .hhghgh .hg.hg. .hg.g.. .h....."),
"dlugie": (3, "....hhhh ...hhhhh ..hhhhhh ..hhghhh ..hghhgh ..hg.hg. ..hg.... ..hg.... ..hg.... ..hg.... .hhg.... .hhg.... .hhg.... .hh..... .hh..... ..h....."),
"bardzodlugie": (3, "....hhhh ...hhhhh ..hhhhhh ..hhghhh ..hghhgh ..hg.hg. ..hg.... ..hg.... .hhg.... .hhg.... .hhg.... .hhg.... .hhg.... .hhg.... .hhg.... .hhg.... .hhg.... .hhg.... .hh..... .hh..... ..h....."),
"zaczes": (3, "...hhhh ..hhhhh .hhhhhh .hhhhhh .hgggss .hg.... .h....."),
"kok": (0, ".....hh ....hhh ....8hh ...hhhh ..hhhhh .hhhhhh .hghhhh .hg.hgh .hg.... .hg...."),
"warkocze": (4, "...hhhhh ..hhhhhh ..hhhghh ..hg.hg. ..hg.... .hh..... .hh..... .8...... .hh..... .hg..... .hh..... .hg..... .8...... .h......"),
"uszyelfa": (9, "s....... ss...... .qs....."),
"broda": (11, ".h..... .hh...h .hhhhhm ..hhhhh ..hhhhh ...hhhh ....hhh .....hh"),
"brodadluga": (11, ".h..... .hhh..h .hhhhhm .hhghhh ..hghhg ..hhghg ...hghg ...hhgh ....hgh ....hhh .....hh .....hh ......h"),
"zarost": (12, ".g....g .ggg.gg ..ggggg"),
"helm": (2, "...8899 ..88998 .889987 .899987 .899987 .888887 .7kkkkk .8keekk .888k87 .788k87 .778k87 ..77k77 ...7777"),
"helmrogi": (0, "8....... 98...... 998..... .9988999 ..888998 ..899987 ..899987 ..888887 ..7kkkkk ..8keekk ..888k87 ..788hh7 ..77hhhh ...hhhhh ...hhhhg ....hhhg .....hhh"),
"helmpioro": (0, "......55 .....555 ....5588 ..559988 .5588998 .5.89987 ...88888 ..7kkkkk ..8keekk ..888k88 ..788k87 ...78k87 ....7777"),
"helmsmok": (0, "9....... 99...... .99...55 ..99.522 ...95223 ..532233 ..522222 .5522eee ..522222 ..5kkkkk ..2kwess ..2kssss ..552sss ...55999 ....5599"),
"kaptur": (2, "....3222 ..322222 .3222222 .3222211 32221111 3221kkkk 322kkkkk 322kkkkk 322keekk 322kkkkk 322kkkkk 3222kkkk .3222111 .3322222"),
"kapturotwarty": (2, "....3222 ..322222 .3222222 .3222211 32221... 3221.... 322..... 322..... 322..... 322..... 322..... 3222.... .3222... .332222."),
"trojrog": (0, ".......3222 3.....32222 23...322222 222.3222222 .2222222222 ..221888888 ....1111111"),
"chusta": (12, ".555555 .455555 ..45555 .556555 .455555"),
"kapeluszmaga": (0, ".......32 ......322 .....3222 .....3221 ....32221 ....88888 ..3322222 332222222 322222111 .11kkkkkk ..kkkeekk ..kkkeekk ..kkkkkkk ...kkkkkk ....11111"),
"malpa": (4, "..hhhhh .hhhhhh .hhhhhh hhhssgg hhsssss hhswess hhswess .hhssss .hhqssk ..hhsqq ..hhhss ...hhhh"),
"obrecz": (6, ".999998 .8....9"),
"maska": (6, "..wwww .wwwww .wwwww .wkkww .wkekw .w5kww .w5wwk .w5www ..wkwk ...kwk"),
"polmaska": (6, "....ww ...www ..wwww ..wkkw ..wkew ..w5kw ...5ww ....kw"),
"dziob": (5, "..11111 .122222 .128882 .18ee82 .18ee82 .128889 ..11299 ...1299 ....199 ....199 .....99 .....98 ......9 ......8"),
"porcelana": (6, "..wwww .wwwww .wwwww .wwwww .wkkkw .wwwww .5wwww .wwwww ..www5 ...www"),
"slomkowy": (0, "..........9 ........999 ......99998 ....9999988 ..999998888 99999888877 77777777777"),
"cienslomki": (7, ".gggggg .gwegg"),
"wilk": (0, "..3.... .33..... .323.... .3232222 .3222222 32228e22 32222222 33222222 .32wkwkw .32...... .32..... .332.... .333.... .33333.."),
"grzyb": (0, ".......555 .....55555 ...5665555 ..55665555 .555555566 .555555566 5566555555 5566555555 4444444444 ...4wwwwww"),
"goblin": (8, "s......... sss....... .ssssssss. ..sss8888. ...s8ee888 ...s8ee889 ...ss888ss ....ssssqs ....swkkkk .....sssss"),
"krasnolud": (8, "..hhhhhh .hhhhhhh .hhhghhh .hh.ssss .hhsggss .8hswess .hhswess .hh.ssss .hg.qssm .8....ss ..h....."),
"opaska": (8, ".555555 .455555"),
"gogle": (7, ".7888888 .78ee878 .7888878"),
"kapelusik": (0, "........55 .......555 ....222255 ...2222225 ...2222222 ...8888888 3222222222 .111111111"),
"welon": (2, "....9999 ...98888 ..322222 ..322222 .3222... .322.... .32..... .32..... .32..... .32..... .322.... .322.... .322.... .322.... .32..... .3......"),
"opaskaoczy": (10, ".555555 .455555"),
"korona": (1, ".9..9..9 .99.9.99 .9999999 .8888888"),
"cierniekorony": (0, "..9...9. ...9..99 ...99.9e ....9999"),
"kaptursow": (2, "....3222 ..322222 .3222222 .3222211"),
"swiecace": (10, "..ee.. ..ee.."),
"szrama": (8, "....5. ....5. ....5. ......"),
}.items()}  # fmt: skip


class Plotno:
    def __init__(self, pal: dict, bok: int = BOK) -> None:
        self.b, self.pal = bok, pal
        self.g: list = [[None] * bok for _ in range(bok)]

    def p(self, x: float, y: float, k: str, pod: bool = False) -> None:
        x, y = math.floor(x + 0.5), math.floor(y + 0.5)
        if 0 <= x < self.b and 0 <= y < self.b and not (pod and self.g[y][x]):
            self.g[y][x] = self.pal.get(k, k)

    def lin(self, x0: float, y0: float, x1: float, y1: float, k: str, gr: int = 1) -> None:
        n = max(1, round(max(abs(x1 - x0), abs(y1 - y0))))
        for i in range(n + 1):
            x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
            for d in range(gr):
                self.p(x + (d if abs(y1 - y0) >= abs(x1 - x0) else 0), y + (d if abs(y1 - y0) < abs(x1 - x0) else 0), k)

    def luk(self, cx: float, cy: float, r: float, k: str, od: float = 0, do: float = 360, sp: float = 1.0) -> None:
        for i in range(int(r * 8) + 8):
            a = math.radians(od + (do - od) * i / (int(r * 8) + 7))
            self.p(cx + r * math.cos(a), cy + sp * r * math.sin(a), k)

    def pole(self, pkt: list, k: str, lustro: bool = False) -> None:
        """Wypełniony wielokąt; lustro dokłada odbicie względem osi płótna."""
        ys = [y for _, y in pkt]
        for y in range(max(0, math.floor(min(ys))), min(self.b, math.ceil(max(ys)) + 1)):
            c, xs = y + 0.5, []
            for (x0, y0), (x1, y1) in zip(pkt, pkt[1:] + pkt[:1]):
                if min(y0, y1) <= c < max(y0, y1):
                    xs.append(x0 + (c - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for a, b in zip(xs[::2], xs[1::2]):
                for x in range(math.ceil(a - 0.5), math.ceil(b - 0.5)):
                    self.p(x, y, k)
                    if lustro:
                        self.p(self.b - 1 - x, y, k)

    def pol(self, y0: int, wiersze: list, dy: int = 0) -> None:
        """Lewa połówka i jej odbicie."""
        for y, w in enumerate(wiersze, y0 + dy):
            for i, c in enumerate(reversed(w)):
                if c != ".":
                    self.p(self.b // 2 - 1 - i, y, c)
                    self.p(self.b // 2 + i, y, c)


# ---------------------------------------------------------------- broń i dodatki: (płótno, wielkość, przesunięcie głowy)


def miecz(t, n, _d):
    x, s = 25, 9 - 3 * n
    for i in range(1 + (n > 1)):
        t.lin(x + i, s + 1, x + i, 20, "9")
    t.lin(x - 1, s + 2 + n, x - 1, 20, "8")
    t.lin(x + 1 + (n > 1), s + 2, x + 1 + (n > 1), 20, "7")
    t.p(x, s, "9")
    t.lin(x, s + 3, x, 19, "e") if n > 1 else None
    t.lin(x - 3, 21, x + 3, 21, "5")
    t.lin(x, 22, x, 25, "4")
    t.p(x, 26, "9")


def plytamiecz(t, n, _d):
    """Płyta stali zamiast miecza, oparta na ramieniu."""
    s = 4 + n
    t.pole([(25, 0), (31, 0), (31, 4), (25 + s / 2, 22), (20 + 1, 22)] if n > 1 else [(25, 3), (30, 3), (30, 6), (26, 22), (22, 22)], "1")
    t.lin(26, 2 if n > 1 else 4, 22.5, 20, "7")
    t.lin(30, 3 if n > 1 else 5, 26, 21, "k")
    for i in range(2 * n):
        t.p(28.5 - i * 1.1, 4 + i * 3, "e")
    t.lin(20, 22, 28, 22, "8")
    t.lin(23, 23, 22, 27, "4")


def katana(t, n, _d):
    t.lin(24, 22, 31, 22 - 6 * n, "9")
    t.lin(25, 22, 31, 23 - 6 * n, "e" if n > 1 else "8")
    t.lin(22, 21, 25, 24, "8")
    t.lin(23, 23, 20, 26, "4")


def kij(t, n, _d):
    t.lin(22, 30, 29, 2, "5", 1 + (n > 1))
    for y in (2, 3, 4, 27, 28, 29):
        x = 22 + 7 * (30 - y) / 28
        t.lin(x, y, x + 1 + (n > 1), y, "9")
    if n > 2:
        for y in range(6, 26, 4):
            t.p(22.6 + 7 * (30 - y) / 28, y, "e")


def pila(t, n, _d):
    """Ząbkowany tasak łowczyni."""
    t.lin(24, 24, 27, 15, "4", 2)
    t.pole([(26, 16), (25, 5 - 2 * n), (29, 3 - n), (30, 15)], "7")
    t.lin(26, 15, 25.5, 6 - 2 * n, "9")
    for y in range(5 - n, 16, 2):
        t.p(30, y, "9")
        t.p(31, y, "8")
    if n > 1:
        t.lin(28, 4 - n, 28, 14, "e")


def kostur(t, n, _d):
    t.lin(25, 6, 25, 30, "5")
    t.lin(26, 9, 26, 30, "4")
    r = 1 + n
    for y in range(-r, r + 1):
        for x in range(-r, r + 1):
            if x * x + y * y <= r * r:
                t.p(25.5 + x, 5 + y, "w" if x + y < -1 and n > 1 or x == y == 0 else "e")
    t.lin(22, 9, 24, 10, "9")
    t.lin(27, 10, 29, 9, "9")
    if n > 1:
        t.lin(21, 4, 22, 9, "9")
        t.lin(30, 4, 29, 9, "9")


def dzwonki(t, n, _d):
    """Laska z pierścieniami."""
    t.lin(25, 2, 25, 30, "9")
    t.luk(25, 4, 2 + n, "8")
    for i in range(1 + n):
        t.p(23 - i + i % 2, 7 + i, "e")
        t.p(27 + i - i % 2, 7 + i, "e")


def wlocznia(t, n, _d):
    t.lin(23, 30, 28, 6, "5")
    t.pole([(26.5, 8), (28 - n * 0.4, 1), (30, -1 + (n < 2) * 2), (30.5, 3), (29.5, 9)], "9")
    t.lin(28, 2, 28, 8, "e")
    t.lin(25, 9, 31, 10, "8")
    if n > 1:
        t.lin(24, 7, 26, 9, "8")
        t.lin(31, 11, 31, 13, "8")
    if n > 2:
        for a in (11, 14, 17):
            t.p(25 + (17 - a) / 6, a, "e")
            t.p(29 + (17 - a) / 6, a, "e")


def rapier(t, n, _d):
    t.lin(24, 22, 30, 4, "9")
    t.luk(24, 22, 2, "8", 180, 360)
    t.p(23, 24, "5")
    if n > 1:
        for i in range(3 * n):
            t.p(25 + i * 5 / (3 * n) + (-1) ** i * 2, 19 - i * 15 / (3 * n), "e")


def piesci(t, n, _d):
    for x in (8, 22):
        t.pole([(x - 1, 21), (x + 3, 21), (x + 3, 25), (x - 1, 25)], "8")
        t.lin(x - 1, 21, x + 2, 21, "9")
        for i in range(n * 3):
            t.p(x - 2 + (i * 5) % 6, 20 - i % (2 * n) - (i % 2), "e", True)


def sztylety(t, n, _d):
    for z, x in ((-1, 7), (1, 24)):
        t.lin(x, 22, x + z * (2 + n), 15 - n, "9")
        t.lin(x + z, 22, x + z * (3 + n), 16 - n, "e" if n > 1 else "7")
        t.lin(x - 1, 22, x + 1, 22, "8")


def mlot(t, n, d):
    t.lin(25, 11, 25, 29, "5", 2)
    w = 2 + n
    t.pole([(25 - w, 6 - n), (28 + w, 6 - n), (28 + w, 13), (25 - w, 13)], "8")
    t.lin(25 - w, 6 - n, 27 + w, 6 - n, "9")
    t.lin(25 - w, 12, 27 + w, 12, "7")
    t.lin(25, 8 - n // 2, 27, 10, "e")
    t.lin(27, 8 - n // 2, 25, 10, "e")


def topory(t, n, _d):
    for z, x in ((-1, 6), (1, 25)):
        t.lin(x, 26, x + z, 12, "5")
        q = [(x + z, 11 - n), (x + z * (4 + n), 9 - n), (x + z * (5 + n), 14), (x + z * (3 + n), 18), (x + z, 15)]
        t.pole(q, "8")
        t.lin(x + z * (4 + n), 10 - n, x + z * (4 + n), 16, "9")
        if n > 1:
            t.p(x + z * 3, 13, "e")


def tarcza(t, n, _d):
    w, y0, y1 = 4 + n, 14 - 2 * n, 28
    c = 8 - n * 0.5
    t.pole([(c - w, y0 + 1), (c, y0 - 1), (c + w, y0 + 1), (c + w, y1 - 5), (c, y1 + 1), (c - w, y1 - 5)], "8")
    t.pole([(c - w + 1.5, y0 + 2.5), (c, y0 + 1), (c + w - 1.5, y0 + 2.5), (c + w - 1.5, y1 - 6), (c, y1 - 1), (c - w + 1.5, y1 - 6)], "2")
    t.lin(c, y0 + 3, c, y1 - 4, "9")
    t.lin(c - 2, y0 + 6, c + 2, y0 + 6, "9")
    if n > 1:
        t.luk(c, y0 + 6, 2.2, "e")


def buzdygan(t, n, _d):
    t.lin(25, 12, 24, 26, "5")
    t.pole([(23, 7 - n), (28, 7 - n), (29, 10), (28, 13), (23, 13), (22, 10)], "8")
    for y in (7 - n, 10, 12):
        t.p(29, y, "9")
        t.p(22, y, "9")
    t.p(25, 9, "e")


def luk(t, n, _d):
    r = 8 + n * 1.5
    t.luk(22, 17, r, "5", -62, 62)
    t.luk(21, 17, r, "9" if n > 1 else "4", -58, 58)
    a = math.radians(62)
    t.lin(22 + r * math.cos(a), 17 - r * math.sin(a), 22 + r * math.cos(a), 17 + r * math.sin(a), "w")
    t.lin(14, 19, 22 + r, 17, "e")
    t.p(21 + r, 16, "e")
    t.p(21 + r, 18, "e")


def lutnia(t, n, _d):
    t.lin(19, 21, 28, 12, "5", 2)
    t.pole([(12, 21), (15, 18), (20, 19), (21, 23), (18, 27), (13, 26)], "8")
    t.pole([(14, 21), (18, 20), (19, 23), (16, 25)], "9")
    t.p(16, 23, "k")
    t.p(17, 22, "k")
    for i in range(n * 2):
        x, y = 26 - i * 5 % 9, 6 + i * 4 % 9
        t.p(x, y, "e", True)
        t.p(x + 1, y - 1, "e", True)
        t.p(x + 1, y - 2, "e", True)


def bomba(t, n, _d):
    for i, (x, y) in enumerate(((25, 21), (5, 22), (27, 12))[:n]):
        r = 3 if i < 2 else 2
        for a in range(-r, r + 1):
            for b in range(-r, r + 1):
                if a * a + b * b <= r * r + 1:
                    t.p(x + a, y + b, "1" if a + b > 0 else "7")
        t.p(x - 1, y - 1, "9")
        t.lin(x, y - r, x + 1, y - r - 2, "5")
        t.p(x + 1, y - r - 3, "e")
        t.p(x + 2, y - r - 2, "e")


def ksiega(t, n, _d):
    t.pole([(21, 18), (26, 16), (31, 18), (31, 25), (26, 23), (21, 25)], "5")
    t.pole([(22, 18), (26, 17), (30, 18), (30, 24), (26, 22), (22, 24)], "w")
    t.lin(26, 17, 26, 23, "4")
    for i in range(3 * n):
        t.p(23 + (i * 3) % 8, 14 - (i * 2) % (2 + 3 * n), "e")


def peleryna(t, n, d):
    t.pole([(12, 15 + d), (8, 17 + d), (6 - n, 30), (15.9, 30), (15.9, 15 + d)], "4", True)
    t.lin(7 - n * 0.7, 28, 9, 17 + d, "5")
    t.lin(24 + n * 0.7, 28, 22, 17 + d, "5")
    t.lin(10 - n, 29, 11, 18, "5")
    t.lin(21 + n, 29, 20, 18, "5")


def strzepy(t, n, d):
    """Postrzępiona peleryna; strzępy inne z każdej strony."""
    for i, (x, y) in enumerate(((6, 27), (8, 30), (10, 26), (12, 30), (19, 28), (21, 31), (23, 27), (25, 30), (27, 25))):
        if i or n > 1:
            sr = 12 if x < 16 else 19
            t.pole([(sr - 2, 15 + d), (sr + 2, 15 + d), (x + 1.5 + (x > 16) * n * 0.5, y), (x - 1 - (x < 16) * n * 0.5, y)], "5" if i % 2 else "4")


def skrzydla(t, n, d):
    """Skrzydła z piór."""
    for z in (-1, 1):
        for i in range(4 + n):
            a = math.radians(-62 + i * 19)
            r = 9 + n * 2 - abs(i - 1.5) * 1.2
            x, y = 15.5 + z * 4, 17 + d
            t.lin(x, y, x + z * r * math.cos(a), y + r * math.sin(a), "5" if i % 2 else "6", 2)
            t.p(x + z * r * math.cos(a), y + r * math.sin(a), "e")


def smocze(t, n, d):
    """Skrzydła z błoną."""
    for z in (-1, 1):
        m = lambda x: 15.5 + z * x  # noqa: E731
        t.pole([(m(3), 17), (m(8), 6 - n), (m(13 + n), 4 - n), (m(15), 13), (m(12), 14), (m(11), 20), (m(8), 18), (m(6), 23)], "4")
        t.lin(m(3), 17, m(8), 6 - n, "5")
        for x, y in ((13 + n, 4 - n), (14.5, 12), (11, 19)):
            t.lin(m(8), 6 - n, m(x), y, "5")
        t.p(m(8), 5 - n, "9")


def jedno(t, n, d):
    """Jedno czarne skrzydło."""
    for i in range(5 + n):
        a = math.radians(-78 + i * 17)
        r = 13 + n - abs(i - 1) * 1.4
        t.lin(11, 17, 11 - r * math.cos(a), 17 + r * math.sin(a), "1" if i % 2 else "k", 2)
        t.p(11 - r * math.cos(a) * 0.96, 17 + r * math.sin(a) * 0.96, "e")


def aureola(t, n, d):
    t.luk(15.5, 9 + d, 7 + n * 1.5, "9")
    if n > 1:
        t.luk(15.5, 9 + d, 8.5 + n * 1.5, "8")
        for i in range(8 if n < 3 else 12):
            a = i * 2 * math.pi / (8 if n < 3 else 12)
            t.lin(15.5 + (9 + n) * math.cos(a), 9 + d + (9 + n) * math.sin(a), 15.5 + (10.5 + n * 1.3) * math.cos(a), 9 + d + (10.5 + n * 1.3) * math.sin(a), "e")


def zegar(t, n, d):
    r = 9 + n * 1.5
    t.luk(15.5, 12, r, "9")
    t.luk(15.5, 12, r - 1, "8")
    for i in range(12):
        a = i * math.pi / 6
        t.p(15.5 + (r - 2.4) * math.cos(a), 12 + (r - 2.4) * math.sin(a), "e")
    if n > 1:
        t.lin(15.5, 12, 15.5 + r * 0.8, 12 - r * 0.45, "e")
        t.lin(15.5, 12, 15.5 - r * 0.5, 12 - r * 0.75, "e")


def ostrza(t, n, d):
    """Miecze unoszące się za plecami."""
    for i in range(2 + n * 2):
        a = math.radians(-172 + i * 164 / (1 + n * 2))
        c, s = math.cos(a), math.sin(a)
        t.lin(15.5 + 9 * c, 17 + 9 * s, 15.5 + (14 + n) * c, 17 + (14 + n) * s, "9")
        t.lin(15.5 + 9 * c - 1.5 * s, 17 + 9 * s + 1.5 * c, 15.5 + 9 * c + 1.5 * s, 17 + 9 * s - 1.5 * c, "8")
        t.lin(15.5 + 7 * c, 17 + 7 * s, 15.5 + 8 * c, 17 + 8 * s, "4")
        t.p(15.5 + (14 + n) * c, 17 + (14 + n) * s, "e")


def ogon(t, n, d):
    k = "h" if "h" in t.pal else "2"
    for i in range(14 + n * 2):
        a = i / (13 + n * 2)
        t.p(12 - 9 * a, 26 - 8 * a * a + 3 * math.sin(a * 5), k)
        t.p(12 - 9 * a, 27 - 8 * a * a + 3 * math.sin(a * 5), "g" if a < 0.85 else "5")


def piora(t, n, d):
    """Dwa długie pióra przy koronie."""
    for z in (-1, 1):
        for i in range(12 + 3 * n):
            a = i / (11 + 3 * n)
            x, y = 15.5 + z * (3 + (10 + n) * a), 5 - 7 * math.sin(a * 2.4) + 7 * a * a
            t.p(x, y, "5" if i % 3 else "9")
            t.p(x, y + 1, "4")
        t.p(15.5 + z * (13 + n), 8, "e")


def poroze(t, n, d):
    for z in (-1, 1):
        m = lambda x: 15.5 + z * x  # noqa: E731
        t.lin(m(3), 5 + d, m(5 + n), 0 + d, "9")
        t.lin(m(4), 3 + d, m(7 + n), 3 + d, "9")
        t.lin(m(7 + n), 3 + d, m(8 + n), 0 + d, "8")
        if n > 1:
            t.lin(m(5), 4 + d, m(10 + n), 6 + d, "8")
            t.lin(m(10 + n), 6 + d, m(11 + n), 2 + d, "9")


def rogi(t, n, d):
    for z in (-1, 1):
        for i in range(5 + 2 * n):
            a = i / (4 + 2 * n)
            x, y = 15.5 + z * (4 + (3 + n) * math.sin(a * 2.2)), 6 + d - (5 + n) * a
            t.p(x, y, "9" if a > 0.7 else "7")
            t.p(x + z, y, "k" if a < 0.4 else "7")


def rog(t, n, d):
    t.lin(20, 6, 23 + n, 0, "9", 2)
    t.p(20, 7, "7")


def _czastki(t, n, k, ile, ziarno, ksztalt=0):
    r = random.Random(ziarno)
    for _ in range(ile * n):
        a, q = r.uniform(0, 2 * math.pi), r.uniform(11, 16)
        x, y = 15.5 + q * math.cos(a), 16 + q * math.sin(a) * 0.95
        t.p(x, y, k, True)
        if ksztalt:
            t.p(x + 1, y + (1 if ksztalt == 2 else 0), k, True)


def platki(t, n, d):
    _czastki(t, n, "e", 6, 4, 2)
    _czastki(t, n, "5", 3, 9, 1)


def iskry(t, n, d):
    _czastki(t, n, "e", 5, 7)


def sople(t, n, d):
    for i in range(3 + 2 * n):
        x = 3 + i * 26 / (2 + 2 * n)
        h = 4 + (i * 7) % 5 + n * 2
        t.pole([(x - 1.6, 31.5), (x, 31 - h), (x + 1.6, 31.5)], "9")
        t.lin(x, 31 - h, x, 31, "e")


def plomienie(t, n, d):
    for i in range(5 + 2 * n):
        x = 4 + i * 24 / (4 + 2 * n)
        h = 5 + (i * 5) % 7 + n * 2
        t.pole([(x - 2, 31.5), (x - 1, 28 - h / 2), (x + 0.5, 30 - h), (x + 1, 28 - h / 2), (x + 2, 31.5)], "5" if i % 2 else "e")


def macki(t, n, d):
    """Cienie wyrastające z ziemi."""
    for i in range(4 + 2 * n):
        x, z = 4 + i * 24 / (3 + 2 * n), (-1) ** i
        for y in range(10 + (i * 5) % 7 + 2 * n):
            t.p(x + z * 2 * math.sin(y * 0.55), 31 - y, "1" if y % 4 else "4")
            t.p(x + 1 + z * 2 * math.sin(y * 0.55), 31 - y, "k")


def duch(t, n, d):
    """Przyzwana bestia za plecami: widmowy wieloryb, potem jeleń."""
    a = t.pal["e"]
    j, c = mix(a, KONTUR, 0.35), mix(a, KONTUR, 0.6)
    t.pole([(1, 11 - n), (6, 4 - n), (16, 2 - n), (27, 4 - n), (31, 9 - n), (28, 15), (18, 17), (6, 16)], c)
    t.pole([(3, 11 - n), (8, 6 - n), (16, 4 - n), (26, 6 - n), (29, 9 - n), (24, 11), (10, 12)], j)
    t.p(6, 10, "w")
    t.p(25, 10, "w")
    for i in range(3 + n):
        t.p(5 + i * 5, 3 - n + i % 2, a)


def drzewo(t, n, d):
    """Złote drzewo ze światła."""
    a = t.pal["9"]
    t.lin(15.5, 30, 15.5, 8, mix(a, KONTUR, 0.4), 2)
    r = random.Random(3)
    for _ in range(80 * n):
        q, f = r.uniform(0, 15), r.uniform(math.pi, 2 * math.pi)
        t.p(15.5 + q * math.cos(f), 13 + q * 0.85 * math.sin(f), r.choice((a, mix(a, "#ffffff", 0.5), mix(a, KONTUR, 0.35))))


def ksiezyc(t, n, d):
    a = t.pal["e"]
    r = 11 + n
    for y in range(-r, r + 1):
        for x in range(-r, r + 1):
            if x * x + y * y <= r * r:
                t.p(15.5 + x, 12 + y, mix(a, KONTUR, 0.25 if (x + 3) ** 2 + (y + 3) ** 2 < (r - 2) ** 2 else 0.5))


def gwiazdy(t, n, d):
    r = random.Random(12)
    for i in range(5 * n):
        x, y = r.randint(1, 30), r.randint(0, 20)
        t.p(x, y, "w", True)
        if i % 2:
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                t.p(x + a, y + b, "e", True)


def kula3(t, n, d):
    """Ogień, lód i grom krążące wokół maga."""
    for (x, y), a in zip(((3, 15), (29, 18), (4, 24)), ("#ff7a2e", "#8fe0ff", "#ffe25a")):
        t.lin(x - 1, y, x + 1, y, a)
        t.lin(x, y - 1, x, y + 1, a)
        t.p(x, y, "w")


def kwiaty(t, n, d):
    for i, (x, y) in enumerate(((11, 4), (20, 5), (15, 3), (9, 7), (22, 8))[: 1 + 2 * n]):
        k = "e" if i % 2 else "5"
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            t.p(x + a, y + b + d, k)
        t.p(x, y + d, "9")


def plecak(t, n, d):
    t.pole([(5 - n, 14), (11, 12), (20, 12), (26 + n, 14), (27 + n, 27), (4 - n, 27)], "5")
    t.pole([(7, 13), (11, 9 - n), (20, 9 - n), (24, 13)], "4")
    for i, x in enumerate((7, 23, 10, 21)[: 1 + n]):
        t.lin(x, 8 - i % 2, x, 13, "e", 2)
        t.lin(x, 7 - i % 2, x + 1, 7 - i % 2, "9")


def welniana(t, n, d):
    t.pole([(7 - n, 15), (24 + n, 15), (26 + n, 20), (5 - n, 20)], "3")
    for x in range(5 - n, 27 + n, 2):
        t.p(x, 20 + x % 3, "2")
        t.p(x, 16, "2")


def lustro(t, n, d):
    for i, (x, y) in enumerate(((4, 9), (28, 11), (3, 21), (28, 23), (16, 1))[: 1 + 2 * n]):
        t.pole([(x - 2, y), (x, y - 4), (x + 2, y), (x, y + 4)], "e")
        t.lin(x - 1, y, x, y - 3, "w")


def bebny(t, n, d):
    """Krąg bębnów gromu."""
    for i in range(3 + 2 * n):
        a = math.radians(-180 + i * 180 / (2 + 2 * n))
        x, y = 15.5 + 13 * math.cos(a), 15 + 13 * math.sin(a)
        t.pole([(x - 2, y - 2), (x + 2, y - 2), (x + 2, y + 2), (x - 2, y + 2)], "5")
        t.p(x - 0.5, y - 0.5, "e")
    t.luk(15.5, 15, 11, "8", -180, 0)


def krew(t, n, d):
    _czastki(t, n, "5", 5, 21, 1)


RZECZY = {k: v for k, v in globals().items() if callable(v) and getattr(v, "__code__", None) is not None and v.__code__.co_varnames[:2] == ("t", "n") and not k.startswith("_")}

WYGLAD = {
    # legendarne
    "kael": "1#3d4a6b 2#7a2433 3#9aa7bd e#a8f0ff b:plyta g:helm t:strzepy p:miecz | g:kapturotwarty,helm t:strzepy.2 p:miecz.2 | 1#1d1f33 2#cfd8ee 3#dfe8f6 h#f2f4ff g:twarz,dlugie,polmaska t:ksiezyc,strzepy.3 p:rog.2,miecz.3",
    "ruo": "1#8a5a2c 2#b5332c 3#d9a53a h#8a5a34 s#f0c89a e#ffe27a b:lekki g:malpa t:ogon p:kij | b:plyta 1#a8442c g:malpa,obrecz t:ogon.2,strzepy p:kij.2 | 1#7a1f2c 2#e0482e 3#f2c14a e#9ff0c8 g:malpa,korona t:ogon.3,strzepy.3,piora.2 p:kij.3,iskry.2",
    "ishara": "1#3a2f45 2#8c1f30 3#a89a8c h#2a2233 s#f2d8c8 e#ff3048 b:plaszcz g:twarz,dlugie,chusta,trojrog p:pila | h#d8d2dc g:twarz,dlugie,szrama,trojrog t:peleryna p:pila.2 | 1#221a2e 2#c02038 h#f2eef6 g:twarz,bardzodlugie,swiecace,trojrog t:ksiezyc.2,strzepy.3 p:pila.3,krew.2",
    "dorn": "1#4a4038 2#6a3a24 3#8d8678 h#b04a28 s#e0b088 e#ff3c3c b:futro g:helmrogi p:plytamiecz | 1#3a3238 2#8c2424 b:plyta g:helmrogi t:strzepy.2 p:plytamiecz.2 | 1#1e1822 2#5a1020 3#57505e h#e8e0e8 g:ostra,kolce,szrama t:jedno.2,strzepy.2 p:rog.3,plytamiecz.3",
    "eldrin": "1#2e3a78 2#a8842c 3#d8b04a e#ffd23c b:szata g:kapeluszmaga p:kostur | 1#3a2468 t:peleryna p:kostur.2,kula3 | 1#1c1840 2#5c3aa0 3#f0c860 e#ff8a3c g:kapeluszmaga t:gwiazdy.3,peleryna.3 p:kostur.3,plomienie.0",
    "yselle": "1#2f6f86 2#d8e8e0 3#c8b070 h#dfeaf4 s#f4dcd0 e#7af0ec b:suknia g:twarz,dlugie p:dzwonki | 1#245a80 g:twarz,bardzodlugie,korona t:duch p:dzwonki.2 | 1#16305e 2#8ce0e0 3#e8d48a g:twarz,bardzodlugie,cierniekorony t:duch.3,peleryna.2 p:dzwonki.3,iskry.2",
    "aurelia": "1#d8d0c0 2#b8923c 3#f0c850 h#f2dc98 s#f8dcc4 e#fff0a0 b:suknia g:twarz,dlugie,welon p:dzwonki | t:aureola.2 g:twarz,bardzodlugie,welon p:dzwonki.2 | 1#f4ecd8 2#e8c060 g:twarz,bardzodlugie,opaskaoczy,cierniekorony t:drzewo.3,skrzydla.3 p:dzwonki.3",
    "orwen": "1#4a5a6a 2#8a6a3a 3#c8a050 h#d8dce4 s#e8c4a4 e#8ff0d8 b:szata g:twarz,zaczes,brodadluga p:ksiega | 1#35506a t:zegar g:kapturotwarty,twarz,brodadluga p:ksiega.2 | 1#203050 2#d0a84a 3#f0d070 h#f6f8ff e#a0fff0 g:twarz,bardzodlugie,brodadluga,swiecace t:zegar.3,peleryna.2 p:ksiega.3,iskry.2",
    # epickie
    "rhaen": "1#38506a 2#b0502c 3#90a4b8 s#ecc8a8 e#ffe060 b:plyta g:helmsmok p:wlocznia | 1#2c3f6a 2#d07030 t:strzepy.2 p:wlocznia.2 | 1#252a58 2#8a3cb0 3#b8c8e8 e#8fd8ff t:smocze.2 p:wlocznia.3,iskry.2",
    "hyoran": "1#5a6c88 2#d8e0ea 3#b89a5c h#e8f0f8 s#f2dccc e#a0ecff b:szata g:twarz,dlugie,cienslomki,slomkowy p:katana | 1#8aa4c4 g:twarz,bardzodlugie,slomkowy t:strzepy p:katana.2,iskry | 1#d4e4f4 2#6aa8d8 3#cfeeff g:ostra,bardzodlugie,korona t:sople.3,strzepy.3 p:katana.3,iskry.3",
    "seren": "1#8c2440 2#e8c8cc 3#d0a860 h#d0503c s#f8dccc e#ff8ab0 b:suknia g:twarz,dlugie p:rapier | 1#a82848 b:plyta g:twarz,bardzodlugie t:peleryna p:rapier.2,platki | 1#5c1230 2#e0405c 3#f0cc80 g:ostra,bardzodlugie,cierniekorony t:skrzydla.2 p:rapier.3,platki.3",
    "bram": "1#7a3c24 2#d08a30 3#8c8478 h#c8582c s#d89c70 e#ff9a30 b:mnich g:twarz,zaczes,broda p:piesci | g:twarz,zaczes,broda,opaska p:piesci.2 | 1#4c1c18 2#f0a030 h#ffe0a0 s#d06848 e#ffe060 g:ostra,kolce,broda,swiecace t:plomienie.3 p:piesci.3,iskry.2",
    "zephra": "1#3c7a5c 2#d8c890 3#a87c48 h#e8dc90 s#f8e0c8 e#a8ffd0 b:lekki g:twarz,uszyelfa,dlugie p:kostur | 1#2f8a78 b:suknia g:twarz,uszyelfa,bardzodlugie t:peleryna p:kostur.2 | 1#dcf4e8 2#48b898 3#e0c870 h#f4f8e0 g:twarz,uszyelfa,bardzodlugie,cierniekorony t:skrzydla.3 p:kostur.3,platki",
    "corvin": "1#2e2c3a 2#54485c 3#a8a098 e#e8f060 b:plaszcz g:dziob,trojrog p:katana | 1#25283c t:strzepy.2 p:katana.2,lustro | 1#16141f 2#6c58a8 3#d0c8d8 e#c8a0ff g:dziob,trojrog t:ostrza.3,strzepy.3 p:katana.3",
    "gideon": "1#4a5a80 2#c8a040 3#b8c0cc e#ffe890 b:plyta g:helmpioro p:buzdygan,tarcza | 1#8c2c34 2#e0b848 3#d0cbbb t:peleryna p:buzdygan.2,tarcza.2 | 1#e8d8a0 2#f0c040 3#f4e4b0 e#fff8d0 t:aureola.3,peleryna.3 p:buzdygan.3,tarcza.3",
    "azrel": "1#3c3438 2#7c2028 3#b8ac9c h#4a4048 e#ff5a3c b:plaszcz g:kaptur p:sztylety | g:kaptur,maska t:strzepy.2 p:sztylety.2 | 1#4a3c34 2#a02824 h#6a5a50 e#ffb040 b:futro g:maska t:poroze.3,strzepy.3 p:sztylety.3,krew",
    # rzadkie
    "finn": "1#4c6a44 2#5a4630 3#a88c5c h#a0602c s#f2cca8 e#ffe25a b:lekki g:twarz,krotkie p:sztylety | 1#33503c g:kapturotwarty,twarz p:sztylety.2 t:peleryna | 1#1e2c30 2#3c5a50 3#e0b850 g:kaptur,korona t:strzepy.3 p:sztylety.3,iskry",
    "greta": "1#7c4428 2#5a5c68 3#b09060 h#d8742c s#f0c09c e#ffa040 b:krepy g:krasnolud p:mlot | 1#8c3820 g:krasnolud,gogle p:mlot.2 | 1#4a2420 2#e07028 3#e8b860 h#ffb050 e#fff0a0 g:krasnolud,gogle t:plomienie.2 p:mlot.3,iskry.2",
    "lirael": "1#4c6c98 2#dce4ec 3#b0b8c8 h#dce4f0 s#f6e0d0 e#b8f4ff b:lekki g:twarz,uszyelfa,dlugie p:luk | 1#3a5488 g:twarz,uszyelfa,kok t:peleryna p:luk.2 | 1#242f6a 2#a8d0f8 3#e8e0b8 g:twarz,uszyelfa,bardzodlugie,cierniekorony t:gwiazdy.3,peleryna.2 p:luk.3",
    "mila": "1#6c8c50 2#c8483c 3#d8c8a0 h#9c6c40 s#f8d8c0 e#c0ff8a b:szata g:twarz,warkocze,grzyb p:kostur | 1#4c7c48 2#d86040 p:kostur.2,platki | 1#2f5c40 2#e8a0a8 3#b89468 h#e0c090 g:twarz,bardzodlugie,uszyelfa t:poroze.3,peleryna p:kwiaty.2,kostur.3,platki.2",
    "oswin": "1#7a4a78 2#d8b048 3#b07a48 h#c89848 s#f4d0b0 e#a0e4ff b:lekki g:twarz,dlugie,kapelusik p:lutnia | 1#5a3c80 t:peleryna p:lutnia.2 | 1#2c2c50 2#6cb0c8 3#d0d8e0 h#eef4fa s#c8d8e0 g:twarz,bardzodlugie,swiecace,kapelusik t:strzepy.3 p:lutnia.3,iskry.2",
    "ragna": "1#8a90a0 2#4c3830 3#a8a8b0 h#e8e0d0 s#f0c8b0 e#a8e8ff b:futro g:twarz,warkocze,wilk p:topory | 1#6c7488 2#782c2c t:strzepy p:topory.2 | 1#dfe6f0 2#4a5a80 3#c8d8ec e#ff4a50 g:ostra,warkocze,szrama,wilk t:ksiezyc,strzepy.3 p:topory.3",
    "pik": "1#7a5c38 2#4a3c30 3#c0964c s#7cae54 e#ffa030 b:krepy g:goblin p:bomba | 2#6a4428 t:plecak p:bomba.2 | 1#5a2c28 2#9c3c24 3#e0b050 s#94c85c e#ffe860 t:plecak.3,plomienie p:bomba.3,iskry.2",
    "sable": "1#2c2840 2#a82c44 3#6c6884 h#241f33 e#b890ff b:lekki g:kaptur,porcelana p:sztylety | 1#201c38 g:porcelana,dlugie t:macki p:sztylety.2 | 1#12101f 2#7c5cc8 3#9c90c0 h#2c2448 g:porcelana,bardzodlugie,cierniekorony t:ksiezyc.2,macki.3 p:sztylety.3,iskry",
}  # fmt: skip


def _czytaj(pid: str, forma: int) -> dict:
    o: dict = {"pal": {}, "b": "lekki", "g": [], "t": [], "p": []}
    for nr, cz in enumerate(WYGLAD[pid].split("|")[: forma + 1]):
        for x in cz.split():
            if x[1] == "#":
                o["pal"][x[0]] = x[1:]
            elif x[0] == "b":
                o["b"] = x[2:]
            elif x[1] == ":":
                o[x[0]] = x[2:].split(",")
            elif x[1] == "+":
                o[x[0]].append(x[2:])
            else:
                o[x[0]].remove(x[2:])
    return o


def paleta(k: dict) -> dict:
    """Z trzech barw robi po trzy odcienie (ciemny, środkowy, jasny)."""
    p = {"k": KONTUR, "w": "#f6f4ff", "e": k.get("e", "#ffffff"), "m": "#9c4a48"}
    for baza, (a, b, c) in zip("123", ("123", "456", "789")):
        v = k.get(baza, "#808080")
        p[a], p[b], p[c] = mix(v, KONTUR, 0.48), v, mix(v, "#fff4e0", 0.38)
    p["s"] = k.get("s", "#f2d0b0")
    p["q"] = mix(p["s"], "#5a2434", 0.32)
    p["h"] = k.get("h", "#4a3a30")
    p["g"] = mix(p["h"], KONTUR, 0.42)
    return p


def rysuj(pid: str, forma: int = 0) -> list:
    """Sylwetka bez poświaty: 32 wiersze po 32 kolory albo None."""
    o = _czytaj(pid, forma)
    pal = paleta(o["pal"])
    krepy = o["b"] == "krepy"
    d = 5 if krepy else 0

    def warstwa(rzeczy: list) -> list:
        x = Plotno(pal)
        for r in rzeczy:
            n, _, w = r.partition(".")
            if w != "0":
                RZECZY[n](x, int(w or 1), d)
        return x.g

    tyl, przod = warstwa(o["t"]), warstwa(o["p"])
    c = Plotno(pal)
    c.pol(*CIALA[o["b"]])
    for g in o["g"]:
        c.pol(*GLOWY[g], d if g in ("gogle", "opaska", "korona", "swiecace") else 0)
    for y in range(28, 32):  # nogi w cieniu
        c.g[y] = [k and mix(k, KONTUR, 0.12 * (y - 27)) for k in c.g[y]] if y < 32 else c.g[y]

    def obrys(g: list) -> set:
        return {(y, x) for y in range(BOK) for x in range(BOK) if not g[y][x] and any(0 <= y + a < BOK and 0 <= x + b < BOK and g[y + a][x + b] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}

    out = [[k and mix(k, KONTUR, 0.14) for k in w] for w in tyl]
    for g in (c.g, przod):  # każda warstwa ma własny kontur, więc broń odcina się od ciała
        for y, x in obrys(g):
            out[y][x] = KONTUR
        out = [[a or b for a, b in zip(w, v)] for w, v in zip(g, out)]
    for y, x in obrys(tyl):
        out[y][x] = out[y][x] or KONTUR
    return out


def glowa(pid: str) -> int:
    """Od którego wiersza zaczyna się portret 16×16."""
    return 6 if " b:krepy" in WYGLAD[pid] else 1
