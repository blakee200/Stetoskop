"""Okno dodatku: logowanie, fiszki na dziś i dopasowanie zadań do talii."""

from __future__ import annotations

import time

from aqt import mw
from aqt.operations import CollectionOp, QueryOp
from aqt.qt import (
    QAbstractItemView, QCheckBox, QDialog, QDialogButtonBox, QFormLayout, QHBoxLayout, QHeaderView, QLabel, QLineEdit, QPushButton,
    QStackedWidget, Qt, QTabWidget, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget, qconnect,
)  # fmt: skip
from aqt.utils import askUser, tooltip

from . import rdzen, siec
from .aktualizacja import A

MIES = ["sty", "lut", "mar", "kwi", "maj", "cze", "lip", "sie", "wrz", "paź", "lis", "gru"]


def data(d: str) -> str:
    return f"{int(d[8:10])} {MIES[int(d[5:7]) - 1]}"


def krotko(talie: list) -> str:
    """„Kiła (2 talie)”, gdy ta sama nazwa jest w teorii i w zdjęciach."""
    n = [t.split("::")[-1] for t in talie]
    return " + ".join(x if n.count(x) == 1 else f"{x} ({n.count(x)} talie)" for x in dict.fromkeys(n))


def etykieta(tekst: str = "") -> QLabel:
    e = QLabel(tekst)
    e.setWordWrap(True)
    return e


def drzewo(naglowki: list, szeroka: int) -> QTreeWidget:
    t = QTreeWidget()
    t.setHeaderLabels(naglowki)
    t.setRootIsDecorated(False)
    t.setUniformRowHeights(False)
    t.setAlternatingRowColors(True)
    h = t.header()
    h.setStretchLastSection(False)
    for i in range(len(naglowki)):
        h.setSectionResizeMode(i, QHeaderView.ResizeMode.Stretch if i == szeroka else QHeaderView.ResizeMode.ResizeToContents)
    return t


