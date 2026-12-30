"""Ergebnis als PDF (fpdf2, Kernschrift Helvetica: Umlaute gehen, Gedankenstrich und Emoji nicht)."""

from fpdf import FPDF

import ebf_constants as C

_REPLACE = {"–": "-", "—": "-", "−": "-", "„": '"', "“": '"', "→": "->"}


def _clean(text: str) -> str:
    for a, b in _REPLACE.items():
        text = text.replace(a, b)
    return text.encode("latin-1", "replace").decode("latin-1")


def _zeile(pdf, text, hoehe=5.5, stil="", groesse=10):
    pdf.set_font("Helvetica", stil, groesse)
    pdf.multi_cell(0, hoehe, _clean(text), new_x="LMARGIN", new_y="NEXT")


def generate_pdf(titel: str, kopfzeilen: list, feld: list, programme: list, tabelle: list) -> bytes:
    """`programme`: [(Überschrift, Programmtext, probierte Programme)], `tabelle`: [(Art, ohne, kurz, lang)] als Texte."""
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    _zeile(pdf, titel, 10, "B", 16)
    for z in kopfzeilen:
        _zeile(pdf, z)
    pdf.ln(3)

    zellen = {tuple(f) for f in feld}
    xs, ys = [x for x, _ in zellen] + [0], [y for _, y in zellen] + [0]
    links, rechts, oben, unten = min(xs) - 1, max(xs) + 1, min(ys) - 1, max(ys) + 1
    s, x0, y0 = 8, pdf.l_margin, pdf.get_y()
    farbe = tuple(int(C.COLOR_FELD[i:i + 2], 16) for i in (1, 3, 5))
    for x in range(links, rechts + 1):
        for y in range(oben, unten + 1):
            pdf.set_fill_color(*(farbe if (x, y) in zellen else (255, 255, 255)))
            pdf.set_draw_color(190, 190, 190)
            pdf.rect(x0 + (x - links) * s, y0 + (y - oben) * s, s, s, style="DF")
    pdf.set_draw_color(180, 83, 42)
    pdf.rect(x0 + (0 - links) * s + 2, y0 + (0 - oben) * s + 2, s - 4, s - 4)          # Start der Schildkröte
    pdf.set_y(y0 + (unten - oben + 1) * s + 3)
    _zeile(pdf, "Start der Schildkröte: eingerahmtes Kästchen, Blick nach oben.", 4.5, "", 8)
    pdf.ln(2)

    for ueberschrift, programm, anzahl in programme:
        _zeile(pdf, f"{ueberschrift}: {anzahl} probierte Programme", 6, "B")
        _zeile(pdf, programm)
    pdf.ln(3)

    _zeile(pdf, "Alle Bilder, typische Zahl probierter Programme (Median)", 6, "B")
    breiten = (45, 40, 45, 45)
    pdf.set_font("Helvetica", "B", 9)
    for breite, kopf in zip(breiten, ("Bilder", "ohne eigenen", "mit kurzem", "mit langem")):
        pdf.cell(breite, 6, _clean(kopf), border=1)
    pdf.ln()
    pdf.set_font("Helvetica", "", 9)
    for zeile in tabelle:
        for breite, wert in zip(breiten, zeile):
            pdf.cell(breite, 6, _clean(wert), border=1)
        pdf.ln()
    return bytes(pdf.output())
