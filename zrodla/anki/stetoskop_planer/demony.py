"""Rysunki świata gry: demony 16×16, bossowie, Iskra i tła krain. Własne, robione w locie, bez okien i bez zasad gry.

Wzory są połówkami, bo prawa strona to lustrzane odbicie lewej, a ciemny kontur dokłada `obrysuj`.
Rysunek demona nazywa się „wzór.barwa”, np. „wilk.szar”; boss ma własną paletę, a po kropce może mieć jej odmianę: „2”, „3” (kolejne formy), „noc”, „zlo”.
"""

from __future__ import annotations

import colorsys
import random

KONTUR = "#1c1430"
BARWY = {  # a kolor, b cień, c jaśniejszy
    "ziel": ("#5fbf5a", "#35804a", "#c0f090"), "nieb": ("#4fa8ec", "#2b66b8", "#b8ecff"), "szar": ("#8d8aa8", "#5a5678", "#c9c6de"), "fiol": ("#9a62d8", "#643a9c", "#d9b4ff"), "braz": ("#a8703f", "#6e4428", "#d8a468"),
    "czer": ("#e0455a", "#96233f", "#ff9f8c"), "roz": ("#f078b4", "#b04484", "#ffc8e4"), "zolt": ("#f2b632", "#b5741e", "#fff09a"), "biel": ("#dceaf8", "#8fa6cc", "#ffffff"), "poma": ("#f0702c", "#8c2c20", "#ffd24a"), "czar": ("#4b4266", "#2c2542", "#857aa8"),
}  # fmt: skip
STALE = {"k": KONTUR, "w": "#ffffff", "r": "#ff4d4d", "z": "#ffd84a", "s": "#ffe0c8"}

