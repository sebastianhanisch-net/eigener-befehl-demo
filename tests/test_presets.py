"""Presets: vollständig, gültige Werte, Start gleich erstem Preset, Startbilder sind die zwei Beispiele von Hand."""

import ebf_constants as C
import ebf_evaluation as E
import ebf_presets as P


def test_jedes_preset_hat_hilfe_und_alle_regler():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name
        assert C.PRESET_HELP[name]


def test_werte_sind_gueltig(daten):
    for preset in C.PRESETS.values():
        assert preset["befehl"] in C.EIGENE and preset["art"] in C.ARTEN
        assert 1 <= preset["bild"] <= E.anzahl(daten, preset["art"])


def test_start_ist_das_erste_preset():
    erstes = next(iter(C.PRESETS.values()))
    assert erstes == {key: P.SETTING_SPECS[state].default for key, state in P.PRESET_KEYS.items()}
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)


def test_startbilder_sind_die_beispiele_von_hand(daten):
    assert set(map(tuple, daten["bilder"]["durchgezogen"][C.BILD_GERADE - 1]["feld"])) == {(0, 0), (0, -1), (0, -2), (0, -3)}
    assert set(map(tuple, daten["bilder"]["gepunktet"][C.BILD_PUNKTE - 1]["feld"])) == {(0, 0), (0, -2), (0, -4)}


def test_die_groesste_bildnummer_passt_zur_groesseren_art(daten):
    assert C.BILD_MAX == max(E.anzahl(daten, a) for a in C.ARTEN)
