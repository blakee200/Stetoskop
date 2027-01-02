"""Figurki postaci 16 na 16 pikseli: opis każdej postaci i składanie jej z części (figurki_czesci.py). Bez okien i bez Qt.

Opis postaci (WYGLAD): „fryzura.kolor skóra strój.kolor[.drugi] oczy dodatek[.kolor] …”, a po „|” zmiany w kolejnych formach:
h:fryzura, s:skóra, o:strój, e:oczy, sam dodatek dokłada, a dodatek z minusem zdejmuje. „=nazwa” to figurka z CALE.
Rysunki są własne; postać poznaje się po fryzurze, kolorach i przedmiocie, a nie po przerysowanym kadrze.
Ostatnia forma każdej postaci dostaje poświatę w kolorze typu, a złoty wariant złoty kontur.
"""

from __future__ import annotations

import base64
import struct
import zlib

try:
    from .figurki_czesci import CALE, CIALO, DODATKI, FRYZURY, STROJE
    from .postacie import POSTACIE
except ImportError:  # testy wczytują ten plik bez pakietu
    from figurki_czesci import CALE, CIALO, DODATKI, FRYZURY, STROJE
    from postacie import POSTACIE

KONTUR, ZLOTY = "#2a2140", "#a8730a"
KOLORY = {
    "cz": "#3a364e", "gr": "#625f78", "sz": "#9aa0b5", "sr": "#cfd6e4", "bi": "#f6f7fb", "zo": "#ffc42e", "bl": "#f0d080", "pl": "#f3ecd0", "br": "#7e4e30", "jb": "#b07a48", "kb": "#54392f",
    "ru": "#c8532c", "cw": "#d9303f", "bo": "#8c2038", "ro": "#f48fb1", "ma": "#d43a8a", "po": "#f08a1c", "be": "#d8bf94", "zi": "#3f9a5a", "cg": "#2f6b57", "li": "#8fd14f", "mi": "#7cc7a5",
    "tu": "#2fa8a8", "bk": "#7cc4ee", "ni": "#3566c8", "gn": "#2f4080", "fi": "#7a4fc4", "lw": "#b39ae0", "zl": "#e0a92c", "kh": "#8a8450",
}  # fmt: skip
SKORA = {"a": "#ffe2cc", "b": "#f7cfa8", "c": "#dca878", "d": "#a87048", "e": "#74482f", "f": "#eef0f6", "g": "#7fbf5a", "h": "#b9d8c8"}
POSWIATA = {"U": "#58c8f0", "S": "#ff9a3c", "C": "#b07aff"}
STALE = {"w": "#ffffff", "z": "#ffc42e", "r": "#d9303f", "l": "#6fbf4a", "n": "#3566c8", "o": "#f08a1c", "j": "#a8703c", "p": "#f4a0b0", "m": "#a83248"}

