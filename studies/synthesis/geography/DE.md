# SYN-G · Wer fehlt, wenn wir Studien verknüpfen?

**Forschungsentwurf 0.2 vom 15. Dezember 2026.** Die Ergebnisse wurden rechnerisch gegengeprüft. Eine fachliche Begutachtung durch Menschen steht aus.

[Englisches Manuskript](paper.pdf) · [Quelltext](paper.tex) · [Interaktiver Vergleich](scenarios.html) · [Daten und Quellen](sources.md) · [Reproduktion](README.md)

## Ein einziges Datenkriterium verändert die Antwort

Deutschland und Indien haben in der verwendeten Statistik zur Arbeitslosenunterstützung einen Eintrag für 2022. Für die USA und Brasilien endet die Reihe 2021. Wer nur neuere Einträge zulässt, berücksichtigt bei der gemeinsamen Auswertung die ersten beiden Länder und verliert die anderen beiden. Ändert sich dadurch auch die Aussage darüber, welchen Einkommensschutz eine bestimmte Auszahlungsmethode leisten kann?

Wir verknüpfen Länder- und Gebietsangaben aus vier Quellen. Sie betreffen die Nutzung von KI, das technische Potenzial in Berufen, die Beschäftigung entlang internationaler Produktionsketten und die gemeldete Absicherung bei Arbeitslosigkeit. Von 225 einzeln geführten Gebieten haben 47 alle vier Angaben. Sie stehen für 51,84 Prozent der Weltbevölkerung, 52,14 Prozent der Beschäftigten und 69,32 Prozent des nominalen Welt-BIP im Jahr 2024. Bei strengeren Anforderungen bleiben 27 Gebiete mit 32,45 Prozent der Beschäftigung und 26,87 Prozent der Wirtschaftsleistung. Alle 20 Ausfälle gehen auf das Jahr der Leistungsstatistik zurück.

Keine der 25 Volkswirtschaften in der niedrigen Einkommensgruppe ist im gemeinsamen Vergleich vertreten. Auch von den 48 Gebieten in Subsahara-Afrika bleibt keines. Nigeria und Senegal kämen bei geringeren Qualitätsanforderungen an die Berufsstatistik hinzu. China, Südkorea und Kanada fehlt die verwendete Hauptkennzahl zur beruflichen Exposition. In Lateinamerika und der Karibik repräsentieren sechs von 42 Gebieten immerhin drei Viertel der erfassten Beschäftigung. Deutschland zählt bei den EU-Summen nur einmal.

## Wer bekommt Geld und wie viel fehlt danach?

In einer Modellrechnung verlieren zehn Prozent der Beschäftigten für einen Monat jeweils eine Einkommenseinheit. Das Risiko sei zunächst überall gleich. Der erste Auszahlungsweg erreicht 80 Prozent der zuvor formell Beschäftigten und niemanden außerhalb dieser Gruppe. Der zweite ist vom Beschäftigungsstatus unabhängig und erreicht jeweils die Hälfte. Einschließlich Verwaltung kostet die Auszahlung einer Einheit 1,05 beziehungsweise 1,20. Für jede betroffene Person stehen 0,40 Einheiten aus einer externen Finanzierungsquelle bereit.

Sobald mehr als 41,67 Prozent der Betroffenen zuvor formell beschäftigt waren, ersetzt der erste Weg mehr Einkommen. Mehr Menschen erreicht er erst oberhalb von 62,5 Prozent. Diese beiden Ziele können auseinanderfallen.

| Gebietsauswahl | Formeller Anteil bei gleichem Risiko | Unterschied beim ersetzten Einkommen in Prozentpunkten |
|---|---:|---:|
| 47 gemeinsame Gebiete | 43,11–50,63 % | +1,15 bis +4,76 |
| 27 mit aktuellen Angaben | 26,67–38,92 % | −12,00 bis −2,19 |
| 20 durch das Datum ausgeschlossene Gebiete | 62,64–79,96 % | +4,76 |
| Übrige 142 Gebiete im Arbeitsmarktmodell | 33,13–41,24 % | −6,83 bis −0,34 |
| Weltmodell mit 189 Gebieten | 42,21 % | +0,43 |

