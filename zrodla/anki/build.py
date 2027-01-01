"""Pakuje dodatek do planer/stetoskop.ankiaddon (zwykły zip z plikami w korzeniu, powtarzalny bajt w bajt)
i zapisuje planer/stetoskop-anki.json, z którego zainstalowane dodatki dowiadują się o nowej wersji."""

import hashlib
import json
import pathlib
import re
import subprocess
import zipfile

TU = pathlib.Path(__file__).resolve().parent
REPO = TU.parents[1]
CEL = REPO / "planer" / "stetoskop.ankiaddon"
OPIS = REPO / "planer" / "stetoskop-anki.json"

wersja = json.loads((TU / "stetoskop_planer" / "manifest.json").read_text("utf-8"))["human_version"]
for plik, wzor in ((TU / "stetoskop_planer" / "rdzen.py", r'^WERSJA = "(.+?)"'), (REPO / "shared" / "planer-anki.js", r"WERSJA = '(.+?)'")):
    inna = re.search(wzor, plik.read_text("utf-8"), re.M).group(1)
    if inna != wersja:
        raise SystemExit(f"{plik.name} ma wersję {inna}, a manifest.json {wersja}")

with zipfile.ZipFile(CEL, "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted((TU / "stetoskop_planer").iterdir()):
        if p.suffix in (".py", ".json", ".ttf", ".txt"):
            i = zipfile.ZipInfo(p.name, (2026, 1, 1, 0, 0, 0))
            i.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(i, p.read_bytes())
suma = hashlib.sha256(CEL.read_bytes()).hexdigest()
OPIS.write_text(json.dumps({"wersja": wersja, "sha256": suma}, indent=1) + "\n", "utf-8")
print(CEL, CEL.stat().st_size, "B, wersja", wersja)

# Dodatek aktualizuje się tylko do wyższego numeru, więc inna paczka pod wydanym już numerem nie dotarłaby do nikogo.
for g in ("origin/test", "origin/main"):
    r = subprocess.run(["git", "show", f"{g}:planer/stetoskop-anki.json"], cwd=REPO, capture_output=True, text=True)
    if r.returncode == 0 and (o := json.loads(r.stdout))["wersja"] == wersja and o["sha256"] != suma:
        print(f"UWAGA: {g} ma już inną paczkę z numerem {wersja}. Podnieś numer wersji.")
