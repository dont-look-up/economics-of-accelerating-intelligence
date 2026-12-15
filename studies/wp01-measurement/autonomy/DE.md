# WP01-A · Kann der Verlag auf die Schlussprüfung verzichten?

**Was sich mit schnellerer Übersetzung an Arbeitszeit und Geld sparen lässt und welche Qualität der Auftraggeber dafür bekommt**

Forschungsentwurf 0.2 vom 15. Dezember 2026 · [Studie mit fünf Abbildungen und Quellen, 28 Seiten](paper.pdf) · [Einzelbefunde](claims.tsv) · [Rechenweg und Prüfbefehle](README.md) · [Kritische Einordnung](response.md)

Ein Verlag will dieselben englischen Texte in sechs Sprachen veröffentlichen. Ohne maschinellen Entwurf brauchen die Übersetzerinnen und Übersetzer dafür zusammen **95,29 Stunden**. Mit einem Entwurf von Google Translate reichen **58,70 Stunden**. Für den Verlag stellen sich damit drei Fragen. Welche Aufgaben sind weggefallen? Könnte er einen Teil der Entwürfe direkt veröffentlichen? Und wie stark könnte er den Preis senken, wenn die eingesparte Arbeitszeit tatsächlich weniger kostet?

Die Antworten unterscheiden sich erheblich. Bei dem schnelleren der beiden untersuchten Systeme fallen 38,40 Prozent der gemessenen Arbeitszeit weg. Mehr als drei Viertel dieser Ersparnis entstehen auf Sätzen, die eine Fachkraft noch ändert. Auch bei den unverändert übernommenen Sätzen stecken über zwei Stunden menschliche Arbeit in der Prüfung. Wie viele Stunden gleichwertiger Leistung ohne Mitwirkung einer Fachkraft möglich wären, bleibt offen.

## 1 · Fester Auftrag, verschiedene Maße