WYGLAD = {
    "naruto": "=naruto | o#d9303f | o#d9303f e#f08a1c b#2a2140",
    "itachi": "przedzialek.cz a golf.gr cz opaska.gn | o:plaszcz.cz.cw e:cw | o:plaszcz.cz.bi podkrazone.gr",
    "ichigo": "kolce.po b kimono.cz.bi kb brwi.po | miecz.gr o:plaszcz.cz.cw | maskapustego miecz.gr e:zo",
    "aizen": "krotkie.br b kimono.cz.bi kb okulary.kb | -okulary h:zaczes.br o:plaszcz.cz.bi | o:plaszcz.bi.cz szpila",
    "kaneki": "=kaneki | u#5a0f22 m#3a0d1c | h#f4f4fb u#5a0f22 m#5a0f22",
    "johan": "przedzialek.bl a garnitur.gn.sr bk | e:ni ksiazka.cw | roza e:bi",
    "thorfinn": "rozwiany.bl b bluza.kb br noz | h:krotkie.bl -noz brodka.bl o:bluza.be | wieniec lisc",
    "maomao": "=maomao | c#e9dcc0 kubek | c#3566c8 szpila",
    "paul": "rozwiany.cz a golf.cz zi | e:ni o:plaszcz.be.cz kaptur.be | -kaptur o:plaszcz.cz.zl korona",
    "rocky": "=rocky | klucz | serce n#ffffff",
    "godzilla": "=godzilla n#6a7488 | n#9aa6ba | n#8fdcff y#ffffff",
    "smierc": "lysy f plaszcz.cz.cz cz kaptur.cz | szachy | kosa -szachy",
    "geralt": "=geralt | -r d#3a364e b#c9303f | y#ff6a00 szpila",
    "sephiroth": "dlugie.sr a plaszcz.cz.sz mi | miecz.sz | skrzydla.cz e:li",
    "kakashi": "kolce.sr a bluza.cg cz maska.gn opaska.gn | e:cw",
    "sasuke": "rozwiany.cz a golf.gn cz | o:kimono.sr.fi | o:plaszcz.gn.sr e:cw",
    "rukia": "bob.cz a kimono.cz.bi fi | h:bob.bk o:kimono.bi.bk",
    "urahara": "rozwiany.bl b kimono.cg.be gr kapelusz.zi | miecz.cw",
    "tenma": "przedzialek.cz b fartuch.bi.ni kb | h:dlugie.cz zarost o:bluza.be walizka | o:fartuch.bi.ni serce -walizka",
    "hinata": "rozwiany.po b numer.cz.po jb siatka | usmiech | skrzydla.cz siatka",
    "kageyama": "grzywka.cz a numer.cz.po ni siatka | korona | brwi.cz -korona szpila",
    "kuroko": "rozwiany.bk a numer.bi.cw bk kosz | o:numer.sr.bk | o:numer.cz.bk e:bi",
    "akashi": "rozwiany.cw a numer.bi.bk cw kosz | e:zo | korona",
    "isagi": "rozwiany.gn b numer.gn.bk ni noga | e:bk | e:li szpila",
    "askeladd": "zaczes.bl b zbroja.sz ni broda.bl | miecz.zl o:plaszcz.bo.sz | korona.zl",
    "okabe": "zaczes.cz b fartuch.bi.gr zo zarost | telefon | o:fartuch.bi.cw szpila",
    "saiki": "krotkie.ro a garnitur.cg.bi fi okulary.li antenki | -okulary szpila | kubek.kb",
    "grace": "krotkie.jb b bluza.po ni okulary | -okulary astronauta o:dres.bi.po | -astronauta okulary kartka",
    "batty": "jez.pl a plaszcz.cz.gr bk | e:bi szwy | deszczyk",
    "batman": "boczny.cz a garnitur.cz.gr ni | kaptnocny.gr o:plaszcz.cz.gr | o:plaszcz.cz.cw kaptnocny.cz e:bi",
    "peter": "krotkie.br a bluza.ni kb | pajak o:dres.cw.ni | pajak o:zbroja.cw ramiona.zl",
    "lecktor": "zaczes.cz a bluza.bi kb | ksiazka | telefon -ksiazka usmiech",
    "ciri": "kok.sr a bluza.bi zi bliznaoko.ro | miecz.zi | skrzydla.tu e:mi",
    "joker": "kudly.cz a bluza.gr gr okulary | -okulary domino.bi o:plaszcz.cz.cw | szpila e:cw",
    "cloud": "kolce.bl a golf.fi.gr bk | miecz.sz ramiona.gr | e:mi szpila",
    "aerith": "warkocz.jb a suknia.ro.cw zi kokarda.ro | kwiat.zo roza.zo",
    "maelle": "kok.cw a garnitur.gn.bi bk | miecz.zl | o:plaszcz.gn.zl roza",
    "touka": "boczny.gn a garnitur.cz.cw ni | uszykrolika maska.bi e:cw",
    "gru": "boczny.cz a golf.gr.cz kb nos | pistolet.zo | h:lysy o:plaszcz.cz.gr",
    "juuzou": "rozwiany.bi a bluza.bi cw szwy spinka.cw | noz kokarda.cw",
    "lunge": "zakola.cz b garnitur.gr.cz sz | telefon",
    "oikawa": "rozwiany.br a numer.bi.tu kb siatka | usmiech korona | -korona o:dres.tu.bi szpila",
    "nagi": "rozwiany.bi a numer.gn.bk gr noga | telefon",
    "bachira": "grzywka.cz b numer.gn.bk zo spinka.zo noga | rozki.zo usmiech",
    "thorkell": "jez.bl c zbroja.br ni przepaska.br brodka.bl | rogi zeby",
    "kurisu": "dlugie.bo a garnitur.bi.cw fi | o:fartuch.bi.cw kubek.ma",
    "mayuri": "bob.cz a suknia.bk bk kapelusz.ni | usmiech zegar",
    "jinshi": "dlugie.fi a kimono.lw.bi fi szpila | korona",
    "yui": "bob.br a garnitur.gn.cw kb spinka.zo | gitara.cw | rumience usmiech szpila",
    "asta": "kolce.sz b bluza.cz zi przepaska.cz | miecz.gr | rogi.cz e:cw skrzydla.cz miecz.gr",
    "aladdin": "warkocz.ni b kimono.ni.bi ni turban.bi | rumience szpila",
    "chani": "rozwiany.kb c bluza.kh ni | noz przepaska.ni",
    "bob": "=minion e#4f9a3d a#ffdc55 -h | korona",
    "block": "krotkie.pl b zbroja.sz ni | tarcza | szachy",
    "wokulski": "krotkie.kb b garnitur.kb.cw kb wasy.kb | cylinder | roza -cylinder h:zaczes.kb",
    "yennefer": "fale.cz a suknia.cz.bi fi szpila | roza.fi",
    "gustave": "krotkie.kb b garnitur.gn.bi kb broda.kb | ramiona.zl",
    "owieczka": "=owieczka | r#ff2f4a d#1c1428 | szpila ksiazka",
    "leon": "boczny.jb a bluza.gn bk | o:zbroja.gn pistolet | o:plaszcz.br.cz",
    "selina": "krotkie.cz d golf.cz zi | uszykota.cz domino.cz",
}  # fmt: skip

