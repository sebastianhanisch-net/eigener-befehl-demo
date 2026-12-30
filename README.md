# Ein eigener Befehl – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-eigener-befehl-demo.streamlit.app/)**

Lern-Demo für die Website „Sebastian Hanisch – Operations Research und Machine Learning“. Eine Schildkröte färbt Kästchen. Eine Suche probiert alle
Programme der Reihe nach durch. **Hilft ein eigener Befehl, den man aus Übungen baut, auch noch, wenn die Bilder anders aussehen?**

## Warum dieses Problem

Wer Programme durch Probieren sucht, kann häufige Folgen zu einem neuen Befehl zusammenfassen. Passende Programme werden dadurch kürzer, aber an
jeder Stelle gibt es eine Möglichkeit mehr. Die Seite zeigt beide Seiten dieser Rechnung an allen Bildern zweier Arten. **Neu ist das nicht**
(siehe unten), die Demo macht es nur sichtbar.

## Modell

* Befehle: **vor, links, rechts, färben**. Start auf einem Kästchen, Blick nach oben.
* Die Suche probiert zuerst das leere Programm, dann alle mit einem Befehl, dann alle mit zwei, und so weiter; innerhalb einer Länge in fester
  Reihenfolge (vor, links, rechts, färben, eigener Befehl). Gezählt werden die probierten Programme bis zum ersten, das genau das Bild färbt.
* Eigener Befehl: **kurz** = „färben, vor“, **lang** = „färben, vor, färben“.
* Ein Weg beginnt auf dem Startkästchen und geht je Schritt geradeaus, links oder rechts, ohne ein Kästchen zweimal zu betreten.
  **Durchgezogen:** alle Kästchen eines Weges aus 3 bis 6 Kästchen, **292** verschiedene Bilder. **Gepunktet:** jedes zweite Kästchen eines Weges aus
  5 oder 7 Kästchen, **259** verschiedene Bilder. Keine Stichprobe, keine Zufalls-Seeds.

## Befunde (gezählt an allen Bildern)

Typische Zahl probierter Programme je Bild (Median):

| Bilder | ohne eigenen Befehl | mit kurzem | mit langem |
|---|---|---|---|
| durchgezogen (292) | 75.997.001 | 486.655 (156-mal weniger) | 92.011 (826-mal weniger) |
| gepunktet (259) | 52.041.753 | 6.048.010 (8,6-mal weniger) | 697.989.910 (13-mal mehr) |

* Die Faktoren vergleichen die beiden Mediane; bei einzelnen Bildern sind sie kleiner oder größer.
* **Für jedes einzelne Bild:** Durchgezogen sind beide Befehle schneller als ohne. Gepunktet ist der kurze schneller und der lange langsamer.
* Der kurze Befehl steckt in jeder gepunkteten Lösung, der lange in keiner: Er färbt zwei Nachbarkästchen, und die enthält kein gepunktetes Bild.
  Mit dem langen wird dort dasselbe Programm gefunden wie ohne, nur später.
* Von Hand: drei gepunktete Kästchen in gerader Linie 17.945 Programme ohne, 3.385 mit dem kurzen, 66.785 mit dem langen. Gerade Linie aus vier
  Kästchen: 18.569 ohne, 780 kurz, 136 lang.
* Die größte Zahl für ein einzelnes Bild der Tabelle liegt bei 15,7 Milliarden; die Programme werden gezählt, nicht einzeln ausgeführt.

## Woher die zwei Befehle kommen

Sie sind Kandidaten, die verglichen werden, nicht „die besten“. Übung sind alle 292 durchgezogenen Bilder; für jede der 336 Folgen aus 2 bis 4
Befehlen zählen die beim Umschreiben der Lösungen gesparten Befehle, minus die eigene Länge.

* Mit **einer** Lösung je Bild gewinnt „färben, vor“ (1.312 Punkte; „färben, vor, färben“ 1.065).
* Darf man sich je Bild unter **allen** kürzesten Lösungen die günstigste aussuchen, gewinnt „färben, vor, färben“ (1.525 gegen 1.312;
  „vor, färben“ liegt mit 1.312 gleichauf mit dem kurzen).
* Die erste Lösung hängt an der Befehlsreihenfolge: Über alle 24 Reihenfolgen gewinnt beim Kürzen einer Lösung je 8-mal „färben, vor“, „vor,
  färben“ und „färben, vor, färben“.