MALE = {k: v.split() for k, v in {
"szlam": """
....... ....... ....... ....... .....cc ...caaa ..caaaa .caaaaa .aawwaa aaawkaa aaaaaaa aaaaakk baaaaaa .bbbbbb""",
"ognik": """
....... ......a .....aa a....aa aa..aac .aa.aac .aaaacc .aaaccc aaaccww aaackww aaacwww .aaccww ..aaacc ....aaa""",
"wilk": """
a...... aa..... aba.... abaa... aaaaaaa aaaaaaa baazzaa bbaazka .baaacc ..baccc ..baack ...bwkw ....bcc .....bb""",
"nietoperz": """
....... a...... aa..... aaa..a. aaaa.aa aaaaaaa babaaaa b.baazk ..b.aaa ....aaw .....aa ......b ....... .......""",
"duch": """
....... ....aaa ..aaaaa ..aaccc .aaaccc .aackkc .aackzc .aaaccc aaaaack a.aaaac ..aaaaa ..aaaab ..a.aab ....a.b""",
"golem": """
....... ...aaaa ...acca ...azka ...aaaa aacbaaa acaabaa aaabacz aba.acz aa.aaaa ab.abaa bb.aa.. ...aa.. ..bbb..""",
"grzyb": """
....... ....aaa ..aaaaw .aawaaa .awwaaa aaaaaaa aaaaaww bbbbbbb ...ssss ...skss ...ssss ...sssr ...ssss ....sss""",
"pajak": """
....... a...a.. a..a... .a.a.aa .aaaaaa a..aaaa .aaaacc .b.azaz ...aaaa .aaaazk a..aaaa a.a.aww .a...bb .a.....""",
"oko": """
....... b...... bb..aaa .b.aaww ..aawww .aawwww .awwwcc .awwcck .awwcck .awwwcc ..awwww ..aaaww .b..aaa b..b..b""",
"osmiornica": """
....... ...aaaa ..aacaa .aacaaa .aaaaaa .aawwaa .aawkaa .aaaaaa ..aaabb .aaaaaa aa.a.aa a.aa.a. c.a..aa ..cc..c""",
"rycerz": """
.....rr ...r.aa ....aac ...aaaa ...akkk ...akzk ...aaaa .cc.aaa caabaac aabbaac aa.baaa zz.aaaa ...aa.. ..bbb..""",
"czaszka": """
..r.... ..rr..r .rrr.rr .rzaaaa rzaaaaa rzakkka rrakzka .rakkka ..aaaak ..baaaa ...akak ...akak ...bbbb .......""",
"ptak": """
....... a....aa aa..aaa aaa.azk baaaazz .baaaaz .bbaaac ..bbaac ...baac ....aac ....aaa ....z.. ...zz.. .......""",
"krysztal": """
......c .....cc ....cca ....caa .a..caa .aa.caa .ca.cak .ca.caz caa.caa caabcaa cabbcab .abbaab ..bbbbb ...bbbb""",
"diablik": """
b...... bb..aaa .bbaaaa ..aaaaa ..azzaa ..azkaa a.aaaaa aa.aaww baa.aaa bbaaaaa b.aaaca ...aaaa ...aa.. ..bb...""",
"ksiega": """
....... ....... aaaaaa. acccccb awwwwwb awwwwwb awzzwwb awzkwwb awwwwwb awkwkwb awwkwkb aaaaaab .bbbbbb .......""",
"lustro": """
...zzzz ..zzzzz ..zcccc .zzccaa .zccaaa .zcakaa .zcakaa .zcaaaa .zcaaak .zzcaaa ..zzaaa ..zzzzz ....zzz ..zzzzz""",
"roslina": """
..aaa.. .arrraa .arwrrr aarrwrw aarrrrr aarrwrw .arwrrr ..aaaaa ....bbb b....bb bb...bb .bbb.bb ..bbbbb ....bbb""",
"szkielet": """
....... ...aaaa ...aaaa ...akka ...akzk ...aaaa ....aka .a...aa aa.aaaa a....aa a..aaaa w....aa ...aa.. ..aaa..""",
"iskra": """
....... ......a .....aa ..a.aac ...aacc ..aaccc ..acccw ..ackww ..ackww ..acwww ..aacww ...aacc ....aaa ......a""",
"nihael": """
....... ...cccc ..ccccc ..cssss ..cskss ..cssss ...cccc ....ccc ..aaacc .aaaaac .aabaaz .sabaaz ...baaa ...aaaa ...aaaa ..bbbbb""",
}.items()}  # fmt: skip

