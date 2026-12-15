# Mehr Menschen warten gleichzeitig, jeder Einzelne im Mittel kürzer?

**WP03-C · Forschungsfassung vom 15. Dezember 2026**

[Englisches Manuskript](paper.pdf) · [Rechenweg und Daten](README.md) · [Aussagen und Belege](claims.csv) · [Einwände und Antworten](response.md)

Eine Arbeitsagentur überlegt, wie viele Berater sie während einer Entlassungswelle braucht. Die Versicherung möchte wissen, für wie viele Monate sie Leistungen bereitstellen muss. Ein Betrieb überlegt, ob er ein neues KI-System langsamer einführen soll. Alle drei können dieselbe Entlassungswelle vor Augen haben und trotzdem andere Informationen brauchen. Für den ersten ist womöglich der größte gleichzeitige Andrang entscheidend, für den zweiten die Dauer der Ansprüche. Für die dritte Entscheidung fehlen zusätzlich der Nutzen der Technologie und ihre Wirkungen auf die übrigen Beschäftigten.

## Was genau wurde gerechnet?

Wir setzen die Zahl der Betroffenen in beiden Fällen gleich. In einem Fall verlieren die Menschen ihre Arbeit gleichmäßig über fünf Jahre verteilt, im anderen nur im mittleren Jahr. Der mittlere Eintrittszeitpunkt ist identisch. Die Geschwindigkeit ändert sich um den Faktor fünf. Eine tatsächliche Zahl von durch KI verursachten Arbeitsplatzverlusten kennen wir nicht.

Wir verwenden US-amerikanische Monatsdaten des Bureau of Labor Statistics über Wechsel zwischen Beschäftigung, Arbeitslosigkeit und Nichterwerbstätigkeit. Die durchgehende Folge reicht von Januar 1995 bis September 2025. Für jede neu eintretende Gruppe zählt der erste Monat als arbeitslos. Die Wartezeit endet mit der ersten beobachteten Beschäftigung oder nach 60 monatlichen Beobachtungen. Wer nicht mehr sucht, hat damit noch keine neue Arbeit gefunden. Wer eine kurze Stelle zwischen zwei Befragungen beginnt und wieder verliert, kann in den Daten durchgängig ohne Beschäftigung erscheinen.

In der Ausgangsrechnung hat die Zahl der gleichzeitig Eintretenden keinen Einfluss auf die Chancen anderer. Die Rechnungen durchlaufen einen historischen Kalender. Sie beschreiben keine beobachteten Entlassungswellen. Alle 251 möglichen Startmonate liegen vor der jüngsten Welle generativer KI. Die letzten künstlichen Zugänge erfolgen im Oktober 2020.

## Drei Antworten auf dieselbe zeitliche Verdichtung

| Maß für die schnelle gegenüber der langsamen Einführung | Ergebnis über 251 Startmonate |
|---|---|
| Größter gleichzeitig wartender Anteil an allen Betroffenen | Jedes Mal 27,01 bis 36,37 Prozentpunkte höher |
| Noch wartender Anteil am Ende der fünf Kalenderjahre | Jedes Mal 6,52 bis 9,27 Punkte niedriger |
| Bis zu diesem Stichtag aufsummierte Wartezeit | Jedes Mal 0,61 bis 1,87 Monate pro Person höher |
| Wartezeit bei gleich langer Beobachtung jedes Einzelnen | 145-mal kürzer und 106-mal länger, zwischen −0,625 und +0,708 Monaten Unterschied |

Am letzten Tag der fünf Jahre ist die letzte langsame Gruppe gerade eingetreten. Die letzte schnelle Gruppe hat bereits 25 Beobachtungen hinter sich. Ein Teil der Belastung des langsamen Szenarios steht zu diesem Zeitpunkt noch aus. Deshalb kann man selbst aus fünf Jahren lückenloser Beobachtung das falsche Vorzeichen für die Wartezeit bei gleicher Nachbeobachtung ablesen.

Im Oktober 2004 beginnt das Beispiel mit dem größten Vorteil der schnellen Variante. Der Höchststand steigt von 18,39 auf 45,66 Prozent der Betroffenen. Die mittlere Wartezeit sinkt von 10,28 auf 9,65 Monate. Mit Dezember 2006 als Startmonat steigt der Höchststand von 20,40 auf 55,97 Prozent und nun steigt auch die Wartezeit von 11,60 auf 12,31 Monate. Die 251 Kalenderfenster überlappen. Aus 145 Fällen folgt keine Wahrscheinlichkeit für die Zukunft.

## Woher kommt der Unterschied?

Bei zeitlich unveränderten Chancen erlebt jede neue Gruppe denselben Verlauf. Das Bündeln erhöht den Spitzenwert oder lässt ihn gleich. Bei gleicher Nachbeobachtung bleibt die gesamte Wartezeit exakt gleich. Sogar wenn die erwartete Wartezeit von Eintrittsmonat zu Eintrittsmonat gleichmäßig ansteigt, hebt sich dieser Trend bei gleichem Mittelpunkt vollständig auf.

Das Manuskript leitet her, welche Änderungen der Steigung übrig bleiben und wie stark sie gewichtet werden. Anschließend ersetzen wir vier einzelne Übergangsraten in allen 24 möglichen Reihenfolgen durch ihre tatsächlichen historischen Verläufe. Die Wahrscheinlichkeit, aus Arbeitslosigkeit eine Stelle zu finden, hat bei 197 Startterminen den größten Einzelbeitrag. Eine gleichwertige andere Zerlegung ändert allerdings in 44 Fällen, aus welchem Zustand der größte einzelne Beitrag stammt. Betrachtet man alle Wechsel aus einem Zustand gemeinsam, haben die Wechsel aus Arbeitslosigkeit bei 191 Terminen den größeren Einfluss. Das ist eine Zerlegung des Rechenergebnisses. Eine bestimmte Krisenursache lässt sich daraus nicht bestimmen.