# drobne dodatki używane raz
DODATKI.update({
    "zegar": (11, [".kkk.", "kwkwk", "kwkkk", "kwwwk", ".kkk."], "zl", 0),
    "latarka": (11, ["..kkk", "kkzzk", "kakzk", ".kakk", "..kk."], "gr", 0),
    "deszczyk": (0, ["n....n.........n", "...............", "..............n.", "n...............", "...............n", "................", "n..............."], "bk", 0),
    "kosa": (0, [".........kkkkk..", "........kwwwwwkk", ".........kkkkkjk", ".............kjk", ".............kjk", ".............kjk"], "sz", 0),
    "klebek": (11, [".kkk.", "kpwpk", "kwpwk", "kpwpk", ".kkk."], "ro", 0),
    "nuta": (11, ["..kkk", "..kwk", "..k.k", "kkk.k", "kkk.."], "cz", 0),
    "gwiazdka": (11, ["..k..", ".kwk.", "kwkwk", ".kwk.", "..k.."], "sz", 0),
    "siodlo": (11, ["................", ".........rrrr...", "........rrzrr..."], "cw", 0),
    "cyklop": (5, ["................", "...sskkkkkkss...", "...skwwwwwwks...", "...skwwzkwwks...", "...sskwwwwkss..."], "zo", 0),
})  # fmt: skip


def _mix(k: str, c: str, ile: float) -> str:
    a, b = (tuple(int(x[i : i + 2], 16) for i in (1, 3, 5)) for x in (k, c))
    return "#" + "".join(f"{round(p + (q - p) * ile):02x}" for p, q in zip(a, b))


