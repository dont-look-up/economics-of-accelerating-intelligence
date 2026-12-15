# Wem nützt ein Kursgewinn, wenn der Lohn ausfällt?

**WP04-P · Rentenvermögen in Chile und Japan · Forschungsentwurf vom 15. Dezember 2026**

[Studie mit Abbildungen](paper.pdf) · [Datengrundlage](sources.md) · [Rechenwege](README.md) · [Einwände und Antworten](response.md)

Ein Beschäftigter in Chile kann über die Altersvorsorge am Erfolg eines ausländischen KI-Zulieferers beteiligt sein, ohne je selbst eine Aktie gekauft zu haben. Was davon erreicht die Familie, wenn in den nächsten sechs Monaten ein Arbeitseinkommen wegbricht?

Die Untersuchung findet einen beachtlichen indirekten Aktienbestand. Wie viel kurzfristig verfügbar wird, entscheidet sich aber an ganz anderen Stellen. Ein aktiver Versicherter hat durch den Arbeitsplatzverlust allein keinen zusätzlichen Zugriff auf sein chilenisches Pflichtguthaben. Bei einer laufenden Entnahme kann schon der Bewertungsstichtag darüber entscheiden, ob die nächste Jahresrate den Gewinn berücksichtigt. In Japan trägt zunächst die öffentliche Reserve das Kursrisiko. Bei der Rentenanpassung im April 2026 waren Lohnentwicklung, Preise und gesetzliche Anpassungsfaktoren maßgeblich.

**Die Grenzen der Aussage sind wichtig.** Wir beobachten weder die Depotanteile gerade der Menschen, die ihre Arbeit verlieren, noch den Anteil eines Kursanstiegs, der auf KI zurückgeht. Untersucht wird, was ein vorgegebener Kursgewinn oder Kursverlust unter den jeweils genannten Bedingungen bewirken kann. Die beiden Systeme stehen für unterschiedliche institutionelle Lösungen. Sie bilden keine repräsentative Stichprobe der Welt.

## Ein beträchtlicher Aktienbestand kann in einer anderen Kategorie stehen

Die chilenische Rentenaufsicht weist direkt gehaltene ausländische Aktien und Hinterlegungsscheine gesondert aus. Wer nur diese Zeile liest, übersieht die Aktien in Investmentfonds. Wir haben sieben Quartalsberichte von Dezember 2024 bis Juni 2026 mit den Bestandsmeldungen dreier US-Fonds abgeglichen. Die wiederholt ausgewiesenen Fonds sind Vanguard Growth, Vanguard S&P 500 und iShares Core S&P 500. Für NVIDIA ließ sich ein gemeinsamer Bestand über alle Stichtage rekonstruieren. Für TSMC und ASML fehlt eine gleichwertige durchgehende Zuordnung.

Je Fonds multiplizieren wir den chilenischen Anlagebetrag mit dem Anteil der NVIDIA-Stammaktien am Nettovermögen des Fonds. Dafür müssen die ausgewiesenen Papiere richtig zugeordnet sein, die Anteilsarten proportional am gemeinsamen Vermögen teilnehmen und Marktwert und Nettoinventarwert zusammenpassen. Die drei eigenständigen Beteiligungen an derselben Gesellschaft zählen. Eine nochmalige Addition der Fondsanteile würde das Vermögen doppelt erfassen.

| Stichtag | Alle direkt gehaltenen Auslandsaktien und ADR, Mio. USD | NVIDIA über die drei Fonds, Mio. USD | Veränderung des gesamten chilenischen Rentenvermögens bei +10 % Kurs, Basispunkte |
|---|---:|---:|---:|
| Dezember 2024 | 68 | 618,43 | 3,32 |
| März 2025 | 93 | 579,96 | 2,90 |
| Juni 2025 | 48 | 911,14 | 4,28 |
| September 2025 | 45 | 970,24 | 4,37 |
| Dezember 2025 | 66 | 971,07 | 4,06 |
| März 2026 | 49 | 781,64 | 3,31 |
| Juni 2026 | 64 | 754,92 | 2,97 |

