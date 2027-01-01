"""Okno gry: sam szkielet (listy, liczby i przyciski) bez grafik. Wygląd powstanie osobno, dlatego nie ma tu żadnych zasad gry."""

from __future__ import annotations

import time

from aqt import mw
from aqt.qt import QCheckBox, QComboBox, QDialog, QHBoxLayout, QPushButton, QStackedWidget, Qt, QTabWidget, QTreeWidgetItem, QVBoxLayout, QWidget, qconnect
from aqt.utils import askUser, tooltip

from . import gra
from .okno import drzewo, etykieta
from .postacie import KOLEKCJE, POSTACIE, RZADKOSCI, STARTERY, TYPY

ROLA = Qt.ItemDataRole.UserRole


def pct(a: float, b: float) -> str:
    return f"{min(100, int(100 * a / b)) if b else 100}%"


class OknoGry(QDialog):
    def __init__(self, g) -> None:
        super().__init__(mw)
        self.g = g
        self.setWindowTitle("Stetoskop – kolekcja")
        self.resize(780, 620)
        self.strony = QStackedWidget()
        self.strony.addWidget(self._start())
        z = QTabWidget()
        for n, w in (("Przegląd", self._przeglad()), ("Postacie", self._postacie()), ("Jajka", self._jajka()), ("Sklep", self._sklep()), ("Odznaki", self._odznaki())):
            z.addTab(w, n)
        self.zakladki = z
        self.strony.addWidget(z)
        QVBoxLayout(self).addWidget(self.strony)
        self.odswiez()

    def _przycisk(self, tekst: str, fn) -> QPushButton:
        b = QPushButton(tekst)
        b.setAutoDefault(False)
        qconnect(b.clicked, lambda _c=False: fn())
        return b

    def _strona(self, *w) -> QWidget:
        s = QWidget()
        u = QVBoxLayout(s)
        for x in w:
            if isinstance(x, list):
                r = QHBoxLayout()
                for y in x:
                    r.addWidget(y)
                r.addStretch()
                u.addLayout(r)
            else:
                u.addWidget(x)
        return s

    # ---------- budowa

    def _start(self) -> QWidget:
        b = []
        for i in STARTERY:
            p = POSTACIE[i]
            b.append(self._przycisk(f"{p['formy'][0]} ({TYPY[p['typ']]})", lambda i=i: self.g.zacznij(i)))
        w = self._strona(
            etykieta(
                "<h3>Wybierz pierwszą postać</h3>Każda karta w Anki, także na telefonie, daje punkty. Punkty trenują drużynę, wykluwają jajka i osłabiają napotkane postacie, "
                "które możesz wtedy dołączyć do kolekcji. Ocena karty nie ma znaczenia, więc odpowiadaj szczerze.<br><br>Umysł wygrywa z Siłą, Siła z Cieniem, a Cień z Umysłem."
            ),
            b,
        )
        w.layout().addStretch()
        return w

    def _przeglad(self) -> QWidget:
        self.e_gracz, self.e_dzien, self.e_walka = etykieta(), etykieta(), etykieta()
        self.t_log = drzewo(["Kiedy", "Ostatnie zdarzenia"], 1)
        self.c_dymki = QCheckBox("Pokazuj nagrody w trakcie nauki")
        self.c_dymki.setChecked(self.g.dymki)
        qconnect(self.c_dymki.toggled, lambda on: self.g.L.ust.update(gra_dymki=on))
        return self._strona(self.e_gracz, self.e_dzien, self.e_walka, self.t_log, [self.c_dymki, self._przycisk("Zacznij od nowa…", self._od_nowa)])

    def _postacie(self) -> QWidget:
        self.e_druzyna = etykieta()
        self.t_post = drzewo(["Postać", "Rzadkość", "Typ", "Poziom", "Gwiazdki", "Skąd"], 0)
        self.t_post.setRootIsDecorated(True)
        self.c_brak = QCheckBox("Pokaż też brakujące")
        qconnect(self.c_brak.toggled, lambda _on: self._wypelnij_postacie())
        b = [self._przycisk(f"Do drużyny: {i + 1}.", lambda i=i: self._na_postaci(lambda s, p: gra.ustaw_druzyne(s, p, i))) for i in range(3)]
        return self._strona(self.e_druzyna, self.t_post, [*b, self._przycisk("Daj cukierek", lambda: self._na_postaci(gra.uzyj_cukierka)), self.c_brak])

    def _jajka(self) -> QWidget:
        self.e_jajka = etykieta()
        self.t_jajka = drzewo(["Jajko", "Kolekcja", "Postęp", ""], 0)
        return self._strona(self.e_jajka, self.t_jajka, [self._przycisk("Przełóż na początek", self._jajko_pierwsze), self._przycisk("Ogrzej pierwsze (termofor)", lambda: self.g.akcja(lambda s: gra.uzyj_termoforu(s, self._dzis())))])

    def _sklep(self) -> QWidget:
        self.e_sklep = etykieta()
        self.b_sklep = {k: self._przycisk(f"{n}: {c} monet", lambda k=k: self._kup(k)) for k, (n, c) in gra.SKLEP.items()}
        self.b_postac = self._przycisk("", lambda: self._kup("postac"))
        self.k_kol = QComboBox()
        self.k_bilet = QComboBox()
        for i, r in enumerate(RZADKOSCI):
            self.k_bilet.addItem(f"od rzadkości: {r} ({gra.CENA_BILETOW[i]} bil.)", i)
        qconnect(self.k_bilet.activated, lambda i: self.g.akcja(lambda s: s.update(min_bilet=i)))
        w = self._strona(
            self.e_sklep, [self.b_postac], [self.b_sklep["zwykle"], self.b_sklep["rzadkie"]], [self.b_sklep["wybrane"], self.k_kol],
            [self.b_sklep["bilet"], self.b_sklep["cukierek"], self.b_sklep["termofor"]], [etykieta("Na kogo wydawać bilety:"), self.k_bilet],
        )  # fmt: skip
        w.layout().addStretch()
        return w

    def _odznaki(self) -> QWidget:
        self.t_odzn = drzewo(["", "Odznaka", "Za co"], 2)
        return self._strona(self.t_odzn)

    # ---------- wypełnianie

    def _dzis(self) -> str:
        return gra.dzis_anki(mw.col)

    def odswiez(self) -> None:
        s = self.g.s
        self.strony.setCurrentIndex(1 if s else 0)
        if not s or not self.g.f:
            return
        f, n = self.g.f, gra.poziom_gracza(s["pkt"])
        self.e_gracz.setText(
            f"<b>Poziom gracza {n}</b>, do następnego {gra.prog_gracza(n + 1) - s['pkt']} pkt · postacie {len(s['postacie'])} z {len(POSTACIE)}<br>"
            f"Monety {s['monety']} · bilety {s['bilety']} · cukierki {s['cukierki']} · termofory {s['termofory']}<br>"
            f"Dni nauki z rzędu: {s['seria'][0]} (rekord {s['seria'][2]}), wolne dni w zapasie: {s['seria'][1]}"
        )
        b = gra.boss(s, f, gra.tydzien(f["dzis"]))
        self.e_dzien.setText(
            "<b>Zadania na dziś</b><br>" + "<br>".join(f"{'✓' if ok else '○'} {nazwa}" + (f": {jest} z {cel} kart" if cel > 1 else "") for _, nazwa, ok, jest, cel in gra.zadania(s, f, f["dzis"]))
            + f"<br><b>Przeciwnik tygodnia</b>: {POSTACIE[b['id']]['formy'][-1]}, {b['jest']} z {b['hp']} kart" + (" ✓" if b["jest"] >= b["hp"] else "")
        )  # fmt: skip
        sp = s["spot"]
        if sp:
            p = POSTACIE[sp["id"]]
            self.e_walka.setText(f"<b>Spotkanie</b>: {p['formy'][0]} ({RZADKOSCI[p['r']]}, {TYPY[p['typ']]}), poziom {sp['n']}, zostało {pct(sp['hp'], sp['max'])} sił" + (" · już w kolekcji" if sp["id"] in s["postacie"] else f" · dołączy za bilety: {gra.CENA_BILETOW[p['r']]}"))
        else:
            self.e_walka.setText("<b>Spotkanie</b>: pojawi się przy następnej karcie")
        self.t_log.clear()
        for t, x in reversed(s["log"]):
            self.t_log.addTopLevelItem(QTreeWidgetItem([time.strftime("%d.%m %H:%M", time.localtime(t)), x]))
        self._wypelnij_postacie()
        self._wypelnij_jajka()
        self._wypelnij_sklep()
        self.t_odzn.clear()
        for i, (nazwa, opis, *_r) in sorted(gra.ODZNAKI.items(), key=lambda x: x[0] not in s["odzn"]):
            self.t_odzn.addTopLevelItem(QTreeWidgetItem(["✓" if i in s["odzn"] else "", nazwa, opis]))

    def _wypelnij_postacie(self) -> None:
        s, t = self.g.s, self.t_post
        if not s:
            return
        zazn = t.currentItem().data(0, ROLA) if t.currentItem() else None
        zwiniete = {t.topLevelItem(i).data(0, ROLA) for i in range(t.topLevelItemCount()) if not t.topLevelItem(i).isExpanded()}
        t.clear()
        self.e_druzyna.setText("<b>Drużyna</b>: " + ", ".join(f"{i + 1}. {o['nazwa']} (poz. {o['poziom']})" for i, o in enumerate(gra.opis(s, p) for p in s["druzyna"])) + f" · miejsc {gra.miejsca(s, gra.DRUZYNA)} z 3")
        otwarte = gra.kolekcje(s)
        for k, (nazwa, poz, lista) in KOLEKCJE.items():
            op = [gra.opis(s, x[0]) for x in lista]
            g = QTreeWidgetItem([f"{nazwa}: {sum(o['ma'] for o in op)} z {len(op)}" + ("" if k in otwarte else f" (od poziomu {poz})")])
            g.setData(0, ROLA, k)
            t.addTopLevelItem(g)
            for o in sorted(op, key=lambda o: (not o["ma"], -o["r"], -o["poziom"])):
                if not o["ma"] and not self.c_brak.isChecked():
                    continue
                i = QTreeWidgetItem([o["nazwa"] + (" (złoty wariant)" if o["zlota"] else ""), RZADKOSCI[o["r"]], TYPY[o["typ"]], str(o["poziom"]) if o["ma"] else "brak", "★" * o["gw"], o["z"]])
                i.setDisabled(not o["ma"])
                i.setData(0, ROLA, o["id"])
                if o["ma"]:
                    i.setToolTip(0, " → ".join(x if j <= o["forma"] else "?" for j, x in enumerate(o["formy"])) + (f"\nDo następnego poziomu: {o['nast'] - o['xp']}" if o["nast"] else ""))
                g.addChild(i)
                if o["id"] == zazn:
                    t.setCurrentItem(i)
            g.setExpanded(k not in zwiniete)

    def _wypelnij_jajka(self) -> None:
        s, t = self.g.s, self.t_jajka
        ile = gra.miejsca(s, gra.INKUBATORY)
        self.e_jajka.setText(f"Jajka w inkubatorach wykluwają się od nauki. Miejsc: {ile} z 3, zajmują je pierwsze jajka z listy." + (f" Następne miejsce na poziomie gracza {gra.INKUBATORY[ile]}." if ile < 3 else ""))
        t.clear()
        for i, j in enumerate(s["jajka"]):
            w = QTreeWidgetItem([gra.JAJKA[j["r"]][0], KOLEKCJE[j["k"]][0] if j["k"] else "dowolna otwarta", f"{j['p']} z {j['c']} pkt", "w inkubatorze" if i < ile else "czeka"])
            w.setData(0, ROLA, j["n"])
            t.addTopLevelItem(w)

    def _wypelnij_sklep(self) -> None:
        s = self.g.s
        self.e_sklep.setText(f"Masz <b>{s['monety']}</b> monet.")
        o = gra.oferta(s, self._dzis())
        self.b_postac.setEnabled(bool(o))
        self.b_postac.setText(f"Postać dnia: {POSTACIE[o]['formy'][0]} ({RZADKOSCI[POSTACIE[o]['r']]}), {gra.CENA_POSTACI[POSTACIE[o]['r']]} monet" if o else "Postać dnia: wróć jutro")
        k = self.k_kol.currentData()
        self.k_kol.clear()
        for x in gra.kolekcje(s):
            self.k_kol.addItem(KOLEKCJE[x][0], x)
        self.k_kol.setCurrentIndex(max(0, self.k_kol.findData(k)))
        self.k_bilet.setCurrentIndex(s["min_bilet"])

    # ---------- działania

    def _na_postaci(self, fn) -> None:
        i = self.t_post.currentItem()
        pid = i.data(0, ROLA) if i else None
        if not pid or pid not in self.g.s["postacie"]:
            tooltip("Najpierw zaznacz swoją postać.", parent=self)
            return
        self.g.akcja(lambda s: fn(s, pid))

    def _jajko_pierwsze(self) -> None:
        i = self.t_jajka.currentItem()
        if i:
            self.g.akcja(lambda s: gra.jajko_na_poczatek(s, i.data(0, ROLA)))
        else:
            tooltip("Najpierw zaznacz jajko.", parent=self)

    def _kup(self, co: str) -> None:
        self.g.akcja(lambda s: gra.kup(s, co, self._dzis(), self.k_kol.currentData()))

    def _od_nowa(self) -> None:
        if askUser("Skasować całą kolekcję i zacząć od nowa? Tego nie da się cofnąć. Karty i postępy w Anki zostają bez zmian.", parent=self, defaultno=True):
            self.g.skasuj()
