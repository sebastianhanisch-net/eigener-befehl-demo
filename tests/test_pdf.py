"""Der PDF-Export läuft für jede Wahl und enthält die Zahlen."""

import zlib

import pytest

import ebf_constants as C
from ebf_pdf_export import generate_pdf


def _text(pdf: bytes) -> str:
    teile = []
    for stueck in pdf.split(b"stream\n")[1:]:
        try:
            teile.append(zlib.decompress(stueck.split(b"\nendstream")[0]).decode("latin-1"))
        except zlib.error:
            pass
    return "".join(teile)


@pytest.mark.parametrize("art", C.ARTEN)
def test_pdf(daten, art):
    bild = daten["bilder"][art][-1]
    pdf = generate_pdf("Ein eigener Befehl", ["Bild: färben – „gepunktet“"], bild["feld"],
                       [("Ohne eigenen Befehl", "vor, färben", "17.945")], [["gepunktet (259)", "1", "2", "3"]])
    assert pdf.startswith(b"%PDF")
    text = _text(pdf)
    assert "17.945" in text and "gepunktet \\(259\\)" in text and "färben" in text