WIELKIE = {k: (dict(zip("abcde", p.split())), v.split()) for k, (p, v) in {
"dab": ("#5c8a3c #3b5f30 #c9965a #8a5a34 #5a3a26", """
..a...a..a. .aa.a.aa.aa aaaaaaaaaaa abaaaabaaaa aaaaaaaaaba .aabaaaaaaa ..aaaabaaaa ...aaaaaaab ....bdddddd .....ddcddd d....drrddd dd...drzdde
.dd..dddddd ..ddddddkkk ....ddckzkz .....ddkkkk ....dddddcd ....ddedddd ...dddedded ..ddd.dd.dd .dde.dd..dd ee..ee...ee"""),
"roj": ("#7bb33c #4a7a2e #d4f0c8 #b0602c #6e3820", """
....z...... .....z..zzz ......zzzrz ......aaaaa .....aarraa .....arrkaa .....aaaaaa ......aakka ccc....abba cwccc.aaaaa .cwwccaabza
..cwwcaaazz ...cccbaaza .aa..bbaaaa a..aaabbddd a....bddddd .....eeeeee ..a.edddddd .a.aeeeeeee .a...eddddd .......eeee .........ee"""),
"lewiatan": ("#2f9fc4 #1d5f94 #b4f2e8 #f27a6a #1a3c70", """
.d.......d. .dd.....ddd ..ddd..aaaa ...dddaaaca ..dddaaacca ...daawwaaa ....aawzaaa ....aaaaaaa .....aaacca .....akkkkk ......wkwkk
......akkkk .......wawa ......bbccc d....bbaacc dd..bbaaccc .ddbbaaabbb ..bbaaacccc .cbaaab.bbb ccaaabb..cc .ccaaabbbbb ...cccbbbbb"""),
"smok": ("#5a55b8 #332c78 #c8c0f0 #ffd84a #fff6c0", """
a......d... aa.....dd.. aaa.....da. aaaa....aaa aabaa..aaaa abbba.aakka abbbbaaazzk abbbbaaaaab abb.bb.aaab ab..bb.aaak ab...b.akwk
a......arrr .......awrw .....aabccc ...aaabcccc ..aaaabcccc ..aab.bcccc ..aab.abccc ..dd.aabccc ....aaabbcc ....aaa.bbb ...ddd....."""),
"wiedzma": ("#7a3c9c #4c2468 #c88ae0 #3c9a5c #f0509c", """
.........aa ........aaa .......aaaa .......aaab ......aaaab ......zzzzz ..aaaaaaaaa aaaaaaaaaaa .bb.dd.ssss ....ddsssss ....ddskrss
....ddsssss ...dddsssrr ...dd..ssss ..e.aaaaaza .ezeaaaaaaa ..eaaabaaaa ..saabbaaab ....abaaaab ....baaaaab ...baaaaaab ..bbbbbbbbb"""),
"wampir": ("#2e2644 #1c1430 #e6dcf0 #54487c #a81c38", """
........... .....ddddd. ....ddddddd ....ddddddd ....dcccddd bb..dkkcccd bbb.dcrkccc .bbbbcccccc ..bbbbcckkk ..bbbbbcwkk ..bbebbwwzw
.bbeebbawww .bbeebaaawz .bbeebaaaaw bbbeebaaaaa bbeeebaaaaa bbeeebbaaab bbeeeebaab. bbeeeebaab. bbeeeeebaab bbbeeee.aab b.bbee.ddd."""),
"krolowa": ("#8cc8f0 #5088c8 #e4f8ff #b8c4f0 #3c5ca0", """
....c....c. ....c.c..cc ....cccc.cz ....ccccccc ....ddsssss ...dddsssss ...ddsskbss ...ddssssss ...dd.sssbb ..ddd..ssss ..dd.aacccw
..d.aaacccw c...aaaacza cc.ssaaaaaa .csss.aaaaa ..c..aaacaa ....aaaacaa ....aaacaab ...aaaacaab ..aaaacaaab .aaaaacaabb ccccccccccc"""),
"ksiaze": ("#4858b0 #2c3478 #c0e8ff #e86ab0 #8c3c80", """
..c......zz .cwc...zzzz ..c....zdzz ......eeeee .....ewwwbb .....ewwwww .....ewkkww .....ewwdww .....ewwwww ......wwkkw c......wwww
wc...zzbbbb c..zzaabbzb ...aaaabbbb ..aaabaabzb ..aab.aabbb .ssa..aabzb .s....aabbb c....aaabbb wc...aaaabb cwc..aa.abb .c...ee.eee"""),
"lisz": ("#3c6c64 #234440 #7cf0b4 #e8e0c8 #a89c84", """
....z..z..z ....zz.zz.z ....zzzzzcz ....ddddddd ...dddddddd ...ddkkkddd ...ddkckddd ...ddkkkddk ....ddddddd .....dkdkdk ..aa.ddkdkd
.aaaa.eeeee aaabaaaazza aabbaaaazcz aab.aaabazz dd..aaabaaa d.d.aaabaab ....aabaaab ...aaabaaab ...aabaaabb ..aaabaabab ..a.aa.aa.a"""),
"diabel": ("#d8324a #5c1440 #ff8a5c #e8d8b0 #ffb02e", """
......d........ .....dd........ .....dd........ b....ddd....... bb....ddd..z..z bb....dddd.zz.z bbb....dddzzzzz bbbb....daaaaaa bbbbb...aaaaaaa brbbbb..aazzaaa
brrbbbb.aazkzaa brrrbbbbaaaaaab brrrrbbb.aaaaaa brrrrrbb.aakkkk brrbrrrbb.awkwk brrbrrrbbaaaaaa brb.brrbaaaaacc brb.bbraaabaacc bb..b.aaabaaaac b...b.aa.baaacc
b....aaa.baaaaa .....aa..bbbbbb ....ddd..bbbebb .....d..bbbbeeb ........bbbbbbb .......bbbb.bbb .......bbb..bbb ......bbbb..bbb ..e...bbb....bb .ee..dddd...ddd eeee.ee.eee.eee"""),
}.items()}  # fmt: skip
assert all(len({len(x) for x in w}) == 1 for w in MALE.values()) and all(len({len(x) for x in w}) == 1 for _, w in WIELKIE.values())
SPECJALNE = {"iskra": ("#ff8a2e", "#d84a2e", "#ffe07a"), "nihael": ("#5a4c8c", "#3a2f64", "#c8c4d8")}

