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
    # Naruto
    "naruto": "=naruto | o#d9303f | o#d9303f e#f08a1c b#2a2140",
    "sasuke": "rozwiany.cz a golf.gn cz | o:kimono.sr.fi | o:plaszcz.gn.sr e:cw",
    "sakura": "bob.ro a bluza.cw zi przepaska.cw | o:kimono.cw.bi tatuaz.fi",
    "kakashi": "kolce.sr a bluza.cg cz maska.gn opaska.gn | e:cw",
    "itachi": "przedzialek.cz a golf.gr cz opaska.gn | o:plaszcz.cz.cw e:cw | o:plaszcz.cz.bi podkrazone.gr",
    "jiraiya": "fale.bi b kimono.cg.cw cz opaska.sz tatuaz.cw | ksiazka.po szpila",
    "gaara": "rozwiany.ru a bluza.bo mi podkrazone tatuaz.cw | o:plaszcz.bi.bo",
    "lee": "grzywka.cz b golf.zi cz brwi.cz | s:c e:bi blizna",
    "shikamaru": "kok.cz b bluza.zi kb | o:kimono.cg.cz kostka",
    "hinatahyuga": "dlugie.gn a bluza.lw lw | podkrazone.lw o:bluza.fi",
    "iruka": "kucyk.kb c bluza.cg kb opaska.gn blizna | ksiazka.zi",
    "konohamaru": "kolce.kb b bluza.zo kb opaska.gn | usmiech szpila",
    # Bleach
    "ichigo": "kolce.po b kimono.cz.bi kb brwi.po | miecz.gr o:plaszcz.cz.cw | maskapustego miecz.gr e:zo",
    "rukia": "bob.cz a kimono.cz.bi fi | h:bob.bk o:kimono.bi.bk",
    "byakuya": "przedzialek.cz a kimono.cz.bi gr spinka.bi | o:plaszcz.bi.cz roza.ro",
    "zaraki": "kolce.cz c kimono.cz.bi kh okopaska | -okopaska bliznaoko e:zo zeby",
    "aizen": "krotkie.br b kimono.cz.bi kb okulary.kb | -okulary h:zaczes.br o:plaszcz.cz.bi | o:plaszcz.bi.cz szpila",
    "urahara": "rozwiany.bl b kimono.cg.be gr kapelusz.zi | miecz.cw",
    "renji": "kucyk.cw b kimono.cz.bi kb przepaska.bi | miecz.gr brwi.cz",
    "ishida": "przedzialek.cz a plaszcz.bi.ni ni okulary.ni | luk.bk",
    "orihime": "dlugie.ru a bluza.bi gr kwiat.bk | szpila o:kimono.ro.bi",
    "chad": "rozwiany.kb d bluza.po kb | o:zbroja.cz ramiona.cw",
    "kon": "=kon | korona",
    "hanataro": "przedzialek.cz a kimono.cz.bi ni | walizka.zi",
    # Black Clover
    "asta": "kolce.sz b bluza.cz zi przepaska.cz | miecz.gr | rogi.cz e:cw skrzydla.cz miecz.gr",
    "yuno": "rozwiany.cz a plaszcz.gn.zo po | skrzydla.li wieniec",
    "noelle": "kitki.sr a suknia.ma.bi lw | o:zbroja.sr rozki.bk",
    "yami": "krotkie.cz c bluza.gr cz zarost | o:plaszcz.cz.bi miecz.cz",
    "magna": "irokez.gr b bluza.cz kb ciemne | plomien usmiech",
    "gauche": "boczny.sz a bluza.cz gr | tarcza.bk",
    # Magi
    "aladdin": "warkocz.ni b kimono.ni.bi ni turban.bi | rumience szpila",
    "alibaba": "rozwiany.bl b kimono.bi.cw zo | o:zbroja.zl noz",
    "morgiana": "bob.ru b toga.bi cw | przepaska.zo ramiona.sz",
    # Haikyu
    "hinata": "rozwiany.po b numer.cz.po jb siatka | usmiech | skrzydla.cz siatka",
    "kageyama": "grzywka.cz a numer.cz.po ni siatka | korona | brwi.cz -korona szpila",
    "tsukishima": "krotkie.bl a numer.cz.po zo okulary siatka | o:dres.cz.po",
    "yamaguchi": "krotkie.cg b numer.cz.po cg piegi siatka | o:dres.cz.po",
    "nishinoya": "kolce.cz b numer.po.cz jb kosmyk.zo siatka | szpila",
    "asahi": "kok.kb b numer.cz.po kb zarost siatka | przepaska.bi",
    "tanaka": "jez.gr b numer.cz.po gr siatka | zeby",
    "sugawara": "krotkie.sr a numer.cz.po jb siatka | usmiech",
    "daichi": "krotkie.kb b numer.cz.po kb siatka | o:dres.cz.po",
    "oikawa": "rozwiany.br a numer.bi.tu kb siatka | usmiech korona | -korona o:dres.tu.bi szpila",
    "kuroo": "kolce.cz b numer.cw.bi zo siatka | uszykota.cz",
    "kenma": "przedzialek.bl a numer.cw.bi zo siatka | uszykota.bl telefon",
    "bokuto": "kolce.sr b numer.bi.cz zo brwi.cz siatka | rozki.sr",
    "ushijima": "krotkie.kh b numer.bi.fi kh siatka | korona",
    # Kuroko
    "kuroko": "rozwiany.bk a numer.bi.cw bk kosz | o:numer.sr.bk | o:numer.cz.bk e:bi",
    "kagami": "kolce.bo b numer.bi.cw cw brwi.bo kosz | szpila | e:po zeby",
    "aomine": "krotkie.gn d numer.cz.ni gn kosz | usmiech | e:bk szpila",
    "akashi": "rozwiany.cw a numer.bi.bk cw kosz | e:zo | korona",
    "midorima": "krotkie.cg a numer.po.bi zi okulary kosz | o:dres.po.bi",
    "murasakibara": "przedzialek.fi a numer.bi.fi fi kosz | szpila",
    "kise": "krotkie.zo a numer.ni.bi zo kosz | blizna.ni usmiech",
    "riko": "bob.br a bluza.bi br | kartka",
    "hyuga": "krotkie.cz b numer.bi.cw cz okulary kosz | brwi.cz",
    "kiyoshi": "krotkie.br b numer.bi.cw br kosz | serce",
    "takao": "przedzialek.cz b numer.po.bi sz kosz | przepaska.po",
    # Blue Lock
    "isagi": "rozwiany.gn b numer.gn.bk ni noga | e:bk | e:li szpila",
    "bachira": "grzywka.cz b numer.gn.bk zo spinka.zo noga | rozki.zo usmiech",
    "nagi": "rozwiany.bi a numer.gn.bk gr noga | telefon",
    "barou": "kolce.cz c numer.gn.bk cw noga | korona",
    "rin": "boczny.cg a numer.gn.bk tu noga | e:mi | szpila brwi.cg",
    "chigiri": "dlugie.cw a numer.gn.bk ma noga | uszykota.cw",
    "reo": "przedzialek.fi a numer.gn.bk fi noga | domino.lw",
    "kunigami": "kolce.po b numer.gn.bk po noga | tarcza.po",
    "gagamaru": "kudly.cz b numer.gn.bk kb noga | zeby",
    "igaguri": "lysy b numer.gn.bk kb noga | tatuaz.cw",
    "ego": "grzywka.cz a bluza.cz cz okulary | kubek",
    # Tokyo Ghoul
    "kaneki": "=kaneki | u#5a0f22 m#3a0d1c | h#f4f4fb u#5a0f22 m#5a0f22",
    "touka": "boczny.gn a garnitur.cz.cw ni | uszykrolika maska.bi e:cw",
    "hide": "rozwiany.bl b bluza.po jb sluchawki.po | usmiech",
    "amon": "krotkie.cz b garnitur.gr.cw kb brwi.cz | o:plaszcz.be.gr walizka.sz",
    "rize": "dlugie.fi a suknia.bi.fi fi okulary.bo | -okulary e:cw usta ramiona.cw",
    "yoshimura": "zaczes.sr b garnitur.kb.bi jb wasy.sr | kubek",
    "tsukiyama": "boczny.fi a garnitur.cw.bi fi | domino.bi roza",
    "juuzou": "rozwiany.bi a bluza.bi cw szwy spinka.cw | noz kokarda.cw",
    "hinami": "bob.jb a bluza.ro jb | ksiazka.ni kwiat.zo",
    # Monster
    "tenma": "przedzialek.cz b fartuch.bi.ni kb | h:dlugie.cz zarost o:bluza.be walizka | o:fartuch.bi.ni serce -walizka",
    "johan": "przedzialek.bl a garnitur.gn.sr bk | e:ni ksiazka.cw | roza e:bi",
    "nina": "dlugie.bl a bluza.cw ni | pistolet",
    "lunge": "zakola.cz b garnitur.gr.cz sz | telefon",
    "grimmer": "krotkie.sr b bluza.kh gr usmiech | pilot.cw",
    "eva": "fale.bl a suknia.bo ni usta | diament",
    "dieter": "krotkie.br a bluza.ni kb noga | usmiech",
    # Vinland
    "thorfinn": "rozwiany.bl b bluza.kb br noz | h:krotkie.bl -noz brodka.bl o:bluza.be | wieniec lisc",
    "askeladd": "zaczes.bl b zbroja.sz ni broda.bl | miecz.zl o:plaszcz.bo.sz | korona.zl",
    "thorkell": "jez.bl c zbroja.br ni przepaska.br brodka.bl | rogi zeby",
    "canute": "dlugie.bl a plaszcz.ni.bi ni | h:krotkie.bl korona brodka.bl",
    "thors": "krotkie.cz b bluza.be kb broda.cz | tarcza.ni",
    "einar": "krotkie.br c bluza.zi kb przepaska.be | lisc",
    "leif": "zakola.jb c bluza.ni kb broda.jb welniana.cw | szachy",
    "bjorn": "krotkie.br b zbroja.kb kb broda.br | rogi e:cw",
    # Steins;Gate
    "okabe": "zaczes.cz b fartuch.bi.gr zo zarost | telefon | o:fartuch.bi.cw szpila",
    "kurisu": "dlugie.bo a garnitur.bi.cw fi | o:fartuch.bi.cw kubek.ma",
    "mayuri": "bob.cz a suknia.bk bk kapelusz.ni | usmiech zegar",
    "daru": "krotkie.cz b bluza.kh kb czapka.be okulary | klucz",
    "suzuha": "warkocz.jb b dres.ni.bi jb | klucz przepaska.ni",
    "moeka": "dlugie.jb a bluza.gr jb okulary | telefon",
    # K-ON!
    "yui": "bob.br a garnitur.gn.cw kb spinka.zo | gitara.cw | rumience usmiech szpila",
    "mio": "dlugie.cz a garnitur.gn.cw gr | gitara.bi",
    "ritsu": "bob.jb a garnitur.gn.cw zo przepaska.zo | usmiech ramiona.jb",
    "mugi": "fale.bl a garnitur.gn.cw ni brwi.bl | kubek.ro",
    "azusa": "kitki.cz a garnitur.gn.cw bo | gitara.cw uszykota.cz",
    "ui": "kucyk.br a garnitur.gn.cw kb | serce",
    "nodoka": "bob.kb a garnitur.gn.cw kb okulary.cw | kartka",
    "sawako": "fale.jb a bluza.be jb okulary | -okulary pas.cz e:cw o:bluza.cz",
    "tonchan": "=tonchan | korona",
    # Zielarka
    "maomao": "=maomao | c#e9dcc0 kubek | c#3566c8 szpila",
    "jinshi": "dlugie.fi a kimono.lw.bi fi szpila | korona",
    "gaoshun": "kok.cz b kimono.gn.sz kb | brwi.cz ksiazka",
    "gyokuyo": "kok.ru a kimono.mi.bi zi szpila | usta kwiat.ro",
    "xiaolan": "koki.br a kimono.be.cw kb | usmiech rumience",
    "lihaku": "kok.kb c kimono.cw.cz kb | o:zbroja.cw",
    "luomen": "zakola.sz b kimono.be.gr kb | lisc",
    # Saiki
    "saiki": "krotkie.ro a garnitur.cg.bi fi okulary.li antenki | -okulary szpila | kubek.kb",
    "nendo": "irokez.zo c bluza.cg gr nos | usmiech",
    "kaidou": "rozwiany.bk a garnitur.cg.bi cw | skrzydla.cz okopaska",
    "teruhashi": "dlugie.gn a garnitur.cg.cw ni | szpila aureola",
    "hairo": "kolce.bo c dres.cw.bi cw przepaska.bi | zeby",
    "kuboyasu": "zaczes.fi b garnitur.cg.bi fi okulary | mlotek",
    # Diuna
    "paul": "rozwiany.cz a golf.cz zi | e:ni o:plaszcz.be.cz kaptur.be | -kaptur o:plaszcz.cz.zl korona",
    "jessica": "kok.ru a suknia.gn zi | kaptur.cz tatuaz.cw e:ni",
    "chani": "rozwiany.kb c bluza.kh ni | noz przepaska.ni",
    "stilgar": "krotkie.kb c plaszcz.be.kb ni broda.kb | kaptur.be",
    "duncan": "dlugie.cz b zbroja.gr kb zarost | miecz.sz",
    "gurney": "jez.sz b zbroja.gr ni blizna | gitara.jb",
    "hawat": "zakola.sr b garnitur.gr.cz gr mentat | kartka",
    "kynes": "krotkie.cz e bluza.kh ni | kaptur.be",
    "feyd": "lysy f zbroja.cz cz | zeby noz",
    "baron": "lysy f plaszcz.cz.gr gr | o:zbroja.gr podkrazone",
    "czerw": "=czerw | p#f0b45c c#ffe0b0 | a#b8603c b#843c28 c#f0a070",
    "grace": "krotkie.jb b bluza.po ni okulary | -okulary astronauta o:dres.bi.po | -astronauta okulary kartka",
    "rocky": "=rocky | klucz | serce n#ffffff",
    "stratt": "kok.bl a garnitur.gr.cz ni | telefon",
    "louise": "dlugie.ru a bluza.po ni | kartka o:bluza.gn",
    "ian": "krotkie.kb b bluza.po kb okulary | kostka",
    "abbott": "=heptapod | i#3566c8",
    "costello": "=heptapod a#6a5f58 b#4a423e c#9a8f86 | i#d9303f",
    "deckard": "krotkie.br b plaszcz.br.fi kb | pistolet",
    "batty": "jez.pl a plaszcz.cz.gr bk | e:bi szwy | deszczyk",
    "rachael": "kok.cz a garnitur.cz.bi kb usta | o:plaszcz.be.cz",
    "pris": "rozwiany.bl a suknia.cz gr pas.cz | szpila",
    "gaff": "zaczes.cz c garnitur.be.cw ni brodka.cz | kapelusz.gn",
    "anderton": "jez.kb b garnitur.cz.gr kb | okulary.bk",
    "agatha": "jez.bl a bluza.bi ni | kaptur.gr",
    "theo": "krotkie.br b plaszcz.cg.gr kb zarost | kubek",
    "kee": "koki.cz e suknia.po kb | aureola",
    # maski
    "batman": "boczny.cz a garnitur.cz.gr ni | kaptnocny.gr o:plaszcz.cz.gr | o:plaszcz.cz.cw kaptnocny.cz e:bi",
    "selina": "krotkie.cz d golf.cz zi | uszykota.cz domino.cz",
    "riddler": "krotkie.br a bluza.kh gr okulary.be | kominiarka.cg okulary.be",
    "pingwin": "zakola.cz c garnitur.fi.bi kb blizna nos | o:plaszcz.cz.bi diament.fi",
    "gordon": "krotkie.cz e plaszcz.be.gr kb wasy.cz okulary | latarka",
    "alfred": "krotkie.gr b garnitur.gr.cz ni brodka.gr | kubek",
    "peter": "krotkie.br a bluza.ni kb | pajak o:dres.cw.ni | pajak o:zbroja.cw ramiona.zl",
    "mj": "loki.kb d bluza.gr kb | ksiazka",
    "ned": "krotkie.cz c bluza.cw kb | sluchawki.cz",
    "may": "dlugie.kb b suknia.be kb okulary.br | serce",
    "happy": "zaczes.cz b garnitur.cz.gr kb | telefon",
    "vulture": "zakola.sr b bluza.cg zi | skrzydla.cg pilot.gr",
    "mysterio": "krotkie.br b zbroja.cg ni brodka.br | kula.bk o:plaszcz.cw.zl",
    "octopus": "grzywka.br b plaszcz.cg.cz kb | ciemne ramiona.sz",
    "goblin": "krotkie.br b garnitur.cg.fi zi | s:g uszykota.fi zeby o:zbroja.fi | e:zo",
    "godzilla": "=godzilla n#6a7488 | n#9aa6ba | n#8fdcff y#ffffff",
    "koichi": "krotkie.cz b bluza.be kb | pilot.br",
    "noriko": "kok.cz a bluza.bi kb | kwiat.cw",
    "noda": "rozwiany.sz b garnitur.be.kb kb okulary | kartka",
    "donnie": "krotkie.cz a bluza.gr ni | kaptur.sz",
    "frank": "=frank | e#ffd873",
    "gretchen": "dlugie.br a bluza.cw kb | ksiazka.ni",
    # Minionki i bobry
    "gru": "boczny.cz a golf.gr.cz kb nos | pistolet.zo | h:lysy o:plaszcz.cz.gr",
    "bob": "=minion e#4f9a3d a#ffdc55 -h | korona",
    "kevin": "=minion | miecz.zl",
    "stuart": "=minion1 | gitara.jb",
    "otto": "=minion -h g#cfd6e4 zeby | usmiech",
    "scarlet": "kok.cz a suknia.cw ni usta | korona",
    "herb": "zaczes.cz a garnitur.ni.zo zi okulary | klucz",
    "nefario": "zakola.sz a fartuch.bi.cz gr ciemne | klucz",
    "belle": "loki.kb e suknia.zo kb | okulary.zo usta",
    "knuckles": "przedzialek.sz b plaszcz.br.cw kb brodka.sz | przepaska.cw zeby",
    "mabel": "bob.cz b bluza.zo kb | =bobr a#c8884c b#96603a kwiat.zo",
    "george": "=bobr | korona | korona ramiona.zl",
    "jerry": "zaczes.br b garnitur.ni.cw ni | zeby mikrofon",
    "brian": "rozwiany.kb b kimono.be.kb ni | aureola",
    "reg": "loki.cz b kimono.kb.be kb broda.kb | kartka",
    "pilat": "krotkie.sz b toga.bi.cw ni | wieniec",
    "mandy": "brak c kimono.kb.be kb nos chusta.be | brwi.cz",
    # miasto noca
    "travis": "krotkie.cz b bluza.kh kb | ciemne | h:irokez.cz pistolet",
    "iris": "dlugie.bl a suknia.cw.zo ni kapelusz.bi | -kapelusz usmiech",
    "howard": "krotkie.cz b garnitur.kh.zo kb brodka.cz okulary | diament",
    "arno": "krotkie.kb c bluza.cz kb broda.kb | telefon",
    "graham": "rozwiany.br b bluza.ni ni brodka.br | aparat",
    "lecktor": "zaczes.cz a bluza.bi kb | ksiazka | telefon -ksiazka usmiech",
    "dollarhyde": "zakola.bl b bluza.bo ni okulary | tatuaz.cw e:cw skrzydla.cw",
    "neil": "zaczes.gr b garnitur.gr.bi kb brodka.gr | walizka.cz",
    "hanna": "loki.cz b garnitur.cz.fi kb | pistolet",
    "shiherlis": "kucyk.bl b bluza.cz ni | pistolet",
    "gittes": "zaczes.br b garnitur.be.cw kb | kapelusz.be plaster",
    "evelyn": "kok.br a garnitur.cz.bi ni usta | kapelusz.cz",
    "cross": "zakola.bi b garnitur.be.kb kb | kapelusz.be",
    "daesu": "loki.cz b bluza.cz kb | zarost o:garnitur.cz.bo | ciemne mlotek",
    "mido": "bob.cz a kimono.bi.cw kb | noz",
    "woojin": "zaczes.cz b garnitur.fi.bi kb | aparat",
    "tanner": "krotkie.kb b bluza.zi ni broda.kb | kowboj.jb",
    "toby": "rozwiany.kb b bluza.be ni wasy.kb | kartka",
    "marcus": "krotkie.bi b bluza.be ni wasy.bi kowboj.bi | ciemne",
    "bond": "krotkie.bl b garnitur.cz.cz ni | pistolet | kostka.cw -pistolet szpila",
    "vesper": "dlugie.cz a suknia.fi zi usta | diament.fi",
    "lechiffre": "krotkie.cz a garnitur.cz.gr bk bliznaoko.bo | kartka",
    "mathis": "zaczes.sz b garnitur.be.bi kb | telefon",
    "kujo": "rozwiany.cz a garnitur.cz.zo kb | roza.ro",
    "aoki": "krotkie.cz a garnitur.cz.zo kb | h:irokez.cz pedzel.cz",
    # klasyka
    "block": "krotkie.pl b zbroja.sz ni | tarcza | szachy",
    "smierc": "lysy f plaszcz.cz.cz cz kaptur.cz | szachy | kosa -szachy",
    "jons": "jez.gr b zbroja.br kb | miecz.sz blizna",
    "jof": "rozwiany.br b dres.cw.zo ni usmiech | gitara.jb",
    "mia": "warkocz.bl a kimono.ro.bi ni | kubek serce",
    "szelestowski": "zaczes.cz b garnitur.gr.cw kb | ksiazka",
    "kruszynski": "rozwiany.jb b bluza.ni ni broda.jb | okulary",
    "przysiegly8": "zaczes.gr b garnitur.bi.cz ni | kartka",
    "przysiegly3": "zakola.gr b garnitur.gr.bo kb brwi.gr | serce",
    "przysiegly9": "zakola.bi b garnitur.kb.zi ni | okulary",
    "wokulski": "krotkie.kb b garnitur.kb.cw kb wasy.kb | cylinder | roza -cylinder h:zaczes.kb",
    "izabela": "kok.bl a suknia.bi.ro ni | diament kwiat.ro",
    "rzecki": "zakola.sz b garnitur.cg.be ni wasy.sz okulary | ksiazka.zi",
    "ochocki": "rozwiany.cz b garnitur.br.be kb | klucz",
    "starski": "zaczes.bl a garnitur.fi.bi ni wasy.bl | kostka",
    "odys": "loki.kb b toga.cw.zl kb broda.kb | chusta.be o:bluza.be | -chusta korona luk",
    "penelopa": "brak c kimono.ro.bi kb chusta.bi | klebek",
    "telemach": "loki.br b toga.bi.ni kb | miecz.zl",
    "atena": "dlugie.br b zbroja.zl gr | helmzloty tarcza.zl",
    "polifem": "krotkie.kb d toga.be.kb zo cyklop broda.kb | zeby",
    "walt": "jez.bi b bluza.be ni | zarost klucz",
    "thao": "krotkie.cz b bluza.sz kb | mlotek",
    "michael": "krotkie.cz b bluza.po kb broda.cz | przepaska.cw o:bluza.kh",
    "nick": "rozwiany.bl a bluza.ni ni | przepaska.cw o:bluza.bi",
    "steven": "krotkie.br b bluza.kh kb | welniana.ni",
    "lester": "krotkie.br b garnitur.gr.bo kb | roza",
    "ricky": "krotkie.cz a bluza.cz ni welniana.cz | aparat",
    # kasety
    "szaman": "dlugie.cz c plaszcz.br.zo kb | kapelusz.cz tatuaz.tu | ciemne.cw skrzydla.fi",
    "krolik": "=krolik | korona.lw",
    "lodowy": "przedzialek.pl a plaszcz.bk.bi bk korona.bk | skrzydla.bi | okulary.bk o:dres.bi.bk",
    "mgielka": "dlugie.lw a bluza.sr lw | aureola s:h",
    "piwniczny": "kudly.kb b bluza.cz kb | gitara.ni zeby",
    "latarnik": "krotkie.sz b plaszcz.zo.gn ni brodadluga.sz policja.gn | latarka",
    "senny": "przedzialek.gr a golf.be.kb gr beret.bo | pedzel podkrazone.sz",
    "deszcz": "grzywka.gn a bluza.zo ni chusta.zo | deszczyk",
    "duet": "bob.ru a bluza.mi zi okulary | gitara.mi",
    "kasjer": "krotkie.jb b bluza.cw kb czapka.cw | gitara.cz",
    "czarny": "kok.cz a plaszcz.cz.fi fi | domino.cz szpila",
    "geek": "krotkie.br b bluza.zi kb czapka.gr okulary | sluchawki.li",
    "ksiaze": "jez.kb b dres.ni.bi kb czapka.ni | korona mikrofon -czapka",
    "producent": "rozwiany.br b bluza.fi kb | sluchawki.fi",
    "neon": "bob.ma a bluza.cz ma ciemne | o:plaszcz.cz.ma usta",
    "karmazyn": "krotkie.bo a dres.cw.zo cw blazen.cw | podkrazone.bo | korona -blazen o:plaszcz.cw.zl",
    "mellotron": "loki.gr b garnitur.bo.zo kb | okulary nuta",
    # gry
    "geralt": "=geralt | -r d#3a364e b#c9303f | y#ff6a00 szpila",
    "ciri": "kok.sr a bluza.bi zi bliznaoko.ro | miecz.zi | skrzydla.tu e:mi",
    "yennefer": "fale.cz a suknia.cz.bi fi szpila | roza.fi",
    "triss": "fale.ru a suknia.zi zi | plomien",
    "vesemir": "zaczes.sz c zbroja.br zo wasy.sz | miecze.gr",
    "jaskier": "krotkie.br b dres.fi.zo ni kapelusz.fi | gitara.jb",
    "plotka": "=plotka | siodlo",
    "joker": "kudly.cz a bluza.gr gr okulary | -okulary domino.bi o:plaszcz.cz.cw | szpila e:cw",
    "makoto": "bob.br a garnitur.cz.cw cw przepaska.br | domino.gr o:zbroja.gr",
    "futaba": "dlugie.po a bluza.cg fi okulary | sluchawki.po",
    "morgana": "=morgana | domino.cz",
    "ryuji": "kolce.zo b bluza.cw kb | domino.sz",
    "ann": "kitki.bl a bluza.bi bk | domino.cw o:suknia.cw uszykota.cw",
    "yusuke": "boczny.gn a bluza.bi gr | domino.bi pedzel",
    "sojiro": "zakola.cz b bluza.ro kb brodka.cz okulary | kubek",
    "cloud": "kolce.bl a golf.fi.gr bk | miecz.sz ramiona.gr | e:mi szpila",
    "sephiroth": "dlugie.sr a plaszcz.cz.sz mi | miecz.sz | skrzydla.cz e:li",
    "tifa": "dlugie.cz b bluza.bi bo | ramiona.cw",
    "aerith": "warkocz.jb a suknia.ro.cw zi kokarda.ro | kwiat.zo roza.zo",
    "barret": "jez.cz e bluza.kh kb broda.cz | pistolet ciemne",
    "redxiii": "=redxiii | h#ffd23f",
    "yuffie": "krotkie.cz b bluza.zi gr przepaska.sz | gwiazdka",
    "chocobo": "=chocobo | serce",
    "maelle": "kok.cw a garnitur.gn.bi bk | miecz.zl | o:plaszcz.gn.zl roza",
    "gustave": "krotkie.kb b garnitur.gn.bi kb broda.kb | ramiona.zl",
    "malarka": "dlugie.bi f suknia.cz.sr sz | pedzel aureola",
    "esquie": "=esquie | szpila",
    "lune": "dlugie.kb c bluza.gn br | tatuaz.bk aureola",
    "sciel": "koki.cz d bluza.bo zo | kartka.zo",
    "monoco": "=ratau a#6a5f58 b#4a423e p#d8bf94 c#8c2038 | pedzel.cw",
    "gestral": "=gestral | walizka",
    "owieczka": "=owieczka | r#ff2f4a d#1c1428 | szpila ksiazka",
    "leshy": "=leshy | korona.cw",
    "ratau": "=ratau | kostka",
    "wyznawca": "=wyznawca | rozki.cw",
    "leon": "boczny.jb a bluza.gn bk | o:zbroja.gn pistolet | o:plaszcz.br.cz",
    "jill": "krotkie.kb a bluza.bk ni | pistolet",
    "ada": "bob.cz a suknia.cw kb | pistolet usta",
    "dimitrescu": "fale.cz f suknia.bi.ro zo kapelusz.cz usta | roza",
    "claire": "kucyk.br a bluza.cw ni | pistolet",
    "kupiec": "lysy c plaszcz.fi.cz zo kaptur.fi maska.cz | diament.cw",
    "ethan": "krotkie.bl b bluza.kh gr | latarka",
    "marvin": "krotkie.cz e bluza.gn kb wasy.cz | policja",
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
        pid, forma = "wyznawca", 0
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