def cien(k: str) -> str:
    return _mix(k, KONTUR, 0.28)


def _kol(x: str | None, dom: str) -> str:
    return KOLORY.get(x or "", KOLORY[dom])


def opis_formy(pid: str, forma: int) -> dict:
    """Składa opis podstawowy ze zmianami aż do podanej formy."""
    cz = [x.split() for x in WYGLAD[pid].split("|")]
    o: dict = {"cala": None, "pal": {}, "dod": {}}

    def dodaj(t: str) -> None:
        n, _, k = t.partition(".")
        if n.startswith("-") and n[1:] in DODATKI:
            o["dod"].pop(n[1:], None)
        elif n.startswith("-"):
            o["pal"][n[1:]] = None
        elif n in DODATKI:
            o["dod"][n] = k or None
        elif len(t) == 8 and t[1] == "#":
            o["pal"][t[0]] = t[1:]
        else:
            raise ValueError(f"{pid}: nieznane „{t}”")

    for nr, t in enumerate(cz[: forma + 1]):
        if nr == 0 and not t[0].startswith("="):
            o.update(h=t[0], s=t[1], o=t[2], e=t[3])
            t = t[4:]
        for x in t:
            if x.startswith("="):
                o.update(cala=x[1:], pal={}, dod={})
            elif len(x) > 2 and x[1] == ":":
                o[x[0]] = x[2:]
            else:
                dodaj(x)
    return o


def siatka(pid: str, forma: int = 0, zlota: bool = False, poswiata: bool = True) -> list:
    """Figurka jako 16 wierszy po 16 kolorów (#rrggbb albo None)."""
    if pid not in WYGLAD:
        pid, forma = "hinata", 0
    o = opis_formy(pid, forma)
    t: list = [[None] * 16 for _ in range(16)]
    kontur = ZLOTY if zlota else KONTUR

    def kladz(y0: int, wiersze: list, pal: dict, pod: bool = False) -> None:
        for y, w in enumerate(wiersze, y0):
            for x, c in enumerate(w):
                if c != "." and 0 <= y < 16 and x < 16 and not (pod and t[y][x]):
                    kol = kontur if c == "k" else pal.get(c)
                    if kol:
                        t[y][x] = kol

    def dodatek(n: str, k: str | None, skora: str) -> None:
        y, w, dom, pod = DODATKI[n]
        a = _kol(k, dom)
        kladz(y, w, {**STALE, "a": a, "b": cien(a), "s": skora, "q": _mix(skora, KOLORY["kb"], 0.35)}, bool(pod))

    if o["cala"]:
        p, w = CALE[o["cala"]]
        pal = {**p, **{k: v for k, v in o["pal"].items()}}
        kladz(0, w, pal)
        skora = pal.get("a") or pal.get("s") or "#ffffff"
    else:
        skora = SKORA[o["s"]]
        fr, _, hk = o["h"].partition(".")
        st, _, sk = o["o"].partition(".")
        sk, _, tk = sk.partition(".")
        h, c = _kol(hk, "kb"), _kol(sk, "gr")
        kladz(0, CIALO, {"s": skora, "q": _mix(skora, KOLORY["br"], 0.22)})
        kladz(12, STROJE[st], {**STALE, "c": c, "d": cien(c), "t": _kol(tk, "bi") if tk else _mix(c, "#ffffff", 0.45), "s": skora, "q": _mix(skora, KOLORY["br"], 0.22)})
        oko = _kol(o["e"], "kb")
        for x, b in ((5, 4), (10, 11)):
            t[7][b] = t[8][b] = "#ffffff"
            t[7][x], t[8][x] = KONTUR, oko
        t[10][7] = t[10][8] = _mix(skora, "#8c2038", 0.6)
        pozne = {n: k for n, k in o["dod"].items() if n in NAD_WLOSAMI}
        for n, k in o["dod"].items():
            if n not in pozne and not DODATKI[n][3]:
                dodatek(n, k, skora)
        kladz(0, FRYZURY[fr], {"h": h, "g": cien(h), "w": "#ffffff"})
        for n, k in pozne.items():
            if not DODATKI[n][3]:
                dodatek(n, k, skora)
    for n, k in o["dod"].items():
        if o["cala"] or DODATKI[n][3]:
            dodatek(n, k, skora)
    ost = len(POSTACIE[pid]["formy"]) - 1 if pid in POSTACIE else 0
    if poswiata and forma and forma == ost:
        g = "#ffd23f" if zlota else POSWIATA[POSTACIE[pid]["typ"]]
        pelne = {(y, x) for y in range(16) for x in range(16) if t[y][x]}
        for y in range(16):
            for x in range(16):
                if (y, x) not in pelne and {(y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)} & pelne:
                    t[y][x] = g
    return t


