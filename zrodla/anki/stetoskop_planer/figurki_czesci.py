"""Części figurek 16 na 16 pikseli: fryzury, stroje, dodatki i figurki rysowane w całości. Składa je figurki.py.

Znaki: . puste, k kontur, h włosy, g cień włosów, a kolor dodatku, b jego cień, c kolor stroju, d jego cień, t drugi kolor stroju,
s skóra, q cień skóry, w biały, z złoty, r czerwony, l zielony. Wiersz krótszy niż 16 znaków jest dopełniany pustymi.
"""

from __future__ import annotations


def _w(t: str) -> list:
    return t.strip("\n").split("\n")


CIALO = _w("""
................
................
....kkkkkkkk....
...kssssssssk...
..kssssssssssk..
..kssssssssssk..
..kssssssssssk..
.kkssssssssssкk.
.ksssssssssssqk.
.kkssssssssssкk.
..ksssssssssqk..
...kssssssqqk...
....kkqqqqkk....""".replace("к", "k"))

FRYZURY = {k: _w(v) for k, v in {
"brak": "................",
"krotkie": """
................
....kkkkkkkk....
...khhhhhhhhk...
..khhhhhhhhhhk..
..khhhhhhhhhhk..
..khhghhhhghhk..
..khg.hg.g.ghk..
..kh........hk..""",
"kolce": """
...k..k..k..k...
..khkkhkkhkkhk..
..khhkhhhhkhhk..
.kkhhhhhhhhhhkk.
.khhhhhhhhhhhhk.
.khhghhhghhghhk.
.kkhg.hg.hg.hkk.
..kh........hk..""",
"grzywka": """
....kkkkkkkk....
...khhhhhhhhk...
..khhhhhhhhhhk..
.khhhhhhhhhhhhk.
.khhhhhhhhhhhhk.
.khhghhhghhhghk.
.khhghhghhghhhk.
.khg........ghk.
.kkk........kkk.""",
"bob": """
....kkkkkkkk....
...khhhhhhhhk...
..khhhhhhhhhhk..
.khhhhhhhhhhhhk.
.khhhhhhhhhhhhk.
.khhghhhhhghhhk.
.khhg.hhg..ghhk.
.khh........hhk.
.khh........hhk.
.khg........ghk.
.khhk......khhk.
..kk........kk..""",
"dlugie": """
....kkkkkkkk....
...khhhhhhhhk...
..khhhhhhhhhhk..
.khhhhhhhhhhhhk.
.khhhhhhhhhhhhk.
.khhghhhhhghhhk.
.khhg.hhg..ghhk.
.khh........hhk.
.khh........hhk.
.khh........hhk.
.khg........ghk.
.khhk......khhk.
.khhhk....khhhk.
.khhgk....kghhk.
.khhk......khhk.
.kkkk......kkkk.""",
"fale": """
....kkkkkkkk....
...khhhhhhhhk...
..khhhhhhhhhhk..
.khhhhhgghhhhhk.
.khhhhg..ghhhhk.
khhhg......ghhhk
khhg........ghhk
khh..........hhk
.khh........hhk.
khhh........hhhk
khhg........ghhk
khhhk......khhhk
.khhhk....khhhk.
khhhgk....kghhhk
khhhk......khhhk
.kkk........kkk.""",
"kucyk": """
..........kkkk..
....kkkkkkhhhhk.
...khhhhhhkghhhk
..khhhhhhhhkghhk
..khhhhhhhhhkhhk
..khhghhhghhkhhk
..khg.hg..ghkghk
..kh.......hkkhk
.............khk
.............kk.""",
"kitki": """
................
....kkkkkkkk....
kkkkhhhhhhhhkkkk
khhkhhhhhhhhkhhk
khhkhhhhhhhhkhhk
khhkhhghhghhkhhk
khhkg.hg.g.gkhhk
khhkh......hkhhk
khgk........kghk
khhk........khhk
khhk........khhk
khgk........kghk
.kk..........kk.""",
"kok": """
......kkkk......
.....khhhhk.....
....kkghhgkk....
...khhhhhhhhk...
..khhhghhghhhk..
..khhhhhhhhhhk..
..khg......ghk..
..kh........hk..""",
"koki": """
..kkk......kkk..
.khhhkkkkkkhhhk.
.khhghhhhhhghhk.
.kkhhhhhhhhhhkk.
..khhhhhhhhhhk..
..khhghhhhghhk..
..khg.hhhg.ghk..
..kh........hk..
..kh........hk..""",
"lysy": """
................
................
................
....ww..........""",
"zakola": """
................
................
................
................
..kh........hk..
..khg......ghk..
..khh......hhk..
..khg......ghk..
..kh........hk..""",
"zaczes": """
................
....kkkkkkkk....
...khhhhhhhhk...
..khghhghhghhk..
..khghhghhghhk..
..khg......ghk..
..kh........hk..
..kh........hk..""",
"rozwiany": """
....k.kk..kk....
..kkhkhhkkhhkk..
.khhhhhhhhhhhhk.
..khhhhhhhhhhhhk
.khhhhhhhhhhhhk.
.khhhghhhhghhhk.
..khg.hhg.hghk..
..kh..g....ghk..
..k..........k..""",
"loki": """
...kk.kkk.kkk...
..khhkhhhkhhhk..
.khhhhghhhghhhk.
khhghhhhhhhhghhk
khhhhhghhhghhhhk
.khhghhhghhhghk.
khhhg.hhg.ghhhhk
.khg........ghk.
.khk........khk.
..k..........k..""",
"warkocz": """
................
....kkkkkkkk....
...khhhhhhhhk...
..khhhhhhhhhhk..
..khhhhhhhhhhk..
..khhghhhghhhk..
..khg.hg..ghhk..
..kh........hkk.
............khhk
............kghk
............khhk
...........kghk.
...........khhk.
...........kghk.
...........khk..
............k...""",
"jez": """
................
................
....kkkkkkkk....
...khhhhhhhhk...
..khhhhhhhhhhk..
..khg......ghk..""",
"przedzialek": """
....kkkkkkkk....
...khhhhhhhhk...
..khhhhgghhhhk..
.khhhhg..ghhhhk.
.khhhg....ghhhk.
.khhh......hhhk.
.khh........hhk.
.khg........ghk.
.khk........khk.
..k..........k..""",
"boczny": """
....kkkkkkkk....
...khhhhhhhhk...
..khhhhhhhhhhk..
.khhhhhhhhhhhhk.
.khhhhhhhhhhhhk.
.khhhhhhhghhhhk.
.khhhhhgg..ghhk.
.khhhhg.....hhk.
.khhhg......khk.
..khg........k..""",
"irokez": """
......kkkk......
.....khhhhk.....
....kkhhhhkk....
...kgghhhhggk...
..kggghhhhgggk..
..kg..ghhg..gk..""",
"kudly": """
..k..kk..k..k...
.khkkhhkkhkkhk..
.khhhhhhhhhhhhk.
khhhhhhhhhhhhhhk
.khhhhhhhhhhhhk.
khhhghhhhghhhhhk
.khhg.hhg.hghhk.
khhg........ghhk
.khh........hhk.
khhg........ghhk
.khhk......khhk.
..khhk....khhk..
...kk......kk...""",
}.items()}  # fmt: skip

