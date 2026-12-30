"""Jede Zahl und jede „immer/nie“-Aussage aus App und README, an den Daten oder neu gerechnet."""

import itertools
import re
from pathlib import Path

import pytest

import ebf_constants as C
import ebf_erzeugen as Z
import ebf_evaluation as E
import ebf_kandidaten as K
import ebf_welt as W

WURZEL = Path(__file__).resolve().parent.parent
README = (WURZEL / "README.md").read_text(encoding="utf-8")


def _bilder(art):
    return [b for b, _ in getattr(W, art)()]


@pytest.fixture(scope="module")
def fund():
    return Z.suchen(_bilder("durchgezogen") + _bilder("gepunktet"))


def test_die_datei_ist_neu_gerechnet_dieselbe(daten, fund):
    for art in C.ARTEN:
        paare = getattr(W, art)()
        assert len(paare) == E.anzahl(daten, art)
        for (bild, weg), gespeichert in zip(paare, daten["bilder"][art]):
            assert sorted(map(list, bild)) == gespeichert["feld"] and [list(p) for p in weg] == gespeichert["weg"]
            for fall in Z.FAELLE:
                assert gespeichert[fall] == [Z.programmtext(fund[fall][bild]), Z.programme(fund, fall, bild)]


def test_die_tabelle(daten):
    erwartet = {"durchgezogen": (75_997_001, 486_655, 92_011), "gepunktet": (52_041_753, 6_048_010, 697_989_910)}
    for art, werte in erwartet.items():
        assert tuple(E.median(daten, art, f) for f in ("ohne", "kurz", "lang")) == werte
    assert E.vergleich_text(75_997_001, 486_655) == "156-mal weniger"
    assert E.vergleich_text(75_997_001, 92_011) == "826-mal weniger"
    assert E.vergleich_text(52_041_753, 6_048_010) == "8,6-mal weniger"
    assert E.vergleich_text(52_041_753, 697_989_910) == "13-mal mehr"


def test_jedes_einzelne_bild_folgt_dem_muster(daten):
    assert E.gleiche(daten, "durchgezogen", "kurz", "spart") == 292
    assert E.gleiche(daten, "durchgezogen", "lang", "spart") == 292
    assert E.gleiche(daten, "gepunktet", "kurz", "spart") == 259       # der kurze steckt in jeder Lösung
    assert E.gleiche(daten, "gepunktet", "lang", "bremst") == 259      # der lange in keiner
    for bild in daten["bilder"]["gepunktet"]:
        assert bild["lang"][0] == bild["ohne"][0]                       # „dasselbe Programm wie ohne ihn“


def test_groesste_zahl(daten):
    assert E.groesste_zahl(daten) == 15_706_771_435 and E.kurzzahl(E.groesste_zahl(daten)) == "15,7 Mrd."


def test_von_hand(daten):
    punkte = daten["bilder"]["gepunktet"][C.BILD_PUNKTE - 1]
    gerade = daten["bilder"]["durchgezogen"][C.BILD_GERADE - 1]
    assert set(map(tuple, punkte["feld"])) == {(0, 0), (0, -2), (0, -4)}
    assert set(map(tuple, gerade["feld"])) == {(0, 0), (0, -1), (0, -2), (0, -3)}
    assert (punkte["ohne"], punkte["kurz"][1], punkte["lang"][1]) == (["SVVSVVS", 17_945], 3_385, 66_785)
    assert len(punkte["kurz"][0]) == 5
    assert (gerade["ohne"][1], len(gerade["ohne"][0]), gerade["kurz"][1], gerade["lang"]) == (18_569, 7, 780, ["MVM", 136])
    assert sum(4 ** k for k in range(7)) == 5_461 and sum(5 ** k for k in range(7)) == 19_531


def test_kandidaten_mit_einer_und_mit_allen_loesungen(daten):
    linien = _bilder("durchgezogen")
    assert len(K.kandidaten()) == daten["kandidaten"]["anzahl"] == 336
    eine = K.rangfolge(K.punkte_eine_loesung(linien))
    assert [list(p) for p in eine[:3]] == daten["kandidaten"]["eine_loesung"]
    assert eine[0] == ("SV", 1312) and eine[1] == ("SVS", 1065)
    alle = K.rangfolge(K.punkte_alle_loesungen(linien))
    assert [list(p) for p in alle[:3]] == daten["kandidaten"]["alle_loesungen"]
    assert alle[0] == ("SVS", 1525) and alle[1] == ("SV", 1312) and alle[2] == ("VS", 1312)


def test_reihenfolgen_in_der_datei(daten):
    reihen = daten["reihenfolgen"]
    assert set(reihen) == {"".join(p) for p in itertools.permutations("VLRS")}
    for grund, r in reihen.items():
        assert r["durchgezogen"] == {f: {"schneller": 292, "langsamer": 0} for f in ("kurz", "lang")}, grund
        assert r["gepunktet"] == {"kurz": {"schneller": 259, "langsamer": 0}, "lang": {"schneller": 0, "langsamer": 259}}, grund
    wahl = [r["eine_loesung"] for r in reihen.values()]
    assert {w: wahl.count(w) for w in set(wahl)} == {"SV": 8, "VS": 8, "SVS": 8}


