# Kann ein festes Strombudget die Forschung bremsen?

**WP07-D · Forschungsentwurf 0.2 · 15. Dezember 2026**
[Englisches Kapitel](paper.pdf) · [Beweise und Quelltext](paper.tex) · [Quellen und Grenzen](sources.md) · [Gegenprüfung](response.md)

Ein Labor bekommt jedes Jahr dieselbe Strommenge für die Prüfung seiner Ergebnisse. Es entwickelt bessere Vorschläge. Zugleich kann die Forschung neue Anlagen ermöglichen, die mit derselben Energie mehr brauchbare Ergebnisse prüfen. Ob sich der Fortschritt unter diesen Bedingungen dauerhaft beschleunigt, hängt auch davon ab, wie viel der besseren Technik das Labor tatsächlich kaufen und in Betrieb nehmen kann.

**Das zentrale Ergebnis ist eine Bedingung, keine Prognose.** Schon bei unveränderter technischer Entwicklung kann eine andere Preisregel für die Erneuerung der Anlagen den langfristigen Befund umkehren. Selbst sehr genaue Daten aus einem begrenzten Zeitraum können beide Entwicklungen zulassen. Die Studie beziffert, wann Messungen überhaupt einen Unterschied zeigen würden.

## Wessen Zeit läuft hier ab?

Gemessen wird der Bestand $x$ an überprüfter Forschungsleistung nach einem festen Qualitätsmaßstab. Er startet bei eins. Für einen Zeitpunkt $t$ betrachten wir die Zeit bis zur nächsten Verdopplung dieses Bestandes. Der Vergleich mit der Dauer einer Prüfung ist nur dann sinnvoll, wenn jede solche Verdopplung tatsächlich einen neuen Prüfauftrag auslöst. Eine andere Aufgabenverteilung, Parallelisierung oder ein anderer Auslöser verändert die Rechnung.

Die Erzeugung neuer Vorschläge und die Inbetriebnahme verbesserter Anlagen beanspruchen jeweils Zeit. Nur was beide Stufen bewältigen, erhöht den Bestand. Kosten für die Herstellung der Anlagen und für die Erzeugung der Vorschläge liegen außerhalb des Strombudgets für die Prüfung. Nicht ausgewertete Vorschläge verfallen. Diese bewusst engen Annahmen begrenzen die Übertragbarkeit.

## Wo die ökonomische Grenze liegt

Angenommen, die Leistungsfähigkeit einer neuen Anlage je Joule wächst mit dem Forschungsbestand nach dem Potenzgesetz $B=x^q$. Die neue Technik wird verzögert eingebaut. Ein gleich großer Anteil der verfügbaren elektrischen Leistung kostet beim Austausch proportional zu $B^\beta$. Mit festem Investitionsbudget sinkt dann der Anteil, den das Labor jedes Jahr erneuern kann. Für den Zufluss wirksamer Kapazität zählt der Exponent

$$\lambda=q(1-\beta).$$

Für den folgenden Vergleich gelten vier zusätzliche Voraussetzungen. Die Vorschläge wachsen bei größerem Wissensbestand überproportional. Beide Verzögerungen sind positiv. Der erreichbare Durchsatz je Joule hat keine feste Obergrenze. Alte Anlagen bleiben bis zum Austausch nutzbar.

| Bedingung | Entwicklung des überprüften Bestands | Zeit bis zur nächsten Verdopplung |
|---|---|---|
| $\lambda>1$ | Langfristig schneller als jede gewöhnliche Exponentialfunktion | Geht gegen null |
| $\lambda=1$ | Nähert sich einer Exponentialfunktion | Nähert sich einer positiven konstanten Dauer |
| $0\le\lambda<1$ | Langfristig eine Potenz der verstrichenen Zeit | Wächst über jede feste Dauer hinaus |

Bei $q=1{,}25$ liegt der kritische Kostenexponent bei $\beta=0{,}2$. Auch oberhalb dieser Schwelle kann der Preis je Einheit nutzbarer Leistung sinken. Zugleich wird es teurer, einen gegebenen Anteil des Anlagenbestands zu ersetzen. Das erklärt, weshalb fallende Kosten je Rechenoperation die Frage nach der langfristigen Geschwindigkeit offenlassen.