JAJKO = """
......kkkk......
....kkaaaakk....
...kaawwaaaak...
..kaawwaaaaaak..
..kawaaaaabaak..
.kaaaaaaabbbaak.
.kaaabaaaabaaak.
.kaabbbaaaaaaak.
.kaaabaaaaaaaak.
.kaaaaaaabaaaak.
.kcaaaaabbbaack.
.kcaaaaaabaaack.
..kccaaaaaacck..
...kccccccckk...
....kkkkkkk.....
................""".strip("\n").split("\n")  # fmt: skip
JAJKA_KOL = {"zwykle": ("#f4ead2", "#b8d0c8", "#d6c6a2"), "rzadkie": ("#8fdccf", "#2f8f8b", "#5cb5ab"), "epickie": ("#c9a2ff", "#7c4fd0", "#a078e0"), "legendarne": ("#ffd873", "#ff6f61", "#f0b13c")}
PEKNIECIA = [(8, 1), (7, 2), (8, 3), (9, 4), (8, 5), (7, 6), (6, 7), (7, 8), (10, 4), (11, 5), (5, 7), (4, 6), (12, 6), (3, 7), (8, 9), (7, 10)]


def siatka_jajka(rodzaj: str, postep: float) -> list:
    """Jajko pęka od góry w miarę nauki."""
    a, b, c = JAJKA_KOL[rodzaj]
    pal = {"k": KONTUR, "a": a, "b": b, "c": c, "w": "#ffffff"}
    t = [[pal.get(z) for z in w] for w in JAJKO]
    for x, y in PEKNIECIA[: int(max(0.0, min(1.0, postep)) * len(PEKNIECIA))]:
        t[y][x] = KONTUR
    return t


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
    """Adres data: do <img>. Rodzaje: postac(pid, forma, złota), cien(pid, kolor), jajko(rodzaj, postęp)."""
    if rodzaj == "jajko":
        a = (a[0], int(a[1] * len(PEKNIECIA)) / len(PEKNIECIA) + 1e-6)
    k = (rodzaj, *a)
    if k not in _pamiec:
        t = siatka_jajka(*a) if rodzaj == "jajko" else cien_figurki(siatka(a[0]), a[1]) if rodzaj == "cien" else siatka(*a)
        _pamiec[k] = "data:image/png;base64," + base64.b64encode(png(t)).decode()
    return _pamiec[k]
