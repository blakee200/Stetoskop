"""Podgląd okna gry w zwykłej przeglądarce: zapisuje strony HTML z przykładowym stanem. python podglad_gry.py FOLDER [dni nauki]"""

import pathlib
import sys
from datetime import date, timedelta

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "stetoskop_planer"))
import gra  # noqa: E402
import widok_gry as W  # noqa: E402

cel, ile = pathlib.Path(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 21
cel.mkdir(parents=True, exist_ok=True)
d0 = date(2027, 1, 1)
s = gra.nowa_gra("grace", d0.isoformat(), 7)
for i in range(ile):
    dni = {(d0 + timedelta(days=j)).isoformat(): {"p": 420, "k": 180 if j < ile - 1 else 118, "pow": 120} for j in range(max(0, i - 3), i + 1)}
    f = {"dzis": (d0 + timedelta(days=i)).isoformat(), "dni": dni, "karty": {(d0 + timedelta(days=j)).isoformat(): 180 for j in range(i)} | {(d0 + timedelta(days=i)).isoformat(): 118}, "czysto": i < ile - 1, "plan": True}
    gra.rozlicz(s, f, 1798800000 + i * 86400)
s["cukierki"], s["termofory"] = 2, 1
dzis = f["dzis"]
for o in gra.oferty_wypraw(s, dzis)[:1]:
    gra.wyslij(s, o["nr"], gra.najlepsza_zaloga(s, o["typ"]), dzis)
s["wypr"][0]["p"] = s["wypr"][0]["c"] // 3
s["wyp"] = {"lampy": 2, "radar": 1}
of = next(o for o in gra.oferty_wypraw(s, dzis) if not o["wzieta"])
brak = next(i for i, p in gra.POSTACIE.items() if i not in s["postacie"] and p["r"] == 2)
s["slady"] = 40
s["zetony"] += 27
for _ in range(3):
    kaps, przy = gra.losuj(s, "staly", 10, dzis)
gra.ustaw_trop(s, brak, dzis)
s["postacie"][s["druzyna"][0]]["z"] = 0
for noc in (False, True):
    for k in ("start", *(x[0] for x in W.STRONY)):
        w = {"strona": k, "kol": "shonen", "wyp": of["nr"], "zal": gra.najlepsza_zaloga(s, of["typ"]), "kaps": kaps, "ot": set(range(7)), "przy": [x for _, x in przy]}
        h = W.strona(None if k == "start" else s, f, w)
        (cel / f"{k}{'-noc' if noc else ''}.html").write_text(f'<!doctype html><meta charset="utf-8"><style>{W.styl()}</style><body class="{"nightMode" if noc else ""}"><div id="app">{h}</div><script>function pycmd(x){{console.log(x)}}{W.JS}</script>', "utf-8")
print(cel, len(s["postacie"]), "postaci")