Die Schwelle gilt nur für das angenommene Gesetz. Bei konstantem Austausch und einer festen technischen Obergrenze $F$ für die Leistung je Joule wächst der Bestand bei positivem $q$ langfristig linear. Selbst ohne technische Obergrenze ändert sich das Ergebnis, wenn Altanlagen ausfallen. Bei proportionalen Erneuerungskosten und einer zusätzlichen Finanzierung des Ersatzes durch Basistechnik wird im Modell aus quadratischem langfristig lineares Wachstum. In keiner dieser Varianten wird der Bestand zu einem endlichen Zeitpunkt unendlich.

## Warum selbst zwanzig Jahre täuschen könnten

Die folgenden Werte stammen vollständig aus **synthetischen Rechnungen**. Die Zeitachse hat keinen Bezug zu bestimmten Kalenderjahren. Die Kostenexponenten sind ausgewählte Annahmen.

| Kostenexponent $\beta$ | Verdopplungsdauer zu Beginn | Verdopplungsdauer ab Jahr 20 | Langfristiger Grenzwert |
|---|---|---|---|
| 0 | 4,572 Jahre | 2,990 Jahre | 0 |
| 0,2 | 4,581 Jahre | 3,438 Jahre | 2,142 Jahre |
| 0,4 | 4,591 Jahre | 4,076 Jahre | $\infty$ |
| 1 | 4,620 Jahre | 7,023 Jahre | $\infty$ |

Die dritte Zeile ist besonders aufschlussreich. Wer nur Anfang und Ende dieses Vergleichs betrachtet, sieht eine Verkürzung um gut ein halbes Jahr. Ein zweites numerisches Verfahren bestätigt den Unterschied. Dennoch wächst die benötigte Zeit langfristig über jede feste Dauer hinaus. Bei den Angaben ab Jahr 20 ist der tatsächliche Zeitpunkt der nächsten Verdopplung bereits bekannt. Mit Daten nur bis Jahr 20 wäre er noch unbeobachtet.

In einem weiteren Vergleich bleibt die durchschnittliche Einbauzeit bei zwei Jahren. Ein Prozent der Anlagen wird ein Jahr früher, ein Prozent ein Jahr später geliefert. In einer der berechneten Varianten verdoppelt sich dadurch die langfristige Steigung des zweifach logarithmierten Bestandes. Der Bestand nach 25 Jahren steigt lediglich um rund 0,24 Prozent. Der Grenzwert allein sagt wenig über den Beginn einer wirtschaftlich bedeutsamen Beschleunigung.

## Warum zusätzliche Messgenauigkeit an Grenzen stößt

Man beobachte bis zum Zeitpunkt $T$ den Forschungsbestand und die durchschnittliche Leistung der eingesetzten Anlagen. Bei einer festen Einbauverzögerung $L$ zählt für den letzten eingebauten Stand nur das Wissen von $T-L$. Unter sonst gleichen Voraussetzungen hat jede harte technische Obergrenze ab $x_\infty(T-L)^q$ bis dahin exakt dieselben Folgen wie überhaupt keine Obergrenze. Dabei steht $x_\infty$ für den Verlauf ohne Obergrenze.

Schon eine etwas niedrigere Obergrenze kann sehr schwer erkennbar sein. Halbiert man den kleinen Abstand zur gerade noch unsichtbaren Grenze, verringert sich der messbare Verlust im Anlagenbestand ungefähr auf ein Viertel. Beim überprüften Forschungsbestand fällt er auf ein Achtel, wenn die Prüfung durchgehend begrenzt. In einem besonderen Übergangsfall fällt er sogar auf ein Sechzehntel. Fehlen prüffähige Vorschläge, bleibt der Verlust dort zunächst ganz aus.