class Okno(QDialog):
    def __init__(self, lacznik) -> None:
        super().__init__(mw)
        self.L = lacznik
        self.setWindowTitle("Stetoskop – fiszki na dziś")
        self.resize(820, 560)
        self.strony = QStackedWidget()
        self.strony.addWidget(self._logowanie())
        self.strony.addWidget(self._glowna())
        u = QVBoxLayout(self)
        u.addWidget(self.strony)
        u.addLayout(self._wersja())
        A.po_zmianie = self._odswiez_wersje
        self._odswiez_wersje()
        self.odswiez()

    # ---------- wersja i aktualizacje (widoczne też bez logowania)

    def _wersja(self) -> QHBoxLayout:
        g = QHBoxLayout()
        self.i_wersja = etykieta()
        g.addWidget(self.i_wersja, 1)
        c = QCheckBox("Pobieraj też wersje testowe")
        c.setToolTip("Nowości trafiają najpierw do wersji testowej. Po wyłączeniu zostaje obecna wersja, aż publiczna ją dogoni.")
        c.setChecked(A.testowe)
        qconnect(c.toggled, A.ustaw_testowe)
        g.addWidget(c)
        self.b_wersja = QPushButton("Sprawdź aktualizacje")
        self.b_wersja.setAutoDefault(False)
        qconnect(self.b_wersja.clicked, lambda: A.sprawdz(recznie=True))
        g.addWidget(self.b_wersja)
        return g

    def _odswiez_wersje(self) -> None:
        self.i_wersja.setText(A.opis())
        self.b_wersja.setEnabled(not A.trwa)

    # ---------- logowanie

    def _logowanie(self) -> QWidget:
        w = QWidget()
        u = QVBoxLayout(w)
        u.addWidget(etykieta("<h3>Połącz Anki ze Stetoskopem</h3>Zaloguj się tym samym kontem, którego używasz na stronie. Hasło nie jest nigdzie zapisywane."))
        f = QFormLayout()
        self.nazwa, self.haslo = QLineEdit(), QLineEdit()
        self.haslo.setEchoMode(QLineEdit.EchoMode.Password)
        f.addRow("Nazwa:", self.nazwa)
        f.addRow("Hasło:", self.haslo)
        u.addLayout(f)
        self.zaloguj = QPushButton("Zaloguj")
        self.zaloguj.setDefault(True)
        qconnect(self.zaloguj.clicked, self._zaloguj)
        u.addWidget(self.zaloguj, alignment=Qt.AlignmentFlag.AlignLeft)
        self.info_log = etykieta()
        u.addWidget(self.info_log)
        u.addStretch()
        return w

    def _zaloguj(self) -> None:
        n, h = self.nazwa.text(), self.haslo.text()
        if not n.strip() or not h:
            self.info_log.setText("Wpisz nazwę i hasło.")
            return
        self.zaloguj.setEnabled(False)
        self.info_log.setText("Loguję…")

        def ok(r: dict) -> None:
            self.zaloguj.setEnabled(True)
            self.haslo.clear()
            self.info_log.clear()
            self.L.ust.update(token=r["token"], user=r["username"])
            mw.pm.save()
            self.L.blad = ""
            self.odswiez()
            self.L.sync(talie=self.L.auto_talie, recznie=True)

        def blad(e: Exception) -> None:
            self.zaloguj.setEnabled(True)
            self.info_log.setText(str(e))

        QueryOp(parent=self, op=lambda _c: siec.zaloguj(n, h), success=ok).failure(blad).without_collection().run_in_background()

    def _wyloguj(self) -> None:
        t = self.L.ust.pop("token", None)
        self.L.plan = []
        mw.pm.save()
        self.odswiez()
        if t:
            QueryOp(parent=self, op=lambda _c: siec.wyloguj(t), success=lambda _r: None).failure(lambda _e: None).without_collection().run_in_background()

    # ---------- główna strona

    def _glowna(self) -> QWidget:
        w = QWidget()
        u = QVBoxLayout(w)
        g = QHBoxLayout()
        self.info = etykieta()
        g.addWidget(self.info, 1)
        self.b_sync = QPushButton("Synchronizuj")
        qconnect(self.b_sync.clicked, lambda: self.L.sync(recznie=True, talie=self.L.auto_talie))
        self.b_sync.setAutoDefault(False)
        g.addWidget(self.b_sync)
        b = QPushButton("Wyloguj")
        b.setAutoDefault(False)
        qconnect(b.clicked, self._wyloguj)
        g.addWidget(b)
        u.addLayout(g)
        z = QTabWidget()
        z.addTab(self._dzis(), "Na dziś")
        z.addTab(self._talie(), "Dopasowanie talii")
        self.zakladki = z
        u.addWidget(z)
        self.c_talie = QCheckBox("Codziennie przygotowuj w Anki talie z powtórkami i fiszkami na dziś")
        self.c_talie.setChecked(self.L.auto_talie)
        qconnect(self.c_talie.toggled, self._auto_talie)
        u.addWidget(self.c_talie)
        self.c_plan = QCheckBox("Codziennie dopasowuj plan w planerze do powtórek i zaległości")
        self.c_plan.setChecked(self.L.auto_plan)
        qconnect(self.c_plan.toggled, self._auto_plan)
        u.addWidget(self.c_plan)
        return w

    def _dzis(self) -> QWidget:
        w = QWidget()
        u = QVBoxLayout(w)
        self.t_dzis = drzewo(["Zadanie z planera", "Nowe", "Do dokończenia", "Razem", ""], 0)
        self.t_dzis.setRootIsDecorated(True)
        self.t_dzis.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        u.addWidget(self.t_dzis)
        self.opis_dzis = etykieta()
        u.addWidget(self.opis_dzis)
        return w

    def _talie(self) -> QWidget:
        w = QWidget()
        u = QVBoxLayout(w)
        u.addWidget(etykieta("Dodatek sam dobiera talie po nazwie, numerze i liczbie kart. Zadań z „?” nie jest pewien i sam ich nie odhacza. Kliknij dwa razy, żeby wybrać talię."))
        self.t_talie = drzewo(["", "Dzień", "Zadanie", "Talie w Anki", "Kart", "W planie"], 3)
        qconnect(self.t_talie.itemDoubleClicked, lambda i, _k: self._zmien(i.data(0, Qt.ItemDataRole.UserRole)))
        u.addWidget(self.t_talie)
        b = QPushButton("Zmień talię…")
        b.setAutoDefault(False)
        qconnect(b.clicked, lambda: self._zmien(self.t_talie.currentItem().data(0, Qt.ItemDataRole.UserRole)) if self.t_talie.currentItem() else tooltip("Najpierw zaznacz zadanie.", parent=self))
        u.addWidget(b, alignment=Qt.AlignmentFlag.AlignLeft)
        return w

    def odswiez(self) -> None:
        L = self.L
        self.strony.setCurrentIndex(1 if L.token else 0)
        if not L.token:
            if L.blad:
                self.info_log.setText(L.blad)
            return
        k = L.ust.get("kiedy")
        self.info.setText(
            f"Konto <b>{L.ust.get('user', '')}</b> · " + ("synchronizuję…" if L.trwa else "ostatnio " + time.strftime("%H:%M", time.localtime(k)) if k else "jeszcze nie zsynchronizowano")
            + (f"<br><span style='color:#c0392b'>{L.blad}</span>" if L.blad else "")
        )  # fmt: skip
        self.b_sync.setEnabled(not L.trwa)
        self._wypelnij_dzis()
        self._wypelnij_talie()

    def _wypelnij_dzis(self) -> None:
        L, t = self.L, self.t_dzis
        g = t.topLevelItem(0)  # przedmioty rozwinięte przed odświeżeniem
        rozwiniete = {g.child(j).text(0) for j in range(g.childCount()) if g.child(j).isExpanded()} if g else set()
        t.clear()
        zostalo, zrobione = (L.stan.get("pow") or [0, 0]) if L.stan else (0, 0)
        if zostalo + zrobione:

            def wiersz(nad, tekst: str, ile: int, razem: str, zid: str) -> QTreeWidgetItem:
                i = QTreeWidgetItem([tekst, "", str(ile), razem, ""])
                nad.addChild(i) if nad else t.addTopLevelItem(i)
                if ile:
                    b = QPushButton("Ucz się")
                    b.setAutoDefault(False)
                    qconnect(b.clicked, lambda _c=False: self._ucz(zid))
                    t.setItemWidget(i, 4, b)
                return i

            g = wiersz(None, ("" if zostalo else "✓ ") + "Powtórki", zostalo, str(zostalo + zrobione), rdzen.ID_POWTOREK)
            for p, tem in L.stan.get("powt") or []:
                pr = wiersz(g, p, sum(n for _, n in tem), "", f"{rdzen.ID_POWTOREK}::{p}")
                for tt, n in tem:
                    wiersz(pr, tt, n, "", f"{rdzen.ID_POWTOREK}::{p}::{tt}")
                pr.setExpanded(p in rozwiniete)
            g.setExpanded(True)
        zad = [w for w in L.plan if w["d"] == L.dzis or (w["d"] < L.dzis and not w["x"])]
        for w in zad:
            opis = w["t"] + (f"  (zaległe z {data(w['d'])})" if w["d"] < L.dzis else "") + ("" if w["talie"] else "  – nie znaleziono talii")
            i = QTreeWidgetItem([("✓ " if w["x"] else "") + opis, str(w["nowe"]), str(w["nauka"]), str(w["razem"]), ""])
            i.setToolTip(0, "\n".join(w["talie"]))
            t.addTopLevelItem(i)
            if not w["x"] and (w["cidy"] or not w["talie"]):
                b = QPushButton("Ucz się" if w["pewne"] else "Sprawdź talię" if w["talie"] else "Wybierz talię")
                b.setAutoDefault(False)
                qconnect(b.clicked, lambda _c=False, x=w["id"], ok=w["pewne"]: self._ucz(x) if ok else self._zmien(x))
                t.setItemWidget(i, 4, b)
        d = (L.stan.get("dni") or {}).get(L.dzis) or [0, 0, 0, 0, 0]
        ile = len((L.stan.get("dop") or {}).get("zm") or [])
        self.opis_dzis.setText(
            ("" if zad or not L.stan else "Na dziś nie ma w planerze zadań „Fiszki: …”. ")
            + (f"Dziś: nowe {d[0]}, powtórki {d[1]}, czas nauki {round(d[2] / 60)} min." if L.stan else "")
            + (f" Plan dopasowany dziś do Anki, przesunięte zadania: {ile} (szczegóły w planerze)." if ile else "")
        )

    def _wypelnij_talie(self) -> None:
        t = self.t_talie
        t.clear()
        for w in sorted(self.L.plan, key=lambda w: (w["pewne"], w["d"])):
            if w["x"]:
                continue
            i = QTreeWidgetItem(["" if w["pewne"] else "?", data(w["d"]), w["t"], krotko(w["talie"]) or "nie znaleziono", str(w["razem"]), str(w["wplanie"] or "")])
            i.setToolTip(3, "\n".join(w["talie"]))
            i.setData(0, Qt.ItemDataRole.UserRole, w["id"])
            t.addTopLevelItem(i)

    # ---------- działania

    def _auto_talie(self, on: bool) -> None:
        self.L.ust["auto_talie"] = on
        if on:
            self.L.sync(talie=True)
        elif mw.col and mw.state != "review" and rdzen.nasze_talie(mw.col) and askUser("Usunąć talie przygotowane na dziś? Karty wrócą do swoich talii.", parent=self):

            def op(col):
                poz = col.add_custom_undo_entry("Stetoskop: usunięcie talii na dziś")
                rdzen.posprzataj(col)
                return col.merge_undo_entries(poz)

            CollectionOp(self, op).run_in_background()

    def _auto_plan(self, on: bool) -> None:
        self.L.ust["auto_plan"] = on
        if on:
            self.L.sync(talie=self.L.auto_talie)

    def _ucz(self, zid: str) -> None:
        if mw.state == "review":
            mw.moveToState("deckBrowser")

        def start(talie: dict) -> None:
            did = talie.get(zid)
            if not did:
                tooltip("Te karty są w innej talii filtrowanej albo zakopane do jutra.", parent=self)
                return
            self.hide()
            mw.col.decks.select(did)
            mw.col.startTimebox()
            mw.moveToState("review")

        self.L.przygotuj(start)

    def _zmien(self, zid: str) -> None:
        w = next((w for w in self.L.plan if w["id"] == zid), None)
        if not w:
            return
        d = WyborTalii(self, w)
        if not d.exec():
            return
        token, kl, nowe = self.L.token, w["klucz"], d.wynik

        def op(_c) -> None:
            m = siec.wczytaj(token)["mapa"]
            if nowe:
                m[kl] = nowe
            else:
                m.pop(kl, None)
            siec.zapisz(token, {siec.MAPA: m})

        QueryOp(parent=self, op=op, success=lambda _r: self.L.sync(talie=self.L.auto_talie, recznie=True)).failure(
            lambda e: tooltip(str(e), parent=self)
        ).without_collection().run_in_background()


