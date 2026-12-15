# Wie ein Einkommensverlust über Hypotheken auf die Wirtschaft zurückwirkt

**WP06-B · Forschungsentwurf 0.2 · 15. Dezember 2026**

[Englische Studie](paper.pdf) · [Ergebnisnachweise](claims.tsv) · [Quellen](sources.md) · [Methodenkritik](response.md) · [Reproduktion](README.md)

Wer über die Folgen schneller Automatisierung nachdenkt, braucht mehr als eine Schätzung der betroffenen Stellen. Ein Haushalt kann eine Einkommenseinbuße verkraften, wenn unverzichtbare Güter billiger werden, Ersparnisse verfügbar sind oder die Kreditrate vorläufig feststeht. Ein anderer muss unter Umständen sein Haus verkaufen. Die Bank trägt einen Teil des Verlusts. Wenn sie darauf mit höheren Zinsen oder weniger neuen Krediten reagiert, kann das die Einkommen anderer Haushalte treffen.

**Das zentrale Ergebnis ist bedingt.** Selbst bei gleicher Dauer des Beobachtungsfensters, gleichem mittleren Umstellungszeitpunkt und gleicher kumulierter technologischer Veränderung kann sich die Rangfolge zweier Übergänge umkehren. Entscheidend sind unter anderem die Vertragsgestaltung, die Verteilung der Sicherheiten und die Frage, wer in einem kritischen Quartal eine auslaufende Forderung ersetzt.

Die Studie schätzt weder den Arbeitsplatzverlust durch KI noch eine Wahrscheinlichkeit für eine Bankenkrise. Sie unterscheidet vier Arten von Aussage. Bilanzgleichungen legen fest, wer welchen Betrag aufbringen muss. Mathematische Ergebnisse gelten unter ausdrücklich genannten Annahmen. Modellrechnungen prüfen, ob ein Mechanismus möglich ist und welche Gegenbeispiele ihn begrenzen. Tatsächliche Kreditdaten und veröffentlichte Stresstests zeigen, welche Abkürzungen bei der Übertragung auf reale Volkswirtschaften scheitern.

## 1. Der Einkommensschock und die Bankbilanz

Im Hauptversuch dauert die Umstellung zwölf oder sechzig Monate. Der längere Übergang beginnt sofort, der kürzere nach zwei Jahren. Beide sind auf denselben Mittelpunkt ausgerichtet. Das Modell verfolgt zehn Jahre und aktualisiert die Konten viermal im Monat. Ein Teil des Drucks auf den Lohnanteil verschwindet mit der Anpassung, ein kleinerer Teil bleibt. Die Unternehmen bedienen die Nachfrage zum jeweils gesetzten Preis. Ihr Umsatz und damit die Lohnsumme hängen auch von den Ausgaben der Haushalte ab.

Die Lohnempfänger besitzen zunächst das Wohneigentum und schulden der Bank das Anderthalbfache der anfänglichen Jahreslohnsumme. Im Hauptmodell zahlen sie Zinsen, tilgen aber bis zum Verkauf nicht. Bei angespannter Liquidität erhöht sich die Verkaufsrate. Der erzielbare Erlös kann unter dem Schätzwert und unter der Restschuld liegen. Die Bank schreibt den ungedeckten Teil ab. Die früheren Eigentümer werden Mieter. Das Wohnrecht bleibt im Modell erhalten. Umzugskosten, die Unsicherheit des Mietverhältnisses und eine persönliche Nachhaftung bleiben außen vor.

Die Käufer erhalten die Immobilie und zahlen den Kaufpreis. Die Bank verliert zugleich einen Kredit und einen Teil der Einlagen. Eigentümer im In- und Ausland erhalten Unternehmensgewinne und gegebenenfalls Bankausschüttungen. Sie finanzieren Investitionen und zusätzliche Staatspapiere aus ihren Konten. Der Staat zahlt Transfers an die Lohnempfänger und erhebt bei den Eigentümern eine Abgabe für den Zinsdienst. Die Studie prüft die Gegenbuchungen bei jedem Schritt. Eine positive Bankbilanz garantiert dabei noch keine ausreichenden liquiden Mittel bei den privaten Käufern.

## 2. Wann Tempo belastet und wann es entlastet

Die folgende Tabelle misst den über zehn Jahre summierten Rückgang des realen Konsums der Lohnempfänger außerhalb des Wohnens. Die Einheit ist **ein Prozent der anfänglichen Jahreslohnsumme**. Ein negativer Wert bedeutet einen Gewinn gegenüber dem Verlauf ohne Umstellung. Alle drei Spalten sind separat gerundet. Die Werte sind keine jährlichen Wachstums- oder Verlustraten.