Das Ergebnis spricht dafür, neue Anlagen und Altbestand getrennt zu erfassen. Nötig wären ein vergleichbarer Aufgabenkorb, tatsächlicher Verbrauch, angenommene und verworfene Arbeiten, Anschaffungspreise, Inbetriebnahmedaten und der erste nachweisbare Nutzen für ein Folgeprojekt. Ein unabhängiger technischer Höchstwert könnte die Mehrdeutigkeit begrenzen. Für gleitende statt harter Leistungsgrenzen ist exakte Gleichheit im Anlagenbestand im Allgemeinen aufgehoben.

## Vier Prüfungen, vier verpasste Fristen und zwei verschiedene Zukunftsverläufe

In einem getrennten Gedankenexperiment löst der Bestand bei 1, 2, 4 und 8 jeweils einen Prüfauftrag aus. Das gemeinsame Ziel ist 16. Ein Team benötigt fünf Jahre pro Auftrag. Die Forschung läuft währenddessen weiter. Ein Projekt mit begrenzter Anlagenleistung und ein Projekt ohne Grenze verfehlen beide alle vier Fristen. Beim Erreichen des Ziels sind 1,675 beziehungsweise 3,137 Jahre Arbeit offen. Setzt sich die Folge unbegrenzt fort, baut das erste Projekt den Rückstand irgendwann ab. Beim zweiten wächst er dauerhaft.

Auch dieselbe Endzeit kann verschiedene Belastungen verdecken. Bei vier Jahren Prüfzeit und Abschluss in Jahr 16 ergeben vorgezogene Meilensteine in einem Beispiel insgesamt acht Jahre Wartezeit, aber keinen Rest am Ende. Späte Verdichtung ergibt nur zwei Jahre Wartezeit, hinterlässt jedoch vier Jahre unerledigte Arbeit. Welche Belastung gesellschaftlich schwerer wiegt, erfordert eine eigenständige Bewertung.

Die Prüfregel beobachtet den Prozess und kann ihn nicht anhalten. Verlangt die Freigabe dagegen zwingend den Abschluss der vorigen Prüfung und lässt sich diese Vorschrift durchsetzen, entsteht eine Untergrenze für die Abstände zwischen Freigaben. Die interne Forschung kann weiter schneller sein. Ob ein Eigentümer oder eine Behörde Budgets, Ziele und Freigaben über mehrere Länder kontrolliert, lässt sich aus einer Wachstumsrate nicht ableiten.

## Was wir tatsächlich wissen und was offenbleibt

Die Aussagen zu den Grenzwerten folgen aus den Gleichungen. Die Rechnungen prüfen, wie stark endliche Zeiträume davon abweichen. Die beobachteten Größen aus der Literatur haben eine andere Funktion. Zwei Berichte über dasselbe Labor beschreiben einen Wechsel der Steigung eines Leistungsindex. Weltweite Stromstatistiken erfassen auch andere Anwendungen. Bilanzielle Nutzungsdauern sagen wenig darüber, welcher Anteil der Stromversorgung eines Labors jedes Jahr auf neue Anlagen wechselt. Keine dieser Quellen identifiziert die entscheidenden Exponenten.

Eine international belastbare Untersuchung müsste Projekte über Standorte hinweg verfolgen. Die Anlage kann in einem Land stehen, ihre Finanzierung aus einem anderen stammen und das Ergebnis zuerst in einem dritten Land genutzt werden. Verlagerte Prüfungen können eine lokale Entlastung erzeugen, ohne die globale Leistung zu erhöhen. Die Studie enthält weder ein solches Länderpanel noch eine Schätzung von Einkommen, Verteilung, Arbeitsmarkteffekten oder gesellschaftlicher Wohlfahrt.

Rechenwege, ursprüngliche Hypothesen, Einwände und Korrekturen sind archiviert. Eine gesonderte interne KI-Gegenprüfung hat die erste Modellfassung und ihre Zahlen kontrolliert. Die späteren Erweiterungen wurden mit analytischen Vergleichsfällen und getrennten Rechenverfahren geprüft. Eine unabhängige menschliche Fachbegutachtung steht aus.
