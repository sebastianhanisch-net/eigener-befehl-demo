"""Unabhängiger Rechenweg: wirklich jedes Programm der Reihe nach ausführen (eigene Schildkröte, keine Funktion aus ebf_*).

Das geht nur für Bilder mit kleiner Zählung; die übrigen sichert test_claims durch Neurechnen ab."""

import itertools

import pytest

FOLGEN = {"ohne": None, "kurz": "SV", "lang": "SVS"}


def _ausfuehren(programm):
    lage, blick, felder = 0j, -1j, set()          # komplexe Zahlen: x + y·i, Blick nach oben ist -i
    for befehl in programm:
        if befehl == "V":
            lage += blick
        elif befehl == "L":
            blick *= -1j
        elif befehl == "R":
            blick *= 1j
        else:
            felder.add((int(lage.real), int(lage.imag)))
    return frozenset(felder)


def _durchzaehlen(eigen, ziel, grenze):
    worte = ["V", "L", "R", "S"] + ([eigen] if eigen else [])
    nummer = 0
    for laenge in itertools.count():
        for folge in itertools.product(range(len(worte)), repeat=laenge):
            nummer += 1
            if _ausfuehren("".join(worte[i] for i in folge)) == ziel:
                return nummer, "".join("VLRS"[i] if i < 4 else "M" for i in folge)
            if nummer >= grenze:
                return None


def test_drehrichtung_des_orakels():
    assert _ausfuehren("RVS") == {(1, 0)} and _ausfuehren("LVS") == {(-1, 0)} and _ausfuehren("VS") == {(0, -1)}


@pytest.mark.parametrize("art", ["durchgezogen", "gepunktet"])
@pytest.mark.parametrize("fall", list(FOLGEN))
def test_zaehlung_und_programm_stimmen_mit_dem_durchzaehlen(daten, art, fall):
    kleine = sorted(daten["bilder"][art], key=lambda b: b[fall][1])[:12]
    geprueft = 0
    grenze = 350_000 if (art, fall) == ("gepunktet", "lang") else 120_000      # dort sind schon die kleinen Zählungen groß
    for bild in kleine:
        ergebnis = _durchzaehlen(FOLGEN[fall], frozenset(map(tuple, bild["feld"])), grenze)
        if ergebnis is None:
            continue
        assert ergebnis == (bild[fall][1], bild[fall][0])
        geprueft += 1
    assert geprueft >= 5, "zu wenige kleine Bilder geprüft"


@pytest.mark.parametrize("art", ["durchgezogen", "gepunktet"])
def test_jedes_gespeicherte_programm_erzeugt_sein_bild(daten, art):
    for bild in daten["bilder"][art]:
        ziel = frozenset(map(tuple, bild["feld"]))
        for fall, eigen in FOLGEN.items():
            text, anzahl = bild[fall]
            assert _ausfuehren(text.replace("M", eigen or "?")) == ziel, (bild["feld"], fall)
            # Zählung aus dem Programm selbst: alle kürzeren plus Rang in der eigenen Länge plus eins.
            a, n = (4 if eigen is None else 5), len(text)
            rang = 0
            for b in text:
                rang = rang * a + (4 if b == "M" else "VLRS".index(b))
            assert anzahl == sum(a ** k for k in range(n)) + rang + 1, (bild["feld"], fall)
