"""Samoaktualizacja w prawdziwym Anki bez ekranu: pip install "aqt[qt6]"; python testy_aktualizacja.py
Każdy krok to osobne uruchomienie Anki na tym samym katalogu, a „strony” publiczna i testowa to foldery na lokalnym serwerze."""

import functools
import hashlib
import http.server
import io
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import threading
import zipfile

TU = pathlib.Path(__file__).resolve().parent
PACZKA = TU.parents[1] / "planer" / "stetoskop.ankiaddon"

STEROWANIE = '''
import json, os, sys, traceback
from aqt import gui_hooks, mw
from aqt.qt import QTimer
M = sys.modules["stetoskop_planer.aktualizacja"]
M.PUBLICZNA, M.TESTOWA = os.environ["PUB"], os.environ["TEST"]
M.PO_STARCIE_MS = 300
KROK = json.loads(os.environ["KROK"])

def start():
    u = mw.pm.profile.setdefault("stetoskop", {})
    u.setdefault("token_testu", "zostaje")
    if "testowe" in KROK: u["testowe"] = KROK["testowe"]
    QTimer.singleShot(1500, czekaj)

def czekaj():
    QTimer.singleShot(200, czekaj if M.A.trwa else koniec)

def koniec():
    w = {"dziala": M.WERSJA, "dysk": M.na_dysku(), "gotowa": M.A.gotowa, "ust": mw.pm.profile["stetoskop"], "wlaczony": mw.addonManager.isEnabled("stetoskop_planer")}
    try:
        P = sys.modules.get("stetoskop_planer")
        if P:
            from stetoskop_planer.okno import Okno
            o = Okno(P.L); w["okno"] = o.i_wersja.text()
            if KROK.get("zrzut"): o.show(); o.grab().save(KROK["zrzut"])
            o.hide()
    except Exception:
        w["blad"] = traceback.format_exc()
    open(os.environ["WYNIK"], "w").write(json.dumps(w))
    mw.unloadProfileAndExit()

gui_hooks.profile_did_open.append(start)
'''


def paczka(wersja: str, **podmien) -> bytes:
    """Obecny dodatek z innym numerem i ewentualnie podmienionymi plikami."""
    b = io.BytesIO()
    with zipfile.ZipFile(PACZKA) as z, zipfile.ZipFile(b, "w") as n:
        for x in z.namelist():
            t = z.read(x).decode()
            if x == "manifest.json":
                t = json.dumps({**json.loads(t), "human_version": wersja})
            n.writestr(x, podmien.get(x[:-3], t))
    return b.getvalue()


def wystaw(folder: pathlib.Path, wersja: str, p: bytes, suma: str = "") -> None:
    (folder / "planer").mkdir(parents=True, exist_ok=True)
    (folder / "planer" / "stetoskop.ankiaddon").write_bytes(p)
    (folder / "planer" / "stetoskop-anki.json").write_text(json.dumps({"wersja": wersja, "sha256": suma or hashlib.sha256(p).hexdigest()}))


def przygotuj(baza: pathlib.Path) -> None:
    from aqt.profiles import ProfileManager

    pm = ProfileManager(baza)
    pm.setupMeta()
    pm.create("Test")
    pm.setLang("pl_PL")
    pm.meta["firstRun"] = False
    pm.meta["last_addon_update_check"] = 4102444800
    pm.openProfile("Test")
    pm.save()
    d = baza / "addons21" / "stetoskop_planer"
    d.mkdir(parents=True)
    with zipfile.ZipFile(io.BytesIO(paczka("1.5"))) as z:
        z.extractall(d)
    s = baza / "addons21" / "zz_sterowanie"
    s.mkdir()
    (s / "__init__.py").write_text(STEROWANIE)


def main() -> None:
    t = pathlib.Path(tempfile.mkdtemp())
    baza, pub, test = t / "anki", t / "pub", t / "test"
    baza.mkdir(), pub.mkdir(), test.mkdir()
    przygotuj(baza)

    class H(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *_a):
            pass

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=str(t)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    adres = f"http://127.0.0.1:{srv.server_port}"

    def anki(**krok) -> dict:
        wynik = t / "wynik.json"
        wynik.unlink(missing_ok=True)
        env = {**os.environ, "QT_QPA_PLATFORM": "offscreen", "PUB": adres + "/pub", "TEST": adres + "/test", "KROK": json.dumps(krok), "WYNIK": str(wynik), "QTWEBENGINE_DISABLE_SANDBOX": "1", "NO_PROXY": "127.0.0.1", "no_proxy": "127.0.0.1", "ANKI_SINGLE_INSTANCE_KEY": "stk" + t.name}
        r = subprocess.run([sys.executable, "-c", "import aqt; aqt.run()", "-b", str(baza), "-p", "Test"], env=env, capture_output=True, text=True, timeout=120)
        assert wynik.exists(), r.stdout[-3000:] + r.stderr[-3000:]
        w = json.loads(wynik.read_text())
        assert "blad" not in w, w["blad"]
        assert w["wlaczony"] and w["ust"]["token_testu"] == "zostaje", w
        print({k: v for k, v in w.items() if k not in ("ust", "wlaczony")})
        return w

    print("strona publiczna bez pliku z wersją: nic się nie dzieje")
    w = anki()
    assert (w["dziala"], w["dysk"], w["gotowa"]) == ("1.5", "1.5", "")
    print("starsza publiczna, nowsza testowa, testowe wyłączone: bez zmian")
    wystaw(pub, "1.4", paczka("1.4")), wystaw(test, "1.10", paczka("1.10"))
    w = anki()
    assert w["dysk"] == "1.5"
    print("zła suma kontrolna i cudza paczka: bez zmian")
    wystaw(test, "1.10", paczka("1.10"), "0" * 64)
    assert anki(testowe=True)["dysk"] == "1.5"
    zla = paczka("1.11")
    wystaw(test, "1.10", zla)
    assert anki()["dysk"] == "1.5"
    print("testowe włączone: 1.10 > 1.5, do restartu działa stara")
    wystaw(test, "1.10", paczka("1.10"))
    w = anki(zrzut=os.environ.get("ZRZUT", ""))
    assert (w["dziala"], w["dysk"], w["gotowa"]) == ("1.5", "1.10", "1.10") and "1.10" in w["okno"], w
    print("po restarcie działa nowa, a po wyłączeniu testowych nie cofa się do publicznej")
    w = anki(testowe=False)
    assert (w["dziala"], w["dysk"], w["gotowa"]) == ("1.10", "1.10", ""), w
    print("publiczna z błędem przy starcie naprawia się następną")
    wystaw(pub, "1.11", paczka("1.11", gra_anki="raise RuntimeError('zepsuta')"))
    assert anki()["dysk"] == "1.11"
    wystaw(pub, "1.12", paczka("1.12"))
    w = anki()
    assert (w["dziala"], w["dysk"]) == ("1.11", "1.12") and "okno" not in w, w
    assert anki()["dziala"] == "1.12"
    print("OK")


if __name__ == "__main__":
    main()