Ein positives Vorzeichen bedeutet, dass die Auszahlung über formelle Beschäftigung mehr ersetzt. In den beiden ersten Gruppen erreicht der statusunabhängige Weg dennoch durchweg mehr Menschen. Die Weltrechnung ergibt einen kleinen Vorteil beim Einkommensersatz über formelle Beschäftigung. Er bleibt unter der vorab gewählten Schwelle von einem Prozentpunkt.

## Wie belastbar ist die Umkehr?

Internationale Summen zur informellen Arbeit lassen offen, auf welche Länder sich die Beschäftigten verteilen. Die erste Rechnung mit 22 getrennten Regionen und Länderzeilen erlaubt bei beiden Gebietsauswahlen beide Vorzeichen. Die Tabelle nutzt eine anschließende Rekonstruktion mit 84 teils überlappenden Ländergruppen. Die Berechnung liefert für jede Grenze eine mögliche Verteilung und einen mathematischen Nachweis, dass keine zulässige Verteilung darüber hinausgeht. Eine kurze Rechnung mit wenigen zusätzlichen Summen belegt schon die unterschiedlichen Vorzeichen.

Die historische Gruppenzuordnung ist eine überprüfbare Annahme. Die Zusammensetzung einiger Aggregate ließ sich nur näherungsweise rekonstruieren. Dürfen alle informellen Anteile in den Gruppen gemeinsam ungünstig von den gedruckten Werten abweichen, genügen 0,677 Prozentpunkte je Gruppe als zulässiger Fehler, um bei den 47 Gebieten einen Gleichstand zu ermöglichen. Schon 0,042 Prozentpunkte können die garantierte Differenz unter einen Punkt drücken. Diese Grenzen sagen nichts über die Wahrscheinlichkeit solcher Abweichungen.

Auch die Verteilung der Verluste zählt. Bei unverändertem Budget sind die entgegengesetzten Vorzeichen für alle zulässigen Verteilungen nur gesichert, wenn das Risiko formell Beschäftigter zwischen rund 94,3 und 112,1 Prozent des Risikos informell Beschäftigter liegt. Frei gewählte Betroffenheit lässt beide Rangfolgen zu. Der [interaktive Vergleich](scenarios.html) zeigt, wie sich diese Aussagen mit dem Risiko, dem Budget und der Zahl der verwendeten Gruppen ändern.

Sieben der 47 Gebiete melden bei der Arbeitslosenunterstützung einen Wert von null. Darunter sind Indien und Indonesien. Zusammen stellen die sieben 47,5 Prozent der Beschäftigten dieser Auswahl. Eine Null ist ein vorhandener Datenpunkt. Wer sie als fehlend behandelt, dreht in diesem Fall sogar die Rangfolge der modellierten Reichweite um. Die Statistik gibt keine Auskunft darüber, wann eine neu arbeitslose Person tatsächlich Geld erhält.

## Internationale Lieferketten

Im zweiten Test bleiben alle Lieferbeziehungen und Aufträge aus WP05-I unverändert. Die Rechnung verfolgt eine Million US-Dollar an US-Investitionen in Computer, Elektronik und optische Geräte. Bei einem bestimmten Wechselverhalten zwischen Lieferländern steigt im Modell für 2022 der Arbeitsbedarf über 68 beobachtete Herkunftsgebiete gerechnet um 0,0189 Personen. Im Ausschnitt der 47 Gebiete sinkt er um 0,0507. Die US-Komponente bleibt in beiden Rechnungen gleich. Für fünf der 24 geprüften Vergleiche hängt das Vorzeichen unter allen Erweiterungen dieser 47 Gebiete allein davon ab, ob Chinas Beitrag mitgezählt wird. Für 2019 zeigt derselbe Beschäftigungsvergleich keine Umkehr.

Die Studie misst weder tatsächliche Arbeitsplatzverluste durch KI noch die Wirkung bestehender Sozialprogramme. Sie zeigt, welche wirtschaftlichen Aussagen allein durch die Auswahl geografisch verfügbarer Daten kippen können. Für die Gesamtschau sollte jede Untersuchung deshalb zuerst die für ihren Mechanismus relevante Bevölkerung ausweisen und anschließend den gemeinsamen Ausschnitt getrennt zeigen.