class WyborTalii(QDialog):
    """Zaznaczenie jednej lub kilku talii; talia obejmuje swoje podtalie."""

    def __init__(self, rodzic: QWidget, w: dict) -> None:
        super().__init__(rodzic)
        self.wynik: list = []
        self.setWindowTitle("Talie do zadania")
        self.resize(560, 520)
        u = QVBoxLayout(self)
        u.addWidget(etykieta(f"Z których talii są fiszki do zadania <b>{w['t']}</b>? Zaznaczona talia obejmuje też jej podtalie."))
        self.szukaj = QLineEdit()
        self.szukaj.setPlaceholderText("Szukaj talii")
        qconnect(self.szukaj.textChanged, self._filtr)
        u.addWidget(self.szukaj)
        self.t = QTreeWidget()
        self.t.setHeaderHidden(True)
        u.addWidget(self.t)
        self.poz: dict = {}
        for d in sorted((d for d in mw.col.decks.all_names_and_ids(include_filtered=False) if not rdzen.WZOR_TALII.match(d.name)), key=lambda d: [rdzen.klucz_kolejnosci(c) for c in d.name.split("::")]):
            cz = d.name.split("::")
            i = QTreeWidgetItem([cz[-1]])
            i.setFlags(i.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            i.setCheckState(0, Qt.CheckState.Checked if d.name in w["talie"] else Qt.CheckState.Unchecked)
            r = self.poz.get("::".join(cz[:-1]))
            r.addChild(i) if r else self.t.addTopLevelItem(i)
            self.poz[d.name] = i
        for n in w["talie"]:
            r = self.poz[n].parent() if n in self.poz else None
            while r:
                r.setExpanded(True)
                r = r.parent()
            if n in self.poz:
                self.t.scrollToItem(self.poz[n])
        b = QDialogButtonBox()
        b.addButton("Zapisz", QDialogButtonBox.ButtonRole.AcceptRole)
        b.addButton("Dobierz automatycznie", QDialogButtonBox.ButtonRole.ResetRole)
        b.addButton("Anuluj", QDialogButtonBox.ButtonRole.RejectRole)
        qconnect(b.accepted, self._zapisz)
        qconnect(b.rejected, self.reject)
        qconnect(b.clicked, lambda x: self.accept() if b.buttonRole(x) == QDialogButtonBox.ButtonRole.ResetRole else None)
        u.addWidget(b)

    def _filtr(self, t: str) -> None:
        q = rdzen.norm(t)
        for n, i in self.poz.items():
            i.setHidden(bool(q) and q not in rdzen.norm(n))
        for n, i in self.poz.items():
            if q and not i.isHidden():
                r = i.parent()
                while r:
                    r.setHidden(False)
                    r.setExpanded(True)
                    r = r.parent()

    def _zapisz(self) -> None:
        z = [n for n, i in self.poz.items() if i.checkState(0) == Qt.CheckState.Checked]
        self.wynik = rdzen.bez_zagniezdzonych(z)
        self.accept()