# odmiany bossów: (obrót barwy, nasycenie razy, jasność razy, kolor poświaty)
ODMIANY = {"2": (0.0, 1.25, 1.06, "#ffd84a"), "3": (0.5, 0.55, 1.35, "#ffffff"), "noc": (0.0, 0.55, 0.5, "#a06aff"), "zlo": (0.46, 1.2, 1.25, "#ff6a3d")}


def _przekrec(k: str, o: tuple) -> str:
    h, s, v = colorsys.rgb_to_hsv(*(int(k[i : i + 2], 16) / 255 for i in (1, 3, 5)))
    return "#" + "".join(f"{round(255 * x):02x}" for x in colorsys.hsv_to_rgb((h + o[0]) % 1, min(1, s * o[1]), min(1, v * o[2])))


def obrysuj(g: list, kolor: str = KONTUR) -> list:
    """Powiększa rysunek o piksel z każdej strony i obwodzi go."""
    w = len(g[0])
    g = [[None] * (w + 2), *([None, *x, None] for x in g), [None] * (w + 2)]
    return [[p or (kolor if any(0 <= y + b < len(g) and 0 <= x + a < w + 2 and g[y + b][x + a] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) else None) for x, p in enumerate(r)] for y, r in enumerate(g)]


def siatka_demona(rys: str) -> list:
    """Kwadrat z kolorami. Nieznana nazwa (np. z zapisu innej wersji) daje cień, żeby gra nigdy się na tym nie zatrzymała."""
    n, _, odm = rys.partition(".")
    if n in WIELKIE:
        pal, w = WIELKIE[n]
        o = ODMIANY.get(odm)
        pal = {**STALE, **({k: _przekrec(v, o) for k, v in pal.items()} if o else pal)}
        poswiata = o[3] if o else ""
    else:
        w, poswiata = MALE.get(n, MALE["duch"]), ""
        pal = {**STALE, **dict(zip("abc", SPECJALNE.get(n) or BARWY.get(odm, BARWY["czar"])))}
    g = obrysuj([[pal.get(z) for z in x + x[::-1]] for x in w])
    if poswiata:
        g = obrysuj(g, poswiata)
    bok = max(len(g), len(g[0]))  # do kwadratu, z nogami na dole
    lewo = (bok - len(g[0])) // 2
    return [[None] * bok for _ in range(bok - len(g))] + [[None] * lewo + r + [None] * (bok - len(g[0]) - lewo) for r in g]


# ---------------------------------------------------------------- tła krain


