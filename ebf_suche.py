"""Die Suche: alle Programme der Reihe nach, die kurzen zuerst, innerhalb einer Länge in fester Befehlsreihenfolge.

Gerechnet wird eine Breitensuche über Zustände (Bild, Ort, Richtung), die jeden Zustand nur einmal ausbaut. Das liefert für das reine
Durchprobieren trotzdem genaue Zahlen: Jedes Anfangsstück des ersten kürzesten Programms für ein Bild ist selbst das erste kürzeste
Programm für seinen Zustand. Länge und Rang (Stelle unter allen Programmen gleicher Länge) reichen dann, um die probierten Programme
zu zählen."""

from dataclasses import dataclass

from ebf_welt import GRUNDBEFEHLE, schritt


@dataclass(frozen=True)
class Treffer:
    laenge: int          # Befehle im Programm (ein eigener Befehl zählt als einer)
    rang: int            # Stelle unter allen Programmen dieser Länge, ab 0
    erzeugt: int         # erzeugte Nachfolger bis zum Treffer (Maß der zusammenfassenden Suche; nur ohne Beschneiden aussagekräftig)
    programm: tuple      # Nummern der Befehle


def aufwand_programme(laenge: int, rang: int, befehle: int) -> int:
    """Probierte Programme bis zum Treffer: alle kürzeren (auch das leere), dann bis zum Rang in der eigenen Länge."""
    return (befehle ** laenge - 1) // (befehle - 1) + rang + 1


def befehlsliste(eigener: str | None, grund: str = GRUNDBEFEHLE):
    """Die Befehle in Suchreihenfolge: die vier Grundbefehle, dahinter gegebenenfalls der eigene (als Folge)."""
    return list(grund) + ([eigener] if eigener else [])


def suche(eigener: str | None, ziele, max_tiefe: int, beschneiden: bool = True, grund: str = GRUNDBEFEHLE) -> dict:
    """{Zielbild: Treffer} für jedes Ziel, das bis `max_tiefe` Befehle erreichbar ist.

    beschneiden: Zustände, deren Bild in keinem Ziel enthalten ist, werden nicht weiterverfolgt (Gefärbtes bleibt gefärbt).
    Länge, Rang und Programm bleiben dabei genau, `erzeugt` nicht."""
    worte = befehlsliste(eigener, grund)
    a = len(worte)
    bit: dict = {}
    orte: dict = {}
    lage: list = []
    nachfolger: list = []

    def nummer(x, y, d):
        k = (x, y, d)
        if k not in orte:
            orte[k] = len(lage)
            lage.append(k)
            nachfolger.append(None)
        return orte[k]

    def maske_von(feld):
        if feld not in bit:
            bit[feld] = len(bit)
        return 1 << bit[feld]

    def ausbauen(ort):
        aus = []
        for i, wort in enumerate(worte):
            x, y, d = lage[ort]
            maske = 0
            for befehl in wort:
                x, y, d, feld = schritt(x, y, d, befehl)
                if feld is not None:
                    maske |= maske_von(feld)
            aus.append((i, nummer(x, y, d), maske))
        nachfolger[ort] = aus
        return aus

    offen = {}
    for ziel in ziele:
        maske = 0
        for feld in ziel:
            maske |= maske_von(feld)
        offen[maske] = ziel

    erlaubt = None
    if beschneiden:
        erlaubt = {0}
        for maske in offen:
            teil = maske
            while teil:
                erlaubt.add(teil)
                teil = (teil - 1) & maske

    gefunden: dict = {}
    if 0 in offen:
        gefunden[offen.pop(0)] = Treffer(0, 0, 0, ())
    start = nummer(0, 0, 0)
    ebene = [(0, start, 0, None)]                 # (Bild, Ort, Rang, Kette der Befehle)
    gesehen = {(0, start)}
    erzeugt = 0
    for tiefe in range(1, max_tiefe + 1):
        if not offen:
            break
        neu = []
        for bild, ort, rang, kette in ebene:
            for i, ziel_ort, maske in (nachfolger[ort] or ausbauen(ort)):
                erzeugt += 1
                b2 = bild | maske
                if maske and b2 in offen:
                    k, teile = (i, kette), []
                    while k is not None:
                        teile.append(k[0])
                        k = k[1]
                    gefunden[offen.pop(b2)] = Treffer(tiefe, rang * a + i, erzeugt, tuple(reversed(teile)))
                    if not offen:
                        return gefunden
                schluessel = (b2, ziel_ort)
                if (erlaubt is None or b2 in erlaubt) and schluessel not in gesehen:
                    gesehen.add(schluessel)
                    neu.append((b2, ziel_ort, rang * a + i, (i, kette)))
        ebene = neu
    return gefunden