# wiersze 12–15 (pierwszy od 12., żeby kołnierz mógł zasłonić szyję)
STROJE = {k: _w(v) for k, v in {
"bluza": """
................
...kcccqqccck...
..kcccccccccdk..
..kkkkkkkkkkkk..""",
"garnitur": """
................
...kccwttwcck...
..kcccwttwccdk..
..kkkkkkkkkkkk..""",
"kimono": """
................
...kcctqqtcck...
..kcccctccccdk..
..kkkkkkkkkkkk..""",
"fartuch": """
................
...kccttttcck...
..kccccttccctk..
..kkkkkkkkkkkk..""",
"dres": """
................
...kctcqqctck...
..kctccttcctdk..
..kkkkkkkkkkkk..""",
"numer": """
................
...ktccqqcctk...
..kscccttcccsk..
..kkkkkkkkkkkk..""",
"zbroja": """
................
...kcdccccdck...
..kccdczzcdcck..
..kkkkkkkkkkkk..""",
"plaszcz": """
...kck....kck...
..kcccktttkcck..
.kcccckttkccccd.
.kkkkkkkkkkkkkk.""",
"golf": """
....kcccccck....
...kcddddddck...
..kccccccccccк..
..kkkkkkkkkkkk..""".replace("к", "k"),
"suknia": """
................
...kscsssscsk...
..kcccctccccck..
..kkkkkkkkkkkk..""",
"toga": """
................
...kssscccttk...
..kssccctttcck..
..kkkkkkkkkkkk..""",
}.items()}  # fmt: skip