[Quartalsrechnung](results/exposure.csv) und [Gegenprüfungen](results/displays.csv). Ein Basispunkt ist ein Hundertstel Prozentpunkt. Die letzte Spalte hält Wechselkurse, Stückzahlen und sämtliche anderen Bewertungen fest. Bei einem Kursverlust von zehn Prozent kehrt sich das Vorzeichen um.

Allein der indirekt rekonstruierte NVIDIA-Bestand war 6,24- bis 21,56-mal so groß wie die gesamte direkte Kategorie. Selbst jeder der drei Einzelbeiträge übertraf die Vergleichszeile an jedem Stichtag, auch unter ungünstiger Rundung und einem angenommenen Preisaufschlag von fünf Prozent. Trotzdem bedeutet ein Kursgewinn von zehn Prozent auf diesen Bestandteil höchstens rund 0,044 Prozent zusätzliches Systemvermögen an den sieben beobachteten Stichtagen. Andere Fonds, Absicherungen, Derivate und direkte Positionen können das gesamte Kursrisiko verändern.

## Wo liegen die Anteile, aus welchen Fonds werden Renten gebucht?

In Chile verwalten mehrere Gesellschaften, die AFP, getrennte Fonds der Typen A bis E. Innerhalb desselben Fonds gilt ein gemeinsamer Anteilswert. Zwischen zwei Verwaltern kann sich die Zusammensetzung trotz gleichen Buchstabens unterscheiden. Die reguläre Wahl bei einer laufenden planmäßigen Entnahme aus den einschlägigen Pflichtmitteln beschränkt sich grundsätzlich auf C bis E. Für Überschüsse, freiwillige Mittel und Übergänge gelten differenzierte Regeln.

Aus den veröffentlichten Summen allein wäre an sechs von sieben Stichtagen jede Verteilung zwischen null und hundert Prozent der rekonstruierten NVIDIA-Position auf C bis E möglich. Nur im Juni 2025 fehlte dort Platz für den gesamten Bestand der drei Fonds. Die Obergrenze lag bei 97,19 Prozent. Ein hypothetisches Limit von fünf Prozent je Anlagevehikel hebt die Untergrenze im selben Quartal auf rund 2,18 Prozent. Eine stärkere Zusammenfassung aller Fonds einer Anbietergruppe scheitert im Dezember 2025 bereits rechnerisch. Das spricht gegen diese Modellannahme. Einen Verstoß gegen die Aufsichtsvorschriften belegt es nicht.

Eine zusätzliche Auswertung erfasst sechs der sieben Verwalter. Ihre Abschlüsse vom September 2026 enthalten Vergleichszahlen für Januar bis September 2025. In beiden Jahren wurden bei allen sechs auch in A und B planmäßige Rentenentnahmen verbucht. 2025 entfielen 2,284 Prozent der erfassten Beträge auf diese beiden Typen, 2026 waren es 2,540 Prozent. Die Buchung erfasst eine entstandene Verpflichtung. Sie verrät weder den Auszahlungszeitpunkt noch die Zahl der Menschen oder die genaue Herkunft des Geldes. Die sechs Verwalter deckten im September 2025 rund 98,27 Prozent des Vermögens ab. Für den siebten, Uno, fehlten vergleichbare Buchungen. Seine Anlagen bleiben in der Rechnung möglich.

Wir gewichten nun den Anteil der rekonstruierten Aktie am Vermögen jeder der 30 beobachteten Kombinationen aus Verwalter und Fondstyp mit deren Anteil an den gebuchten Rentenentnahmen. Diese Größe beschreibt die Portfolios, in denen die Buchungen anfallen. Sie ist keine gemessene Rendite der Rentenbeziehenden. Unter allen Verteilungen, die zu den berücksichtigten Anlagebeträgen und Gesamtvermögen passen, ergibt sich für September 2025 eine Spanne von 0,38 bis 99,53 Basispunkten. Der Vergleichswert des gesamten Systems liegt bei 43,66.

### Ein Tag zwischen Dividendenanspruch und Bilanz

