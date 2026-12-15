# Lässt sich der KI-Einsatz vor Beginn einer Aufgabe sinnvoll auswählen?

**WP01-S · Forschungsentwurf 0.2 · 15. Dezember 2026**

Ein Entwickler erwartet, dass er mit KI eine Aufgabe in 80 statt 100 Minuten erledigt. Wäre es sinnvoll, den Zugang an genau so eine Prognose zu knüpfen? In einem randomisierten Feldversuch liegen für jede abgeschlossene Aufgabe beide Zeitschätzungen vor. Welche Hilfsmittel tatsächlich erlaubt waren, erfuhren die Teilnehmenden erst danach. Das macht eine konkrete Auswahlregel prüfbar.

## Was gemessen wurde

Die [Studie von Becker und Kollegen](https://arxiv.org/abs/2507.09089v2) begleitet 16 erfahrene Entwickler bei der Arbeit an großen, vertrauten Open-Source-Projekten Anfang 2025. Die [öffentliche Datei](https://github.com/METR/Measuring-Early-2025-AI-on-Exp-OSS-Devs/tree/7ff2d7670235f531dff77eff58355bd77392f396) enthält 246 abgeschlossene Aufgaben. Bei 136 Aufgaben war KI erlaubt, bei 110 untersagt. Die Teilnehmenden erhielten eine Einführung und 150 US-Dollar je Stunde. Ob sie die erlaubten Werkzeuge tatsächlich nutzten, blieb ihnen überlassen.

Gemessen wird die von den Entwicklern selbst erfasste Arbeitszeit bis zum Einreichen einer Änderung und für eigene Nacharbeiten. Die Wartezeit auf die Prüfung sowie die Arbeitsstunden der Prüfer bleiben außen vor. Die Datei enthält 109 ausdrücklich eingetragene Nullen bei den Nacharbeiten und 16 leere Felder. Im Aufsatz ist an dieser Stelle von 27 Aufgaben ohne abgeschlossene Prüfung die Rede. Welche davon den fehlenden Einträgen entsprechen, lässt sich aus den veröffentlichten Angaben nicht vollständig bestimmen.

## Zwei Mittelwerte beantworten verschiedene Fragen

Das ursprüngliche Rechenverfahren ersetzt fehlende Nacharbeiten durch den jeweiligen Gruppenmittelwert. Ohne KI-Erlaubnis dauerte eine Aufgabe im arithmetischen Mittel 100,61 Minuten, mit Erlaubnis 134,49 Minuten. Der Unterschied beträgt **33,67 Prozent**. Schon vor der Zuteilung waren die Aufgaben der späteren KI-Gruppe im Durchschnitt als etwas aufwendiger eingeschätzt worden.

Die Originalstudie berücksichtigt die erwartete Dauer ohne KI und arbeitet mit logarithmierten Zeiten. Unsere eigenständige Umsetzung reproduziert den veröffentlichten Anstieg von **18,84 Prozent** und alle drei veröffentlichten Varianten der Unsicherheitsrechnung. Die beiden Prozentzahlen unterscheiden sich durch die statistische Anpassung und die Skala. Das Verfahren mit logarithmierten Zeiten erfordert zusätzliche Annahmen, wenn man seinen Koeffizienten als Verhältnis arithmetischer Mittel lesen will.

## Wie viele einzelne Aufgaben könnten schneller geworden sein?

Für eine Aufgabe ist immer nur die Zeit unter der tatsächlich zugeteilten Bedingung bekannt. Dieselbe Aufgabe lässt sich mit demselben Vorwissen kein zweites Mal unter der anderen Bedingung beobachten. Deshalb können identische Gruppenverteilungen mit sehr verschiedenen individuellen Wirkungen vereinbar sein.

Wir interessieren uns für eine Zeitersparnis von mindestens einem Fünftel. Eine Aufgabe, die ohne KI höchstens 110 Minuten dauert, müsste mit KI in höchstens 88 Minuten zu schaffen sein. In der Kontrollgruppe bleiben 84 von 110 Aufgaben unter oder auf der ersten Grenze. In der KI-Gruppe erfüllen 64 von 136 die zweite. Die Differenz dieser Anteile begrenzt, wie viele Aufgaben sich selbst bei der günstigsten denkbaren Zuordnung um ein Fünftel beschleunigen lassen.

| Annahmen | Vereinbarer Anteil mit mindestens 20 % Zeitgewinn |
|---|---:|
| Beobachtete Verteilungen fest, fehlende Nacharbeit durch Gruppenmittel ersetzt | 0 bis 70,7 % |
| Beobachtete Verteilungen fest, fehlende Nacharbeit beliebig lang | 0 bis 75,8 % |
| Zusätzlich Unsicherheit der Zuteilung, unter der vereinfachenden Annahme durchgehend unabhängiger Münzwürfe | 0 bis 96,3 % |
| Tatsächlich dokumentierter Wechsel des Zuteilungsverfahrens mit 25 nicht gekennzeichneten frühen Fällen | 0 bis 100 % |

Die ersten beiden Zeilen sind rechnerisch scharfe Grenzen für festgehaltene Verteilungen. Die letzten beiden Zeilen beruhen auf einem gemeinsamen, konservativen 95-Prozent-Verfahren für mehrere Zielgrößen. Es setzt eine unveränderte Aufgabenliste und keine Rückwirkung einer Zuteilung auf andere Aufgaben voraus. Für die wichtigste Variante bleibt offen, wie viele einzelne Aufgaben erheblich profitiert haben. Die Spannweite sagt nichts darüber aus, welche Werte wahrscheinlicher sind.

## Was bringt eine umsetzbare Regel?

Die vorab festgelegte Regel erlaubt KI für Aufgaben, bei denen der Entwickler mindestens 20 Prozent Zeitgewinn erwartet. Das trifft auf 130 der 246 Aufgaben zu. Wir rechnen zunächst höchstens vier Stunden je Aufgabe an. Das beschreibt, wie viel von einem halben Arbeitstag beansprucht wird. Längere Aufgaben können darüber hinaus weitere Kosten verursachen.

| Entscheidung | Angerechnete Minuten je Aufgabe |
|---|---:|
| KI durchgehend untersagen | 90,18 |
| KI nach der Prognoseregel erlauben | 99,52 |
| KI durchgehend erlauben | 111,06 |

Mit der ursprünglichen Ergänzung fehlender Nacharbeit kostet die Regel gegenüber einem durchgehenden Verbot rechnerisch 9,35 Minuten und spart gegenüber einer allgemeinen Erlaubnis 11,54 Minuten je Aufgabe. Die Differenzen wurden vor dem Runden berechnet. Die Zahlen beruhen auf den zufällig zugeteilten Aufgaben und ihren Prognosen. Es gab im ursprünglichen Versuch keine dritte Gruppe, die tatsächlich unter der Auswahlregel arbeitete.

Das gemeinsame Unsicherheitsverfahren lässt gegenüber dem Verbot sowohl 65,81 Minuten Mehrarbeit als auch 54,64 Minuten Ersparnis zu. Gegenüber allgemeiner Erlaubnis reicht es von 46,19 Minuten Mehrarbeit bis 63,06 Minuten Ersparnis. Der vorab gewählte Anspruch, beiden Alternativen um mindestens fünf Minuten überlegen zu sein, bleibt damit unerfüllt.

Eine theoretisch perfekte Auswahl könnte beide möglichen Zeiten im Voraus sehen. Hält man die beobachteten Verteilungen und die ursprüngliche Ergänzung fest, läge ihr möglicher Gewinn gegenüber dem Verbot zwischen 0,10 und 43,54 Minuten je Aufgabe. Wie viel davon mit real verfügbaren Informationen erreichbar wäre, lässt sich aus der Obergrenze allein nicht ableiten.

## Wie kleine Gruppen scheinbar sichere Gewinner erzeugen

Für die erste Bearbeitungsphase liegen alle Zeiten vor. Berechnet man die Grenzen getrennt nach Entwickler, ergibt sich im beobachteten Datensatz ein scheinbar sicherer Mindestanteil von **16,3 Prozent** mit erheblichem Zeitgewinn.

Eine nachträglich entworfene Gegenprobe nimmt für jede Aufgabe dieselbe Dauer mit und ohne KI an. Der tatsächliche Anteil erfolgreicher Fälle beträgt damit genau null. Nun werden innerhalb jedes Entwicklers die beobachteten Anzahlen erlaubter und untersagter Aufgaben beibehalten und alle gleich wahrscheinlichen Zuteilungen exakt ausgezählt. Der vermeintlich sichere Mindestanteil erreicht dabei im Mittel **19,9 Prozent**. Unterteilt man noch zusätzlich nach der Prognoseregel, stehen 22,5 Prozent im beobachteten Datensatz sogar 25,0 Prozent im konstruierten Fall ohne Wirkung gegenüber.

Bereits zwei Aufgaben von 40 und 100 Minuten genügen als Beispiel. Wenn per Los die kurze Aufgabe die KI-Erlaubnis erhält, sehen die beiden Einzelbeobachtungen wie ein großer Erfolg aus. Bei umgekehrter Zuteilung fällt der vermeintliche Erfolg weg. Beide Aufgaben können unter beiden Bedingungen genau gleich lange dauern. Die Gegenprobe illustriert einen Stichprobeneffekt. Sie beweist keine tatsächliche Wirkungslosigkeit von KI.

## Was für die nächste Studie zählt

Ein besserer Versuch würde Teams direkt einer von drei Regeln zuweisen, Aufgabenlisten vorab festlegen und Qualität, spätere Fehler, abgebrochene Aufgaben sowie die Arbeitszeit anderer Beteiligter mitmessen. Ein eigener Versuchsteil müsste prüfen, ob Entwickler ihre Prognosen verändern, sobald davon der Zugang abhängt.

Diese Analyse greift denselben Versuch auf wie der Überblick zu betrieblichen Feldstudien. In einer Gesamtschau darf er nur einmal zählen. Die Ergebnisse betreffen eine ausgewählte Gruppe und frühe Werkzeuge von 2025. Aussagen über heutige KI, Schwellenländer, gesamtwirtschaftliche Produktivität oder Beschäftigung erfordern eigene Daten.

[Englische Studie](paper.pdf) · [Rechenweg und Datenzugang](README.md) · [Interne Gegenprüfung](review/review.md) · [Antwort auf Einwände](review.md)

Die Gegenrechnung erfolgte in einer getrennten KI-gestützten Analyse. Eine Begutachtung durch unabhängige Fachleute steht aus.
