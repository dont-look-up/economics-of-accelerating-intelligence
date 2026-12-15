# Beschleunigt KI ihre eigene Erforschung?

**WP07-H · Eigenständige Zusammenfassung des empirischen Kapitels**

Forschungsentwurf 0.2 vom 15. Dezember 2026. Die Nummern in Klammern beziehen sich auf das [Quellenverzeichnis](evidence.md).

Eine KI kann an der Entwicklung ihrer Nachfolger mitwirken. Der ökonomisch entscheidende Schritt folgt danach. Bringen die Verbesserungen auch in der nächsten Forschungsrunde mehr unabhängig geprüfte Erkenntnisse hervor, wenn Arbeitszeit, Rechenkapazität und Budget gleich bleiben? Aus einzelnen Erfolgen und selbst aus deutlich steileren Leistungskurven lässt sich diese Frage bisher nicht verlässlich beantworten.

## Was bereits gelungen ist

Google DeepMind berichtet, dass eine mit KI gefundene Änderung einen Rechenschritt um 23 Prozent beschleunigte. Die gesamte Trainingsdauer sank um ein Prozent (2). Das ist ein Beispiel für eine Verbesserung, die tatsächlich in der Entwicklung ankam. Ihr Einfluss auf den nächsten Forschungserfolg hängt davon ab, worauf das Team warten muss. Ein freier Rechenplatz kann ein weiteres Experiment erlauben. Steht die unabhängige Prüfung noch aus, kann sich das Veröffentlichungsdatum trotzdem überhaupt nicht verschieben.

In einem achttägigen Versuch von Weco AI wurden sieben aufeinanderfolgende Änderungen an der Software eines Forschungsagenten übernommen. Die Ergebnisse übertrugen sich auch auf zuvor zurückgehaltene Prüfungen. In einem Vergleich betrug der Vorsprung gegenüber der Ausgangsversion 4,9 Prozentpunkte, gegenüber dem von Menschen entwickelten Vergleichssystem 0,3 Punkte. Die Autoren konnten nicht abschließend zeigen, dass der verbesserte Agent selbst zuverlässiger weitere Verbesserungen hervorbringt (3). Viele Versuche innerhalb einer Entwicklungsgeschichte ersetzen keine Wiederholungen der gesamten Geschichte.

Andere Teams testeten die Grenzen. Forschende von TCS Research und Yale untersuchten fünf Aufgaben mit jeweils drei Durchläufen. Einmal übertraf das System sogar eine veröffentlichte Lösung. Nur bei diesem einen von 15 Versuchen schlug es die vorgegebenen Vergleichswerte (26). Bei zwei noch unveröffentlichten Forschungsfragen lehnten die ursprünglichen Autorinnen und Autoren beide erzeugten Arbeiten ab (5). Eine viel beachtete Untersuchung zur Materialforschung blieb wegen ihres Rückzugs vollständig aus der Auswertung ausgeschlossen (8).

## Was die Labore messen

Eine externe Bewertung mit internem Datenzugang bei Anthropic schätzt, dass ein Fähigkeitsindex nach einem Bruch im Oktober 2025 rund 1,9-mal so schnell stieg wie davor. Die Prüfer halten KI im Oktober 2026 für den wahrscheinlich wichtigsten Beitrag zu dieser Beschleunigung. Sie stützen sich dabei auch auf Gespräche. Das Unternehmen selbst führt den Beginn der Beschleunigung überwiegend auf andere Faktoren zurück. Forschungsarbeit liegt zeitlich vor der Messung am fertigen System (14, 15).

Schon die Annahmen über die Verteilung leichter und schwerer Aufgaben verschieben den geschätzten Faktor von 1,1 bis 2,9, bei ähnlich guter Vorhersage beobachteter Testwerte. Eine andere Arbeitsgruppe kommt anhand öffentlich verfügbarer Modelle mehrerer Anbieter auf 1,10 mit einem 95-Prozent-Intervall von 0,59 bis 1,91 (16). Diese Daten lassen eine erhebliche Beschleunigung zu. Unterschiede bei den einbezogenen Modellen, beim Datum der internen Nutzung und bei der Skalierung verhindern einen direkten Vergleich der Faktoren.

## Ein Test mit später veröffentlichten Systemen

Das Kapitel berechnet die viel zitierte Verdopplung des Zeithorizonts von KI-Systemen anhand archivierter Daten neu. Der Horizont benennt die Dauer, die Menschen für eine Aufgabe benötigen, bei der das Modell laut geschätzter Kurve mit einer bestimmten Wahrscheinlichkeit erfolgreich ist. Ein Horizont von 30 Minuten bei 80 Prozent Erfolg bedeutet weder 30 Minuten ununterbrochenen KI-Betrieb noch 30 eingesparte Arbeitsminuten.

