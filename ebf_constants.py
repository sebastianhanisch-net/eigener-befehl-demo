"""Konstanten: die zwei eigenen Befehle, die Bilderarten, Farben und Presets."""

EIGENE = {"kurz": "SV", "lang": "SVS"}                       # Folge aus Grundbefehlen
BEFEHL_TEXT = {"kurz": "kurz: färben, vor", "lang": "lang: färben, vor, färben"}
BEFEHL_NAME = {"kurz": "der kurze Befehl", "lang": "der lange Befehl"}
ARTEN = ("durchgezogen", "gepunktet")
ART_TEXT = {"durchgezogen": "durchgezogen (wie geübt)", "gepunktet": "gepunktet (neu)"}
WORT = {"V": "vor", "L": "links", "R": "rechts", "S": "färben"}

COLOR_FELD = "#2F6B65"
COLOR_SPUR = "rgba(47,107,101,0.18)"                          # ausgelassene Kästchen eines gepunkteten Weges
COLOR_TURTLE = "#B4532A"
COLOR_EIGEN = "#B4532A"

BILD_MAX = 292                                                # größte Zahl an Bildern einer Art

# Die Startbilder der Presets sind die zwei Beispiele aus „Von Hand“: die gerade Viererlinie (durchgezogen) und drei gepunktete
# Kästchen in gerader Linie (tests/test_presets.py prüft die Nummern gegen die Daten).
BILD_GERADE, BILD_PUNKTE = 160, 149

PRESETS = {
    "Wie geübt": {"befehl": "lang", "art": "durchgezogen", "bild": BILD_GERADE},
    "Nach dem Wechsel": {"befehl": "lang", "art": "gepunktet", "bild": BILD_PUNKTE},
    "Der kurze hält": {"befehl": "kurz", "art": "gepunktet", "bild": BILD_PUNKTE},
}
PRESET_HELP = {
    "Wie geübt": "Langer Befehl, durchgezogene Wege: Bei dieser Kombination spart er im Mittel am meisten.",
    "Nach dem Wechsel": "Langer Befehl, gepunktete Wege: Er passt nirgends und bremst die Suche.",
    "Der kurze hält": "Kurzer Befehl, gepunktete Wege: Er passt weiter in jede Lösung.",
}
DEFAULT_BEFEHL, DEFAULT_ART, DEFAULT_BILD = "lang", "durchgezogen", BILD_GERADE
