"""Ein eigener Befehl – hilft er auch bei neuen Aufgaben? Interaktive Lern-Demo.
Sebastian Hanisch – Operations Research und Machine Learning

Eine Suche probiert alle Programme einer Schildkröte durch. Mit einem eigenen Befehl werden passende Programme kürzer, aber jede Stelle
hat eine Möglichkeit mehr. Die Seite zeigt beides an allen Bildern zweier Arten. Lauffähig mit: streamlit run app.py
"""
# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
import streamlit as st

import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden

import ebf_constants as C
import ebf_evaluation as E
from ebf_layout import dunkles_design, kopf_css
from ebf_pdf_export import generate_pdf
from ebf_presets import (
    anderes_bild,
    begrenze_bild,
    init_session_state_defaults,
    load_permalink_settings,
    sidebar_presets,
    sync_query_params,
)
from ebf_visualization import befehl_woerter, build_bild, karten

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben geladenen Hilfsmodule merken

st.set_page_config(page_title="Ein eigener Befehl – Sebastian Hanisch", layout="wide")

daten = E.lade_daten()

st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🐢 Ein eigener Befehl")
st.markdown(
    """
Eine **Schildkröte** färbt Kästchen. Ein Computer sucht zu einem Bild das Programm, indem er **alle Programme der Reihe nach durchprobiert**, die
kurzen zuerst. Aus Übungen mit durchgezogenen Wegen lässt sich ein **eigener Befehl** bauen, der eine häufige Folge in einem Zug erledigt.
**Hilft der auch, wenn die Bilder plötzlich gepunktet sind?** Woher die Befehle kommen und wo die Grenzen liegen, steht unten.
"""
)
st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um sie zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()
    st.header("⚙️ Einstellungen")
    befehl = st.radio("Eigener Befehl", list(C.EIGENE), format_func=C.BEFEHL_TEXT.get, key="befehl_radio",
                      help="Der fünfte Befehl, den die Suche zusätzlich zu vor, links, rechts und färben benutzen darf.")
    art = st.radio("Bilder", list(C.ARTEN), format_func=C.ART_TEXT.get, key="art_radio",
                   help="Durchgezogen: alle Kästchen eines Weges. Gepunktet: nur jedes zweite.")
    anzahl = E.anzahl(daten, art)
    begrenze_bild(anzahl)
    nummer = st.number_input(f"Bild Nr. (1 bis {anzahl})", min_value=1, max_value=anzahl, step=1, key="bild_input")
    st.button("🎲 Anderes Bild", width="stretch", on_click=anderes_bild, args=(anzahl,))

sync_query_params({"befehl_radio": befehl, "art_radio": art, "bild_input": int(nummer)})

bild = E.bilder(daten, art)[int(nummer) - 1]
eigener = C.EIGENE[befehl]
ohne, mit = bild["ohne"], bild[befehl]

with st.expander("So probiert die Suche", expanded=True):
    st.markdown(
        f"""
1. Erst kommt das leere Programm, dann alle mit einem Befehl, dann alle mit zwei, und so weiter, bis eines genau das Bild färbt. **Gezählt** wird, wie viele Programme dafür nötig sind.
2. Ohne eigenen Befehl gibt es an jeder Stelle **vier** Möglichkeiten, mit ihm **fünf**.
3. Passt der neue Befehl, werden die Programme kürzer. Schneller wird die Suche nur, wenn er dabei genug Befehle spart. Passt er gar nicht, gibt es nur mehr zu probieren.

Die Programme werden gezählt, nicht einzeln ausgeführt: Bis zu {E.kurzzahl(E.groesste_zahl(daten))} sind es für ein einziges Bild.
"""
    )

# --- Das Bild und die Programme --------------------------------------------------------------------------------------------------------------

