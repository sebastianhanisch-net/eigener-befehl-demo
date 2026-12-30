"""End-to-end Smoke-Test via Streamlits offiziellem AppTest-Framework: laedt app.py mit den
Standardeinstellungen, klickt jeden Preset-Button und prueft jede Wahl am ersten und letzten Bild und prueft, dass
kein Python-Fehler auftritt - insbesondere `streamlit.errors.StreamlitDuplicateElementId` (mehrere
st.plotly_chart-Aufrufe ohne eindeutiges key= koennen zufaellig identischen Inhalt rendern und kollidieren)
und `StreamlitAPIException` bei Slidern mit berechneten Grenzen (min == max)."""

import os

import pytest
from streamlit.testing.v1 import AppTest

import ebf_evaluation as E

APP_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))  # unter Last (parallele Läufe) reichen 180 s nicht immer; Umgebungsvariable zum Anpassen
AUTOPLAY_MARKER = "\u25b6"  # Auto-Play-Buttons (Animation mit sleep) im Smoke-Test auslassen


def _fresh_app() -> AppTest:
    at = AppTest.from_file(APP_PATH)
    at.run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    return at


def test_app_loads_without_exception():
    _fresh_app()


def test_every_button_click_does_not_raise():
    labels = [b.label for b in _fresh_app().button]
    assert labels, "keine Buttons gefunden"
    for index, label in enumerate(labels):
        if AUTOPLAY_MARKER in label:
            continue
        at = _fresh_app()
        at.button[index].click().run(timeout=TIMEOUT)
        assert not at.exception, (label, [str(e) for e in at.exception])


@pytest.mark.parametrize("befehl", ["kurz", "lang"])
@pytest.mark.parametrize("art", ["durchgezogen", "gepunktet"])
def test_jede_wahl_am_ersten_und_letzten_bild(befehl, art):
    at = _fresh_app()
    at.sidebar.radio(key="befehl_radio").set_value(befehl)
    at.sidebar.radio(key="art_radio").set_value(art).run(timeout=TIMEOUT)
    for nummer in (1, E.anzahl(E.lade_daten(), art)):
        at.sidebar.number_input(key="bild_input").set_value(nummer).run(timeout=TIMEOUT)
        assert not at.exception, [str(e) for e in at.exception]
        assert any(f"**Bild {nummer}** ({art})" == m.value for m in at.markdown)
        melde = list(at.success) + list(at.warning) + list(at.info)
        assert len(melde) == 1
        assert bool(at.warning) == (befehl == "lang" and art == "gepunktet")


def test_wechsel_auf_die_kleinere_art_begrenzt_die_bildnummer():
    at = _fresh_app()
    at.sidebar.number_input(key="bild_input").set_value(292).run(timeout=TIMEOUT)
    at.sidebar.radio(key="art_radio").set_value("gepunktet").run(timeout=TIMEOUT)
    assert not at.exception
    assert at.sidebar.number_input(key="bild_input").value == 259


def test_permalink_mit_gueltigen_und_ungueltigen_werten():
    at = AppTest.from_file(APP_PATH)
    at.query_params["befehl"] = "kurz"
    at.query_params["bilder"] = "gepunktet"
    at.query_params["bild"] = "9999"
    at.run(timeout=TIMEOUT)
    assert not at.exception
    assert at.sidebar.radio(key="befehl_radio").value == "kurz" and at.sidebar.number_input(key="bild_input").value == 259
    at = AppTest.from_file(APP_PATH)
    at.query_params["befehl"] = "riesig"
    at.query_params["bild"] = "abc"
    at.run(timeout=TIMEOUT)
    assert not at.exception
    assert at.sidebar.radio(key="befehl_radio").value == "lang" and at.sidebar.number_input(key="bild_input").value == 160


def test_schnellstart_zeigt_die_zahlen_von_hand():
    at = _fresh_app()
    at.sidebar.button(key="preset_Nach dem Wechsel").click().run(timeout=TIMEOUT)
    assert [m.value for m in at.metric] == ["17.945", "66.785"]
    assert "Passt nicht und bremst" in at.warning[0].value and "3,7-mal mehr" in at.warning[0].value
    at.sidebar.button(key="preset_Der kurze hält").click().run(timeout=TIMEOUT)
    assert [m.value for m in at.metric] == ["17.945", "3.385"]
    at.sidebar.button(key="preset_Wie geübt").click().run(timeout=TIMEOUT)
    assert [m.value for m in at.metric] == ["18.569", "136"]


def test_weniger_programme_ist_gruen_mehr_ist_rot():
    at = _fresh_app()
    gruen = at.metric[1].proto
    at.sidebar.button(key="preset_Nach dem Wechsel").click().run(timeout=TIMEOUT)
    rot = at.metric[1].proto
    assert (gruen.MetricColor.Name(gruen.color), gruen.MetricDirection.Name(gruen.direction)) == ("GREEN", "DOWN")
    assert (rot.MetricColor.Name(rot.color), rot.MetricDirection.Name(rot.direction)) == ("RED", "UP")