## Ehrliche Grenzen

* Ein einziger eigener Befehl, alle Befehle gleich oft probiert. Gewichtete Verfahren können die Strafe kleiner machen (nicht gemessen).
* **Ein Wechsel muss nicht schaden:** Bei durchgezogenen Wegen aus 7 Kästchen (522 Bilder) bleiben beide Befehle bei jedem Bild schneller.
* **„Passt“ allein reicht nicht:** Ein Befehl kann in der Lösung stecken und trotzdem bremsen, wenn er zu wenig spart. Für das Startkästchen und das
  Kästchen sechs davor braucht die Suche ohne eigenen Befehl 71.001 Programme, mit dem kurzen 82.035.
* **Eine Suche, die gleiche Zwischenstände zusammenfasst, gewinnt viel weniger.** Gemessen an den Bildern, die ohne eigenen Befehl höchstens 11
  Befehle brauchen (68 durchgezogene, 52 gepunktete), in der hier verwendeten Befehlsreihenfolge: Der kurze ist gepunktet bei 10 Bildern
  langsamer, der lange bei allen 52 (zusammen 8,8-mal so viel Aufwand). Durchgezogen bleiben beide bei allen 68 schneller; der lange zusammen nur
  18-fach schneller statt 264-fach.
* Beim stumpfen Durchprobieren ändert die Reihenfolge der vier Grundbefehle die Zahlen, aber bei keinem Bild die Richtung (alle 24 nachgerechnet,
  der eigene Befehl bleibt hinten). Bei der zusammenfassenden Suche gilt das für den kurzen Befehl nicht: In anderer Reihenfolge kann er gepunktet
  bei den meisten Bildern langsamer sein.
* Die meisten gepunkteten Bilder stammen aus Wegen mit Abbiegungen und sehen oft wie schräge Muster aus.

## Verwandtes

Breite gegen Tiefe: [Ellis u. a. 2020, DreamCoder](https://arxiv.org/abs/2006.08381), Fußnote 1. Gelerntes Wissen kann eine Suche bremsen:
[Minton 1988](https://cdn.aaai.org/AAAI/1988/AAAI88-100.pdf). Bei anderer Verteilung der Aufgaben kann der Gewinn verschwinden:
[Zenkner u. a. 2024, AbstractBeam](https://arxiv.org/abs/2405.17514). Abkürzungen beim Lernen aus Belohnungen zeigt die
[Etappen-Demo](https://sebastianhanisch-etappen-nutzen-demo.streamlit.app/).

## Verifikation

* **Unabhängiger Rechenweg:** `tests/test_oracle_eigener_befehl.py` führt mit eigener Schildkröte für bis zu 12 kleine Bilder je Art und Fall jedes
  Programm der Reihe nach aus. Bei allen gespeicherten Programmen prüft es, dass sie das Bild färben und die Zahl zu ihrer Stelle passt.
* **Aussagen:** `tests/test_claims.py` rechnet die Datei neu (von den 24 Befehlsreihenfolgen stichprobenweise zwei) und prüft die Zahlen und die
  „bei jedem Bild“-Aussagen.
* **Kern von Hand:** `tests/test_algorithm.py`, Randfälle in `tests/test_edge_cases.py`.
* **Oberfläche:** AppTest (jede Kombination aus Befehl und Bilderart, Permalink, Schnellstart), Layout, Urteil, PDF, Footer.

## Dateien

| Datei | Zweck |
|---|---|
| `app.py` | Streamlit-App |
| `ebf_welt.py` | Schildkröte, Wege, alle Bilder |
| `ebf_suche.py` | Suche und Zählung |
| `ebf_kandidaten.py` | Kürzen der Übungslösungen |
| `ebf_erzeugen.py` | erzeugt `daten/ebf_daten.json` (rund 10 Minuten) |
| `ebf_evaluation.py` | Kennzahlen und Urteil |
| `ebf_visualization.py` | Bild und Programm-Kärtchen |
| `ebf_presets.py`, `ebf_layout.py`, `ebf_constants.py`, `ebf_pdf_export.py` | Schnellstart, Permalink, fester Kopf, Konstanten, PDF |
| `modul_frisch.py` | lädt geänderte Hilfsmodule nach einem Update neu |

## Lokal ausführen

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
