# Wie stark verzerren fehlende Beschäftigungsgewichte den Vergleich der KI-Nutzung?

**WP01-G · Eigenständige Zusammenfassung des Messanhangs · 14. Dezember 2026**

Zwischen den Angaben für das erste und zweite Quartal 2026 wuchs der Abstand der ausgewiesenen KI-Nutzungsquoten zwischen den beiden untersuchten Ländergruppen. Gewichtet man die Länder nach ihrer Beschäftigtenzahl und berücksichtigt die fehlenden Gewichte über regionale Summen, beträgt der Anstieg **1,2784 bis 1,2788 Prozentpunkte**. Beschränkt man die Rechnung auf Länder mit einem eigenen Beschäftigungswert, sind es 1,2759 Punkte. Die fehlenden Gewichte erklären den Anstieg unter diesen Annahmen also kaum.

## Was wird verglichen?

Microsoft veröffentlicht für 147 Länder und Gebiete eine Schätzung der Nutzung generativer KI unter 15- bis 64-Jährigen. Sie beruht auf bereinigten technischen Nutzungsdaten und umfasst auch private Nutzung. Für 141 Gebiete liegen Werte der Weltbank für Bevölkerung und Bruttoinlandsprodukt 2024 vor. Wir sortieren sie nach dem nominalen BIP je Einwohner in US-Dollar und vergleichen die obersten mit den untersten 35. Die Gruppen bleiben in allen Rechnungen gleich.

Bei gleichem Gewicht je Land nimmt der Abstand um 1,0114 Prozentpunkte zu. Im hier vertieften Vergleich haben Länder mit mehr Erwerbstätigen ein höheres Gewicht. Dafür verwenden wir die Erwerbstätigkeit 2024 aus den Modellschätzungen der Internationalen Arbeitsorganisation (ILO), Ausgabe November 2026. Auch Selbstständige zählen dazu. Ein eigener Länderwert kann modelliert sein. Die Gewichtung erlaubt keinen Rückschluss darauf, wie viele Erwerbstätige KI im Beruf verwenden oder wie viele Arbeitsstunden entfallen.

## Was fehlt?

In der unteren Gruppe fehlen Afghanistan, die Zentralafrikanische Republik und Sudan als eigene Beschäftigungszeilen. Hinzu kommen im Mittelfeld Libanon und die Ukraine. Für die obere Gruppe liegen alle 35 Gewichte vor. Die 136 Länder mit eigenen Werten im Vergleichsdatensatz stehen für 96,9560 % der weltweiten Erwerbstätigkeit laut ILO. Mit den regionalen Annahmen lassen sich den 141 Ländern zusammen 97,6696 bis 98,2710 % zuordnen.

Die ILO-Gebietsliste umfasst 189 Einheiten. Die 175 einzeln ausgewiesenen Werte liegen zusammen um knapp 69,84 Millionen Personen unter der Weltsumme. Auch Gebiete ohne KI-Nutzungsangabe können Anteile an dieser Differenz haben. Für jede der 20 Teilregionen ziehen wir die vorhandenen Länderwerte von der regionalen Summe ab. Fehlen mehrere Länderwerte, prüfen wir sämtliche möglichen Verteilungen des Rests mit nichtnegativen Gewichten. Die Verteilung bleibt in beiden Quartalen gleich.

| Annahme über fehlende Gewichte | Zunahme des absoluten Abstands in Prozentpunkten |
|---|---:|
| Nur vorhandene Länderzeilen | 1,2759 |
| Alle Aufteilungen des weltweiten Rests | 1,2744 bis 1,2988 |
| Alle Aufteilungen innerhalb der Teilregionen | 1,2784 bis 1,2788 |
| Zusätzliche Annahmen über Einkommensgruppen | 1,2784 |

Die letzte Zeile setzt eine bestimmte Zuordnung der Länder zu Einkommensgruppen voraus. Mit der Einkommensspalte auf der ILO-Webseite widersprechen vier von neun geprüften Summen den Länderwerten. Wir verwenden für diese Zusatzrechnung die archivierten Weltbank-Kategorien und für die Westsahara die ILO-Zuordnung. Die daraus berechneten Restbeträge sind bedingte Rechenergebnisse. Sie dürfen nicht als veröffentlichte Länderstatistiken ausgegeben werden.

## Wo endet die Aussagekraft?

In der oberen Gruppe steigt die gewichtete Quote von 33,94 % auf 35,61 %. In der unteren steigt sie je nach regionaler Aufteilung um etwa 0,385 Punkte. Zwei der drei Gebiete ohne eigenes Gewicht in der unteren Gruppe weisen fast genau diesen Anstieg aus. Das erklärt, weshalb die Gewichtsverteilung am Ergebnis wenig ändert.

Anders verhält es sich mit der Genauigkeit der Nutzungsquoten. Erlaubt man für jeden angezeigten Wert unabhängig eine Abweichung von ±0,05 Prozentpunkten, kann der absolute Abstand bei regionaler Aufteilung um **1,0784 bis 1,4788 Prozentpunkte** wachsen. Die prozentuale Veränderung des Verhältnisses von oberer zu unterer Quote reicht hingegen von **−0,4470 % bis +2,2061 %**. Ob die untere Gruppe relativ aufholt, bleibt damit offen. Diese Spannen sind rechnerische Möglichkeiten und keine statistischen Konfidenzintervalle.

Vier Angaben für das erste Quartal weichen im Microsoft-Bericht um je 0,1 Prozentpunkte von der Datendatei ab. Von den beiden Vergleichsgruppen betrifft das nur Gambia. Mit den Berichtswerten beträgt der Anstieg bei regionaler Gewichtung 1,2786 bis 1,2789 Punkte. Schwerer wiegt eine andere Grenze. 26 der 35 unteren Länder teilen ihre gesamte ausgewiesene Zeitreihe mit mindestens einem anderen Gebiet. Zusammengefasste Schätzungen können unterschiedliche nationale Entwicklungen verdecken. Die Rechnung belegt daher weder eine Entwicklung der tatsächlichen nationalen Nutzung noch einen langfristigen Trend oder eine Verdrängung von Arbeit.

[Englischer Anhang](appendix.md) · [Datenquellen und Nutzungsbedingungen](sources.md) · [Rechenweg und Tests](README.md)

Explorative Auswertung mit internen KI-Prüfungen. Eine unabhängige fachliche Begutachtung und die Bestätigung der genauen regionalen Zuordnungen durch den Datenanbieter stehen aus.
