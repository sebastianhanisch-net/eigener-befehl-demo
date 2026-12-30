"""Die Einheiten von Hand nachgerechnet: Schildkröte, Wege, Zählformel, Suche, Kürzen."""

import ebf_kandidaten as K
import ebf_suche as SU
import ebf_welt as W


def test_die_schildkroete_faerbt_vor_sich_her():
    assert W.bild_von("SVSVS") == {(0, 0), (0, -1), (0, -2)}          # nach oben heißt y sinkt
    assert W.bild_von("RSVS") == {(0, 0), (1, 0)}
    assert W.bild_von("LSVS") == {(0, 0), (-1, 0)}
    assert W.bild_von("SS") == {(0, 0)}                               # erneut färben ändert nichts
    assert W.spur("RVLV") == (1, -1, 0)


def test_wege_gehen_nie_zurueck_und_beruehren_kein_kaestchen_zweimal():
    assert len(list(W.wege(2))) == 3                                   # geradeaus, links, rechts: nicht nach hinten
    assert len(list(W.wege(3))) == 9
    for weg in W.wege(6):
        assert len(set(weg)) == 6
        for (a, b), (c, d) in zip(weg, weg[1:]):
            assert abs(a - c) + abs(b - d) == 1


def test_bilderzahlen():
    assert len(W.durchgezogen()) == 292 and len(W.gepunktet()) == 259 and len(W.laengere()) == 522


def test_gepunktete_bilder_enthalten_keine_zwei_nachbarn():
    for feld, _ in W.gepunktet():
        assert not any(abs(a - c) + abs(b - d) == 1 for a, b in feld for c, d in feld), feld


def test_zaehlformel():
    assert SU.aufwand_programme(0, 0, 4) == 1                          # nur das leere Programm
    assert SU.aufwand_programme(1, 0, 4) == 2
    assert SU.aufwand_programme(2, 3, 4) == 1 + 4 + 3 + 1


def test_erste_programme_von_hand():
    ziel = frozenset({(0, 0)})                                         # nur das Startkästchen
    t = SU.suche(None, [ziel], 3)[ziel]
    assert t.programm == (3,) and SU.aufwand_programme(t.laenge, t.rang, 4) == 5     # leer, V, L, R, S
    zwei = frozenset({(0, -1)})                                        # vor, dann färben
    t = SU.suche(None, [zwei], 3)[zwei]
    assert t.programm == (0, 3) and SU.aufwand_programme(t.laenge, t.rang, 4) == 1 + 4 + 3 + 1


def test_ein_eigener_befehl_zaehlt_als_ein_befehl():
    ziel = frozenset({(0, 0), (0, -1)})
    ohne = SU.suche(None, [ziel], 4)[ziel]
    mit = SU.suche("SVS", [ziel], 4)[ziel]
    assert ohne.laenge == 3 and mit.laenge == 1 and mit.programm == (4,)
    assert SU.aufwand_programme(mit.laenge, mit.rang, 5) == 6


def test_leeres_bild_und_unerreichbares_ziel():
    leer = frozenset()
    assert SU.suche(None, [leer], 2)[leer].laenge == 0
    fern = frozenset({(0, -9)})
    assert fern not in SU.suche(None, [fern], 3)


def test_kuerzen_von_hand():
    assert K.rangfolge({"SVS": 3, "SV": 3, "LL": 1}) == [("SV", 3), ("SVS", 3), ("LL", 1)]
    assert len(K.kandidaten()) == 16 + 64 + 256
    zwei = [frozenset({(0, 0), (0, -1)})]                              # einzige Lösung: SVS
    a = K.AlleLoesungen(zwei)
    assert a.gespart("SVS") == 2 and a.gespart("SV") == 1 and a.gespart("LL") == 0


def test_alle_loesungen_sieht_mehr_als_die_erste():
    """Ein Bild mit mehreren kürzesten Programmen: die beste Umschreibung kann eine andere als die erste nutzen."""
    bilder = [b for b, _ in W.durchgezogen()][:40]
    a = K.AlleLoesungen(bilder)
    eine = K.punkte_eine_loesung(bilder)
    for k in ("SV", "SVS", "SVSV"):
        assert a.gespart(k) - len(k) >= eine[k]
