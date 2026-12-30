"""Kennzahlen und Urteil aus daten/ebf_daten.json. Reine Funktionen, kein Streamlit."""

import json
import statistics
from functools import lru_cache
from pathlib import Path

import ebf_constants as C

PFAD = Path(__file__).resolve().parent / "daten" / "ebf_daten.json"


@lru_cache(maxsize=1)
def lade_daten(pfad: str = str(PFAD)) -> dict:
    return json.loads(Path(pfad).read_text(encoding="utf-8"))


def bilder(daten, art):
    return daten["bilder"][art]


def anzahl(daten, art) -> int:
    return len(daten["bilder"][art])


def median(daten, art, fall) -> float:
    """Typische Zahl probierter Programme je Bild."""
    return statistics.median(b[fall][1] for b in daten["bilder"][art])


def zahl(n) -> str:
    """Ganze Zahl mit Tausenderpunkten."""
    return f"{round(n):,}".replace(",", ".")


def kurzzahl(n) -> str:
    """Große Zahlen lesbar: 75,997,001 -> „76 Mio.“, 486,655 -> „487.000“."""
    if n >= 1_000_000_000:
        return f"{n / 1e9:.1f} Mrd.".replace(".", ",", 1)
    if n >= 10_000_000:
        return f"{round(n / 1e6)} Mio."
    if n >= 1_000_000:
        return f"{n / 1e6:.1f} Mio.".replace(".", ",", 1)
    if n >= 100_000:
        return zahl(round(n, -3))
    return zahl(n)


def faktor_text(f: float) -> str:
    """Faktor ab 1: unter 10 mit einer Nachkommastelle, sonst ganz."""
    return f"{f:.1f}".replace(".", ",") if f < 10 else zahl(f)


def vergleich_text(ohne: float, mit: float) -> str:
    """„156-mal weniger“ oder „13-mal mehr“."""
    if mit == ohne:
        return "gleich viele"
    if mit < ohne:
        return f"{faktor_text(ohne / mit)}-mal weniger"
    return f"{faktor_text(mit / ohne)}-mal mehr"


def benutzt(bild, fall) -> bool:
    """Steht der eigene Befehl im gefundenen Programm?"""
    return "M" in bild[fall][0]


def ausgang(bild, fall) -> str:
    """„spart“ (kommt vor, weniger Programme), „bremst“ (kommt nicht vor, mehr Programme) oder „anders“."""
    ohne, mit = bild["ohne"][1], bild[fall][1]
    if benutzt(bild, fall) and mit < ohne:
        return "spart"
    if not benutzt(bild, fall) and mit > ohne:
        return "bremst"
    return "anders"


def gleiche(daten, art, fall, wie: str) -> int:
    """Bei wie vielen Bildern dieser Art derselbe Ausgang?"""
    return sum(ausgang(b, fall) == wie for b in daten["bilder"][art])


def urteil(bild, fall, art, wie_viele: int, alle: int):
    """(Art der Meldung, Text) für das gewählte Bild."""
    ohne, mit = bild["ohne"][1], bild[fall][1]
    name = C.BEFEHL_NAME[fall]
    worin = f"bei jedem der {alle} {art}en Bilder" if wie_viele == alle else f"bei {wie_viele} von {alle} {art}en Bildern"
    wie = ausgang(bild, fall)
    if wie == "spart":
        return "success", (f"**Passt in die Lösung und spart:** {zahl(mit)} statt {zahl(ohne)} probierte Programme, also "
                           f"{vergleich_text(ohne, mit)}. Dass er passt und spart, gilt {worin}; wie viel er spart, ist von Bild zu Bild verschieden.")
    if wie == "bremst":
        return "warning", (f"**Passt nicht und bremst:** {name[0].upper() + name[1:]} kommt in der Lösung nicht vor. Gefunden wird dasselbe Programm "
                           f"wie ohne ihn, aber vorher kommen mehr andere dran: {zahl(mit)} statt {zahl(ohne)}, also "
                           f"{vergleich_text(ohne, mit)}. Das gilt {worin}; der Faktor ist von Bild zu Bild verschieden.")
    return "info", f"{zahl(mit)} statt {zahl(ohne)} probierte Programme ({vergleich_text(ohne, mit)})."


def summen_faktor(daten, art, fall, bis: int) -> float:
    """Summe der probierten Programme mit / ohne, über die Bilder, die ohne eigenen Befehl höchstens `bis` Befehle brauchen."""
    wahl = [b for b in daten["bilder"][art] if len(b["ohne"][0]) <= bis]
    return sum(b[fall][1] for b in wahl) / sum(b["ohne"][1] for b in wahl)


def groesste_zahl(daten) -> int:
    return max(b[fall][1] for art in C.ARTEN for b in daten["bilder"][art] for fall in ("ohne", "kurz", "lang"))