Vier Verwalter nennen in den Anmerkungen zu ihren Abschlüssen konkrete ausstehende Fondsausschüttungen. Drei Vanguard-Fonds stellten am 29. September 2025 fest, welchen Anteilen die Ausschüttung zustand. Die Bilanz gilt für den 30. September. Die Zahlung war für den 1. Oktober vorgesehen. Bei Habitat passen alle 15 Dollarbeträge für die fünf Fondstypen und drei Anlagevehikel auf den Cent zu ganzen Stückzahlen und den Bruttosätzen. Eine Umrechnung aller Werte mit einem einheitlichen Wechselkurs innerhalb der üblichen halben Rundungseinheit scheitert knapp. Wir dokumentieren beide Befunde.

Wer am 29. September anspruchsberechtigt war, konnte bis zum Bilanzstichtag verkaufen. Deshalb hängt der zusätzliche Informationsgewinn von der Annahme ab, wie viele Anteile mindestens noch im Portfolio waren. Die Zuordnung bei drei der vier Verwalter setzt außerdem voraus, dass die Peso-Einträge dieselbe Ausschüttung betreffen.

| Annahme für die gemeldeten Ansprüche | Anteil des rekonstruierten Bestands in C bis E | Mit Rentenbuchungen gewichteter Anteil am Bruttovermögen |
|---|---:|---:|
| Kein Mindestbestand am Folgetag | 0–100 % | 0,38–99,53 Basispunkte |
| Mindestens die Hälfte noch im Bestand | 9,08–87,65 % | 6,13–88,76 Basispunkte |
| Gesamter Mindestbestand weiter gehalten | 18,16–75,29 % | 11,87–75,74 Basispunkte |
| Zusätzlich höchstens 5 % je genanntem Anlagevehikel | 18,16–75,29 % | 12,76–62,81 Basispunkte |

[Rechnung für alle Annahmen](results/entitlement_overlap.csv) und [unabhängige interne Nachrechnung](review-debits/review.md). Selbst bei vollständigem Halten bleibt eine überdurchschnittliche wie eine unterdurchschnittliche Beteiligung möglich. Schon bei einem Prozent Mindestbestand liegen mindestens 55,23 Prozent der erfassten Rentenbuchungen in Portfolios mit einem positiven Anteil. Dieser kann sehr klein sein. Eine Ausschüttung des Fonds kann überdies aus vielen Wertpapieren stammen.

## Von der Depotbewertung bis zum Haushaltskonto

Bei der planmäßigen chilenischen Entnahme wird der Jahresbetrag neu berechnet und in zwölf Raten gezahlt. Ein fiktives Beispiel zeigt die Größenordnung. Wir setzen ein Guthaben von 1.000 inflationsindexierten Recheneinheiten (UF), einen Jahresbetrag von einem Fünfzehntel des Guthabens und einen Lohnausfall im Haushalt von 30 UF je Monat an. Der angenommene Aktienanteil entspricht dem chilenischen Gesamtwert vom März 2026. Der tatsächliche Anteil eines solchen Haushalts ist unbekannt.

Steigt nur die Aktie um zehn Prozent, wächst das Guthaben um 0,3315 UF. Fließt der Gewinn sofort in die Berechnung ein, bekommt der Haushalt in sechs Monaten 0,01105 UF zusätzlich. Das deckt rund 0,0061 Prozent der Lücke von 180 UF. Bleiben sechs Monatsraten unverändert, beträgt der zusätzliche Zahlungsstrom null. Ein Kursverlust wirkt unter denselben Annahmen entgegengesetzt. Bei einer bereits gekauften festen Leibrente in UF trägt zunächst der Versicherer das Anlagerisiko der übertragenen Mittel.

Ein Grenzfall kann die Größenordnung verändern. Hängt der vorzeitige Rentenbeginn von einer Mindestleistung ab, kann ein kleiner Wertzuwachs die Schwelle überschreiten. Damit kann auch zuvor angespartes Kapital zugänglich werden. Im [Beispiel](results/entry_gate.csv) genügt ein Abstand von rund 1,25 UF unter einer Schwelle von 3.780 UF. Ob jemand so nahe an der Schwelle lag, die übrigen Bedingungen erfüllte und tatsächlich einen Antrag stellte, lässt sich nicht sagen.

## Japan trennt Anlagegewinn, Überweisung und Leistungsanspruch