links, rechts = st.columns([2, 3])
with links:
    st.markdown(f"**Bild {int(nummer)}** ({art})")
    st.plotly_chart(build_bild(bild["feld"], bild["weg"], art), width="stretch", key="bild_chart", config={"displayModeBar": False})
    st.caption("Dreieck: die Schildkröte am Start, Blick nach oben."
               + (" Blass: die ausgelassenen Kästchen des Weges." if art == "gepunktet" else ""))
with rechts:
    st.markdown("**Ohne eigenen Befehl**")
    st.markdown(karten(ohne[0], eigener), unsafe_allow_html=True)
    st.markdown(f"**Mit eigenem Befehl** ({C.BEFEHL_TEXT[befehl]})")
    st.markdown(karten(mit[0], eigener), unsafe_allow_html=True)
    m1, m2 = st.columns(2)
    m1.metric("Probierte Programme ohne", E.zahl(ohne[1]))
    # Der Vergleich ist ein Text ohne Vorzeichen, Streamlit liest ihn als Zunahme: „normal“ färbt ihn grün, „inverse“ rot.
    weniger = mit[1] < ohne[1]
    m2.metric("Probierte Programme mit", E.zahl(mit[1]), delta=E.vergleich_text(ohne[1], mit[1]),
              delta_color="normal" if weniger else "inverse", delta_arrow="down" if weniger else "up")

art_meldung, text = E.urteil(bild, befehl, art, E.gleiche(daten, art, befehl, E.ausgang(bild, befehl)), anzahl)
getattr(st, art_meldung)(text)
if art == "gepunktet" and befehl == "lang":
    st.markdown("Er **kann** dort nie passen: „färben, vor, färben“ färbt zwei Nachbarkästchen, und die gibt es in gepunkteten Bildern nicht.")

# --- Alle Bilder -----------------------------------------------------------------------------------------------------------------------------

st.markdown("## 📊 Alle Bilder")
ZELLE = "padding:5px 8px;"
tabelle = []
zeilen_html = []
for a in C.ARTEN:
    m_ohne = E.median(daten, a, "ohne")
    zellen = [f"<td style='{ZELLE}'>{a}<br><small>{E.anzahl(daten, a)} Bilder</small></td>", f"<td style='{ZELLE}white-space:nowrap'>{E.kurzzahl(m_ohne)}</td>"]
    zeile = [f"{a} ({E.anzahl(daten, a)})", E.zahl(m_ohne)]
    for fall in C.EIGENE:
        m = E.median(daten, a, fall)
        stil = ZELLE + (f"border:2px solid {C.COLOR_EIGEN};" if (a, fall) == (art, befehl) else "")
        zellen.append(f"<td style='{stil}'><b style='white-space:nowrap'>{E.kurzzahl(m)}</b><br><small>{E.vergleich_text(m_ohne, m)}</small></td>")
        zeile.append(E.zahl(m))
    zeilen_html.append("<tr>" + "".join(zellen) + "</tr>")
    tabelle.append(zeile)
kopf = "".join(f"<th style='{ZELLE}text-align:left'>{t}</th>" for t in ("Bilder", "ohne", "mit kurzem", "mit langem"))
st.markdown(f"<div style='overflow-x:auto'><table style='font-size:0.95rem'><tr>{kopf}</tr>{''.join(zeilen_html)}</table></div>", unsafe_allow_html=True)
st.caption("Typische Zahl probierter Programme je Bild (Median: die eine Hälfte der Bilder braucht weniger, die andere mehr). "
           "„Mal weniger“ und „mal mehr“ vergleichen diese mittleren Werte; bei einzelnen Bildern ist der Faktor kleiner oder größer. Umrahmt: Ihre Wahl.")


def _programm_text(programm):
    return ", ".join(f"[{w}]" if eigen else w for w, eigen in befehl_woerter(programm, eigener))


