"""Woher die zwei eigenen Befehle kommen: Kürzen der Übungslösungen.

Übung sind alle durchgezogenen Bilder. Kandidaten sind alle 336 Folgen aus 2 bis 4 Grundbefehlen. Punkte eines Kandidaten = die Befehle,
die er beim Umschreiben der Lösungen spart, minus seine eigene Länge. Zwei Arten:

* eine Lösung je Bild: das erste kürzeste Programm, das die Suche findet (hängt an der Befehlsreihenfolge);
* alle kürzesten Lösungen: je Bild und Kandidat die beste Umschreibung über alle kürzesten Programme (hängt nicht an der Reihenfolge).
"""

import itertools

import numpy as np

from ebf_suche import suche
from ebf_welt import GRUNDBEFEHLE, schritt


def kandidaten():
    return ["".join(f) for k in (2, 3, 4) for f in itertools.product(GRUNDBEFEHLE, repeat=k)]


def rangfolge(punkte: dict):
    """Beste zuerst; bei Gleichstand der kürzere, dann alphabetisch."""
    return sorted(punkte.items(), key=lambda p: (-p[1], len(p[0]), p[0]))


def punkte_eine_loesung(bilder, grund: str = GRUNDBEFEHLE) -> dict:
    """Umschreiben (nicht überlappend von links) der einen gefundenen Lösung je Bild."""
    fund = suche(None, bilder, 30, grund=grund)
    texte = ["".join(grund[i] for i in fund[b].programm) for b in bilder]
    return {k: sum(t.count(k) for t in texte) * (len(k) - 1) - len(k) for k in kandidaten()}


class AlleLoesungen:
    """Alle Zustände auf kürzesten Wegen zu den Übungsbildern, nach Tiefe geordnet."""

    def __init__(self, bilder):
        ziele = set(bilder)
        erlaubt = set()
        for ziel in ziele:
            teile = [frozenset()]
            for feld in ziel:
                teile += [t | {feld} for t in teile]
            erlaubt.update(teile)
        start = (frozenset(), 0, 0, 0)
        nummer = {start: 0}
        zustaende, tiefen, kinder = [start], [0], []
        offen = set(ziele)
        anfang, tiefe = 0, 0
        grenzen = [0, 1]
        while offen:
            tiefe += 1
            ende = len(zustaende)
            for i in range(anfang, ende):
                bild, x, y, d = zustaende[i]
                zeile = []
                for befehl in GRUNDBEFEHLE:
                    u, v, w, feld = schritt(x, y, d, befehl)
                    neu = bild if feld is None or feld in bild else bild | {feld}
                    if neu not in erlaubt:
                        zeile.append(-1)
                        continue
                    k = (neu, u, v, w)
                    j = nummer.get(k)
                    if j is None:
                        j = nummer[k] = len(zustaende)
                        zustaende.append(k)
                        tiefen.append(tiefe)
                        offen.discard(neu)
                    zeile.append(j)
                kinder.append(zeile)
            anfang = ende
            grenzen.append(len(zustaende))
        # Die Zustände der letzten Ebene bekommen keine Nachfolger: hinter ihnen endet keine kürzeste Lösung.
        kinder += [[-1] * 4] * (len(zustaende) - len(kinder))
        self.tiefen = np.array(tiefen, dtype=np.int32)
        # Eine zusätzliche Zeile für „gibt es nicht“: der Index -1 führt wieder auf -1.
        self.kinder = np.array(kinder + [[-1] * 4], dtype=np.int32)
        self.grenzen = grenzen
        beste = {}
        for i, z in enumerate(zustaende):
            if z[0] in ziele and (z[0] not in beste or tiefen[i] < beste[z[0]][0]):
                beste[z[0]] = (tiefen[i], [i])
            elif z[0] in ziele and tiefen[i] == beste[z[0]][0]:
                beste[z[0]][1].append(i)
        self.laengen = np.array([beste[b][0] for b in bilder])
        self.enden = np.array([i for b in bilder for i in beste[b][1]])
        self.je_bild = np.cumsum([0] + [len(beste[b][1]) for b in bilder])[:-1]

    def gespart(self, kandidat: str) -> int:
        """Summe über alle Bilder: eingesparte Befehle bei der besten Umschreibung irgendeiner kürzesten Lösung."""
        n = len(self.tiefen)
        sprung = np.arange(n)
        for befehl in kandidat:
            sprung = self.kinder[sprung, GRUNDBEFEHLE.index(befehl)]
        gross = np.iinfo(np.int32).max // 2
        kosten = np.full(n + 1, gross, dtype=np.int32)
        kosten[0] = 0
        for t in range(len(self.grenzen) - 2):                 # Ebene für Ebene
            a, b = self.grenzen[t], self.grenzen[t + 1]
            nach = kosten[a:b] + 1
            for spalte in range(4):
                ziel = self.kinder[a:b, spalte]
                gilt = (ziel >= 0) & (self.tiefen[ziel] == t + 1)
                np.minimum.at(kosten, ziel[gilt], nach[gilt])
            ziel = sprung[a:b]                                  # der Kandidat zählt nur, wenn jeder seiner Schritte vorankommt
            gilt = (ziel >= 0) & (self.tiefen[ziel] == t + len(kandidat))
            np.minimum.at(kosten, ziel[gilt], nach[gilt])
        kleinste = np.minimum.reduceat(kosten[self.enden], self.je_bild)
        return int((self.laengen - kleinste).sum())


def punkte_alle_loesungen(bilder, welche=None) -> dict:
    a = AlleLoesungen(bilder)
    return {k: a.gespart(k) - len(k) for k in (welche or kandidaten())}
