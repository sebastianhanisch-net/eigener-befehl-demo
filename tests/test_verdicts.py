"""Urteil und Zahlendarstellung an handgesetzten Werten (nicht an den Daten)."""

import pytest

import ebf_evaluation as E


def _bild(ohne, mit, programm_mit):
    return {"ohne": ["SVS", ohne], "lang": [programm_mit, mit]}


def test_passt_und_spart():
    art, text = E.urteil(_bild(1000, 10, "M"), "lang", "durchgezogen", 5, 5)
    assert art == "success" and "10 statt 1.000" in text and "100-mal weniger" in text and "bei jedem der 5 durchgezogenen Bilder" in text


def test_passt_nicht_und_bremst():
    art, text = E.urteil(_bild(100, 370, "SVS"), "lang", "gepunktet", 3, 4)
    assert art == "warning" and "370 statt 100" in text and "3,7-mal mehr" in text and "bei 3 von 4 gepunkteten Bildern" in text
    assert text.startswith("**Passt nicht und bremst:** Der lange Befehl")


@pytest.mark.parametrize("bild", [_bild(100, 120, "M"), _bild(100, 90, "SVS"), _bild(100, 100, "SVS")])
def test_sonstige_faelle_behaupten_nichts(bild):
    art, text = E.urteil(bild, "lang", "gepunktet", 1, 9)
    assert art == "info" and "passt" not in text.lower() and "bremst" not in text


@pytest.mark.parametrize("wert, text", [(486_655, "487.000"), (92_011, "92.011"), (6_048_010, "6,0 Mio."), (75_997_001, "76 Mio."),
                                        (697_989_910, "698 Mio."), (15_706_771_435, "15,7 Mrd."), (7, "7")])
def test_kurzzahl(wert, text):
    assert E.kurzzahl(wert) == text


def test_vergleich_text():
    assert E.vergleich_text(10, 10) == "gleich viele"
    assert E.vergleich_text(99, 10) == "9,9-mal weniger"
    assert E.vergleich_text(10, 100) == "10-mal mehr"
