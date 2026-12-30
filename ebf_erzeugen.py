"""Erzeugt daten/ebf_daten.json. Lauf: python ebf_erzeugen.py (rund 10 Minuten, davon die meiste Zeit die 24 Befehlsreihenfolgen).

Je Bild und Fall (ohne, kurz, lang): das erste kürzeste Programm und die Zahl der probierten Programme. Im Programm steht M für den
eigenen Befehl. Dazu die Gegenproben, die die Seite und die README nennen."""

import itertools
import json
from pathlib import Path

import ebf_constants as C
import ebf_kandidaten as K
import ebf_suche as SU
import ebf_welt as W

PFAD = Path(__file__).resolve().parent / "daten" / "ebf_daten.json"
FAELLE = {"ohne": None, **C.EIGENE}
TIEFE = 30                      # weit über der längsten Lösung; die Suche endet, sobald alle Bilder gefunden sind
ZUSAMMEN_BIS = 11               # die zusammenfassende Suche nur über Bilder, die ohne eigenen Befehl so kurz lösbar sind


def suchen(bilder, grund=W.GRUNDBEFEHLE):
    return {fall: SU.suche(eigener, bilder, TIEFE, grund=grund) for fall, eigener in FAELLE.items()}


def programme(fund, fall, bild):
    return SU.aufwand_programme(fund[fall][bild].laenge, fund[fall][bild].rang, 4 if fall == "ohne" else 5)


def programmtext(treffer, grund=W.GRUNDBEFEHLE):
    return "".join(grund[i] if i < len(grund) else "M" for i in treffer.programm)


def vergleich(fund, bilder):
    """Je eigenem Befehl: wie viele Bilder schneller und langsamer als ohne (reines Durchprobieren)."""
    return {fall: {"schneller": sum(programme(fund, fall, b) < programme(fund, "ohne", b) for b in bilder),
                   "langsamer": sum(programme(fund, fall, b) > programme(fund, "ohne", b) for b in bilder)}
            for fall in C.EIGENE}


def zusammengefasst(bilder, fund):
    kurz = [b for b in bilder if fund["ohne"][b].laenge <= ZUSAMMEN_BIS]
    voll = {fall: SU.suche(eigener, kurz, ZUSAMMEN_BIS, beschneiden=False) for fall, eigener in FAELLE.items()}
    aus = {"bilder": len(kurz)}
    for fall in C.EIGENE:
        aus[fall] = {"schneller": sum(voll[fall][b].erzeugt < voll["ohne"][b].erzeugt for b in kurz),
                     "langsamer": sum(voll[fall][b].erzeugt > voll["ohne"][b].erzeugt for b in kurz),
                     "summe_faktor": sum(voll[fall][b].erzeugt for b in kurz) / sum(voll["ohne"][b].erzeugt for b in kurz)}
    return aus


def bauen():
    arten = {"durchgezogen": W.durchgezogen(), "gepunktet": W.gepunktet()}
    alle = [b for paare in arten.values() for b, _ in paare]
    fund = suchen(alle)
    daten = {"bilder": {}}
    for art, paare in arten.items():
        daten["bilder"][art] = [
            {"feld": sorted(map(list, bild)), "weg": [list(p) for p in weg],
             **{fall: [programmtext(fund[fall][bild]), programme(fund, fall, bild)] for fall in FAELLE}}
            for bild, weg in paare
        ]
    linien = [b for b, _ in arten["durchgezogen"]]
    punkte = [b for b, _ in arten["gepunktet"]]
    print("Hauptdaten fertig", flush=True)

    lange = [b for b, _ in W.laengere()]
    daten["laengere"] = {"bilder": len(lange), **vergleich(suchen(lange), lange)}
    print("längere Wege fertig", flush=True)

    daten["zusammengefasst"] = {art: zusammengefasst(bilder, fund) for art, bilder in (("durchgezogen", linien), ("gepunktet", punkte))}
    print("zusammenfassende Suche fertig", flush=True)

    daten["kandidaten"] = {
        "eine_loesung": K.rangfolge(K.punkte_eine_loesung(linien))[:3],
        "alle_loesungen": K.rangfolge(K.punkte_alle_loesungen(linien))[:3],
        "anzahl": len(K.kandidaten()),
    }
    print("Kandidaten fertig", flush=True)

    reihenfolgen = {}
    for folge in itertools.permutations(W.GRUNDBEFEHLE):
        grund = "".join(folge)
        f = suchen(alle, grund=grund)
        reihenfolgen[grund] = {
            "durchgezogen": vergleich(f, linien), "gepunktet": vergleich(f, punkte),
            "eine_loesung": K.rangfolge(K.punkte_eine_loesung(linien, grund=grund))[0][0],
        }
        print("Reihenfolge", grund, "fertig", flush=True)
    daten["reihenfolgen"] = reihenfolgen
    return daten


if __name__ == "__main__":
    PFAD.parent.mkdir(exist_ok=True)
    daten = bauen()
    PFAD.write_text(json.dumps(daten, separators=(",", ":"), ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print("geschrieben:", PFAD, PFAD.stat().st_size, "Bytes")