| Fall | 12 Monate | 60 Monate | Schnell minus langsam |
|---|---:|---:|---:|
| Referenz | −10,12 | −10,10 | −0,02 |
| Schwache Sicherheiten und stärkere Einkommensreaktion | 10,19 | 8,64 | 1,55 |
| Größerer Preisrückgang und zusätzliche Investitionen | −85,23 | −83,78 | −1,46 |
| Ohne Preissenkung und zusätzliche Investitionen | 25,03 | 25,11 | −0,08 |

In der Referenz sinkt die nominale Lohnsumme. Sinkende Güterpreise gleichen das für den gemessenen Konsum mehr als aus. Im stärkeren Angebotsszenario nimmt sogar die kumulierte Lohnsumme zu. In der ungünstigen Konstellation verschärfen sich Einkommens- und Kreditausfälle gegenseitig. Nach der schnellen Umstellung haben am Ende 11,92 Prozent der ursprünglichen Haushalte ihr Wohneigentum verloren. Die Bank erreicht ihre Kapitalvorgabe wieder.

Ein fester Hypothekenzins dreht in diesem ungünstigen Fall den kleinen Vergleich der Konsumsummen. Die schnelle Variante liegt dann um 0,041 Prozent einer anfänglichen Jahreslohnsumme günstiger. Zugleich steigen die Abschreibungen gegenüber dem langsameren Übergang um 2,04 Prozentpunkte des anfänglichen Kreditbestands. Ein Haushalt, der eine überschuldete Immobilie ohne Restforderung abgibt, kann rechnerisch an Nettovermögen gewinnen und dennoch an Wohnsicherheit verlieren. Keine einzelne dieser Größen ergibt eine Wohlfahrtsrangfolge.

[Die Modellrechnungen](results/main.csv) und [Vertragsvarianten](results/contract_grid.csv) zeigen auch die Bedeutung des Zeitfensters. Bei gemeinsamem Beginn werden Güter im schnellen Fall früher billiger. Bei gemeinsamem Ende profitiert der langsamere Übergang schon vor dem Beginn des schnelleren. Selbst die Diskontierung kehrt den kleinen Vergleich im Referenzfall um.

## 3. Weshalb die Kapitalquote täuschen kann

Eine höhere Rate bringt der Bank zusätzliche Zinseinnahmen, solange ein Haushalt zahlen kann. Sie kann gleichzeitig weitere Verkäufe auslösen. Für jeden ausgeschiedenen Kredit sinkt die verlangte Eigenkapitalsumme. Daher kann der Betrag des Eigenkapitals fallen, während sich die Lücke zur Zielvorgabe schließt. Eine günstigere Quote muss hier keine wirtschaftliche Erholung bedeuten.

Die Studie verfolgt eine kleine Störung bei konstantem Immobilienpreis, fehlender Gewinnreserve und einem Monat Verzögerung der Lohnwirkung. Ein Teil der Störung wirkt sofort, ein anderer zeitversetzt. Ist die Summe beider lokalen Koeffizienten kleiner als eins, verschwindet eine genügend kleine Kapitallücke. Oberhalb von eins wächst die Abweichung zunächst über einen festen kleinen Bereich hinaus. Ob die Bank später scheitert, bleibt offen.

* An der Grenze von eins geht die Lücke wieder zurück. Der dauerhaft ausscheidende Kreditanteil wächst für kleine Anfangsstörungen in erster Näherung mit deren Quadratwurzel. Eine hundertmal kleinere Ausgangsstörung reduziert diesen Anteil näherungsweise um den Faktor zehn.
* In einem Gegenbeispiel mit vier Anpassungen im Monat wächst die Lücke zunächst. Später stabilisiert sich die Bank. Nach 500 rechnerischen Modelljahren bestehen noch etwa 3,18 Prozent des ursprünglichen Kreditbestands. Eine separate Rechnung mit kontrollierten Rundungsgrenzen beweist für diese Regeln, dass das Eigenkapital auch danach positiv bleibt. Bei nur einer Anpassung im Monat wird es mit denselben Ausgangswerten in Monat 604 aufgezehrt. Diese langen Horizonte prüfen eine mathematische Folgerung.
* Würde die Bank jede verkaufte Immobilie sofort wieder zum vollen Schätzwert finanzieren, fehlte die Entlastung durch den kleineren Bestand. In einem weiteren Beispiel steigt die Summe der beiden Koeffizienten von 0,99031 auf 1,00698. Auch eine reguläre Tilgung wirkt zweifach. Sie entlastet die Bilanz und kann gleichzeitig die laufenden Käufe des Haushalts drosseln.

