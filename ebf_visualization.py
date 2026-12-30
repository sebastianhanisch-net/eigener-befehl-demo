"""Das Bild auf Kästchenpapier (Plotly, Achsen gesperrt) und die Programm-Kärtchen (HTML)."""

import plotly.graph_objects as go

import ebf_constants as C


def build_bild(feld, weg, art, mindestens: int = 7):
    """`feld`: gefärbte Kästchen, `weg`: alle Kästchen des Weges (bei gepunkteten Bildern werden die ausgelassenen blass gezeigt)."""
    gefaerbt = {tuple(f) for f in feld}
    alle = [tuple(p) for p in weg]
    xs, ys = [p[0] for p in alle] + [0], [p[1] for p in alle] + [0]
    seite = max(mindestens, max(xs) - min(xs) + 3, max(ys) - min(ys) + 3)
    links = (min(xs) + max(xs)) // 2 - seite // 2
    oben = (min(ys) + max(ys)) // 2 - seite // 2

    fig = go.Figure()

    def kasten(x, y, farbe, rand):
        fig.add_shape(type="rect", x0=x - 0.46, x1=x + 0.46, y0=y - 0.46, y1=y + 0.46, fillcolor=farbe, line={"color": rand, "width": 1},
                      layer="below")

    for x in range(links, links + seite):
        for y in range(oben, oben + seite):
            kasten(x, y, "rgba(0,0,0,0)", "rgba(128,128,128,0.25)")
    if art == "gepunktet":
        for x, y in alle:
            if (x, y) not in gefaerbt:
                kasten(x, y, C.COLOR_SPUR, "rgba(128,128,128,0.25)")
    for x, y in sorted(gefaerbt):
        kasten(x, y, C.COLOR_FELD, C.COLOR_FELD)
    fig.add_trace(go.Scatter(x=[0], y=[0], mode="markers", marker={"symbol": "triangle-up", "size": 18, "color": C.COLOR_TURTLE,
                             "line": {"color": "white", "width": 2}}, hovertext="Schildkröte am Start, Blick nach oben", hoverinfo="text"))
    fig.add_trace(go.Scatter(x=[links - 0.5, links + seite - 0.5], y=[oben - 0.5, oben + seite - 0.5], mode="markers",
                             marker={"size": 0.1, "color": "rgba(0,0,0,0)"}, hoverinfo="skip"))
    fig.update_xaxes(visible=False, fixedrange=True)
    fig.update_yaxes(visible=False, fixedrange=True, scaleanchor="x", scaleratio=1, autorange="reversed")
    fig.update_layout(height=340, margin={"l": 0, "r": 0, "t": 0, "b": 0}, showlegend=False,
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    return fig


def befehl_woerter(programm: str, eigener: str):
    """Die Befehle eines Programms als Wörter; der eigene (M) als seine ausgeschriebene Folge."""
    aus = []
    for b in programm:
        if b == "M":
            aus.append((", ".join(C.WORT[t] for t in eigener), True))
        else:
            aus.append((C.WORT[b], False))
    return aus


def karten(programm: str, eigener: str) -> str:
    """Kärtchen als HTML; der eigene Befehl farbig."""
    stil = "display:inline-block;padding:2px 8px;margin:2px;border-radius:6px;font-size:0.95rem;white-space:nowrap;"
    teile = []
    for wort, ist_eigen in befehl_woerter(programm, eigener):
        farbe = f"background:{C.COLOR_EIGEN};color:white;" if ist_eigen else "border:1px solid rgba(128,128,128,0.5);"
        teile.append(f'<span style="{stil}{farbe}">{wort}</span>')
    return '<div style="line-height:2.1">' + "".join(teile) + "</div>"
