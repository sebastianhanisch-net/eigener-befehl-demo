"""Randfälle der Kernroutinen."""

import pytest

import ebf_evaluation as E
import ebf_suche as SU
import ebf_welt as W


def test_unbekannter_befehl():
    with pytest.raises(ValueError):
        W.bild_von("X")


def test_leeres_programm_leeres_bild():
    assert W.bild_von("") == frozenset() and W.bild_von("VLR") == frozenset()


def test_suche_ohne_ziele_und_mit_tiefe_null():
    assert SU.suche(None, [], 3) == {}
    ziel = frozenset({(0, 0)})
    assert SU.suche(None, [ziel], 0) == {}
    assert SU.suche(None, [ziel], 1)[ziel].laenge == 1            # Grenze gilt inklusive


def test_doppelte_ziele_zaehlen_einmal():
    ziel = frozenset({(0, 0)})
    assert list(SU.suche(None, [ziel, ziel], 2)) == [ziel]


def test_beschneiden_aendert_laenge_rang_und_programm_nicht():
    ziele = [b for b, _ in W.gepunktet()][:8]
    voll = SU.suche("SV", ziele, 9, beschneiden=False)
    knapp = SU.suche("SV", ziele, 9)
    assert voll.keys() == knapp.keys() and voll
    for z in voll:
        assert (voll[z].laenge, voll[z].rang, voll[z].programm) == (knapp[z].laenge, knapp[z].rang, knapp[z].programm)


def test_mittlere_zahl_bei_gerader_anzahl():
    daten = {"bilder": {"x": [{"ohne": ["S", 1]}, {"ohne": ["S", 4]}]}}
    assert E.median(daten, "x", "ohne") == 2.5