Die Rekonstruktion mit elf Systemen trifft beide im März 2025 veröffentlichten Verdopplungszeiten bis auf einen Tag. Die spätere Publikation bezieht zusätzlich o3 ein. Nach dieser Anpassung trifft die frühere Rechenmethode den späteren Wert bei 50 Prozent. Bei 80 Prozent liegt sie rund zwei Tage daneben. Die genaue Datenfassung der späteren Publikation ist offen.

Für den Vorhersagetest bleibt o3 das erste von sechs später erschienenen Systemen. Bei 80 Prozent Erfolg unterschätzt die alte Trendlinie alle sechs. Die durchschnittliche Abweichung beträgt 1,10 Verdopplungen. Davon waren 0,95 bereits beim letzten bekannten System zu sehen. Dort hatte die Trendlinie 7,76 Minuten ergeben. Gemessen wurden 15,03 Minuten.

| Fortschreibung bei 80 Prozent Erfolg | Sechs ausgewählte Systeme | Alle 15 späteren Systeme |
|---|---:|---:|
| Letzten Wert beibehalten | 0,973 | 0,817 |
| Historische Trendlinie fortschreiben | 1,099 | 0,895 |
| Veröffentlichte Rate auf den letzten Wert anwenden | 0,265 | 0,625 |

Die Werte sind mittlere absolute Fehler in Verdopplungen. Kleinere Werte sind besser. Gewichtet man unter allen 15 Systemen jeden Anbieter gleich, verliert die letzte Methode ihren Vorteil gegenüber einem unveränderten Wert. Weder eine Auswahl besonders leistungsfähiger Systeme noch gleiche Anbietergewichte bilden die weltweite Forschungsarbeit ab.

Eine zweite KI hat die Rechnung zunächst aus den Koeffizienten und erst danach anhand der Rohdaten geprüft. Eine ergänzende Rechnung zeigt, dass die historische Trendlinie und der unveränderte letzte Wert bei einer Erfolgsanforderung von 72,4 Prozent die Plätze tauschen. Beide unterschätzen alle sechs späteren Systeme im gesamten Bereich von 50 bis 80 Prozent. Im Unterschied der beiden mittleren Fehler fallen die beobachteten Werte daher heraus. Die Grenze von 72,4 Prozent folgt aus den beiden Prognosen und den Veröffentlichungsterminen. Sie sagt nichts über eine sinnvolle Mindestanforderung an reale Forschung aus.

## Fünf zusätzliche Erfolge verkürzen einen Horizont

Eine nachträgliche Prüfung zweier Archivstände zeigt ein besonders anschauliches Messproblem. Für Claude Opus 4.5 wurden 396 Einträge durch andere ersetzt. Bei gleicher Aufgabenverteilung und gleichen Gewichten finden sich fünf zusätzliche Erfolge. Keine Aufgabe hat weniger erfolgreiche Versuche. Weshalb die Einträge ersetzt wurden, bleibt offen.

Trotzdem fällt bei unveränderter Schätzmethode der 50-Prozent-Horizont von 256,7 auf 246,8 Minuten. Der 80-Prozent-Horizont steigt von 31,3 auf 36,0 Minuten. Die zusätzlichen Erfolge betreffen zwei kurze Aufgaben. Dadurch wird die geschätzte Kurve steiler. Sie schneidet die alte Kurve bei etwa 162 Minuten. Für längere Aufgaben sinkt die geschätzte Erfolgswahrscheinlichkeit, obwohl sich dort die beobachteten Ergebnisse gar nicht geändert haben. Bei festgehaltener Steigung wachsen beide Horizonte um 3,1 Prozent. Diese Vorgabe schließt allerdings auch echte Änderungen der Kurvenform aus.

## Welcher Nachweis fehlt?

Ein belastbarerer Versuch würde zunächst den Zugang zu besseren Werkzeugen zwischen Forschungsteams auslosen. Unabhängige Gutachter würden bis zu einem vorab festgelegten Termin auch verwertbare Nullbefunde prüfen. Anschließend bekämen neue Teams nach einem zweiten Losverfahren früher oder später Zugang zu diesen Ergebnissen. Auch Teams, bei denen nichts Verwertbares ankommt, müssten in der Auswertung bleiben. So ließe sich testen, ob ein besser ausgestattetes Ursprungsteam den Fortschritt anderer Teams in der nächsten Runde stärker beschleunigt.

Dazu braucht es mehrere Standorte mit unterschiedlichen Engpässen, einschließlich solcher mit knapper Rechenkapazität. Herkunft des Modells, Arbeitsort, Eigentum an der Infrastruktur und Ort der späteren Nutzung können in vier verschiedenen Ländern liegen. Eine globale Wachstumsrate, eine Beschäftigungswirkung oder ein Datum für eine selbsttragende Beschleunigung ergibt sich aus diesen Daten nicht.

[Englisches Manuskript](paper.pdf) · [Rechenweg und Daten](README.md) · [Einwände und Antworten](response.md)