# te dodatki zasłaniają włosy; reszta (zarost, blizny, okulary) leży pod grzywką
NAD_WLOSAMI = {
    "opaska", "przepaska", "kapelusz", "cylinder", "kowboj", "czapka", "beret", "welniana", "policja", "kaptur", "chusta", "helm", "helmzloty", "pilot", "rogi", "rozki", "korona", "uszykota", "uszykrolika", "sluchawki",
    "kwiat", "kokarda", "spinka", "szpila", "kosmyk", "aureola", "astronauta", "kula", "turban", "wieniec", "antenki", "kominiarka", "kaptnocny", "pajak", "blazen", "maskapustego", "okopaska", "domino", "pas",
    "siatka", "kosz", "noga", "ksiazka", "kubek", "pistolet", "mikrofon", "lisc", "klucz", "diament", "pedzel", "noz", "telefon", "walizka", "mlotek", "szachy", "kostka", "plomien", "aparat", "serce", "kartka", "tarcza", "luk", "roza",
    "zegar", "latarka", "deszczyk", "kosa", "klebek", "nuta", "gwiazdka",
}  # fmt: skip


# przeciwnicy: choroby jako stworki. a kolor, b cień, c jaśniejszy, k kontur, w biały
CHOROBY = {k: (p, v.strip("\n").split("\n")) for k, (p, v) in {
"kosc": (("#f3ecd0", "#c9bb94", "#ffffff"), """
................
..kkk......kkk..
.kaaak....kaaak.
.kacaak..kaaabk.
.kaaaakkkkaaabk.
..kaaaaaaaaabk..
...kaaaaaaabk...
...kawkaawkak...
...kakkaakkbk...
...kaaaaaaabk...
..kaaakkkaaabk..
.kaaaabbbbaaabk.
.kaaabkkkkaaabk.
.kaabk....kabbk.
..kkk......kkk..
................"""),
"mozg": (("#f4a0b0", "#c86f8c", "#ffd0da"), """
................
....kkkkkkkk....
..kkaaabaaaakk..
.kaccabaabaaaak.
.kacaabaabbaaak.
kaabbaabaaabaaak
kaaaabaaabaaabak
kabaaaabbaaabbak
kaawkaaaaawkaabk
kabkkabbaakkaabk
kaaaaaaaaaaaabbk
.kaaakkkkkkaabk.
.kkabbbbbbbbkkk.
...kkkkkkkkbbk..
.........kabk...
..........kk...."""),
"kropla": (("#58b4e8", "#2f78b8", "#bfe8ff"), """
.......kk.......
......kaak......
......kaak......
.....kacaak.....
.....kcaaak.....
....kacaaaak....
...kacaaaaaak...
...kaaaaaaaak...
..kaawkaaawkak..
..kaakkaaakkbk..
..kaaaaaaaaabk..
..kaaakkkkaabk..
..kaaaaaaaabbk..
...kaaaaaabbk...
....kkbbbbkk....
......kkkk......"""),
"plomien": (("#ff8a3c", "#d9402f", "#ffd34d"), """
.......k........
......kak.......
.....kaak..k....
..k..kaaakkak...
.kak.kaaaaaak...
.kaakaaaaaaaak..
.kaaaaacaaaaak..
kaaaaaccaaaaaak.
kaaaacccccaaaak.
kaaawkcccwkaabk.
kabakkccckkaabk.
kabccccccccaabk.
.kabcckkkccabk..
.kbbacccccabbk..
..kkbbbbbbbkk...
....kkkkkkk....."""),
"serce": (("#e04a5c", "#a02a44", "#ff9aa4"), """
.....kkk.kk.....
....kbbkkbbk....
..kkkbbkkbbkkk..
.kaaaabbbbaaaak.
kaccaaaaaaaaaaak
kacaaaaaaaaaaabk
kaaaaaaaaaaaaabk
kaaawkaaaawkaabk
kaaakkaaaakkaabk
.kaaaaaaaaaaabk.
.kaaaakkkkaaabk.
..kaaaaaaaaabk..
...kaaaaaaabk...
....kaaaaabk....
.....kkbbkk.....
.......kk......."""),
"ziarniak": (("#a877e8", "#7449b4", "#dcc4ff"), """
.....kkkk.......
....kaaaakkkk...
...kaccaakaaak..
...kacaaakcaaak.
.kkkaaaabkaaabk.
kaaakabbkkkabbk.
kacaakkkaaakkkk.
kaaaakkacaaaaaak
kaaabkaaawkawkak
.kbbkkaaakkakkak
..kkkkaaaaaaaabk
.kaaakbaakkkaabk
.kacaakaaaaaabk.
.kaaabkkbbbbbk..
..kbbk..kkkkk...
...kk..........."""),
"wirus": (("#6fc25a", "#3f8a48", "#c4f09a"), """
...k...kk...k...
..kbk..kbk.kbk..
...kk..kk..kk...
....kkkaakkk....
.k..kaaaaaak..k.
kbkkacaaaaaakkbk
.kkaccaaaaaaakk.
...kaaaaaaaaak..
kk.kawkaaawkak..
kbkkakkaaakkakkk
.kkkaaaaaaaaakbk
...kaaakkkaabkk.
....kaaaaaabk...
...kkkkbbkkkk...
..kbk..kk..kbk..
...k...kk...k..."""),
"paleczka": (("#3fb8a8", "#23807a", "#b0f0e0"), """
...k...k........
..k...k..kkkk...
...k.k.kkaaaak..
....kkkaaaaaaak.
...kkaaacaaaaak.
..kaaaccaaawkak.
..kaaccaaaakkak.
.kaaaaaaaaaaaabk
.kaaaawkaaaaabk.
.kaaaakkaakabk..
.kaaaaaaakabk...
.kaaaaaaaabkk...
..kaaaaabbk.k...
...kbbbbkk...k..
....kkkk.k..k...
..........k..k.."""),
"pluca": (("#f0909c", "#b85a72", "#ffc8cc"), """
.......kk.......
.......kk.......
......kwwk......
..kkk.kwwk.kkk..
.kaaakkkkkkaaak.
.kacaakkkkaaaak.
kaccaaakkaaaaaak
kacaaaakkaaaaabk
kaawkaakkawkaabk
kaakkaakkakkaabk
kaaaaaakkaaaaabk
kaaaaabkkaaaaabk
kaaaabk..kaaaabk
kaabbk....kaabbk
.kkkk......kkkk.
................"""),
"nerka": (("#c8644c", "#8c3c38", "#f0a088"), """
................
...kkkkkk.......
..kaaaaaakk.....
.kaccaaaaaakk...
.kacaaaaaaaaak..
kaaaaaaaaaaaak..
kaaaaaaaaaaakk..
kaawkaawkaakkkk.
kaakkaakkakzzzk.
kaaaaaaaaakkkzk.
kaaakkkaaaak.kzk
.kaaaaaaaaabkkzk
.kaaaaaaaaabk.kk
..kabbaaabbk....
...kkbbbbkk.....
.....kkkk......."""),
"krwinka": (("#d9404c", "#982a40", "#ff8c8c"), """
................
....kkkkkkkk....
..kkaaaaaaaakk..
.kaaccaaaaaaaak.
kaaccaaaaaaaaaak
kaacaaabbbbaaabk
kaaaabbbbbbbaabk
kaaabbwkbbwkbabk
kaaabbkkbbkkbabk
kaaabbbbbbbbbabk
kaaaabbkkkbbaabk
kaaaaabbbbbaaabk
.kaaaaaaaaaaabk.
..kkaaaaaaabkk..
....kkbbbbkk....
......kkkk......"""),
"gruczol": (("#f0b848", "#b87c28", "#ffe8a0"), """
..kkk......kkk..
.kaaak....kaaak.
kaacaak..kaaaaak
kacaaaak.kaaaabk
kacaaaakkkaaaabk
kaaaaaaaaaaaaabk
kaaaaaaaaaaaaabk
kaaawkaaaawkaabk
.kaakkaaaakkabk.
.kaaaaaaaaaaabk.
.kaaaakkkkaaabk.
..kaaaaaaaaabk..
..kaaaakkaaabk..
...kaaak.kabk...
....kkk...kk....
................"""),
"komorka": (("#8a86b8", "#565088", "#c4c0ea"), """
.....kkk...kk...
..kkkaaakkkaak..
.kaaaaaaaaaaaak.
.kacaaaaaaaaaabk
kaccaabbbbaaaabk
kaaaabrrrbbaaak.
.kaabrrrrrrbaabk
.kaabwkrrwkbaabk
kaaabkkrrkkbaabk
kaaabrrrrrrbaak.
kaaaabrkkrbaaabk
.kaaaabbbbaaaabk
.kaaaaaaaaaaabk.
..kabbaaaabbbk..
...kkkkaabkkk...
......kkkk......"""),
}.items()}  # fmt: skip


