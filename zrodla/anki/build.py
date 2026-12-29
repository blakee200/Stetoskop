"""Pakuje dodatek do planer/stetoskop.ankiaddon (zwykły zip z plikami w korzeniu). Wynik jest powtarzalny bajt w bajt."""

import pathlib
import zipfile

TU = pathlib.Path(__file__).resolve().parent
CEL = TU.parents[1] / "planer" / "stetoskop.ankiaddon"
with zipfile.ZipFile(CEL, "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted((TU / "stetoskop_planer").iterdir()):
        if p.suffix in (".py", ".json"):
            i = zipfile.ZipInfo(p.name, (2026, 1, 1, 0, 0, 0))
            i.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(i, p.read_bytes())
print(CEL, CEL.stat().st_size, "B")