Die [Belege zur langfristigen Rechnung](results/proof.csv) unterscheiden einen nachgewiesenen Fortbestand von einem bloß bis zum letzten berechneten Datum positiven Saldo. Der Befund gilt für den beschriebenen Kreditbestand. Er liefert keine Schätzung einer realen Banklaufzeit.

## 4. Die Gegenproben

**Ausfälle im Modell.** Von 512 vorgegebenen Kombinationen aus neun Einflussgrößen erreichen 483 mit beiden Geschwindigkeiten das Ende. In 259 davon kostet die schnelle Variante mehr Konsum, in 224 weniger. In 16 Paaren scheitert nur die schnelle Bank, in einem nur die langsame und in zwölf beide. Die [29 abgebrochenen Vergleiche](results/stops.csv) bleiben einzeln erhalten. Es gibt keine angenommene Fortsetzung mit null Konsum.

Bleiben Verkäufe endgültig und entstehen keine neuen Kredite, liegt der mittlere Unterschied beim verbliebenen ursprünglichen Eigentümeranteil über alle 512 Fälle zwischen −4,82 und −0,17 Prozentpunkten. Für den mittleren Konsumverlust lässt sich selbst mit zusätzlichen Obergrenzen für den laufenden Konsum keine eindeutige Richtung sichern. Die Eckpunkte haben keine empirischen Wahrscheinlichkeitsgewichte.

**Verteilung.** Zwei gleich große Gruppen erhalten unterschiedlich hohe Lohnverluste. Liegen die schwächeren Sicherheiten bei der stärker betroffenen Gruppe, wächst der zusätzliche Konsumverlust bei rascher Umstellung in einem Beispiel auf 30,30 Prozent einer Jahreslohnsumme. Vertauscht man allein die Immobilien zwischen den Gruppen, fällt er knapp unter null. Das Durchschnittseinkommen und die durchschnittliche anfängliche Immobilienbewertung reichen für diese Frage nicht aus.

**Kreditvergabe.** Banken können alte Verträge oft nur schwer ändern. In einer Gegenrechnung benötigen Investitionsprojekte einjährige Kredite. Selbst bei festem Hypothekenzins kann der schnellere Übergang dann stärker belasten. Die Bank lehnt mehr Projekte ab, die Nachfrage fällt und die Lohnsumme reagiert. Besonders streng ist die Regel, wenn der Kapitalbedarf schon vor den laufenden Einnahmen geprüft und jeder bisherige Überschuss ausgeschüttet wird. Die Reihenfolge der Buchungen entscheidet dann mit.

**Zinsen und Währungen.** Eine Zinssenkung kann einer Bank mit festverzinslichen Hypotheken über niedrigere Kosten ihrer Einlagen helfen. Bei variablen Hypotheken profitieren zusätzlich die Kreditnehmer. Das Ergebnis hängt von beiden Anpassungsgeschwindigkeiten ab. Sind Forderungen und Einlagen betragsgleich in Fremdwährung gebunden, kann die Bank bei einer Abwertung dennoch eine schlechtere Kapitalquote ausweisen. Die Schulden der Haushalte steigen in heimischer Währung.

## 5. Können zwei Staaten gleichzeitig finanzieren?

Die Studie verbindet den Zahlungskalender aus [WP06-F](../balances/README.md) mit dem Bankmodell. Zwei getrennte Emittenten nutzen dieselbe begrenzte Kapazität zur Platzierung ihrer Anleihen. Beide haben zu Beginn dieselbe Quartalsproduktion in einer gemeinsamen Recheneinheit. Die Abgaben, Schulden, Transfers und Haushalte bleiben getrennt. Eine auslaufende Anleihe kann der bisherige Gläubiger wieder anlegen. Erst der nicht automatisch erneuerte Teil benötigt freie Platzierungskapazität.

| Erneuerung passender Fälligkeiten | Zusätzliche Spitze bei schneller Umstellung | Bei langsamer Umstellung |
|---|---:|---:|
| Keine | 6,588 % | 7,515 % |
| 80 Prozent | 2,571 % | 2,440 % |
| Vollständig | 2,346 % | 1,466 % |

Die Werte beziehen sich auf die gemeinsame anfängliche Quartalsproduktion. Bei 30 Prozent ausländischem Eigentum, vier Quartalen Laufzeit und gleichzeitiger schneller Umstellung wechselt die Reihenfolge bei rund 76,71 Prozent Erneuerung. Bei voller Erneuerung und zwei zusätzlichen Prozentpunkten Kapazität scheitert die schnelle Variante erstmals in Quartal 10. Verschiebt man nur den Beginn der ersten staatlichen Maßnahme nach vorn, passen beide Varianten unter dieselbe Grenze.