SZER, WYS, GRUNT = 120, 72, 54  # od wiersza GRUNT zaczyna się ziemia, na której stoją postacie
NIEBA = [  # (niebo od góry, światło na niebie, dalej, bliżej, ziemia, jej cień)
    ("#1d3a4c #2a5a5c #44806a #7cae7c", "#e8f6c0", "#2c5a50", "#1c3e3c", "#3f6b3c", "#2c4f34"),
    ("#26302c #3a4a34 #5c6c3c #8c9450", "#d8e878", "#3c4c34", "#262f28", "#4e5a30", "#39431f"),
    ("#0e2450 #14386c #1c5488 #2c78a0", "#a8ecf4", "#184470", "#0f2c54", "#2a6484", "#1c4a6a"),
    ("#1e1c40 #2f2c5c #4c4880 #7a74a4", "#ffe98a", "#3a3868", "#242248", "#5a5678", "#403c5c"),
    ("#301c4c #54306c #8c4884 #c870a0", "#ffd0e0", "#54346c", "#341f4c", "#4a7048", "#335438"),
    ("#200c20 #3c1028 #641c34 #943044", "#ff6a5a", "#38142c", "#200c1e", "#4c3040", "#34202e"),
    ("#1c3468 #30588c #5c8cb8 #a0cce4", "#f0fcff", "#6c9cc8", "#4474a8", "#dcecf8", "#a8c8e4"),
    ("#141434 #24205a #443488 #6c50b0", "#d0f0ff", "#3a3480", "#221f54", "#4c4894", "#34306c"),
    ("#0c1c20 #143034 #1e4c48 #307060", "#90f0b8", "#183c3c", "#0e2426", "#3c4c44", "#28352f"),
    ("#14060e #300a14 #64141c #b43420", "#ffb040", "#3a0e18", "#1c0810", "#4c2024", "#32141a"),
    ("#05060f #0a0d20 #10142e #181c40", "#8088b8", "#14183a", "#0c0f26", "#20244c", "#171a3a"),  # 10: zgaszony Wielki Płomień (prolog)
    ("#101a44 #24306c #5c4a84 #c87c60", "#fff0b0", "#34346c", "#22224c", "#4c4470", "#383254"),  # 11: rozpalony (epilog)
]  # fmt: skip


