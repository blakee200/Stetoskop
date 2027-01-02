"""Obrazki do okna i paska: sylwetki bohaterów 32×32 (sylwetki.py) z poświatą, portrety 16×16 i zamiana siatek kolorów na PNG. Bez okien i bez Qt."""

from __future__ import annotations

import base64
import struct
import zlib

try:
    from . import sylwetki
    from .demony import siatka_demona, tlo
    from .postacie import POSTACIE
except ImportError:  # testy wczytują ten plik bez pakietu
    import sylwetki
    from demony import siatka_demona, tlo
    from postacie import POSTACIE

KONTUR = sylwetki.KONTUR
ZLOTO = "#ffd23f"
KOLOR_ZYWIOLU = {"ogien": "#ff7a2e", "mroz": "#7fdcff", "grom": "#ffe34d", "wicher": "#7fe8b4", "blask": "#fff0a8", "mrok": "#a46cff"}
_siatki: dict = {}


def siatka(pid: str, forma: int = 0, zlota: bool = False) -> list:
    """Bohater jako 32 wiersze po 32 kolory (#rrggbb albo None). Trzecia forma ma poświatę żywiołu, a pełne przebudzenie złotą."""
    k = (pid, forma, zlota)
    if k not in _siatki:
        pid = pid if pid in POSTACIE else next(iter(POSTACIE))
        t = sylwetki.rysuj(pid, min(2, forma))
        if zlota or forma >= 2:
            g = ZLOTO if zlota else KOLOR_ZYWIOLU[POSTACIE[pid]["zy"]]
            n = len(t)
            obok = lambda y, i: sum(bool(0 <= y + a < n and 0 <= i + b < n and t[y + a][i + b]) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))  # noqa: E731
            t = [[x or (g if 1 <= obok(y, i) <= 2 else None) for i, x in enumerate(w)] for y, w in enumerate(t)]  # więcej sąsiadów to dziura w postrzępionym płaszczu
        _siatki[k] = t
    return _siatki[k]


def portret(pid: str, forma: int = 0, zlota: bool = False) -> list:
    """Głowa i ramiona, 16×16: do małych obrazków, na których cała sylwetka byłaby nieczytelna."""
    y = sylwetki.glowa(pid if pid in POSTACIE else next(iter(POSTACIE)))
    return [w[8:24] for w in siatka(pid, forma, zlota)[y : y + 16]]


def cien_figurki(t: list, kolor: str) -> list:
    """Sama sylwetka: postać, której jeszcze nie ma."""
    return [[kolor if x else None for x in w] for w in t]


WIELORYB = """
................................
................................
..c.c...........................
.c...c..........................
...c...................bb....bb.
...c...................bbb..bbb.
....................c...bbbbbb..
......bbbbbbbbb..........bbbb...
....bbbbbbbbbbbbbb.......bbb....
...bbcbbbbbbcbbbbbbb....bbbb....
..bbbbbbbbbbbbbbcbbbbbbbbbb.....
..bbbbbbbbcbbbbbbbbbbbbbbb......
.bbwkbbbbbbbbbbbbbbcbbbbb.......
.bbkkbbbbbbbbbbbbbbbbbbb........
.bbbbbbbbbaabbbbbbbbbb..........
.aabbbbbbbbaabbbbbbb............
..aaaaabbbbbaaabbaa.............
..a.a.aaaaaaabaaaa..............
....a.a.a.aaabb.................
.............bbb................
..............bb................
................................"""


def bestia(zy: str) -> list:
    """Przyzwana bestia: widmowy wieloryb w barwie żywiołu, 32×32, patrzy w prawo jak bohaterowie."""
    pal = {"b": KOLOR_ZYWIOLU[zy], "a": "#eaf6ff", "c": "#ffffff", "w": "#ffffff", "k": KONTUR}
    w = [[pal.get(z) for z in x[::-1]] for x in WIELORYB.strip("\n").split("\n")]
    return [[None] * 32 for _ in range(5)] + w + [[None] * 32 for _ in range(27 - len(w))]


def png(t: list) -> bytes:
    """PNG 1:1; powiększa go dopiero okno, bez wygładzania."""
    dane = b"".join(b"\0" + b"".join(bytes.fromhex(k[1:]) + b"\xff" if k else b"\0\0\0\0" for k in w) for w in t)

    def blok(n: bytes, d: bytes) -> bytes:
        return struct.pack(">I", len(d)) + n + d + struct.pack(">I", zlib.crc32(n + d))

    return b"\x89PNG\r\n\x1a\n" + blok(b"IHDR", struct.pack(">IIBBBBB", len(t[0]), len(t), 8, 6, 0, 0, 0)) + blok(b"IDAT", zlib.compress(dane, 9)) + blok(b"IEND", b"")


RODZAJE = {
    "postac": siatka, "portret": portret, "demon": siatka_demona, "tlo": tlo, "bestia": bestia,
    "cien": lambda pid, kolor, forma=0: cien_figurki(sylwetki.rysuj(pid, forma), kolor), "cien_portretu": lambda pid, kolor: cien_figurki(portret(pid), kolor), "cien_demona": lambda rys, kolor: cien_figurki(siatka_demona(rys), kolor),
}  # fmt: skip
_pamiec: dict = {}


def adres(rodzaj: str, *a) -> str:
    """Adres data: do <img>; rodzaje i ich argumenty są w RODZAJE."""
    k = (rodzaj, *a)
    if k not in _pamiec:
        _pamiec[k] = "data:image/png;base64," + base64.b64encode(png(RODZAJE[rodzaj](*a))).decode()
    return _pamiec[k]