Auch eine rechnerisch platzierbare Anleihe braucht einen Käufer mit Guthaben. Wenn ausländische Eigentümer keine weiteren Anleihen kaufen und ihr Anteil 70 Prozent beträgt, können die inländischen Eigentümer in der schnellen Variante nur 47,28 Prozent des bisherigen Bankbestands übernehmen, in der langsamen 51,88 Prozent. Die Hälfte passt folglich nur in die zweite Rechnung. Die ausländischen Eigentümer behalten ihren Anspruch auf Ausschüttungen. Das Ergebnis beschreibt ein Liquiditätsproblem bei gegebenen Preisen und Zinsen. Eine Insolvenz des Staates folgt daraus nicht.


## 6. Was die Daten tragen

### Gemeldete Kreditergebnisse in den USA

Die Federal Reserve veröffentlicht für Geschäftsbanken den Bestand überfälliger Kredite und die Nettoabschreibungen. Zwischen dem zweiten Quartal 1991 und dem dritten Quartal 2026 liegen 142 gemeinsame Vergleichsquartale für Wohnimmobilien, Kreditkarten und andere Konsumentenkredite vor. Selbst wenn wir in jedem Quartal einen anderen Faktor zulassen, findet sich kein einziges Quartal, in dem derselbe Faktor den überfälligen Bestand des Vorquartals in die Abschreibungsrate aller drei Gruppen übersetzen kann. Die Rundung der Meldungen ist berücksichtigt. Rückflüsse aus früher abgeschriebenen Forderungen, unterschiedliche Bezugsbestände und die Zeit zwischen Verzug und Verwertung machen eine direkte Umrechnung problematisch.

Kann der bisherige Verlauf trotzdem bei der Vorhersage helfen? In einer bis Ende 2019 geschätzten Rechnung sinkt der mittlere absolute Fehler für die unbereinigten Daten ab 2020 von 0,163 auf 0,141 annualisierte Prozentpunkte gegenüber der Fortschreibung des Vorquartals. Bei Wohnimmobilien allein ist die Fortschreibung besser. Mit saisonbereinigten Daten liegt sie auch im Durchschnitt vorn.

Eine zweite Rechnung ab 2007 ergänzt die jüngsten Kreditdaten um Veränderungen der Arbeitslosigkeit und der Immobilienpreise. Der mittlere absolute Fehler fällt von 0,22808 auf 0,22802 Punkte. Der Fehler mit stärkerem Gewicht auf große Abweichungen steigt von 0,345 auf 0,455. Schon das Weglassen eines zusammenhängenden Jahres kann die Richtung des kleinen Vorteils drehen. Dies sind rückblickende Rechnungen mit inzwischen revidierten Daten. Sie zeigen, wie wenig ein solcher aggregierter Zusammenhang über einen bestimmten Haushalt aussagt.

### Bedingte Bankprojektionen

In den US-Stresstests 2024 bis 2026 lassen sich 85 Bank-Jahres-Fälle untersuchen. Ein Kreditverlust kann über laufende Erträge aufgefangen werden, während zusätzliche Bewertungsänderungen oder Ausschüttungen das Eigenkapital belasten. In 33 Fällen scheitert selbst ein eigens für die Bank gewählter Faktor zwischen null und eins, wenn er die gesamten projizierten Kreditverluste in den Rückgang des harten Kernkapitals übersetzen soll. In 456 von 1.192 Paarvergleichen innerhalb eines Jahres stehen Verlusthöhe und Kapitalverzehr in entgegengesetzter Rangfolge. Beide Größen sind auf die anfänglichen risikogewichteten Aktiva normiert. Diese Umkehrungen überstehen die erlaubte Rundung.

Die Größenordnung zeigt sich im Test 2026. Würde man alle projizierten Kreditverluste durch zusätzliche Zinserträge auf demselben Kreditvolumen über neun Quartale ersetzen, entspräche das 306,7 Basispunkten jährlich. Die Wiederherstellung der anfänglichen Eigenkapitalsumme entspräche rund 8,8 Punkten, die Wiederherstellung der ursprünglichen Quote rund 6,2. Diese drei Ziele dürfen nicht addiert werden. Keine dieser Zahlen gibt an, welchen Zins Banken verlangen können.

### Internationale Gegenproben