st.download_button(
    "📄 Ergebnis als PDF herunterladen",
    data=generate_pdf("Ein eigener Befehl", [f"Eigener Befehl: {C.BEFEHL_TEXT[befehl]}", f"Bild {int(nummer)} von {anzahl} ({art})"], bild["feld"],
                      [("Ohne eigenen Befehl", _programm_text(ohne[0]), E.zahl(ohne[1])), ("Mit eigenem Befehl", _programm_text(mit[0]), E.zahl(mit[1]))],
                      tabelle),
    file_name="eigener_befehl.pdf", mime="application/pdf", key="pdf_download",
)

# --- Ausklapper ------------------------------------------------------------------------------------------------------------------------------

with st.expander("✋ Von Hand"):
    st.markdown(
        """
**Drei gepunktete Kästchen in gerader Linie** (Schnellstart „Nach dem Wechsel“). Das Programm braucht 7 Befehle: färben, vor, vor, färben, vor, vor, färben.

* Schon die **kürzeren** Programme (0 bis 6 Befehle) sind ohne eigenen Befehl 5.461, mit ihm 19.531: 1 + 4 + 16 + … gegen 1 + 5 + 25 + …
* Bis zum Treffer sind es ohne eigenen Befehl **17.945** Programme, mit dem langen **66.785**: dasselbe Programm, nur später erreicht.
* Mit dem kurzen reichen 5 Befehle, und es sind **3.385** Programme.

**Gerade Linie aus vier Kästchen** (Schnellstart „Wie geübt“): ohne eigenen Befehl 18.569 Programme (7 Befehle), mit dem kurzen 780, mit dem
langen 136 (nur 3 Befehle: lang, vor, lang). Gezählt wird immer auch das leere Programm.
"""
    )

kand = daten["kandidaten"]
with st.expander("🧰 Woher die zwei Befehle kommen"):
    st.markdown(
        f"""
Die zwei Befehle sind **Kandidaten**, die wir vergleichen, nicht „die besten“. So entstehen sie: Alle {E.anzahl(daten, 'durchgezogen')}
durchgezogenen Bilder sind die Übung. Für jede der {kand['anzahl']} Folgen aus 2 bis 4 Befehlen wird gezählt, wie viele Befehle sie spart, wenn
man die Lösungen damit umschreibt (minus ihre eigene Länge). Dem Prinzip nach wählen so Verfahren, die sich eine Bibliothek eigener Befehle bauen.

* Mit **einer** Lösung je Bild gewinnt „färben, vor“: {E.zahl(kand['eine_loesung'][0][1])} Punkte, der lange bekommt {E.zahl(kand['eine_loesung'][1][1])}.
* Darf man sich je Bild unter **allen** kürzesten Lösungen die günstigste aussuchen, gewinnt „färben, vor, färben“: {E.zahl(kand['alle_loesungen'][0][1])} gegen {E.zahl(kand['alle_loesungen'][1][1])} Punkte.
* Welche Lösung man zuerst findet, hängt an der Reihenfolge der Befehle: Über alle 24 Reihenfolgen gewinnt beim Kürzen einer Lösung je 8-mal
  „färben, vor“, „vor, färben“ und „färben, vor, färben“.
"""
    )