## Die Bewährungsprobe an Menschen, die tatsächlich eine Stelle verloren

Wir prüfen mit der US-Zusatzbefragung zu Arbeitsplatzverlusten, ob die Rechnung überhaupt die Verteilung auf die drei Erwerbszustände erklären kann. Untersucht werden Menschen ab 20, die nach mindestens drei Jahren im Betrieb ihre Stelle aus bestimmten wirtschaftlichen Gründen verloren haben. Das Modell darf für jede Befragung selbst die günstigste Verteilung der Verlustzeitpunkte über die drei erfassten Kalenderjahre wählen.

Beginnen alle Betroffenen sofort in Arbeitslosigkeit, scheitert diese Rechnung in **sämtlichen 13 Befragungen von 2000 bis 2024**. Der kleinste Abstand beträgt je nach Welle 11,31 bis 16,14 Prozentpunkte. Im Januar 2024 müssten mindestens 15,54 Prozent der gesamten Gruppe rechnerisch zwischen Zuständen verschoben werden. Bei den 55- bis 64-Jährigen ist sogar jeder der drei Anteile einzeln erreichbar. Sie lassen sich trotzdem nicht mit ein und derselben Verteilung der Verlustzeitpunkte gemeinsam erklären.

Erlaubt man Beschäftigung direkt nach dem Verlust, passt die Gesamtverteilung in allen zwölf Januarerhebungen. Im Februar 2000 fehlen noch 0,74 Punkte. Die Möglichkeit, den Einstieg und die Datumsgewichte frei zu wählen, macht den Test deutlich schwächer. Manche passenden Lösungen konzentrieren alle Arbeitsplatzverluste auf nur zwei Monate. Für eine gesonderte Zweijahresauswahl von 1998 scheitert selbst die freie Wahl aller drei Anfangszustände. Außerdem hatten unter einer offengelegten Annahme über die Vergleichbarkeit zweier Tabellen mindestens 30,29 Prozent der zum Befragungszeitpunkt Beschäftigungslosen zwischenzeitlich wieder gearbeitet.

In der Befragung vom Januar 2026 fehlen für die Übergangsrechnung zwei Monate aus dem Vorjahr. Auch wenn wir die Übergänge in diesen Monaten beliebig wählen lassen, müssten bei sofortiger Arbeitslosigkeit für das normierte Befragungsergebnis allein im Dezember 22,62 bis 33,05 Prozent der dreijährigen Arbeitsplatzverluste angefallen sein. Setzen wir den ersten erfassten Zustand einen Monat später an, sind es höchstens 16,90 Prozent. Die beiden Bereiche sind Anforderungen des Modells. Keiner ist eine Schätzung des tatsächlichen Dezemberanteils.

## Dieselben Monatsdaten passen zu verschiedenen Lebensläufen

Wer zuletzt noch gearbeitet hat, kann bessere Chancen auf die nächste Stelle haben als jemand, der schon lange sucht. Wir verteilen die neu besetzten Stellen innerhalb jeder Gruppe anders und halten dabei jede der monatlichen Übergangswahrscheinlichkeiten der Gesamtgruppe konstant. Eine einzige zeitlich unveränderte Regel kann bei 86 Startmonaten gleichzeitig das Vorzeichen für die mittlere Wartezeit umdrehen. Darf man je nach Start eine andere Regel wählen, sind es insgesamt 106.

Für die Spitzenbelastung gilt eine stärkere Aussage. In der untersuchten Familie zeitlich konstanter Regeln bleibt die schnelle Variante in allen Fällen um mindestens 4,58 Prozentpunkte höher. Wenn die Regel monatlich wechselt, gibt es Gegenbeispiele. Das Manuskript grenzt die kleinste dafür nötige Abweichung ein und zeigt die konkreten Monatsfolgen. In einem dieser Beispiele würden in der Hälfte der Monate mindestens 46,69 Prozent aller Übergänge in Beschäftigung zwischen Menschen mit unterschiedlicher Vorgeschichte umverteilt. Das ist ein extremer Belastungstest. Eine empirische Grenze der KI-Geschwindigkeit ergibt sich daraus nicht.

## Welche Schlussfolgerung bleibt?

Eine befristete Aufstockung der Vermittlungskapazität kann wegen des Andranges sinnvoll erscheinen, selbst wenn die mittlere Wartezeit fällt. Ob zusätzliches Personal hilft, ist eine eigene empirische Frage. Um eine Verlangsamung der Einführung zu bewerten, müssen wir außerdem messen, wie sich der Zustrom auf andere Arbeitssuchende, neue Stellen, Löhne und die wirtschaftlichen Gewinne der Technik auswirkt. Das Manuskript formuliert dafür einen überprüfbaren Vergleich.

Alle Berechnungen arbeiten mit einer festgehaltenen Datenfassung. Die angegebenen Intervalle betreffen Modellannahmen, Rundung und numerische Genauigkeit. Unsicherheit durch Stichprobenauswahl und spätere Datenrevisionen ist damit nicht erfasst. Mehrere getrennte KI-gestützte Nachrechnungen verwenden dieselben Ausgangsdaten. Eine unabhängige menschliche Begutachtung steht aus.
