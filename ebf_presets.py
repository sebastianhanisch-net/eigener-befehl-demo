"""Permalink (nur gültige Werte), Presets (Schnellstart in der Seitenleiste) und der Würfel für ein anderes Bild."""

import random
from dataclasses import dataclass

import streamlit as st

import ebf_constants as C


@dataclass(frozen=True)
class SettingSpec:
    url_param: str
    caster: type
    default: object
    lo: float | None = None
    hi: float | None = None
    wahl: tuple = ()


SETTING_SPECS = {
    "befehl_radio": SettingSpec("befehl", str, C.DEFAULT_BEFEHL, wahl=tuple(C.EIGENE)),
    "art_radio": SettingSpec("bilder", str, C.DEFAULT_ART, wahl=C.ARTEN),
    "bild_input": SettingSpec("bild", int, C.DEFAULT_BILD, 1, C.BILD_MAX),
}
PRESET_KEYS = {"befehl": "befehl_radio", "art": "art_radio", "bild": "bild_input"}


def init_session_state_defaults():
    for state_key, spec in SETTING_SPECS.items():
        if state_key not in st.session_state:
            st.session_state[state_key] = spec.default


def load_permalink_settings():
    """Einmal je Sitzung: Werte aus der Adresszeile übernehmen; Unbekanntes wird ignoriert, Zahlen werden begrenzt."""
    if "permalink_loaded" in st.session_state:
        return
    qp = st.query_params
    for state_key, spec in SETTING_SPECS.items():
        if spec.url_param not in qp:
            continue
        try:
            value = spec.caster(qp[spec.url_param])
        except (ValueError, TypeError):
            continue
        if spec.wahl and value not in spec.wahl:
            continue
        if spec.lo is not None:
            value = max(spec.lo, value)
        if spec.hi is not None:
            value = min(spec.hi, value)
        st.session_state[state_key] = value
    st.session_state["permalink_loaded"] = True


def sync_query_params(values):
    """`values`: {state_key: aktueller Wert}; die Adresszeile spiegelt die Konfiguration."""
    try:
        for state_key, value in values.items():
            st.query_params[SETTING_SPECS[state_key].url_param] = str(value)
    except Exception:
        pass


def begrenze_bild(anzahl: int):
    """Vor dem Zeichnen des Feldes: Die zwei Bilderarten haben verschieden viele Bilder."""
    st.session_state["bild_input"] = min(int(st.session_state.get("bild_input", C.DEFAULT_BILD)), anzahl)


def apply_preset(name):
    """Setzt JEDEN Regler (ein Preset ohne Eintrag für einen Regler meint dessen Standardwert, wie `aktives_preset`)."""
    for key, state_key in PRESET_KEYS.items():
        st.session_state[state_key] = C.PRESETS[name].get(key, SETTING_SPECS[state_key].default)


def aktives_preset():
    """Name des Presets, dessen Werte GENAU den aktuellen Einstellungen entsprechen, sonst None."""
    preset_key_of = {state_key: key for key, state_key in PRESET_KEYS.items()}
    for name, preset in C.PRESETS.items():
        if all(st.session_state.get(k, spec.default) == preset.get(preset_key_of.get(k), spec.default) for k, spec in SETTING_SPECS.items()):
            return name
    return None


def sidebar_presets():
    st.header("🎯 Schnellstart")
    st.caption("Ein Beispiel laden:")
    aktiv = aktives_preset()
    for name in C.PRESETS:
        st.button(name, width="stretch", on_click=apply_preset, args=(name,), help=C.PRESET_HELP.get(name, ""), key=f"preset_{name}",
                  type="primary" if aktiv == name else "secondary")


def anderes_bild(anzahl: int):
    st.session_state["bild_input"] = random.randint(1, anzahl)