# nazwa: (pierwszy wiersz, rysunek, kolor domyślny, czy pod postacią)
DODATKI = {k: (y, _w(v), kol, pod) for k, (y, v, kol, pod) in {
"okulary": (6, """
...aaaa..aaaa...
...a..aaaa..a...
...a..a..a..a...
...aaaa..aaaa...""", "gr", 0),
"ciemne": (7, """
..aaaaaaaaaaaa..
...awaa..awaa...
....aa....aa....""", "cz", 0),
"broda": (9, """
..ka........ak..
..kaaaakkaaaak..
...kaaaaaaaak...
....kkaaaakk....""", "kb", 0),
"brodka": (9, """
.....aaaaaa.....
.....a.kk.a.....
......aaaa......
....kkqaaqkk....""", "kb", 0),
"brodadluga": (9, """
..ka.aaaaaa.ak..
..kaaaakkaaaak..
...kaaaaaaaak...
....kaaaaaak....
....kaaaaaak....
.....kaaaak.....
......kkkk......""", "sz", 0),
"wasy": (9, """
.....aaaaaa.....
....a..kk..a....""", "kb", 0),
"zarost": (10, """
...qqqq..qqqqk..
...kqqqqqqqqk...""", "kb", 0),
"maska": (9, """
..kaaaaaaaaaak..
..kaaaaaaaaabk..
...kaaaaaabbk...""", "gn", 0),
"domino": (6, """
..kaaaaaaaaaak..
..ka..aaaa..ak..
..kb..baab..bk..
....bb....bb....""", "cz", 0),
"opaska": (4, """
..kaawwwwwwaak..
..kaawkwwkwabk..""", "gn", 0),
"przepaska": (5, """
..kaaaaaaaaabk..""", "cw", 0),
"okopaska": (5, """
...kkk..........
......kk..kkkk..
........kkkkkk..
..........kkkk..""", "cz", 0),
"kapelusz": (0, """
....kkkkkkkk....
...kaaaaaaaak...
...kaaaaaaaak...
...kbbbbbbbbk...
.kkkkkkkkkkkkkk.
kaaaaaaaaaaaaabk
.kkkkkkkkkkkkkk.""", "br", 0),
"cylinder": (0, """
...kkkkkkkkkk...
...kaawaaaaak...
...kaawaaaaak...
...krrrrrrrrk...
.kkkkkkkkkkkkkk.
.kaaaaaaaaaaaak.
..kkkkkkkkkkkk..""", "cz", 0),
"kowboj": (0, """
.....kk..kk.....
....kaakkaak....
....kaaaaaak....
kk..kbbbbbbk..kk
kakkkaaaaaakkkak
.kaaaaaaaaaaaak.
..kkkkkkkkkkkk..""", "jb", 0),
"czapka": (1, """
....kkkkkkkk....
...kaaaaaaaak...
..kaaaaaaaaaak..
..kaaaaaaaaaakkk
..kkbbbbbbbbbbbk
...kkkkkkkkkkkk.""", "cw", 0),
"beret": (0, """
.......kk.......
...kkkkaakkkk...
..kaaaaaaaaaak..
.kaaaaaaaaaaabk.
..kkbbbbbbbbkk..""", "cz", 0),
"welniana": (0, """
.......ww.......
....kkkwwkkk....
...kaaaaaaaak...
..kaaaaaaaaaak..
..kabababababk..
..kkkkkkkkkkkk..""", "gr", 0),
"policja": (1, """
...kkkkkkkkkk...
..kaaaaaaaaaak..
..kaaaazzaaaak..
...kbbbbbbbbk...
..kkkkkkkkkkkk..""", "gn", 0),
"kaptur": (0, """
.....kkkkkk.....
...kkaaaaaakk...
..kaaaaaaaaaak..
.kaaaaaaaaaaaak.
.kaaabbbbbbaaak.
.kaab......baak.
.kab........bak.
.kab........bak.
.kab........bak.
.kab........bak.
.kaab......baak.
.kaaab....baaak.
.kaaaakkkkaaaak.""", "cz", 0),
"chusta": (1, """
....kkkkkkkk....
...kaaaaaaaak...
..kaaaaaaaaaak..
.kaaab....baaak.
.kaab......baak.
.kab........bak.
.kab........bak.
.kab........bak.
.kab........bak.
.kaa........aak.
.kaaak....kaaak.
.kaaaakkkkaaaak.""", "be", 0),
"helm": (1, """
....kkkkkkkk....
...kaawaaaaak...
..kaawaaaaaabk..
..kaaaaaaaaabk..
..kkkkkkkkkkkk..
..ka..kaak..bk..
..ka...kk...bk..
..ka........bk..""", "sz", 0),
"helmzloty": (0, """
.....krrrrk.....
....krrrrrrk....
...kaawaaaaak...
..kaawaaaaaabk..
..kaaaaaaaaabk..
..kkkkkkkkkkkk..
..ka..kaak..bk..
..ka...kk...bk..
..ka........bk..""", "zl", 0),
"pilot": (1, """
....kkkkkkkk....
...kaaaaaaaak...
..kaaaaaaaaaak..
..kkwwwkkwwwkk..
..kkwwwkkwwwkk..
..kbkkkkkkkkbk..
..kb........bk..
..kb........bk..
..kb........bk..
..kk........kk..""", "br", 0),
"rogi": (0, """
kk............kk
kwk..........kwk
kwwkk......kkwwk
.kwwk......kwwk.
..kk........kk..""", "bi", 0),
"rozki": (0, """
...k........k...
..kak......kak..
..kaak....kaak..
...kk......kk...""", "cz", 0),
"korona": (0, """
...k...kk...k...
..kak.kaak.kak..
..kaakaaaakaak..
..kaaraaaaraak..
..kkkkkkkkkkkk..""", "zl", 0),
"uszykota": (0, """
..k..........k..
.kak........kak.
.kaakk....kkaak.
.kabak....kabak.""", "cz", 0),
"uszykrolika": (0, """
...kk......kk...
..kaak....kaak..
..kabk....kbak..
..kabk....kbak..""", "bi", 0),
"sluchawki": (0, """
....aaaaaaaa....
...a........a...
..a..........a..
.a............a.
.a............a.
.a............a.
kaak........kaak
kabk........kbak
kabk........kbak
kaak........kaak""", "cw", 0),
"kwiat": (2, """
...a............
..aza...........
...a............""", "ro", 0),
"kokarda": (0, """
.....kk..kk.....
....kaakkaak....
....kaabbaak....
.....kk..kk.....""", "cw", 0),
"spinka": (4, """
...aa...........
...aa...........""", "zo", 0),
"szpila": (1, """
.zz.........zz..
..zz.......zz...""", "zl", 0),
"kosmyk": (3, """
......aaaa......
......aaaa......
.......aa.......
.......a........""", "zo", 0),
"blizna": (8, """
...........r....
..........r.....
...........r....""", "cw", 0),
"bliznaoko": (5, """
...........r....
...........r....
...........r....
................
...........r....
...........r....""", "cw", 0),
"piegi": (9, """
...q.q....q.q...""", "br", 0),
"wasiki": (9, """
...q........q...
...qq......qq...""", "br", 0),
"rumience": (9, """
...pp......pp...""", "ro", 0),
"usta": (10, """
......rrrr......""", "cw", 0),
"aureola": (0, """
....zzzzzzzz....""", "zl", 0),
"astronauta": (0, """
...kkkkkkkkkk...
..kwwwwwwwwwwk..
.kw..........wk.
kw............wk
kw............wk
kw............wk
kw............wk
kw............wk
kw............wk
kw............wk
kw............wk
.kw..........wk.
..kwwwwwwwwwwk..""", "bi", 0),
"kula": (0, """
....kkkkkkkk....
...kaaaaaaaak...
..kawwaaaaaaak..
.kawwaaaaaaaaak.
.kawaaaaaaaaaak.
.kaaaaaaaaaaaak.
.kaaaaaaaaaaaak.
.kaaaaaaaaaaabk.
.kaaaaaaaaaaabk.
..kaaaaaaaaabk..
..kbaaaaaaabbk..
...kbbbbbbbbk...
....kzzzzzzk....""", "bk", 0),
"turban": (1, """
.....kkkkkk.....
...kkaarraakk...
..kaabaabaabak..
..kabaabaabaak..
..kkkkkkkkkkkk..""", "bi", 0),
"wieniec": (3, """
..l..........l..
.lll.l....l.lll.
..lzllzllzllzl..""", "zi", 0),
"tatuaz": (4, """
.......aa.......
.......aa.......""", "cw", 0),
"mentat": (10, """
......aaaa......
.......aa.......""", "bo", 0),
"pas": (6, """
..aaaaaaaaaaaa..
..aa..aaaa..aa..
..aa..aaaa..aa..
..aaaaaaaaaaaa..""", "cz", 0),
"podkrazone": (6, """
...kkkk..kkkk...
...k..k..k..k...
...k..k..k..k...
....kk....kk....""", "cz", 0),
"plaster": (8, """
......wwww......
......wwww......""", "bi", 0),
"szwy": (8, """
...........r....
..........rrr...
...........r....""", "cw", 0),
"antenki": (0, """
.ka..........ak.
kaaa........aaak
.kakk......kkak.""", "ro", 0),
"kominiarka": (1, """
....kkkkkkkk....
...kaaaaaaaak...
..kaaaaaaaaaak..
..kaaaaaaaaaak..
..kaaaaaaaaaak..
..kaaaaaaaaaak..
..ka..aaaa..ak..
..ka..aaaa..ak..
..kaaaaaaaaabk..
..kaaakkkkaabk..
...kaaaaaabbk...
....kbbbbbbk....""", "cg", 0),
"kaptnocny": (0, """
..k..........k..
..kk........kk..
..kakkkkkkkkak..
..kaaaaaaaaaak..
..kaaaaaaaaaak..
..kaaaaaaaaaak..
..kakkaaaakkak..
..ka..aaaa..ak..
..kab......bak..
..ka........ak..
..k..........k..""", "cz", 0),
"pajak": (1, """
....kkkkkkkk....
...krrkrrkrrk...
..krrrrkkrrrrk..
..krkrrrrrrkrk..
..krrrrrrrrrrk..
..krkkkrrkkkrk..
..krkwwkkwwkrk..
..krkwwkkwwkrk..
..krrkkrrkkrrk..
..krkrrkkrrkrk..
...krrrrrrrrk...
....kkrrrrkk....""", "cw", 0),
"blazen": (0, """
zk............kz
akk..kkkkkk..kbb
aaakkaaabbbkkbbb
kaaaaaaabbbbbbbk
.kaaaaaabbbbbbk.
..kkzkkzzkkzkk..""", "cw", 0),
"maskapustego": (4, """
........kwwwwk..
........wrwwwk..
........wrwwwwk.
........wkkkwwk.
........wkzkwwk.
........wwwwwwk.
........kwkwkk..""", "bi", 0),
"brwi": (6, """
...aaa....aaa...""", "kb", 0),
"nos": (8, """
.......qq.......
......qqqq......
......qqqq......""", "kb", 0),
"zeby": (10, """
.....kwwwwk.....
......kkkk......""", "bi", 0),
"usmiech": (10, """
......mmmm......
.......mm.......""", "cz", 0),
"miecz": (0, """
..............kk
.............kak
............kak.
...........kwk..""", "br", 1),
"miecze": (0, """
kk............kk
kak..........kak
.kakk......kkak.
..kk........kk..""", "gr", 1),
"gitara": (1, """
.............kkk
............kaak
.............kak
.............kwk
.............kwk
.............kwk
.............kwk
.............kwk
.............kwk
.............kwk
.............kwk
.............kwk
.............kwk""", "cw", 1),
"skrzydla": (3, """
kk............kk
kakk........kkak
kaaak......kaaak
kabaak....kaabak
.kabk......kbak.
kaabk......kbaak
kabk........kbak
.kkk........kkk.""", "zi", 1),
"ramiona": (4, """
kkk..........kkk
kak..........kak
.kak........kak.
..kk........kk..
kkk..........kkk
kakk........kkak
.kak........kak.""", "sz", 1),
"siatka": (11, """
............kkk.
...........kzznk
...........kwzwk
...........knnzk
............kkk.""", "zo", 0),
"kosz": (11, """
............kkk.
...........kojok
...........kjojk
...........kojok
............kkk.""", "po", 0),
"noga": (11, """
............kkk.
...........kwwwk
...........kwkwk
...........kwwwk
............kkk.""", "bi", 0),
"ksiazka": (11, """
kkkkk
kawak
kaaak
kaaak
kkkkk""", "cw", 0),
"kubek": (11, """
.w.w.
kkkk.
kaakk
kaakk
kkkk.""", "bi", 0),
"pistolet": (12, """
kkkkk
kaaak
kakkk
kk...""", "gr", 0),
"mikrofon": (11, """
.kkk.
kaaak
kaaak
.kwk.
..k..""", "gr", 0),
"lisc": (11, """
..kkk
.klak
klalk
kalk.
kkk..""", "zi", 0),
"klucz": (11, """
k.k..
kakk.
.kakk
..kak
...kk""", "sz", 0),
"diament": (11, """
.kkk.
kwaak
kaaak
.kak.
..k..""", "ma", 0),
"pedzel": (11, """
...kk
..kak
.kjk.
kjk..
kk...""", "ni", 0),
"noz": (11, """
...kk
..kwk
.kwk.
kjk..
kk...""", "sz", 0),
"telefon": (11, """
.kkk.
.kwk.
.kwk.
.kak.
.kkk.""", "gr", 0),
"walizka": (11, """
.kkk.
kkkkk
kaaak
kazak
kkkkk""", "br", 0),
"mlotek": (11, """
kkkk.
kaaak
kkjkk
.kjk.
.kkk.""", "sz", 0),
"szachy": (11, """
.kkk.
.kwk.
.kwk.
kwwwk
kkkkk""", "bi", 0),
"plomien": (11, """
..k..
.kok.
kozok
kzwzk
.kkk.""", "po", 0),
"kostka": (11, """
kkkkk
kkwkk
kwwwk
kkwkk
kkkkk""", "bi", 0),
"aparat": (11, """
.kkk.
kkkkk
kawak
kaaak
kkkkk""", "gr", 0),
"serce": (11, """
.k.k.
krkrk
krrrk
.krk.
..k..""", "cw", 0),
"kartka": (11, """
kkkkk
kwwwk
kwkwk
kwwwk
kkkkk""", "bi", 0),
"tarcza": (11, """
.kkk.
kawak
kwzwk
kawak
.kkk.""", "cw", 0),
"luk": (11, """
kk...
kjkk.
k.kjk
kjkk.
kk...""", "br", 0),
"roza": (11, """
.kkk.
karak
kraak
.klk.
..lk.""", "cw", 0),
}.items()}  # fmt: skip

