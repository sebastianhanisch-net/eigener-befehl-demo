"""Die Welt: eine Schildkröte auf Kästchenpapier, die Befehle und alle möglichen Bilder.

Befehle als Buchstaben: V = vor, L = links, R = rechts, S = färben. Start auf dem Kästchen (0, 0), Blick nach oben; x wächst nach rechts,
y nach unten. Ein Bild ist die Menge der gefärbten Kästchen. Ein Weg geht je Schritt geradeaus, links oder rechts (nie direkt zurück) und
betritt kein Kästchen zweimal. Nur Standardbibliothek, kein Zufall."""

GRUNDBEFEHLE = "VLRS"
RICHTUNG = ((0, -1), (1, 0), (0, 1), (-1, 0))       # oben, rechts, unten, links


def schritt(x: int, y: int, d: int, befehl: str):
    """Ein Grundbefehl: neue Lage und das dabei gefärbte Kästchen (oder None)."""
    if befehl == "V":
        return x + RICHTUNG[d][0], y + RICHTUNG[d][1], d, None
    if befehl == "L":
        return x, y, (d - 1) % 4, None
    if befehl == "R":
        return x, y, (d + 1) % 4, None
    if befehl == "S":
        return x, y, d, (x, y)
    raise ValueError(befehl)


def bild_von(programm: str) -> frozenset:
    """Das Bild eines Programms aus Grundbefehlen."""
    x = y = d = 0
    felder = set()
    for befehl in programm:
        x, y, d, feld = schritt(x, y, d, befehl)
        if feld is not None:
            felder.add(feld)
    return frozenset(felder)


def spur(programm: str):
    """Lage der Schildkröte am Ende: (x, y, Richtung)."""
    x = y = d = 0
    for befehl in programm:
        x, y, d, _ = schritt(x, y, d, befehl)
    return x, y, d


def wege(laenge: int):
    """Alle Wege aus `laenge` Kästchen ab (0, 0), in fester Reihenfolge (geradeaus, links, rechts)."""
    def weiter(felder, d):
        if len(felder) == laenge:
            yield tuple(felder)
            return
        x, y = felder[-1]
        for dreh in (0, -1, 1):
            e = (d + dreh) % 4
            naechstes = (x + RICHTUNG[e][0], y + RICHTUNG[e][1])
            if naechstes not in felder:
                yield from weiter(felder + [naechstes], e)

    yield from weiter([(0, 0)], 0)


def bilder(laengen, jedes: int = 1):
    """Alle verschiedenen Bilder, die entstehen, wenn man von Wegen der Längen `laengen` jedes `jedes`-te Kästchen färbt.

    Ergebnis: Liste von (Bild, Weg), nach den Kästchen sortiert; je Bild der erste Weg, aus dem es entsteht."""
    gefunden = {}
    for laenge in laengen:
        for weg in wege(laenge):
            gefunden.setdefault(frozenset(weg[::jedes]), weg)
    return sorted(gefunden.items(), key=lambda paar: sorted(paar[0]))


def durchgezogen():
    return bilder((3, 4, 5, 6))


def gepunktet():
    return bilder((5, 7), jedes=2)


def laengere():
    """Ein anderer Wechsel: durchgezogene Wege aus 7 Kästchen."""
    return bilder((7,))