* **Großbritannien.** Ein Rückgang der Wertberichtigungen bei Konsumentenkrediten um eine halbe Milliarde Pfund verdeckt zwei größere gegenläufige Veränderungen. In einer symmetrischen Zerlegung wirken niedrigere Quoten mit rund −4,59 Milliarden und eine höhere rechnerische Kreditbasis mit +4,09 Milliarden. Schon die Bezugsgröße verändert damit das Urteil.
* **Australien.** Die ausgewiesene Entlastung durch Kreditversicherung entspricht unter den Annahmen der dortigen Rechnung einem geschützten Anteil von rund 46 Prozent der Bruttorisiken. In einer separaten Konsumrechnung entfallen etwa drei Viertel des Einbruchs auf Vermögenseffekte. Dieser Kanal ist im einfachen Einkommensmodell nur eingeschränkt abgebildet.
* **Frankreich.** Ein Forschungsbeitrag zu KI-bedingten Kreditrisiken rechnet mit einem monatlichen Zahlungsfaktor von 0,0055 des anfänglichen Kapitals. Eine gewöhnliche nachschüssige Annuität über 25 Jahre zu nominal 3,5 Prozent ergibt etwa 0,005006. Unter der veröffentlichten Verteilungsannahme sinkt dadurch der rechnerische Anteil der Fälle über einer Belastung von 35 Prozent von 39,9 auf 22,5 Prozent. Versicherung, andere Schulden und die amtliche Einkommensdefinition sind gesondert zu prüfen. Die Rechnung bewertet weder einzelne Verträge noch die übrigen Ergebnisse des Beitrags.
* **Brasilien.** Der veröffentlichte durchschnittliche Beleihungsgrad sank von 54,9 auf 54,0 Prozent. Die angegebene Schwelle für negatives hartes Kernkapital lag im späteren Test bei einem geringeren Preisrückgang. Bei gleichem Mittelwert können wenige stark beliehene Kredite den ungedeckten Betrag entscheidend erhöhen. Die Studie leitet Grenzen für zwei unterschiedliche Gewichtungen her.
* **Korea.** Schulden von Haushalten mit Liquiditätsproblemen und negativem Nettovermögen überschneiden sich erheblich stärker als bei unabhängiger Zuordnung. Unter einer ausdrücklich angenommenen gemeinsamen Ausgangslage lässt sich der Anteil neu doppelt gefährdeter Schulden an den neu von Liquiditätsproblemen betroffenen Beträgen bei unveränderter Gruppe mit negativem Vermögen nur auf 8,3 bis 53,5 Prozent eingrenzen. Die zugrunde liegenden Bestände messen keine individuellen Übergänge.
* **Ungarn und Irland.** Der ungarische Fall zeigt, warum eine Währungsumstellung neben der Entlastung der Haushalte die Gegenpositionen der Banken betrifft. Das irische Beispiel verweist auf einen anderen gemeinsamen Schock. Eine Neubewertung großer Technologieunternehmen kann zugleich Investitionen, privates Vermögen und Unternehmenssteuern treffen, selbst bei begrenzter direkter Projektfinanzierung durch inländische Banken.

## 7. Was die These widerlegen könnte

Besonders aufschlussreich wäre ein Vergleich ähnlich verschuldeter Haushalte, deren Zinsanpassung vertraglich kurz vor oder nach einer betrieblichen Umstellung festgelegt wurde. Dafür müssten Einkommen, Stunden, liquide Reserven, Kreditänderungen, Rückkehr zur regulären Zahlung, Verwertungserlöse und spätere Kreditangebote zusammen beobachtet werden. Auch Wechsel zu anderen Kreditgebern und die Barfinanzierung von Investitionen gehören in die Auswertung.

Wenn eine deutliche Erhöhung der Rate selbst bei knappen Rücklagen kaum die Ausgaben und Zahlungsausfälle verändert, verliert der beschriebene Mechanismus an Gewicht. Verschiebt sich nur die Neuvergabe, müsste die Investitionsfinanzierung stärker gewichtet werden. Eine solche Untersuchung müsste zusätzlich nachweisen, welches Stück des Einkommensverlusts tatsächlich auf die Technologie zurückgeht. Eine Rezession oder ein lokaler Immobilienpreisrückgang könnte andernfalls dieselben Beobachtungen erzeugen.

**Prüfstand.** Ein zweiter interner KI-gestützter Rechenweg hat die zentralen US-Auswertungen und das ursprüngliche dynamische Modell unabhängig von den zugehörigen Programmen nachgebildet. Die vier US-Dateien wurden zusätzlich an den Originaltabellen geprüft. Spätere Ergänzungen und Länderübertragungen sind getrennt ausgewiesen. Eine menschliche Begutachtung steht aus. Die [Prüfnotizen](checks.md) und die [Antwort auf Einwände](response.md) halten auch die Grenzen der Nachrechnung fest.