Der japanische Government Pension Investment Fund (GPIF) hielt Ende März 2026 etwa 130,37 Millionen NVIDIA-Aktien, ein Jahr zuvor 133,57 Millionen. Trotz 2,40 Prozent weniger Aktien stieg die Bewertung von 2.165,0 auf 3.617,2 Milliarden Yen. Wechselkurs und Kursentwicklung spielen dabei eine Rolle. Eine Rechnung mit den ausgewiesenen Wechselkursen lässt für 2025 eine kleine Differenz außerhalb der engen Rundungstoleranz. Die Studie bewahrt diese Abweichung.

Im Geschäftsjahr 2024 überwies das Konto der japanischen Volksrente 320,2 Milliarden Yen an den staatlichen Rentensonderhaushalt, obwohl der laufende Gewinn nur 82,18 Milliarden betrug. Beim Konto der Beschäftigtenrente gab es im Geschäftsjahr 2025 trotz eines Gewinns von rund 39,39 Billionen Yen keine entsprechende Gewinnüberweisung. Über beide Konten zusammen überwog in beiden Jahren der Zufluss neu anvertrauten Kapitals die ausgehenden Beträge. [Kontenabgleich](results/pension_accounts.csv)

Die Renten stiegen ab April 2026 regulär um 1,9 Prozent im Grundteil und 2,0 Prozent im verdienstabhängigen Teil. Bei unverändertem Recht und unveränderten Bemessungsgrößen erhöht ein isolierter Kursgewinn die nächste Rente nicht. Ein Verlust kann trotzdem die langfristige Finanzierung verschlechtern. Die spätere Verteilung auf Leistungsbeziehende, Beitrags- und Steuerzahlende bleibt offen.

## Ein historischer Gegenfall aus Chile

Bei der außergewöhnlichen Entnahme 2020 galt eine besondere Zahlungsfolge. Bis einschließlich 35 UF sollte der beantragte Betrag innerhalb von zehn Arbeitstagen gezahlt werden. Oberhalb der Grenze war zunächst die Hälfte fällig und der Rest innerhalb von dreißig Arbeitstagen nach der ersten Zahlung.

Ein Guthaben von 350 UF erlaubte eine Entnahme von 35 UF. Ein Zuwachs um ein Prozent hob den Höchstbetrag auf 35,35 UF. Wer jeweils das Maximum beantragte, erhielt bei getrennten Zahlungen zunächst nur noch 17,675 UF. Die Wahl von 99 Prozent des neuen Höchstbetrags ergab dagegen 34,9965 UF in einer Zahlung. Nach den Verfahrensvorgaben konnte der Rest dann nicht nachgefordert werden. Das Beispiel hält die Bewertung fest und beschreibt den Zahlungsplan, keine beobachteten Bankeingänge.

Die Annahme, alle hätten den Höchstbetrag gewählt, besteht einen weiteren Test nicht. In der 150-UF-Gruppe liegt der ausgewiesene Mittelwert unter dem kleinsten vollen Gegenwert zum Tageskurs. Selbst bei einem zusätzlichen Bewertungsspielraum von einem Prozent und einem Peso lässt er sich mit dem Median für dieselben Personen nicht vereinbaren. Andere Stichtage, Teilanträge, abweichende Grundgesamtheiten und Datenaufbereitung bleiben mögliche Gründe. Das ist kein Nachweis einer fehlerhaften Auszahlung. Es wäre unzulässig, die historischen Antragstellenden den heutigen Portfolios zuzuordnen.

**Was als Nächstes gemessen werden müsste.** Für die eigentliche Verteilungsfrage braucht man rechtlich zulässige, geschützte Verknüpfungen von Beschäftigungsverlust, Kontenart, Anteilen vor dem Ereignis, Bewertungsstichtag und Geldeingängen. Erst dann lässt sich untersuchen, ob derselbe Haushalt zugleich Lohn verliert und vom Kursgewinn profitiert. Zusätzlich müsste die Ursache der Kursbewegung getrennt ermittelt werden.

Der Entwurf entstand mit KI-Unterstützung. Eine zweite interne KI-Instanz hat zentrale Rechnungen mit eigenem Code und gemeinsamen Eingabedaten wiederholt. Unabhängige fachliche Begutachtung durch Menschen steht aus. Die Beispiele sind weder Anlageberatung noch eine Prüfung persönlicher Leistungsansprüche.