@pytest.mark.parametrize("grund", ["SRLV", "LSVR"])
def test_reihenfolge_stichprobe_neu_gerechnet(daten, grund):
    linien, punkte = _bilder("durchgezogen"), _bilder("gepunktet")
    f = Z.suchen(linien + punkte, grund=grund)
    r = daten["reihenfolgen"][grund]
    assert Z.vergleich(f, linien) == r["durchgezogen"] and Z.vergleich(f, punkte) == r["gepunktet"]
    assert K.rangfolge(K.punkte_eine_loesung(linien, grund=grund))[0][0] == r["eine_loesung"]


def test_laengere_wege(daten):
    lange = _bilder("laengere")
    assert len(lange) == 522
    neu = {"bilder": len(lange), **Z.vergleich(Z.suchen(lange), lange)}
    assert neu == daten["laengere"]
    assert neu["kurz"] == neu["lang"] == {"schneller": 522, "langsamer": 0}


def test_zusammenfassende_suche(daten, fund):
    for art in C.ARTEN:
        neu = Z.zusammengefasst(_bilder(art), fund)
        gespeichert = daten["zusammengefasst"][art]
        assert neu["bilder"] == gespeichert["bilder"]
        for fall in C.EIGENE:
            assert (neu[fall]["schneller"], neu[fall]["langsamer"]) == (gespeichert[fall]["schneller"], gespeichert[fall]["langsamer"])
            assert neu[fall]["summe_faktor"] == pytest.approx(gespeichert[fall]["summe_faktor"])
    z = daten["zusammengefasst"]
    assert (z["durchgezogen"]["bilder"], z["gepunktet"]["bilder"]) == (68, 52)
    assert z["gepunktet"]["kurz"]["langsamer"] == 10 and z["gepunktet"]["lang"]["langsamer"] == 52
    assert z["durchgezogen"]["kurz"]["schneller"] == z["durchgezogen"]["lang"]["schneller"] == 68
    assert E.faktor_text(z["gepunktet"]["lang"]["summe_faktor"]) == "8,8"
    assert E.faktor_text(1 / z["durchgezogen"]["lang"]["summe_faktor"]) == "18"
    assert E.faktor_text(1 / E.summen_faktor(daten, "durchgezogen", "lang", 11)) == "264"


def test_andere_reihenfolge_kippt_die_zusammenfassende_suche(fund):
    """„In anderer Reihenfolge kann der kurze gepunktet bei den meisten Bildern langsamer sein.“"""
    kurz = [b for b in _bilder("gepunktet") if fund["ohne"][b].laenge <= Z.ZUSAMMEN_BIS]
    ohne = Z.SU.suche(None, kurz, Z.ZUSAMMEN_BIS, beschneiden=False, grund="SVLR")
    mit = Z.SU.suche("SV", kurz, Z.ZUSAMMEN_BIS, beschneiden=False, grund="SVLR")
    assert sum(mit[b].erzeugt > ohne[b].erzeugt for b in kurz) > len(kurz) / 2


def test_passt_und_bremst_trotzdem():
    bild = frozenset({(0, 0), (0, -6)})
    f = Z.suchen([bild])
    assert (Z.programme(f, "ohne", bild), Z.programme(f, "kurz", bild)) == (71_001, 82_035)
    assert "M" in Z.programmtext(f["kurz"][bild])


def test_die_meisten_gepunkteten_bilder_brauchen_keine_gerade():
    wege = {}
    for laenge in (5, 7):
        for weg in W.wege(laenge):
            wege.setdefault(frozenset(weg[::2]), []).append(weg)
    nur_gerade = sum(all(len({x for x, _ in w}) == 1 or len({y for _, y in w}) == 1 for w in liste) for liste in wege.values())
    assert (len(wege), nur_gerade) == (259, 6)


def test_faustregel():
    import math
    assert 1 - math.log(4) / math.log(5) == pytest.approx(0.14, abs=0.005)


ZAHLEN_IM_README = ["292", "259", "75.997.001", "486.655", "92.011", "52.041.753", "6.048.010", "697.989.910", "156-mal weniger",
                    "826-mal weniger", "8,6-mal weniger", "13-mal mehr", "17.945", "3.385", "66.785", "18.569", "780", "136",
                    "1.312", "1.065", "1.525", "522", "68", "52", "15,7", "264-fach", "8,8-mal", "71.001", "82.035"]


@pytest.mark.parametrize("zahl", ZAHLEN_IM_README)
def test_zahl_steht_im_readme(zahl):
    assert re.search(rf"(?<![\d.,]){re.escape(zahl)}(?![\d]|[.,]\d)", README), zahl