zus = daten["zusammengefasst"]
rein_lang = 1 / E.summen_faktor(daten, "durchgezogen", "lang", 11)
with st.expander("⚠️ Annahmen, Grenzen und bekannte Probleme"):
    st.markdown(
        f"""
* **Ein einziger eigener Befehl,** und alle Befehle werden gleich oft probiert. Viele Verfahren gewichten Befehle nach Nützlichkeit; dann kann die
  Strafe kleiner ausfallen (hier nicht gemessen).
* **Ein Wechsel muss nicht schaden:** Bei längeren durchgezogenen Wegen (7 Kästchen, alle {daten['laengere']['bilder']} Bilder) bleiben beide
  Befehle schneller.
* **„Passt“ allein reicht nicht:** Ein Befehl kann in der Lösung stecken und trotzdem bremsen, wenn er zu wenig spart. Für das Startkästchen und das
  Kästchen sechs davor braucht die Suche ohne eigenen Befehl 71.001 Programme, mit dem kurzen 82.035.
* **Eine klügere Suche verkleinert die Gewinne.** Fasst sie Programme zusammen, die zum selben Zwischenstand führen (Bild, Ort, Blickrichtung),
  so ist der kurze Befehl bei {zus['gepunktet']['kurz']['langsamer']} von {zus['gepunktet']['bilder']} gepunkteten Bildern langsamer als ohne, der
  lange bei allen {zus['gepunktet']['lang']['langsamer']} (zusammen {E.faktor_text(zus['gepunktet']['lang']['summe_faktor'])}-mal so viel Aufwand). Durchgezogen
  bleiben beide schneller, der lange zusammen nur {E.faktor_text(1 / zus['durchgezogen']['lang']['summe_faktor'])}-fach statt {E.faktor_text(rein_lang)}-fach.
  Gemessen nur an Bildern, die ohne eigenen Befehl höchstens 11 Befehle brauchen, und in der hier verwendeten Befehlsreihenfolge.
* **Die Reihenfolge der vier Grundbefehle:** Beim stumpfen Durchprobieren ändert sie die Zahlen, aber bei keinem Bild die Richtung (alle 24
  nachgerechnet, der eigene Befehl bleibt hinten). Bei der zusammenfassenden Suche gilt das für den kurzen Befehl nicht: In anderer Reihenfolge
  kann er gepunktet bei den meisten Bildern langsamer sein.
* **Die meisten gepunkteten Bilder** stammen aus Wegen mit Abbiegungen und sehen oft wie schräge Muster aus.
* **Bekannt** ist der Zusammenhang längst: Eine Suche wird mit jedem zusätzlichen Befehl breiter und mit kürzeren Lösungen flacher
  ([Ellis u. a. 2020, DreamCoder](https://arxiv.org/abs/2006.08381), Fußnote 1); gelerntes Wissen kann eine Suche bremsen
  ([Minton 1988](https://cdn.aaai.org/AAAI/1988/AAAI88-100.pdf)); bei einer anderen Verteilung der Aufgaben kann der Gewinn verschwinden
  ([Zenkner u. a. 2024, AbstractBeam](https://arxiv.org/abs/2405.17514)).
"""
    )

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(
        r"""
**Gegeben** ein Bild $Z$ (Menge gefärbter Kästchen). **Gesucht** das erste Programm, das genau $Z$ färbt.

| Symbol | Bedeutung |
|---|---|
| $B$ | die Befehle: vor, links, rechts, färben, mit eigenem Befehl zusätzlich dieser (eine feste Folge aus den vier) |
| $a = \lvert B\rvert$ | Zahl der Befehle, 4 oder 5 |
| $p = (i_1, \dots, i_n)$ | ein Programm aus $n$ Befehlen, $i_k \in \{0, \dots, a-1\}$ |
| $I(p)$ | die Kästchen, die $p$ färbt |

Probiert wird nach Länge, innerhalb einer Länge in fester Reihenfolge. Die Zahl der probierten Programme bis zum ersten $p$ mit $I(p) = Z$ ist
"""
    )
    st.latex(r"N(p) = \underbrace{\frac{a^{n}-1}{a-1}}_{\text{alle kürzeren}} + \underbrace{\sum_{k=1}^{n} i_k\,a^{\,n-k}}_{\text{Rang in der Länge}} + 1")
    st.markdown(
        r"""
**Faustregel** (nur die führenden Glieder): Spart der Befehl $s$ von $n$ Befehlen, stehen etwa $5^{\,n-s}$ gegen $4^{\,n}$. Er lohnt also grob,
wenn $s > n\,(1 - \ln 4 / \ln 5) \approx 0{,}14\,n$. Bei $s = 0$ bringt er nichts und kostet so gut wie immer zusätzliche Versuche.
"""
    )

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)