def siatka_choroby(n: str) -> list:
    (a, b, c), w = CHOROBY[n]
    pal = {"k": KONTUR, "a": a, "b": b, "c": c, "w": "#ffffff", "r": "#c85a9a", "z": "#f0d080"}
    return [[pal.get(z) for z in x.ljust(16, ".")[:16]] for x in w]


def cien_figurki(t: list, kolor: str) -> list:
    """Sama sylwetka: postać, której jeszcze nie ma."""
    return [[kolor if x else None for x in w] for w in t]


def png(t: list) -> bytes:
    """PNG 1:1 (16 na 16); powiększa go dopiero okno, bez wygładzania."""
    dane = b"".join(b"\0" + b"".join(bytes.fromhex(k[1:]) + b"\xff" if k else b"\0\0\0\0" for k in w) for w in t)

    def blok(n: bytes, d: bytes) -> bytes:
        return struct.pack(">I", len(d)) + n + d + struct.pack(">I", zlib.crc32(n + d))

    return b"\x89PNG\r\n\x1a\n" + blok(b"IHDR", struct.pack(">IIBBBBB", len(t[0]), len(t), 8, 6, 0, 0, 0)) + blok(b"IDAT", zlib.compress(dane, 9)) + blok(b"IEND", b"")


_pamiec: dict = {}


def adres(rodzaj: str, *a) -> str:
    """Adres data: do <img>. Rodzaje: postac(pid, forma, złota poświata), cien(pid, kolor), choroba(rysunek)."""
    k = (rodzaj, *a)
    if k not in _pamiec:
        t = siatka_choroby(*a) if rodzaj == "choroba" else cien_figurki(siatka(a[0]), a[1]) if rodzaj == "cien" else siatka(*a)
        _pamiec[k] = "data:image/png;base64," + base64.b64encode(png(t)).decode()
    return _pamiec[k]