Die Untersuchung wertet die kontrollierte Übersetzungsstudie [DivEMT](https://aclanthology.org/2022.emnlp-main.532/) von Sarti und Koautoren neu aus. 18 Berufstätige bearbeiteten kurze Ausschnitte aus Nachrichten, Reise- und Lehrtexten. Je drei arbeiteten in eine Zielsprache. Für jeden Text übernahm eine Person die Übersetzung aus dem Englischen, eine andere die Nachbearbeitung von Google Translate und die dritte die von mBART-50. Die Aufgaben der drei wechselten von Text zu Text. Der Vergleich hält den Inhalt konstant. Wer genau den jeweiligen Satz bearbeitet, kann sich unterscheiden.

Die sechs Zielsprachen sind Arabisch, Niederländisch, Italienisch, Türkisch, Ukrainisch und Vietnamesisch. Die Hauptauswertung umfasst 413 Ausgangssätze in 107 Textausschnitten, mithin 2.478 Kombinationen aus Satz und Zielsprache. Pro Zielsprache sind 8.792 englische Wörter zu übertragen. Wir verwenden die tatsächlich gemessene Zeit für die Übersetzung ohne maschinellen Entwurf als Gewicht. Eine solche **Standardstunde** bezieht sich auf den vorliegenden Auftrag. Sie ist kein weltweit gültiger Zeitbedarf.

| Hauptauswertung | Google Translate mit Nachbearbeitung | mBART-50 mit Nachbearbeitung |
|---|---:|---:|
| Benötigte Arbeitsstunden | 58,70 | 73,07 |
| Eingesparte Stunden bei gleichem Auftragsumfang | 36,59 | 22,22 |
| Anteil an der bisherigen Zeit | 38,40 % | 23,32 % |
| Mögliche Mehrleistung bei gleichem Zeitbudget | 62,34 % | 30,40 % |
| Zeitgewinn auf geänderten Sätzen in Prozentpunkten der bisherigen Zeit | 29,33 | 21,93 |
| Prüfstunden auf unverändert übernommenen Sätzen | 2,42 | 1,23 |
| Vollständig unveränderte Ausschnitte unter 564 vollständigen Zieltexten | 4 | 3 |

Eine um 38,40 Prozent kürzere Bearbeitungszeit bedeutet, dass ein gleichartiger Auftrag noch 61,60 Prozent der bisherigen Zeit braucht. Bei ausreichender Nachfrage und gleichbleibender Qualität ließen sich im alten Zeitbudget rund 62,34 Prozent mehr Aufträge erledigen. Diese Modellrechnung setzt voraus, dass sich der beobachtete Ablauf wiederholen lässt. Ob die zusätzlichen Aufträge existieren oder die Qualität gleich bleibt, ist eine eigene empirische Frage.

Die 18 veröffentlichten Medianwerte für Wörter pro Minute und alle zwölf Geschwindigkeitszuwächse lassen sich nachrechnen. Beim Übergang zum ganzen Auftrag weichen sechs der zwölf umgerechneten Zeitersparnisse um mindestens fünf Prozentpunkte ab. Beim Arabischen ergeben die publizierten 84 Prozent Geschwindigkeitsgewinn für Google Translate rechnerisch 45,65 Prozent Zeitersparnis für einen typischen Ausschnitt. Für den gesamten Auftrag bleiben 29,99 Prozent. Beim Türkischen kehrt sich die Richtung um. Dort stehen 25,37 Prozent für den typischen Ausschnitt 40,33 Prozent für den ganzen Auftrag gegenüber.

### Welche Ausreißer gehören zur Arbeit?

Die Publikation spricht von 17 ausgeschlossenen Sätzen, druckt jedoch nur 16 Kennungen ab. Das öffentliche Auswertungsprogramm enthält zusätzlich die Kennung 132. Genau dieselben 17 Sätze ergeben sich, wenn ein Satz überall entfällt, sobald in irgendeiner Sprache und Arbeitsweise mindestens 45 Minuten erfasst wurden. Die Hauptauswertung bildet diesen Ausschluss nach. Die Satzdauer selbst kann jedoch von der eingesetzten Technik abhängen. Ein langes Intervall kann eine Unterbrechung, eine schwierige Recherche oder erhebliche Nacharbeit bedeuten.

Deshalb rechnen wir auch ohne Ausschlüsse und mit weiteren Zeitdefinitionen. Für Google Translate bleiben in allen sechs Sprachen und allen sieben Spezifikationen mindestens 14,38 Prozent Ersparnis. Für mBART-50 im Arabischen wird aus einem Vorteil von 4,04 Prozent in der Hauptauswertung ein **Mehraufwand von 15,44 Prozent** über alle Sätze. Das ist eine wirtschaftlich relevante Unsicherheit. Die Tabelle zählt auch Fälle, in denen ein Entwurf mehr Arbeit macht als eine Übersetzung von Grund auf.

[Ergebnisse nach Zeitmessung und Sprache](tables/timing.csv) · [Gesamtdauern](tables/baskets.csv) · [Auslassen einzelner Sprachen und Artikel](tables/omit.csv)

## 2 · Was könnte man direkt veröffentlichen?

Eine erste, absichtlich strenge Anforderung lautet, die Ausgabe der jeweils zuständigen Fachkraft zu reproduzieren. Wir gleichen Leerraum und die Unicode-Darstellung desselben Textes an. Ein unverändert übernommener Google-Entwurf liegt bei 369 von 2.478 Fällen vor. Das sind 14,89 Prozent der Fälle, 11,61 Prozent der ursprünglichen Stunden und nur 4,12 Prozent der tatsächlichen Nachbearbeitungszeit. Mit dem letzten Gewicht verschwinden gerade die Aufgaben aus der Statistik, die inzwischen schnell gehen.

Eine Freigabe ohne Einzelfallprüfung fand im Versuch nie statt. Für die Frage nach einer möglichen Direktlieferung formulieren wir deshalb einen überprüfbaren Vertrag. Der Verlag möchte auf mindestens **10 Prozent der ursprünglichen Arbeitsstunden** die Prüfung einsparen. Auf höchstens **5 Prozent dieser ausgewählten Stunden** darf sich die Fassung vom Ergebnis der zuständigen Fachkraft unterscheiden. Beide Werte sind Annahmen dieser Studie. Der Wortlaut ist beobachtbar, die inhaltliche Gleichwertigkeit aller Fassungen ist es nicht.

Als Entscheidungshilfe vor der Freigabe verwenden wir die Übereinstimmung der beiden maschinellen Entwürfe anhand gemeinsamer Zeichenfolgen. Dauer, menschliche Übersetzung und Schlussfassung bleiben der Auswahl verborgen. Ganze Artikel gehen mit allen Sprachen gemeinsam entweder in die 57 Texte zur Regelwahl oder in die 50 Testtexte. Damit gelangen Varianten derselben Quelle nicht auf beide Seiten. Das Personal und die historische Modellgeneration bleiben gleich.

- **Auswahl nach Fehlertoleranz.** Keine Schwelle mit positiver Menge hält die Vorgabe von fünf Prozent in den 57 Texten ein. Beide Verfahren geben daher auf den Testtexten nichts frei. Bei leerer Auswahl ist die Abweichungsrate undefiniert.
- **Auswahl nur nach Menge.** Die strengste Schwelle, die in den 57 Texten mindestens zehn Prozent erreicht, erfasst auf den 50 Testtexten 149 Satz-Sprach-Paare und 9,47 Prozent der bisherigen Arbeitsstunden. Bei Google weicht der Wortlaut auf 82,43 Prozent der freigegebenen Stunden ab, bei mBART-50 auf 87,94 Prozent. Würde ein kostenloser, unfehlbarer Prüfer ausschließlich die abweichenden Google-Fälle zur Nacharbeit zurückgeben, blieben von 2,69 zunächst ersparten Prüfstunden etwa zehn Minuten übrig.
- **Bestmögliche Auswahl mit Kenntnis des Ergebnisses.** Selbst wenn der Verlag nachträglich die günstigsten Gruppen aus Zielsprache und Übereinstimmungswert beliebig mischen dürfte, erreichte er bei fünf Prozent Abweichung höchstens 1,72 und 0,53 Prozent der bisherigen Teststunden. Mit perfektem Wissen über jeden einzelnen Satz wären 11,49 und 3,58 Prozent erreichbar. Bei ganzen vollständigen Ausschnitten bliebe selbst dann jeweils weniger als ein Prozent.

Diese Grenzen gelten für die jeweils zugelassenen Informationen, die historischen Texte und das gewählte Produkt. Ein neueres System mit Kenntnis von Fachgebiet, Terminologie und Kundenanforderungen kann die Auswahl verbessern. Ein lockerer Maßstab kann auch zu viel günstigeren Zahlen führen. Wertet man nur solche Änderungen als relevant, die die textliche Übereinstimmung mit **beiden** Vergleichsübersetzungen um mehr als fünf Punkte erhöhen, erreicht eine nachträglich auf die Testergebnisse zugeschnittene Google-Regel 84,92 Prozent Abdeckung bei 4,74 Prozent Abweichung. Diese Regel kann einen gemeinsamen Bedeutungsfehler übersehen. Sie wurde nach Kenntnis der Ergebnisse ausgewählt.

[Auswahlregeln](tables/policies_pe1.csv) · [Obere Grenzen](tables/oracle_pe1.csv) · [Weitere Definitionen](validation.md)

## 3 · Was ist eine notwendige Korrektur?

Im Übungsteil bearbeiten drei Personen denselben Entwurf. Unter den 24 geordneten Paaren, in denen die erste Person den Entwurf unverändert lässt, ändert ihn die zweite 16-mal. Hinter einer Änderung kann also auch eine zulässige sprachliche Variante stehen. Der umgekehrte Schluss ist ebenfalls riskant. Eine unberührte Stelle kann sachlich falsch sein.

### Bekannte Fehler und gemeinsame Fehleinschätzungen

In der separaten Studie [QE4PE](https://aclanthology.org/2025.tacl-1.64/) haben Forschende 13 kritische Probleme in zwölf Segmenten gezielt eingebaut, jeweils im Italienischen und Niederländischen. In einem Versuchsarm waren alle 26 Problem-Sprach-Kombinationen markiert. Dennoch blieben bei drei Personen je Sprache **31 von 78 Gelegenheiten** ohne Eingriff an der betroffenen Stelle. Diese Häufigkeit beschreibt den Umgang mit den eingebauten Problemen. Sie taugt nicht als Schätzwert für die Fehlerquote normaler Aufträge.

Bei einer Prüfung ohne Markierung greifen die Fachkräfte in 34 von 78 Fällen an der betreffenden Stelle ein. Würde jede weitere Person mit genau derselben durchschnittlichen Chance und unabhängig treffen, ergäbe das bei drei Personen mindestens einen Treffer in 82,05 Prozent der Fälle. Die veröffentlichten Zahlen nach Problem begrenzen das tatsächliche Ergebnis der drei auf **15 bis 18 von 26** oder höchstens 69,23 Prozent. Selbst der optimistische Wert unterstellt, dass sich die richtigen Eingriffe kostenlos erkennen und zusammenführen lassen. Die Unabhängigkeitsrechnung überschätzt den erreichbaren Höchstwert bei 50 der 255 möglichen Zusammensetzungen eines Prüfteams. Auch bei allen zwölf Fachkräften pro Sprache sind 22 bis 26 Treffer mit den veröffentlichten Daten vereinbar.

Dafür müssen wir eine doppelt betroffene Textstelle gemeinsam auswerten. Zwei der ausgewiesenen Prozentwerte lassen sich bei sechs Einzelprüfungen rechnerisch nicht erzielen. Die Zusammenfassung über zwölf Gelegenheiten erklärt die Gesamtsummen aller Gruppen. Eine Unstimmigkeit bei den Markierungen durch vorherige Fachkräfte bleibt bestehen. Aus den Zeilen ergeben sich 16 Markierungen, aus dem Prozentsatz der Summe 17. Sie betrifft einen anderen Versuchsarm als die 31 ausgelassenen Eingriffe.

Die Studie enthält zugleich ein positives Ergebnis für menschliche Arbeit. Auf einem gesondert benoteten Teilbestand sinkt nach einer Prüfung ohne Hervorhebungen in beiden Sprachen die durchschnittliche Zahl kleiner wie großer Probleme. Welche Hervorhebung zusätzlich hilft, hängt von Sprache, Fehlerart und der Gewichtung schwerer Mängel ab.

### Ein günstiges Gegenbeispiel aus Japan

[Rozetta](https://www.rozetta.jp/metarozetta/level4/) meldet im September 2026 für die automatische Übertragung japanischer Handbücher ins Englische drei eindeutig wesentliche Fehlübersetzungen unter 100.000 Sätzen. Die interne Prüfung durch Fachleute und KI erfolgt nach der Erzeugung. Mit gemeldeten 0,003 Prozent wäre die Vorgabe des Anbieters von weniger als 0,01 Prozent erfüllt. Die [Produktbeschreibung](https://www.rozetta.jp/metarozetta/) nennt drei Dokumente.

Welche Liefermenge wäre damit abgedeckt? Wendet man dieselbe Satzquote auf jedes Dokument einzeln an, können höchstens 30.000 Sätze in durchgefallenen Dokumenten stehen. Ein Dokument mit einem Fehler fällt bei höchstens 10.000 Sätzen durch, eines mit zwei Fehlern bei höchstens 20.000. **Mindestens 70.000 Sätze liegen damit in bestandenen Dokumenten.** Dauert der aufwendigste Satz bei menschlicher Übersetzung höchstens doppelt so lange wie der kürzeste, entspricht das mindestens 7/13 aller ursprünglichen Stunden. Ohne eine solche Zeitbeschränkung fällt die Untergrenze gegen null. Und verlangt der Kunde völlig fehlerfreie Dokumente, könnten alle drei betroffen sein.

Die Zahlen des Anbieters sind eine ernst zu nehmende Möglichkeit für einen eng begrenzten Anwendungsfall. Auftrag, Eingaben, Fehlerurteile und Zeiten konnten wir nicht unabhängig überprüfen. Eine zweite, vom Mutterunternehmen [MetaReal auf Seite 49](https://fs2.magicalir.net/tdnet/2026/6182/20261015551499.pdf#page=49) berichtete Kundenprüfung fand keine eindeutige Fehlübersetzung in 19.648 überwiegend kurzen Sätzen. Hier geht es um Produktinformationen aus dem Englischen ins Japanische. Wir halten die beiden Prüfungen getrennt.

[Prüfteams](validation/output/panels.csv) · [Japanische Fälle und Annahmen](manuals/design.md) · [Mögliche Dokumentverteilungen](manuals/output/allocations.csv)

## 4 · Wer kann die eingesparte Zeit in Geld umsetzen?

Für eine bedingte Rechnung bewerten wir die beobachteten Zeiten mit dem [US-Medianstundenlohn 2022](https://www.bls.gov/oes/2022/May/oes273091.htm) von 25,79 US-Dollar für angestellte Dolmetscher und Übersetzer. Der Satz ist eine Rechengröße. Selbstständige fehlen in dieser Statistik. Über den Wohnort, den Lohn der Beteiligten oder deren tatsächliche Rechnung sagt er nichts aus. In der Studie wurden alle Wörter als neue Übersetzung vergütet.

Für Google setzen wir beispielhaft 20 Dollar je Million Eingabezeichen an. Über alle sechs Sprachen kosten die 319.314 Zeichen damit 6,39 Dollar. Den eingesparten Stunden entspricht ein Arbeitswert von rund 943,70 Dollar. Nach Abzug des Zeichentarifs bleiben mit ungerundeten Größen **937,32 Dollar**. Daraus müssen sich zusätzliche Kosten und ein möglicher Preisnachlass gemeinsam finanzieren, wenn der Deckungsbeitrag in Dollar je Auftrag unverändert bleiben soll. Beim zweiten System verbleiben 572,99 Dollar für die Maschine und alle weiteren Mehrkosten zusammen. Ein tatsächlicher Rechenpreis dieses Systems fehlt.

Zwei Sprachrichtungen finden sich auch in der Preistabelle für Übersetzung mit zusätzlichem Korrekturlesen der [US-Branchenbefragung von 2023](https://assets.ctfassets.net/e4gjw6cmthxq/6xpcRXXecCwdZ5B7be3aVH/cfae4f7061d0033a8384a252927ac63e/2023_ALC_Industry_Survey__1_.pdf#page=65). Bei unveränderten übrigen Leistungen ergibt sich für den Google-Ablauf folgende Rechnung.

| Je Auftrag über 8.792 Ausgangswörter | Arabisch | Vietnamesisch |
|---|---:|---:|
| Medianpreis je Wort, US-Dollar | 0,24 | 0,25 |
| Anteil der gemessenen Arbeitsstufe am Verkaufspreis | rund 17 % | rund 23 % |
| Höchster finanzierbarer Nachlass vor weiteren Kosten | 5,07 % | 6,34 % |
| Fehlbetrag bei 20 % Nachlass, US-Dollar | 315,11 | 300,23 |
| Für 20 % erforderliche variable Arbeitskosten je Stunde, US-Dollar | 101,06 | 80,93 |

Die Ersparnis reicht bei diesen Preisen für **zwei bis drei von 34** gemeldeten Nachlässen. Selbst wenn alle zehn weiteren möglichen Antworten von Unternehmen mit maschineller Übersetzung günstig ausfielen, bliebe es bei höchstens 13 von 44. Eine andere Kombination kann das Ergebnis drehen. Beim niedrigsten arabischen Verkaufspreis, dem höchsten der fünf verwendeten Löhne und ausschließlich vollständigen Ausschnitten wären 16 bis 24 von 34 Nachlässen finanzierbar. Die Befragung verknüpft diese Extremwerte mit keinem konkreten Auftrag.

Ein zweiter Einwand betrifft die Vergleichbarkeit der Dienstleistungen. Die separate Grafik auf Seite 67 weist für die einstufige Humanübersetzung gegenüber dem nachbearbeiteten maschinellen Entwurf Abstände von sechs und sieben US-Cent je Wort aus. Die obige Rechnung ergibt 1,22 und 1,59 Cent Ersparnis. Selbst unter den günstigsten Zeit- und Lohnvarianten und einschließlich Preisrundung bleibt eine Lücke. Die Grafik beruht für diese Leistungsarten aber nur auf zwei und drei Antworten. Die beteiligten Anbieter sind nicht miteinander verknüpft. Daraus lässt sich kein beobachteter Gewinn oder Verlust ableiten.

Eine nach Wort bezahlte Fachkraft steht vor einer anderen Entscheidung. Bei voller Auslastung, vom Auftraggeber übernommener Maschinenrechnung und unveränderter Nebenarbeit je Arbeitsstunde könnte sie im Verhältnis der eingesparten Zeit auf bis zu 29,99 beziehungsweise 28,28 Prozent ihres Wortpreises verzichten und pro gemessener Stunde gleich viel verdienen. Bei unverändertem Auftragsvolumen sinkt ihr Umsatz. Bei Angestellten wird aus freier Zeit nur dann eine wirtschaftliche Ersparnis, wenn sie sich anders einsetzen lässt oder variable Kosten entfallen.

Für eine Vollkostenrechnung fehlen unter anderem die Zeiten für Eingaben, Abnahme und Reklamationen, die Rechnung für beide Entwürfe einer Auswahlregel, Fehlversuche, Auffangarbeit, Integration, laufende Kontrolle und Haftung. Im Eigenbetrieb zählen Kapitalbindung, Restwert, Nutzungsdauer, tatsächliche Auslastung, Strom und Kühlung. Beim Fremdbezug sind die darin bereits enthaltenen Aufwendungen des Anbieters nicht nochmals anzusetzen. Der Nenner einer Kostenrechnung je autonom erledigter Stunde fehlt ebenfalls, solange die tatsächlich ohne Eingriff gelieferten und qualitätsgeprüften Aufträge unbekannt sind.

[Restbeträge](tables/budget.csv) · [Annahmen zu Nachlässen](tables/tariff.csv) · [Einstufige Dienste](prices/check.md)

## 5 · Warum ein zweiter Versuch schaden kann

Die Übersetzungsaufgabe enthält pro System nur einen Entwurf. Deshalb prüfen wir die Annahme zu Wiederholungen getrennt an der [ursprünglichen GDPval-Rechnung](https://cdn.openai.com/pdf/d5eb7428-c4e9-4a33-bd86-86dd4bcf12ce/GDPval.pdf#page=12). Die Tabelle setzt 404 Minuten für die menschliche Aufgabe und 109 Minuten für die erste Prüfung an. Ein Sieg im Vergleich mit der menschlichen Leistung geht dort als Erfolg ein. Für GPT-5 sind das 39 Prozent. Alle 16 angepassten Zeit- und Kostenverhältnisse der vier Systeme sind bei gemeinsamer Berücksichtigung der Rundung mit den publizierten Ausgangswerten vereinbar.

Wir lassen den zweiten Versuch nur nach einem Fehlschlag zu, rechnen erneut den vollen Prüfaufwand und nach erneutem Fehlschlag die komplette menschliche Erledigung. Ein Wert über eins bedeutet, dass gegenüber sofortiger menschlicher Arbeit Zeit gewonnen wird. Bei GPT-5 ergibt sich mit einem Versuch **1,122**. Bei einem zweiten Versuch steigt der Wert unter unabhängigen Ziehungen mit stets gleicher Erfolgswahrscheinlichkeit auf **1,213**. Scheitern beide Versuche immer an denselben Aufgaben, fällt er auf **0,941**. Der zweite Versuch lohnt sich gegenüber einem einzigen erst, wenn er unter den zunächst gescheiterten Fällen öfter als in 28,09 Prozent gelingt. Die allgemeine Erfolgsquote gibt darüber keine Auskunft.

Das ist ein Gegenbeispiel zur bedingungslosen Empfehlung, es immer erneut zu versuchen. Es liefert keine Schätzung der tatsächlichen Fehlerabhängigkeit. Gezielte Nachbesserung, eine schnellere Zweitprüfung oder andere Aufgaben können die Rechnung ändern. Spätere Angaben zu Siegen **oder** Gleichständen verwenden zudem ein anderes Erfolgskriterium.

## 6 · Bedeutung für die globale Forschungsfrage

Ein kurzer technischer Text, ein literarischer Auftrag und ein Büroprojekt mit mehreren Arbeitsschritten haben unterschiedliche Abnahmekriterien. Eine wachsende Zahl leichter Aufträge kann den Anteil autonomer Arbeit erhöhen, selbst wenn auf jeder einzelnen Aufgabe alles beim Alten bleibt. Umgekehrt können neue, schwierige Aufträge den Anteil senken, obwohl absolut mehr Arbeit autonom erledigt wird. Die Studie trennt deshalb die Entwicklung auf wiederkehrenden Aufgaben, die Verschiebung ihrer Gewichte und neu hinzukommende oder entfallende Arbeit. Aus einem historischen Auftrag ergibt sich keine jährliche Beschleunigungsrate.

Jüngere Leistungstests ändern die Fragestellung jeweils ein Stück. [OpenAI meldet für GPT-5.4](https://openai.com/index/introducing-gpt-5-4/) in 83,0 Prozent der GDPval-Vergleiche über 44 Berufe einen Sieg oder Gleichstand. Das ist ein Hinweis auf bessere bewertete Ergebnisse. Die frühere Rechnung für einen Sieg allein, die alten Prüfzeiten und die damalige Rechnung für Modellaufrufe lassen sich damit nicht einfach fortschreiben. Auch für die menschliche Vergleichszeit kommt es auf die Auswahl an. In [APEX-Agents, Abschnitt 3.5](https://arxiv.org/abs/2601.14242v3) stehen 1,82 geschätzte Stunden über alle 480 Aufgaben einer gemessenen Dauer von 1,37 Stunden auf 96 nachgearbeiteten Aufgaben gegenüber. Für genau diese 96 hatten Fachleute 1,70 Stunden geschätzt. Auf denselben Aufgaben beträgt der Abstand also 0,33 statt 0,45 Stunden.

Eine entscheidende Folgestudie müsste Auftraggeber vorab Fehlerarten und Toleranzen festlegen lassen. Auf unveränderten und zusätzlich neu eingehenden Aufträgen wären ungestützte Arbeit, Nachbearbeitung und eine vorerst parallel getestete Direktlieferung zufällig zuzuteilen. Unabhängige Fachleute müssten die vollständigen Ergebnisse ohne Kenntnis des Verfahrens beurteilen. Erst wenn sich jede Abnahme mit Wiederholungen, Arbeitszeiten, Rechnung und Folgeschäden verbinden lässt, wird der Vergleich der Vollkosten je autonom erledigter Standardstunde belastbar.

### Prüfstand

Die Studie wurde mit Codex ausgearbeitet. Die Tests verwenden vorhandene Daten und intern festgehaltene Entscheidungen. Es gab keine externe Vorregistrierung oder menschliche Begutachtung. Eine zweite, getrennt programmierte Berechnung im selben Projekt deckte einen fehlerhaften Filter bei der alternativen Zeitmessung auf. Bei der Gegenrechnung selbst war eine Referenzübersetzung zunächst der falschen Zielsprache zugeordnet. Beide Fassungen und die Korrekturen bleiben nachvollziehbar. Nach Korrektur stimmen 63.222 überlappende Felder überein. Die Prüfung ersetzt keine fachliche Beurteilung der Übersetzungen. [Protokoll](execution.md) · [Unabhängige Nachrechnung innerhalb des Projekts](review/README.md)
