# KI und Arbeit · Wer gewinnt Zeit, wer muss warten?

[Deutsche Lesefassung mit Grafiken, 10 Seiten](KI-und-Arbeit-Zwischenstand.pdf) · [Text und Abbildungen](bericht.tex) · [Zahlen prüfen](zahlen.py)

**15. Dezember 2026.** Dieser Zwischenbericht erklärt Ergebnisse der laufenden internationalen Forschungsreihe in Alltagssprache. Er ist als Einstieg gedacht. Er enthält ausgewählte Beobachtungen, Modellvergleiche und eine ergänzende Auswertung der Lieferketten. Die eigentliche Synthese muss auch die Einwände, Grenzen der Übertragbarkeit und die Abhängigkeit zwischen den Arbeiten berücksichtigen.

### Präzisierungen der Lesefassung

Die [erste Fassung](https://github.com/dont-look-up/economics-of-accelerating-intelligence/blob/2f730d2ec7a7810cc9c072715ab7bdab5f6e96ed/publications/v02/einblicke/KI-und-Arbeit-Zwischenstand.pdf) ist archiviert. Seite 3 trennt jetzt Monate bis zum nächsten Job von den Monaten, in denen eine Person als arbeitslos zählt. 145 ist die Zahl der Zeitfenster mit kürzerer Wartezeit. Seite 6 gibt den zusätzlichen Prüfaufwand gegenüber dem bisherigen Verfahren an und zeigt den alternativen Fall gleicher Prüfung. Seite 8 stellt die summierte Zusatzschuld der Kreditaufnahme inklusive Anschlussfinanzierung gegenüber. Über die Dauer der Verschuldung wurde nichts geschätzt. Auf Seite 10 betrifft der mittlere absolute Vorhersagefehler die Änderung der Quote offener Stellen. Die einfache Prognose einer unveränderten Quote steht jetzt daneben. Die zugrunde liegenden Studienzahlen bleiben gleich.

## Wie die Zahlen zustande kommen

| Seite | Rechnung und Aussagegrenze |
|---|---|
| 1 | [WP03-L](../../../studies/wp03-speed/matching/calculated/challenges/staffing.csv), tech_reference_10_3_10, 12 und 60 Monate. Nur hier werden 146 Stellen im fiktiven Betrieb verglichen. Von entfallenen Nachbesetzungen lässt sich nicht auf dieselbe Zahl langfristig arbeitsloser Personen schließen. |
| 2 | [WP02-P](../../../studies/wp02-hiring/postings/), Fenster main, pre und 2023base. Die Balkenlänge ist der Betrag des Rückganges. Sechs Märkte, keine Hochrechnung auf die Welt. |
| 3 | [WP03-C](../../../studies/wp03-speed/calendar/), Spalten gap_wait und gap_peak. Die Beispielkurve zeigt die ersten 60 Kalendermonate für den Start Oktober 2004. Die durchschnittliche Wartezeit berücksichtigt die volle individuelle Nachbeobachtung, soweit im Versuch vorgesehen. |
| 4 | [Zugangsvergleich](../../../studies/wp03-speed/matching/calculated/challenges/access.csv), zwölf Monate, rank, contacts und recruit gegen equal. Gerundete Gruppenwerte. Keine Aussage über die Verteilung der Ansprüche innerhalb der Gruppen. |
| 5 | [WP04-F2](../../../studies/wp04-distribution/income/), Belegung 51234. Einheiten der jeweiligen Warenkörbe mal 100, keine Landeswährung. |
| 6 | [WP01-F](../../../studies/wp01-measurement/field/) und [WP01-S](../../../studies/wp01-measurement/selective/), Tabellen der Feldstudien, methodisch angepasste Ergebnisse und zusätzliche Beispielannahme zur Kontrolle. |
| 7 | [WP05-I](../../../studies/wp05-trade/input-output/), OECD ICIO, empirische Beschaffungsanteile und modellierte Änderung. Die Auswahl von 47 Produktionsorten wurde zusätzlich auf die bestehende Rechnung angewendet. Details unten. |
| 8 | [WP07-P](../../../studies/wp07-innovation/power/), Ortszeit einschließlich Zeitumstellung, Grenzwert nach Einsicht gewählt. [WP06-F](../../../studies/wp06-fiscal/balances/), hypothetische Finanzierung. |
| 9 | [WP08-C](../../../studies/wp08-policy/social/), Originalverweise und Vergleichsgruppen in der [deutschen Erklärung](../../../studies/wp08-policy/social/summary_de.md). |
| 10 | [WP01-B](../../../studies/wp01-measurement/business/) mit [vorab hinterlegten Prognosen](../../../studies/wp01-measurement/business/forward/), [WP07-H](../../../studies/wp07-innovation/horizon/) und [WP06-C](../../../studies/wp06-fiscal/coverage/). |

## Die zusätzliche Länderauswahl auf Seite 7

Die Erweiterung nimmt die [47 Kennungen](auswahl.txt) aus der ersten getrennten Nachrechnung zur länderübergreifenden Abdeckung, Arbeitstitel SYN-G. Die Auswahl vor der Auswertung der neuen Summen erfolgte nach diesen Kriterien.

* Länderangabe zur KI-Nutzung im zweiten Quartal 2026 in WP01-G.
* Mittlere oder hohe Güte der beruflichen Expositionsangabe in WP01-X.
* Verfügbare Beschäftigungskoeffizienten in allen drei Sektorgruppen für 2022 in WP05-I.
* Mindestens eine veröffentlichte ILOSTAT-Angabe für 2019 bis 2024 zum Anteil der Erwerbslosen mit Leistungen bei Arbeitslosigkeit, auch bei einem Wert von null.

Die Länderliste wurde gegen die erste Hauptrechnung geprüft. Die Verwendung der Liste ist hier exakt wiederholbar. Ihre Herleitung aus den einzelnen Eingangsquellen gehört zur separaten Untersuchung SYN-G. Die Liste erfasst verschiedene Zeiträume und Berufsgruppen. Ein gemeinsames Land bedeutet nicht, dass dieselben Personen oder Betriebe beobachtet wurden. Die zusätzlichen Rechnungen für China wurden nach dem ersten Vergleich gewählt.

Die Wiederholung summiert die Produktionsbeiträge je Standort aus den Tabellen nodes_2019 und nodes_2022 mit unveränderter Nachfrage und Zulieferstruktur des jeweiligen Gegenfaktums. Der Bericht zeigt einen der sechs untersuchten Werte der Austauschbarkeit der Lieferanten. [Alle zwölf Rechnungen](daten/handel.dat) sind je Million US-Dollar angegeben. Die Spalten sind Jahr, Austauschbarkeit, alle 68, Auswahl der 47, USA und die übrigen 21. Das Beispiel im Bericht verwendet den hundertfachen Auftragswert. Im 2022er Fall mit Austauschbarkeit eins sind alle 21 ausgelassenen Beiträge nichtnegativ. Ohne China reichen selbst sämtliche übrigen Beiträge nicht aus, um die Summe über null zu heben. Bei Hinzunahme Chinas allein ist die Summe bereits positiv. Diese Aussage ist eng an die konkrete Rechnung gebunden.

## Reproduktion

Vom Verzeichnis dieses Dokuments mit Python 3 und TeX Live einschließlich Babel für Deutsch, PGFPlots, New PX und Source Sans Pro ausführen.

~~~sh
shasum -a 256 -c daten/quellen.sha256
python3 -B zahlen.py
sh build.sh
cmp KI-und-Arbeit-Zwischenstand.pdf build/bericht.pdf
~~~

Der Rechner vergleicht jede erzeugte Tabelle in einem temporären Verzeichnis. Die numerischen Prüfungen beginnen bei den verzeichneten Kapitelergebnissen. Die Tabellen und Belege zu einzelnen Aussagen im Fließtext stehen in den verlinkten Kapiteln. Mit anderen TeX-Versionen kann sich die PDF-Datei technisch unterscheiden. Eine externe Fachprüfung steht aus.