def tlo(o: int) -> list:
    """Krajobraz krainy o, SZER na WYS."""
    niebo, sw, dal, blisko, ziemia, cien = NIEBA[o]
    niebo, r = niebo.split(), random.Random(o + 7)
    pas = GRUNT / len(niebo)
    g = []
    for y in range(WYS):  # pasy nieba przechodzą w siebie szachownicą
        i = min(len(niebo) - 1, int(y / pas))
        blisko_granicy = (i + 1) * pas - y <= 2 and i + 1 < len(niebo)
        g.append([niebo[i + 1] if blisko_granicy and (x + y) % 2 else niebo[i] for x in range(SZER)])

    def p(x: int, y: int, k: str) -> None:
        if 0 <= x < SZER and 0 <= y < WYS:
            g[y][x] = k

    def prost(x0: int, y0: int, x1: int, y1: int, k: str) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                p(x, y, k)

    def kolo(cx: int, cy: int, q: float, k: str) -> None:
        for y in range(int(cy - q), int(cy + q) + 1):
            for x in range(int(cx - q), int(cx + q) + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= q * q:
                    p(x, y, k)

    def szczyt(x: int, gora: int, nach: float, k: str, dol: int = GRUNT, snieg: str = "") -> None:
        for y in range(gora, dol):
            s = int((y - gora) * nach) + (r.random() < 0.3)
            prost(x - s, y, x + s, y, snieg if snieg and y - gora < 5 + (x + y) % 2 else k)

    def drzewo(x: int, gora: int, k: str) -> None:
        prost(x - 1, gora, x + 1, GRUNT, k)
        for _ in range(9):
            kolo(x + r.randint(-7, 7), gora + r.randint(-4, 8), r.randint(3, 5), k)

    def baszta(x: int, szer: int, gora: int, k: str, okno: str = "", dach: bool = True) -> None:
        prost(x, gora, x + szer, GRUNT, k)
        if dach:
            for i in range(szer // 2 + 3):
                prost(x - 1 + i, gora - 1 - i * 2, x + szer + 1 - i, gora - i * 2, k)
        else:
            for i in range(x, x + szer + 1, 3):
                prost(i, gora - 2, i + 1, gora, k)
        if okno:
            for y in range(gora + 4, GRUNT - 4, 8):
                prost(x + szer // 2, y, x + szer // 2 + 1, y + 2, okno)

    gwiazdy = lambda n, k: [p(r.randrange(SZER), r.randrange(GRUNT - 18), k) for _ in range(n)]  # noqa: E731
    if o == 0:
        kolo(88, 15, 8, sw)
        for x in range(4, 120, 13):
            drzewo(x, r.randint(20, 28), dal)
        for x in (2, 30, 66, 112):
            drzewo(x, r.randint(10, 18), blisko)
        for _ in range(14):
            p(r.randrange(SZER), r.randint(30, 52), sw)
    elif o == 1:
        kolo(30, 14, 7, sw)
        kolo(33, 12, 6, niebo[0])
        for x in range(0, 124, 17):
            kolo(x, GRUNT + 4, r.randint(9, 15), dal)
        for x in (12, 58, 104):  # uschnięte drzewa
            prost(x, 22, x + 2, GRUNT, blisko)
            for i in range(9):
                p(x - i, 30 - i // 2, blisko), p(x - i, 31 - i // 2, blisko), p(x + 2 + i, 27 - i, blisko), p(x + 3 + i, 27 - i, blisko)
        for x in range(2, SZER, 4):
            prost(x, GRUNT - r.randint(2, 9), x, GRUNT, blisko)
    elif o == 2:
        for x in (20, 52, 84):  # smugi światła z powierzchni
            for y in range(0, GRUNT):
                for i in range(7):
                    if (x + i + y) % 2:
                        p(x + i - y // 3, y, niebo[3])
        for x in range(0, 120, 12):
            baszta(x, r.randint(7, 10), r.randint(26, 40), dal, sw)
        baszta(54, 12, 20, blisko, "#ffe08a")
        baszta(36, 9, 34, blisko, "#ffe08a"), baszta(76, 9, 32, blisko, "#ffe08a")
        for _ in range(26):
            p(r.randrange(SZER), r.randrange(GRUNT), sw)
    elif o == 3:
        for x in range(0, 130, 18):
            szczyt(x, r.randint(14, 28), 0.75, dal, snieg="#a8a4d0")
        for x in (10, 62, 110):
            szczyt(x, r.randint(26, 34), 0.95, blisko)
        x = 84
        for y in range(0, 32):  # błyskawica
            x += (-2, 1, 1, -1, -1)[y % 5]
            prost(x, y, x + 1, y, sw)
    elif o == 4:
        kolo(96, 16, 9, sw)
        for x in range(0, 124, 15):
            kolo(x, GRUNT + 2, r.randint(8, 13), dal)
        for x in (8, 34, 64, 90, 112):  # wielkie kwiaty
            y = r.randint(18, 32)
            prost(x, y, x + 1, GRUNT, blisko)
            k = r.choice(("#f0509c", "#ffb03c", "#b06af0"))
            for a, b in ((-4, 0), (4, 0), (0, -4), (0, 4)):
                kolo(x + a, y + b, 3, k)
            kolo(x, y, 2, "#fff0a0")
    elif o == 5:
        kolo(28, 17, 11, sw)
        for x in range(0, 130, 20):
            szczyt(x, r.randint(34, 42), 1.3, dal)
        baszta(50, 10, 20, blisko, "#ffc04a"), baszta(94, 10, 24, blisko, "#ffc04a"), baszta(68, 18, 12, blisko, "#ffc04a")
        baszta(60, 38, 36, blisko, "", False)
        for x, y in ((18, 24), (34, 30), (44, 12)):
            for a, b in ((-3, -1), (-2, 0), (-1, 0), (0, 1), (1, 0), (2, 0), (3, -1)):
                p(x + a, y + b, blisko)
    elif o == 6:
        for x in range(SZER):  # zorza
            y = 10 + round(4 * (1 if (x // 14) % 2 else -1) * ((x % 14) / 14))
            for i in range(6):
                if (x + i) % 2:
                    p(x, y + i, "#8cf0d0")
        for x in range(0, 128, 11):
            szczyt(x, r.randint(20, 36), 0.33, dal)
        for x in (14, 60, 72, 104):
            szczyt(x, r.randint(10, 26), 0.25, blisko, snieg="#ffffff")
        gwiazdy(30, "#ffffff")
    elif o == 7:
        gwiazdy(40, sw)
        for x, y, w, h in ((8, 14, 10, 20), (28, 30, 8, 16), (48, 8, 14, 30), (76, 24, 10, 20), (96, 10, 12, 26)):  # lustra wiszące w pustce
            prost(x - 1, y - 1, x + w + 1, y + h + 1, "#e0b84a")
            for yy in range(y, y + h + 1):
                for xx in range(x, x + w + 1):
                    p(xx, yy, sw if (xx - x + yy - y) % 13 in (0, 1, 2) else niebo[3])
    elif o == 8:
        kolo(92, 14, 7, sw)
        for x in range(0, 124, 9):
            baszta(x, r.randint(5, 8), r.randint(32, 42), dal, "", r.random() < 0.5)
        prost(50, 18, 54, GRUNT, blisko), prost(68, 18, 72, GRUNT, blisko), prost(48, 14, 74, 18, blisko)  # brama
        for x in (4, 20, 36, 82, 98, 112):
            prost(x, GRUNT - 9, x + 6, GRUNT, blisko), prost(x + 1, GRUNT - 11, x + 5, GRUNT - 9, blisko)
        for x in (51, 70):
            prost(x, 24, x + 1, 27, sw)
    elif o >= 10:  # sala Wielkiego Płomienia
        gwiazdy(50, sw)
        for x in (10, 30, 84, 104):
            prost(x, 12, x + 6, GRUNT, dal), prost(x - 2, 8, x + 8, 12, dal), prost(x - 2, GRUNT - 3, x + 8, GRUNT, dal)
        if o == 11:
            for q, k in ((21, "#c8481e"), (16, "#f0802a"), (11, "#ffc44a"), (6, "#fff4c0")):
                kolo(60, GRUNT - 6 - q // 2, q * 0.8, k), szczyt(60, GRUNT - 12 - 2 * q, 0.32, k, GRUNT - 6 - q // 2)
        else:
            prost(58, GRUNT - 9, 62, GRUNT - 8, "#4c5080"), prost(60, GRUNT - 12, 60, GRUNT - 9, "#4c5080")
        prost(46, GRUNT - 7, 74, GRUNT - 4, blisko), prost(50, GRUNT - 4, 70, GRUNT, blisko)
    else:
        for x in range(0, 126, 9):  # stalaktyty
            for y in range(r.randint(8, 22)):
                s = max(0, 4 - y // 4)
                prost(x - s, y, x + s, y, blisko)
        for x in range(0, 130, 22):
            szczyt(x, r.randint(30, 42), 0.8, dal)
        for x in (26, 92):  # lawa spływa ze ścian
            prost(x, 22, x + 2, GRUNT, sw), prost(x + 3, 26, x + 3, GRUNT, "#e8501e")
        baszta(54, 12, 22, blisko, "", False), prost(50, 40, 70, GRUNT, blisko), prost(57, 30, 63, 46, "#e8501e")
    for y in range(GRUNT, WYS):
        for x in range(SZER):
            g[y][x] = ziemia if y < GRUNT + 2 or r.random() > 0.04 + (y - GRUNT) * 0.012 else cien
    for _ in range(26):  # kępki, kamienie i pęknięcia
        x, y = r.randrange(SZER), r.randint(GRUNT + 1, WYS - 2)
        prost(x, y, x + r.randint(1, 4), y, sw if o == 9 and r.random() < 0.6 else cien)
    return g