# Figurki rysowane w całości: (paleta, rysunek). Litery z palety są tylko dla danej figurki.
CALE = {k: (p, _w(v)) for k, (p, v) in {
"naruto": ({"y": "#ffc42e", "o": "#f08a1c", "s": "#ffd9b0", "b": "#3566c8", "w": "#ffffff", "g": "#c9d3e0", "e": "#3566c8"}, """
...k..k..k..k...
..kykkykkykkyk..
..kyykyyyykyyk..
.kkyyyyyyyyyykk.
.kyyyyyyyyyyyyk.
.kbbggggggggbbk.
.kbbgkggkkggbbk.
.kkggggggggggkk.
..kssssssssssk..
..kswksssskwsk..
.kkswesssseskkk.
..kooksssskook..
...kssskksssk...
..kooksssskook..
.koookooookoook.
.kkkkkkkkkkkkkk."""),
"kaneki": ({"h": "#4a4a63", "s": "#f7dcc8", "r": "#ff3b4e", "w": "#ffffff", "m": "#15101f", "u": "#15101f"}, """
....kkkkkkkk....
...khhhhhhhhk...
..khhhhhhhhhhk..
.khhhhhhhhhhhhk.
.khhhshhhhshhhk.
.khhsshhsshsshk.
.khsswkssmmmshk.
.khsswkssmrmshk.
..ksssssssmsskk.
..kmmmmmmmmssk..
..kmwkwkwkmmk...
...kmmmmmmmk....
....kkssskk.....
...kuukkkuuk....
..kuuuuuuuuuk...
..kkkkkkkkkkk..."""),
"maomao": ({"h": "#2f6b57", "g": "#8fd14f", "s": "#ffdfc4", "e": "#3f8fd6", "f": "#d98a6a", "c": "#7cc7a5"}, """
.......kk.......
......kggk......
.kk..kggkk..kk..
khhkkkggkkkkhhk.
khhhhhkkhhhhhhk.
.khhhhhhhhhhhk..
.khhshhshhshhk..
khhsshsshssshhk.
khssekssskesshk.
khssekssskesshk.
.ksfsfsssssssk..
.kkssskkssskkk..
.khkkssssskkhk..
.khkcckckcckhk..
..kcccckccccck..
..kkkkkkkkkkkk.."""),
"geralt": ({"h": "#eef1f7", "g": "#b9c2d6", "s": "#f0cfae", "y": "#ffb400", "r": "#c23a4a", "d": "#5a5870", "b": "#8a5a34"}, """
kk............kk
kdk..kkkkkk..kdk
.kdkkhhhhhhkkdk.
..kkhhhhhhhhkk..
..khhhhhhhhhhk..
..khhshhhhshhk..
.khhsssssssrhhk.
.khskkssskkrshk.
.khsykssskysshk.
.khssssssssrshk.
.khggsskkssgghk.
.khkggggggggkhk.
..k.kkggggkk.k..
...kddkkkkddk...
..kdddbddbdddk..
..kkkkkkkkkkkk.."""),
"rocky": ({"a": "#c79a6b", "b": "#9a6f4b", "c": "#e9c79b", "n": "#58e0d0"}, """
..........nnnn..
......kk..n..n..
.....kcck.n..n..
.....kcaknn.nn..
.....kaaknn.nn..
.kkk.kaak.......
kcaakkaakkkkkk..
kakaaccccaakaak.
kakkacccaaabkak.
kakkaaccaabbkak.
kak.kaaaabbkkakk
kak.kaabbbbk.kak
kkk.kakkkkak.kak
...kaak.kaak.kkk
...kak...kak....
...kkk...kkk...."""),
"owieczka": ({"r": "#e02f45", "w": "#ffffff", "g": "#d9d3e6", "d": "#3b3050", "p": "#ff9fb0"}, """
...k...kk...k...
..krk.krrk.krk..
..krrkrrrrkrrk..
..krrrwwwwrrrk..
..krrwwkkwwrrk..
..kkkkkkkkkkkk..
.kwwwwwwwwwwwwk.
kkwwwddddddwwwkk
kpkwddddddddwkpk
.kkwdwwddwwdwkk.
.kwwdwwddwwdwwk.
.kgwddddddddwgk.
..kwwdwwwwdwwk..
..kggwwwwwwggk..
...krrrkkrrrk...
...kkkkkkkkkk..."""),
"wyznawca": ({"a": "#e8a25a", "b": "#c97d3c", "r": "#c9303f", "w": "#ffffff", "p": "#ff9fb0"}, """
................
.kkk........kkk.
kaaak......kaaak
kapakkkkkkkkapak
kaaaaaaaaaaaaaak
.kkaaaaaaaaaakk.
..kaaaaaaaaaak..
..kawkaaaakwak..
..kakkaaaakkak..
..kpaaakkaaapk..
..kaaaaaaaaabk..
...kkaaaaaakk...
..krrrkkkkrrrk..
.krrrrrrrrrrrrk.
.krrrrwrrwrrrrk.
.kkkkkkkkkkkkkk."""),
"czerw": ({"a": "#d8a868", "b": "#a87840", "c": "#f0cf98", "d": "#4a2030", "w": "#fff6e0", "p": "#e9c48a"}, """
....kkkkkkkk....
..kkccaaaaabkk..
.kcaakkkkkkaabk.
.kaakwdwdwdkabk.
kcakwddddddwkabk
kaakddwddwddkabk
kaakwddddddwkabk
kaakddwddwddkbbk
.kaakwdwdwdkabk.
.kcaakkkkkkabbk.
..kccaaaaabbbk..
..kkkkkkkkkkkk..
..kcaaaaaaabbk..
.pkkkkkkkkkkkkp.
pppcaaaaaaabbppp
pppppppppppppppp"""),
"godzilla": ({"a": "#5c6675", "b": "#424a58", "c": "#8593a6", "n": "#8fdcff", "w": "#ffffff", "y": "#ffd873"}, """
.............n..
....kkkkkk..knk.
...kaaaaaakkknnk
..kacaaaaaakknk.
..kaaakyaaakknnk
.kaaaaakaaaaknk.
.kwkwkaaaaaaknnk
..kkkkkaaaabknk.
.kwkwkaaaaabknnk
.kaaaaaaaaabknk.
..kkkkaaaaabbknk
.kk.kaaccaabbkk.
.kakkacccaabbbk.
..kkaaaccaabbbbk
...kaaaaaabbbbbk
...kkkkkkkkkkkkk"""),
"heptapod": ({"a": "#4d5068", "b": "#363850", "c": "#7a7f9c", "i": "#15101f"}, """
.....kkkkkk.....
...kkccaaaakk...
..kccaaaaaaabk..
..kcaaaaaaaabk..
..kcaaaaaaaabk..
..kaaaaaaaabbk..
...kaaaaaabbk...
..kkakaakabkkk..
.kakkakaakbkkbk.
kak.kakaakbk.kbk
kak.kakkakbk.kbk
kak.kak.kakbk.kk
kk..kak.kak.kbk.
...kak...kak.kbk
...kk.....kk..kk
iii..iiii..iii.."""),
"chocobo": ({"a": "#ffd23f", "b": "#e0a020", "o": "#f08a1c", "w": "#ffffff", "e": "#3fa0e0"}, """
......k.k.......
.....kakak......
....kkaaakk.....
...kaaaaaaak....
..kaaaaaaaaak...
..kaakwaaaaak...
..kaakeaaaaakk..
.kkaaaaaaaaaaak.
koookkaaaaaaaaak
koooookaaaaaaabk
.kkkookaaaaaabbk
...kkkaaaakaabbk
....kaaaakbbkabk
....kaaaaakkabbk
.....kaaaaaabbk.
......kkkkkkkk.."""),
"kon": ({"a": "#e8a33c", "b": "#b8702a", "c": "#ffe0a8", "w": "#ffffff"}, """
..kkk......kkk..
.kbbbkkkkkkbbbk.
.kbbbbbbbbbbbbk.
kbbkaaaaaaaakbbk
kbkaaaaaaaaaakbk
kbkaaaaaaaaaakbk
kbkakkaaaakkakbk
kbkakwaaaawkakbk
kbkaaacccaaaakbk
kbkaaccckccaakbk
.kkaacckkkcaakk.
.kbkaackkkcakbk.
..kkkaacccakkk..
...kaakkkkaak...
..kaaaaccaaaak..
..kkkkkkkkkkkk.."""),
"tonchan": ({"a": "#7fa08a", "b": "#55745f", "c": "#cfe0c0", "w": "#ffffff", "p": "#f4b0a8"}, """
................
....kkkkkk......
..kkbabababkk...
.kbababababakk..
.kababababbbakk.
kbababababaabaak
kababababkaaaaak
kbabababkaawkaak
kabababakaakkppk
kkkkkkkkaaaapkpk
.kaacccckaaapppk
kaakcccccckkkkkk
kak.kkkkkkaak...
kk....kaak.kk...
.......kk.......
................"""),
"minion": ({"a": "#ffd53d", "b": "#dba31f", "n": "#3c62b4", "m": "#2b4687", "g": "#b9c2d0", "e": "#7a4b2e", "w": "#ffffff", "h": "#2a2140"}, """
.....h.hh.h.....
.....kkkkkk.....
...kkaaaaaakk...
..kaaaaaaaaabk..
..kakkkaakkkbk..
..kkgggkkgggkk..
.kkgwwwggwwwgkk.
.kkgwewggwewgkk.
..kkgggkkgggkk..
..kakkkaakkkbk..
..kaaaaaaaaabk..
..kaaawkkwaabk..
..knaaaaaaanbk..
..knnnnnnnnnmk..
..knnnmmmmnnmk..
..kkkkkkkkkkkk.."""),
"minion1": ({"a": "#ffd53d", "b": "#dba31f", "n": "#3c62b4", "m": "#2b4687", "g": "#b9c2d0", "e": "#7a4b2e", "w": "#ffffff", "h": "#2a2140"}, """
....hhhkkhhh....
.....kkkkkk.....
...kkaaaaaakk...
..kaaaaaaaaabk..
..kaaakkkkaabk..
..kkkkggggkkkk..
.kkkkgwwwwgkkkk.
.kkkkgweewgkkkk.
..kkkgwwwwgkkk..
..kaakggggkabk..
..kaaakkkkaabk..
..kaaaaaaaaabk..
..knaawkkwanbk..
..knnnnnnnnnmk..
..knnnmmmmnnmk..
..kkkkkkkkkkkk.."""),
"bobr": ({"a": "#a86a3c", "b": "#7a4a2a", "c": "#e0b080", "w": "#ffffff", "n": "#3a2418"}, """
................
................
..kkk......kkk..
.kabakkkkkkabak.
.kaaaaaaaaaaabk.
..kaaaaaaaaaak..
..kakwaaaawkak..
..kakkaaaakkak..
.kaaaacnncaaabk.
.kaaacccccccabk.
.kaaccckkcccabk.
..kaacwwwwcabk..
..kkaakwwkaakk..
.kaaakcccckaabk.
.kaaacccccccabk.
..kkkkkkkkkkkk.."""),
"morgana": ({"a": "#2e2b3d", "w": "#ffffff", "e": "#58c8f0", "y": "#ffd23f", "p": "#f4a0b0"}, """
.kk..........kk.
kaak........kaak
kapak......kapak
kapaakkkkkkaapak
kaaaaaaaaaaaaaak
.kaaaaaaaaaaaak.
kaawwaaaaaawwaak
kaweewaaaaweewak
kawekwaaaawkewak
kaawwwwwwwwwwaak
.kawwwwkkwwwwak.
.kkwwwwwwwwwwkk.
..kkkwwwwwwkkk..
..kyyyyyyyyyyk..
..kaaaawwaaaak..
..kkkkkkkkkkkk.."""),
"redxiii": ({"a": "#c8442c", "b": "#96301f", "h": "#f08a1c", "w": "#ffffff", "y": "#ffd23f", "c": "#f0a070"}, """
.k...kkkkkk...k.
kakkkhhhhhhkkkak
kaakhhhhhhhhkaak
kabkkhhhhhhkkbak
.kaakkhhhhkkaak.
.kaaaakhhkaaaak.
.kaaaaakkaaaaak.
.kakyaaaaaakkak.
.kakkaaaaaawkak.
.kaaaacccaaaabk.
..kaacckkccabk..
..kaaccccccabk..
...kkwckkcwkk...
..kyyyyyyyyyyk..
..kaaaaaaaaabk..
..kkkkkkkkkkkk.."""),
"plotka": ({"a": "#9a5f38", "b": "#74442a", "h": "#3a2620", "w": "#ffffff", "c": "#e8c8a8"}, """
....kk...kk.....
...kakk.kakk....
...kahhhhaak....
..kaahhhhaakk...
..kaawhhaaahhk..
..kakwwaaaahhk..
..kakkwaaaaahhk.
..kaawwaaaaahhk.
.kaaawwaaaaahhk.
.kaaawwaaaabhhk.
kaaccwaaaaabhhk.
kaccccaaakabhhk.
kckccckkkkabbhk.
kcccck..kaabbhk.
.kkkk..kaaaabbhk
.......kkkkkkkkk"""),
"esquie": ({"a": "#f4f2ff", "b": "#c3bce6", "g": "#e0a92c", "n": "#6a5fb0", "w": "#ffffff", "r": "#e06a6a"}, """
.kk..........kk.
kggkkkkkkkkkkggk
kgaaaaaaaaaaaagk
.kaaaaaaaaaaaak.
kaannaaaaaannaak
kanaanaaaanaanak
kaaaaaaaaaaaaaak
kaarrakkkkarraak
kaaaakrrrrkaaabk
.kaaaakkkkaaabk.
.kkaaaaaaaaabkk.
kggkkkkkkkkkkggk
kaaabnngggnnbabk
kaaaaannnnaaaabk
kaaaaaaaaaaaabbk
kkkkkkkkkkkkkkkk"""),
"gestral": ({"a": "#c98f58", "b": "#96643a", "h": "#4a3028", "r": "#d9303f", "w": "#fff3d8", "c": "#3f9a8a"}, """
.......k........
......khk.......
.....khhhk......
.....khhrk......
......krrk......
....kkkkkkkk....
...kaaaaaaabk...
..kawwwwwwwabk..
..kawkkwkkwabk..
..kawkkwkkwabk..
..kawwwwwwwabk..
...kaawwwaabk...
....kkkkkkkk....
...kccrccrcck...
..kcccccccccck..
..kkkkkkkkkkkk.."""),
"leshy": ({"a": "#4f8a4a", "b": "#33603a", "l": "#8fd14f", "w": "#f4ead2", "r": "#c9303f", "g": "#c9b48a"}, """
.k..k......k..k.
kgkkgk....kgkkgk
.kggk.klk..kggk.
..kgkklllkkkgk..
..kklllllllllk..
.klllalllallllk.
.klaaalaaallalk.
klaaaaaaaaaaaalk
kawwwwwwwwwwwwak
kawwrrwwwwrrwwbk
.kwwwwwwwwwwwwk.
.kaaaakkkkaaabk.
..kaakwkwkkabk..
.klaaakkkkaablk.
klllaaaaaaablllk
kkkkkkkkkkkkkkkk"""),
"ratau": ({"a": "#a9a3b5", "b": "#7f788f", "p": "#f4a0b0", "c": "#6a4a8a", "w": "#ffffff"}, """
.kkk........kkk.
kaaak......kaaak
kappak....kappak
kappakkkkkkappak
.kaaaaaaaaaaaak.
..kaaaaaaaaaak..
..kakkaaaakkak..
..kakwaaaawkak..
..kaaaaaaaaaak..
..kwaaappaaawk..
...kaaakkaabk...
....kkwwwwkk....
..kccckwwkccck..
.kccccckkcccccк.
.kcccccwwcccccк.
.kkkkkkkkkkkkkk.""".replace("к", "k")),
"krolik": ({"a": "#f4f2fa", "b": "#c9c3da", "p": "#f4a0b0", "e": "#d9303f", "c": "#7a4fc4", "w": "#ffffff"}, """
...kkk....kkk...
..kapak..kapak..
..kapak..kapak..
..kapak..kapak..
..kapakkkkapak..
..kaaaaaaaaaak..
.kaaaaaaaaaaaak.
.kakeaaaaaaekak.
.kakkaaaaaakkak.
.kaaaaappaaaaak.
.kbaaakaakaaabk.
..kbaaakkaaabk..
...kkkwwwwkkk...
..kccckwwkccck..
..kcccckkcccck..
..kkkkkkkkkkkk.."""),
"frank": ({"a": "#8d8a99", "b": "#615e70", "p": "#4a475a", "e": "#ffffff", "c": "#4a475a", "w": "#e8e4d0"}, """
..kkk......kkk..
..kapk....kpak..
...kapk..kpak...
...kapk..kpak...
..kkaakkkkaakk..
..kaaaaaaaaaak..
.kaaaaaaaaaaaak.
.kaeeaaaaaaeeak.
.kakeaaaaaaekak.
.kaaaaakkaaaabk.
.kakwkwkwkwkabk.
.kakwkwkwkwkbbk.
..kkkkkkkkkkkk..
..kccccccccccck.
..kcccccccccccк.
..kkkkkkkkkkkkk.""".replace("к", "k")),
}.items()}  # fmt: skip
