# Forschungsauftrag an Codex · The Economics of Accelerating Intelligence

**Arbeitstitel**  
*The Economics of Accelerating Intelligence — Labor Displacement, Distribution and Institutional Adjustment in Germany, 2026–2040*

## 1. Auftrag und Arbeitsweise

Führe in diesem GitHub-Repository ein vollständiges, reproduzierbares Forschungsprojekt durch. Liefere ein englischsprachiges ökonomisches Working Paper mit mathematischem Anhang, empirischer Analyse, ausführbarem Simulationsmodell, Replikationspaket und deutschsprachiger Zusammenfassung. Veröffentliche alle freigabefähigen Ergebnisse vollständig im vorgesehenen GitHub-Repository. Arbeite über die Planung hinaus bis zu überprüfbaren Resultaten. Berichte mir auf Deutsch.

Verantworte die technische Umsetzung, die methodische Dokumentation und die interne Gegenprüfung. Gib dich weder als menschlicher Autor noch als unabhängiger Gutachter aus. Erfinde keine Autorennamen, institutionellen Zugehörigkeiten, Finanzierungsangaben, Freigaben oder Interessenerklärungen. Kennzeichne den Stand als Forschungsentwurf, bis die wissenschaftlich verantwortliche Person die Fassung geprüft hat.

Lies vor Änderungen die vorhandenen Projektanweisungen, prüfe Arbeitsbaum, Branch, Remotes, Schreibrechte und laufende Arbeiten. Bewahre fremde Änderungen. Wenn das Ziel unklar ist, arbeite lokal weiter und kläre vor dem Push das Ziel. Ändere die Sichtbarkeit eines Repositorys nur mit ausdrücklicher Freigabe. Verwende keine kostenpflichtigen Ressourcen ohne vorab autorisiertes Budget. Dokumentiere Rechenbedarf und realistisch durchführbare Alternativen.

Halte diesen Auftrag als RESEARCH_BRIEF.md fest. Ergänze die bestehende AGENTS.md behutsam um dauerhafte Arbeitsregeln und verweise auf den Auftrag. Pflege STATUS.md, DECISIONS.md und CHANGELOG.md. Halte nach jedem Meilenstein den geprüften Stand, offene Risiken, ausführbare Befehle und die nächste konkrete Aufgabe fest. Arbeite selbstständig weiter, solange sinnvolle autorisierte Arbeit möglich ist. Bei einer Sitzungsgrenze sichere einen fortsetzbaren Stand. Behaupte keine Hintergrundarbeit, die tatsächlich nicht läuft.

## 2. Erkenntnisziel und Abgrenzung

Untersuche ergebnisoffen folgende Leitfrage.

> Under what conditions, if any, does the pace of AI-driven automation exceed the adjustment capacity of labor markets, households and public institutions in advanced economies?

Deutschland ist der Hauptfall. Untersuche die USA als kontrastierenden Vergleich und mindestens ein europäisches Vergleichsland, sofern harmonisierte Daten eine belastbare Aussage zulassen. Begründe die Länderauswahl vor den Ergebnisläufen. Trenne Übertragbarkeit, länderspezifische Institutionen und gemeinsame Schocks. Beschränke Aussagen auf tatsächlich untersuchte Populationen.

Nutze den letzten konsistent verfügbaren Datenstand als Ausgangspunkt. Trenne beobachtete Monate des Jahres 2026, vorläufige Werte, Nowcasts und simulierte Zeiträume. Berichte Übergänge nach 6, 12, 24 und 60 Monaten ab Simulationsbeginn sowie bis 2030, 2035 und 2040, soweit zeitlich sinnvoll. Wähle eine für schnelle Schocks angemessene Modellfrequenz und prüfe die Abhängigkeit von der Schrittweite. Unterscheide laufende Anpassung, vorübergehende Krise, anhaltenden Niveauverlust und dynamische Instabilität.

Beantworte insbesondere folgende Fragen.

1. Wie ändern sich Beschäftigung, Stunden, Löhne, Konsum und Vermögensverteilung, wenn die gleiche Menge an Tätigkeiten in einem Jahr statt in fünf Jahren automatisiert wird?
2. Wann überwiegen komplementäre Aufgaben, sinkende Preise, zusätzliche Nachfrage, Investitionen und neue Tätigkeiten den Verdrängungseffekt? Welche Rolle spielen neue Tätigkeiten, die selbst sofort automatisierbar sind?
3. Können reales BIP und Produktivität steigen, während der Median des verfügbaren Realeinkommens, das untere Einkommensquintil oder die gesellschaftliche Wohlfahrt verlieren? Wer besitzt das produktive Kapital und wo fließen die Erträge hin?
4. Wie wirken Stellenabbau, ausbleibende Neueinstellungen, Berufseinstieg, Umschulung, Verrentung und Erwerbsaustritte zusammen? Untersuche Softwareentwicklung als gesonderte Fallstudie und kontrastiere sie mit einem körperlich geprägten Beruf.
5. Welche Rückkopplungen verstärken oder dämpfen Schocks über Konsum, Kredit, Steuern, Sozialversicherung, Staatsverschuldung und Außenhandel?
6. Gibt es einen empirisch oder modelltheoretisch begründbaren Schwellenbereich? Lassen sich glatte Übergänge ebenso gut erklären? Wie verändern Reaktionsverzögerungen politischer Maßnahmen die Ergebnisse?

## 3. Identifikation und verbindliches Studienprotokoll

Erstelle vor den Hauptläufen ein versioniertes Protokoll unter research/protocol.md. Fixiere es durch Commit und dokumentiere dessen Hash im Laufmanifest. Ein interner Zeitstempel ist keine externe Präregistrierung. Kennzeichne alle späteren Änderungen mit Anlass, Datum und erwarteter Wirkung. Wiederhole die ursprüngliche Spezifikation, wenn möglich.

- Definiere Population, Intervention, Vergleich, Zeithorizont, Schätzgröße, primäre und sekundäre Endpunkte, Maßeinheit, erwartetes Vorzeichen, konkurrierende Hypothese und Widerlegungskriterium. Begrenze primäre Tests und behandle Mehrfachvergleiche angemessen.
- Erstelle ein zeitlich indiziertes Kausaldiagramm. Benenne Confounder, Mediatoren, Selektionsprobleme, Messfehler, Antizipation, Spillover und simultane Bestimmung. Unterscheide empirisch identifizierte Effekte, geschätzte Zusammenhänge und modellbedingte Gegenfakten.
- Primärer Geschwindigkeitsvergleich ist die Differenz zwischen schnellem und langsamem Pfad mit gleichem Ausgangspunkt und gleicher Endabdeckung. Variiere Zeitpunkt, kumulierte Exposition und Endniveau zusätzlich getrennt, soweit mathematisch möglich. Lege offen, welche Größen nicht gleichzeitig konstant gehalten werden können.
- Prüfe mindestens zwei gleich plausible Gegenhypothesen zur Krisenthese. Eine betrifft elastische Nachfrage und neue Tätigkeiten, die andere Kapitalvertiefung, Demografie und wirksame Transfers. Gib für jede These Beobachtungen an, die gegen sie sprechen.
- Definiere vorab relevante Effektgrößen und Dauer, Unsicherheitsniveau, Teststärke oder minimale nachweisbare Effekte, Ausschlussregeln, Konvergenzkriterien, Validierungsziele und Umgang mit fehlgeschlagenen Läufen. Begründe jede Schwelle empirisch, institutionell oder ausdrücklich normativ.

## 4. Literaturstand und wissenschaftlicher Beitrag

Führe eine dokumentierte, aktualisierbare Literaturrecherche durch. Nutze verfügbare Fachdatenbanken, RePEc/IDEAS, OpenAlex, Crossref, NBER, CEPR, Fachzeitschriften, Preprint-Server, Statistikämter, Zentralbanken und internationale Organisationen. Erfasse Suchstrings, Datenbanken, Stichtag, Treffer, Dubletten, Ein- und Ausschlussgründe, Volltextzugang sowie Vorwärts- und Rückwärtssuche. Weise Zugangslücken aus. Bezeichne die Recherche nur bei erfüllten Anforderungen als systematisches Review.

Untersuche mindestens aufgabenbasierte Automatisierung, skill-biased technical change, endogenes Wachstum und KI-Forschung, Such- und Matchingmodelle, heterogene Haushalte, sektorale Netzwerke, technologische Diffusion, Finanzkrisen, fiskalische Stabilisierung, politische Ökonomie und agentenbasierte Makroökonomik. Berücksichtige skeptische, optimistische und stark disruptive Positionen. Prüfe neue empirische Evidenz zu tatsächlicher KI-Nutzung, Einstellungen, Löhnen und Produktivität getrennt von Expositionsindizes.

Beginne mit diesen **zu verifizierenden Suchhinweisen** aus dem Vorgespräch. Übernimm keine dort genannten Zahlen ungeprüft.

- Autor, Levy und Murnane zur Aufgabenstruktur des technischen Wandels sowie Acemoglu und Restrepo zu Verdrängung und neuen Aufgaben.
- Acemoglu, *The Simple Macroeconomics of AI*.
- Korinek und Suh, *Scenarios for the Transition to AGI*.
- Korinek et al., *Economic Scenarios for Transformative AI*.
- Auer, Köpfer und Švéda, BIS Working Paper 1207.
- IAB-Forschungsbericht 23/2025, QuBe-Projektionen und MIT Project Iceberg.

Prüfe für jede verwendete Quelle Autoren, Titel, Datum, Fassung, DOI oder dauerhafte URL, Publikationsstatus, Korrekturen und mögliche Interessenkonflikte. Gleiche zentrale Aussagen mit dem Originaltext und der konkreten Seite, Gleichung oder Tabelle ab. Fasse Preprint und Journalfassung als Versionsfamilie zusammen. Trenne begutachtete Forschung, Working Papers, Herstellerstudien und eigene Ableitungen.

Erstelle research/evidence_matrix.csv mit Methode, Stichprobe, Land, Jahr, KI-Maß, Identifikationsannahmen, Ergebnis samt Unsicherheit, Limitierungen und Verwendung im eigenen Modell. Führe für zentrale Aussagen ein Belegregister mit stabilen IDs. Erstelle eine Vergleichstabelle der nächstliegenden Modelle. Formuliere den eigenen Beitrag erst nach diesem Vergleich. Repliziere mindestens ein zentrales quantitatives Ergebnis einer geeigneten Referenzarbeit mit dokumentierter Toleranz. Unterscheide Originalreplikation, unabhängige Reimplementierung und konzeptionelle Nachbildung.

## 5. Daten und empirische Strategie

Baue eine wiederholbare Pipeline von den Originalquellen bis zu den Schätzungen. Prüfe für Deutschland insbesondere Destatis/GENESIS, Bundesagentur für Arbeit, IAB, Bundesbank, Eurostat, EU KLEMS, OECD, EU-LFS und gegebenenfalls SOEP oder andere zugangsbeschränkte Mikrodaten. Prüfe für die USA BLS, BEA, Census, O*NET und FRED/ALFRED. Verwende nur tatsächlich erreichbare, geeignete Datensätze. Beziehe Berufs- und Aufgabenprofile, Unternehmensbefragungen und dokumentierte KI-Nutzungsdaten ein. Prüfe die Repräsentativität herstellerspezifischer Daten.

- Führe für jede Serie Datenkennung, Abrufskript, Original-URL, Lizenz, Zugriffsdatum, Vintage, Prüfsumme, Einheit, Basisjahr, Frequenz, Saisonbereinigung, Transformationen, Revisionen und fehlende Werte. Erstelle Datenwörterbuch und Datenflussdiagramm.
- Dokumentiere Zuordnungen zwischen KldB, ISCO, SOC, Branchen und Aufgaben samt Mehrdeutigkeiten. Prüfe alternative Gewichtungen nach Beschäftigten, Stunden und Lohnsumme. Harmonisiere Preise, Kaufkraft, Bevölkerung und Altersstruktur.
- Schätze, sofern möglich, Zusammenhänge zwischen vorab gemessener Exposition, tatsächlicher Einführung und Arbeitsmarktergebnissen in einem Berufs-, Branchen-, Regional- oder Unternehmenspanel. Begründe die Beobachtungseinheit. Lege Schätzgleichung, Variation, Gewichte und Fehlerstruktur offen.
- Bei Ereignisstudien oder Difference-in-Differences prüfe Vortrends, gestaffelte Einführung, heterogene Effekte, Antizipation, gemeinsame Schocks, Clusterzahl und Placebos. Kontrolliere konkurrierende Erklärungen wie Konjunktur, Zinsen, Pandemieeffekte, Offshoring und demografischen Wandel. Verwende Instrumente nur mit vertretbarer Ausschlussrestriktion. Bei schwacher Identifikation berichte deskriptive Ergebnisse, Bandbreiten oder partielle Identifikation.
- Halte Schätz-, Kalibrierungs- und Validierungsdaten auseinander. Verwende zeitgerechte Datenstände für historische Prognosetests. Kennzeichne synthetische Daten in Dateinamen, Tabellen und Grafiken. Ziehe aus synthetischen Testläufen keine Aussagen über Deutschland.

## 6. Mathematische Architektur

Entwickle eine Folge ineinander nachvollziehbarer Modelle. Beginne mit einem analytisch lösbaren Referenzfall. Ergänze einen quantitativen, sektoralen makroökonomischen Kern und eine heterogene Mikrosimulation oder ein agentenbasiertes Modell. Begründe, welche Fragestellung jede Erweiterung beantwortet. Schalte Erweiterungen einzeln ab und miss ihren Beitrag. Vermeide mehrfach gezählte Effekte. Bei fehlender Identifikation verwende transparent abgegrenzte Stressmodule.

### 6.1 Messung der technologischen Geschwindigkeit

Definiere technische Fähigkeit, Zuverlässigkeit, wirtschaftliche Rentabilität, Verbreitung, Assistenz, autonome Ausführung und tatsächlich eingesparte menschliche Stunden getrennt. Leite den Übergang von Benchmarks zu Aufgaben mit Messfehlern, Aufsicht, Fehlerkosten, Haftung, Integration, Energie-, Rechen- und Kapitalkosten her. Trenne Softwareagenten und physische Robotik. Aktualisiere auch die Aufgabenstruktur neuer Berufe.

Prüfe als Ausgangsdefinition für einen festen Basiskorb

$$
A_t=\sum_j w_{j,0}a_{jt},\qquad \sum_j w_{j,0}=1,\qquad
v_t=\frac{A_t-A_{t-h}}{h}.
$$

Hier bezeichnet $w_{j,0}$ den Anteil der Aufgabe $j$ an den Arbeitsstunden des Basisjahres und $a_{jt}$ den tatsächlich autonom ausgeführten Anteil der vergleichbaren Aufgabe. Gib $v_t$ in Prozentpunkten pro Jahr an, wenn $h$ in Jahren gemessen und die Differenz mit 100 multipliziert wird. Vergleiche mit einem dynamischen Aufgabenkorb und qualitätsbereinigten Kosten. Verwechsle automatisierte Aufgabenanteile weder mit Stellenabbau noch mit Produktivitätsgewinnen.

Modelliere sowohl exogene Pfade als auch einen endogenen Kanal von KI-Forschungsproduktivität über Investitionen und neue Fähigkeiten zur weiteren Automatisierung. Untersuche Verzögerungen, abnehmende Erträge, Engpässe und Sättigung. Eine Verdopplung von Rechenleistung impliziert keine Verdopplung wirtschaftlicher Leistungsfähigkeit. Prüfe hypothetische Verdopplungszeiten von 36, 18, 9 und 6 Monaten nur für ein präzise definiertes, dafür geeignetes Leistungsmaß. Kennzeichne sie als Stresstests.

### 6.2 Mikrofundierung und Aggregation

Modelliere mindestens folgende Entscheidungen und Zustandsübergänge.

- Unternehmen wählen Arbeit, konventionelles Kapital, KI-Dienste und Investitionen unter Nachfrage-, Kosten- und Finanzierungsbedingungen. Vergleiche Substitute und Komplemente, variable Substitutionselastizitäten, Marktmacht, Preisdurchreichung, Firmeneintritt und -austritt.
- Beschäftigte wechseln zwischen Tätigkeiten, Erwerbslosigkeit, Weiterbildung und Nichterwerbstätigkeit. Unterscheide Entlassungen, ausbleibende Einstellungen, Stellenangebote, Matching, Suchdauer und Humankapitalverlust. Bilde Berufseinsteiger und regionale Mobilitätsgrenzen ab.
- Haushalte unterscheiden sich in Einkommen, Vermögen, Schulden, Alter, Qualifikation, Kapitalbesitz und Konsumneigung. Leite Konsum, Ersparnis und Liquiditätsrestriktionen konsistent her. Berücksichtige Haushaltszusammensetzung und äquivalenzgewichtete Einkommen.
- Der Staat erhebt Steuern und Beiträge, leistet Transfers, finanziert Renten und weitere Sozialleistungen. Modelliere Bemessungsgrenzen, Reaktionszeiten, Schuldenservice und Gegenfinanzierung. Prüfe Rechtsstand und Reformannahmen getrennt.
- Ergänze sektorale Vorleistungsverflechtungen, Außenhandel, ausländischen KI-Kapitalbesitz und Gewinnabflüsse. Trenne BIP, Nationaleinkommen und verfügbares Haushaltseinkommen. Prüfe einen Finanzkanal über Schuldendienst, Ausfälle, Sicherheiten und Kreditvergabe. Berücksichtige die geldpolitischen Rahmenbedingungen des Euroraums.

Lege je Modul Informationsmengen, Erwartungen, Zielfunktionen oder empirische Verhaltensregeln, Restriktionen, Anfangs- und Randbedingungen, Zeitfolge, Markt- und Bilanzabschluss fest. Zeige die Aggregation von Mikroentscheidungen zu Makrogrößen und deren Rückwirkung. Dokumentiere für agentenbasierte Modelle zusätzlich Aktivierungsreihenfolge, Netzwerke, Lernregeln und Zufallsprozesse nach einem anerkannten Beschreibungsstandard wie ODD. Prüfe alternative Reihenfolgen.

### 6.3 Herleitungen und Stabilität

Führe eine Symboltabelle mit Indizes, Domänen, Einheiten und Frequenz. Nummeriere Gleichungen. Leite zentrale Aussagen schrittweise her. Diskutiere Existenz und Eindeutigkeit, Mehrfachgleichgewichte, stationäre Zustände oder Wachstumspfade, komparative Statik und Übergangsdynamik, soweit mathematisch anwendbar. Unterscheide bewiesene Sätze, numerische Befunde und Vermutungen.

Nutze als Prüfgerüst für ein zeitdiskretes System

$$
x_{t+1}=F(x_t,v_t,\theta,p_t,\varepsilon_{t+1}).
$$

Definiere Zustände, Parameter, Politik und Schocks. Prüfe bei geeigneter differenzierbarer autonomer Dynamik um einen Fixpunkt die Eigenwerte von $D_xF$. Ein Spektralradius unter eins zeigt lokale asymptotische Stabilität. Behandle Grenzfälle, nichtautonome Pfade und nichtglatte Regeln gesondert. Nutze bei Bedarf Pfadstörungen, Rückkehrzeiten, Hysterese- und Bifurkationsanalysen. Trenne ökonomische Instabilität vom Versagen des numerischen Lösers.

Unterscheide drei Begriffe konsequent.

1. Mathematischer Stabilitätswechsel eines dynamischen Systems.
2. Statistisch nachweisbarer Strukturbruch oder nichtlinearer Zusammenhang.
3. Überschreitung einer gesellschaftlich gesetzten Belastungsgrenze.

Für den dritten Fall definiere vorab ein Ereignis $E$ aus Ausmaß und Mindestdauer einer Belastung, beispielsweise eines Rückgangs realer Medianeinkommen. Prüfe für festgelegte Pfadfamilien und eine begründete Risikotoleranz $q$ die Risikomenge

$$
\mathcal R(\theta,p)=\{v:\Pr(E\mid v,\theta,p)\ge q\}.
$$

Berichte die Wahrscheinlichkeit nur unter einer begründeten Schockverteilung. Bei reinen Szenariogittern berichte Anteile im Design. Fasse die Menge nur bei geeigneter Monotonie als kritische Geschwindigkeit zusammen. Berichte leere, getrennte oder unbestimmte Bereiche. Vergleiche glatte und Schwellenmodelle außerhalb der Schätzstichprobe. Zeige Unsicherheit der Lage und Sensitivität gegenüber der Ereignisdefinition. Erzwinge keinen Kipppunkt.

## 7. Kalibrierung, Verifikation und Validierung

1. Führe ein maschinenlesbares Parameterregister mit Symbol, Definition, Einheit, Zentralwert, Bereich, Verteilung, Abhängigkeiten, Herkunft, Fundstelle, Übertragbarkeit und Status als geschätzt, kalibriert, übernommen oder hypothetisch.
2. Zeige, welche Datenmomente welche Parameter identifizieren. Dokumentiere Zielfunktion, Gewichtungsmatrix, Optimierung, Startwerte, Konvergenz und alternative Parametersätze. Prüfe schwache Identifikation und äquivalente Modellanpassungen. Berichte bei bayesianischen Verfahren Priors, Diagnostik und posterior-prädiktive Prüfungen.
3. Implementiere Tests für volkswirtschaftliche Identitäten, Budget- und Bestandsflusskonsistenz, Erhaltung der Personenbestände, zulässige Wahrscheinlichkeiten, Einheiten, analytische Grenzfälle, unveränderte Politik und Nullschocks. Prüfe Grenzfälle ohne neue Automatisierung, mit kostenfreier Umschulung und bei starker Substitution.
4. Vergleiche mit einer naiven Prognose und einem einfacheren ökonomischen Benchmark. Reserviere historische Zeitfenster und ungenutzte Datenmomente. Berichte Vorhersagefehler, Intervallabdeckung und Verteilungsmaße. Historische Automatisierungswellen können Teilmechanismen prüfen. Leite daraus keine empirische Bestätigung bislang unbeobachteter AGI-Regime ab.
5. Prüfe Zeitschritt, Populationsgröße, Stichprobengewichte, Rundung, Toleranzen, Solver, Zufallszahlengenerator und Parallelisierung. Protokolliere alle Abbrüche nach Parameterregion. Untersuche, ob Ausschluss gescheiterter Läufe die Schlussfolgerungen verzerrt.
## 8. Experimente und Unsicherheit

Erstelle eine versionierte Experimentmatrix mit IDs, Hypothesen, Konfigurationen, Vergleichsgruppen, benötigter Präzision und Auswertungsregeln. Plane zuerst Pilotläufe für Laufzeit und Varianz. Halte Pilot- und Hauptläufe getrennt.

- Vergleiche einen Pfad ohne zusätzlichen KI-Fortschritt bei bestehender Adoption, eine Fortschreibung beobachteter Trends, graduelle Assistenz, schnelle autonome Wissensarbeit, zusätzliche Robotik und endogene Forschungsbeschleunigung. Ergänze einen Fall mit stark fallenden KI-Kosten bei stockender Diffusion sowie einen Fall mit hohem Produktivitätsgewinn und breiter Kapitalbeteiligung.
- Variiere Fähigkeiten und Einführung unabhängig. Teste Schocks, S-Kurven, anhaltenden Fortschritt, Stopps und Vorzieheffekte. Vergleiche identische Technologiepfade bei verschiedenen institutionellen Reaktionszeiten.
- Verwende gepaarte Zufallsfolgen für geeignete Gegenfakten und unabhängige Replikationen zur Fehlerabschätzung. Bestimme die Zahl der Läufe anhand vorab definierter Monte-Carlo-Fehler und Präzisionsziele, auch für seltene Krisen. Protokolliere Seeds, Zufallsströme und Stoppregeln.
- Trenne Mess-, Parameter-, Prozess-, Modell- und Szenariounsicherheit. Nutze globale Sensitivitätsanalysen, etwa Morris-Screening und geeignete Varianzzerlegung. Berücksichtige korrelierte Eingaben. Teste alternative Produktionsfunktionen, Erwartungen, Verteilungsregeln und Politikreaktionen. Weise Interaktionen und Mechanismen durch gezielte Abschaltungen aus.
- Berichte Niveaus, Veränderungen zur Referenz, kumulierte Effekte, Tiefpunkte, Zeit bis zur Erholung, Perzentile und Verlustverteilungen. Unterscheide Konfidenz-, Prognose-, Glaubwürdigkeits- und Simulationsintervalle. Vergib keine unbegründeten Eintrittswahrscheinlichkeiten für AGI oder konkrete Kalenderjahre.

## 9. Gesellschaftliche Folgen und Politik

Berichte neben Produktion und Produktivität mindestens Beschäftigungsquote, Erwerbsbeteiligung, Arbeitsstunden, Arbeitslosigkeitsdauer, offene Stellen, Einstiegsquoten, reale Löhne, Lohnquote, verfügbare Einkommen nach Dezilen, Armutsrisiko, Konsum, Vermögenskonzentration, Sozialbeiträge, Transferausgaben und Schuldenquote. Zeige absolute und relative Armutsmaße. Trenne Markt- und Nettoeinkommen. Prüfe Unterschiede nach Alter, Bildung, Region, Beruf, Geschlecht und Kapitalbesitz, soweit Stichprobengrößen dies erlauben.

Untersuche soziale Folgen über beobachtbare Indikatoren wie Langzeitarbeitslosigkeit, Wohnkostenbelastung, materielle Entbehrung und institutionelles Vertrauen. Verwende für politische Instabilität eigenständige Daten und eine begründete Identifikationsstrategie. Ohne diese Grundlage behandle entsprechende Mechanismen als offene Hypothesen. Vermeide mechanische Umrechnungen ökonomischer Verluste in politische Ereignisse.

Vergleiche bei identischen Schocks und transparenten Finanzierungssalden den institutionellen Status quo einschließlich automatischer Stabilisatoren mit folgenden Instrumenten einzeln und in begründeten Kombinationen.

1. Weiterbildung, Vermittlung, Lohnversicherung und gezielte Einkommenssicherung.
2. Arbeitszeitverkürzung und Kurzarbeit mit unterschiedlichen Lohnausgleichsregeln.
3. Grundeinkommen oder negative Einkommensteuer mit expliziter Gegenfinanzierung.
4. Besteuerung von Kapitalerträgen, ökonomischen Renten oder automatisierter Wertschöpfung unter alternativen Steuerbasen.
5. Gesellschaftlicher Kapitalfonds, öffentliche Beteiligungen und Bürgerdividende einschließlich Aufbauphase und Erwerbskosten.
6. Verzögerte Einführung, zeitweilige Begrenzung oder international koordinierte Pause als hypothetische Gegenfakten mit Durchsetzungskosten, Ausweichreaktionen und entgangenen Vorteilen.

Unterscheide kurzfristige Budgetneutralität und intertemporale Tragfähigkeit. Prüfe Finanzierungsinzidenz, administrative Verzögerungen, internationale Verlagerung, Verhaltensänderungen und Übergangsverlierer. Definiere Wohlfahrtsfunktion, Diskontierung und Verteilungsgewichte. Berichte Zielkonflikte, robuste Maßnahmen und maximalen Regret über plausible Szenarien. Trenne positive Ergebnisse und normative Werturteile.

## 10. Einsatz von Frontier-Modellen und Gegenprüfung

Dokumentiere die KI-Nutzung in research/ai_usage.md. Unterscheide Rechercheassistenz, Modellbildung, Programmierung, Textarbeit, Klassifikation, simulierte Akteure und Untersuchungsgegenstand. Halte Anbieter, tatsächlich bekannte Modellkennung, Datum, Einstellungen, Promptvorlagen, Eingabedatenstand und Prüfverfahren fest. Kennzeichne unbekannte Angaben.

Wenn Sprachmodelle Tätigkeiten bewerten, erstelle eine geschichtete, unabhängig manuell zu prüfende Referenzstichprobe. Vergleiche unterschiedliche Prompts, Modellversionen und eine einfache Baseline. Quantifiziere Übereinstimmung, systematische Fehler und deren Fortpflanzung in die Ergebnisse. Wenn unabhängige Bewertungen fehlen, weise dies aus. Modelliere menschliches Verhalten mit LLMs nur nach geeigneter externer Validierung. Sorge dafür, dass der Kernlauf mit archivierten, rechtmäßig teilbaren Eingaben ohne erneute kostenpflichtige Modellaufrufe möglich ist.

Erstelle vier getrennte interne Prüfberichte aus Sicht von Arbeitsmarktökonomik, Makroökonomik, Ökonometrie und wissenschaftlicher Softwareentwicklung. Suche aktiv nach dem stärksten Gegenargument, reproduziere zentrale Zahlen über einen zweiten Rechenweg und prüfe jede Hauptaussage gegen alternative Erklärungen. Führe ein Register mit Befund, Schweregrad, Korrektur, Commit und Restunsicherheit. Bezeichne simulierte Rollen nie als unabhängiges Peer-Review.

## 11. Manuskript und öffentliche Darstellung

Verfasse präzises wissenschaftliches Englisch. Verwende LaTeX und eine geprüfte BibTeX-Datenbank. Richte Gliederung und Länge nach dem Erkenntnisbeitrag aus. Liefere folgende Bestandteile.

- Titelblatt mit Version und Datum, Abstract mit quantitativen Hauptergebnissen und Unsicherheit, Keywords und geprüften JEL-Codes.
- Motivation, präzise Forschungsfrage, Beitrag relativ zu den engsten Vorarbeiten, institutioneller Kontext und deskriptive Fakten.
- Daten, Messung, Identifikationsstrategie, theoretisches Modell, Herleitungen, Schätzung und Kalibrierung, Validierung und Experimentdesign.
- Hauptresultate, Mechanismen, Heterogenität, Gegenfakten, gesellschaftliche Folgen, Politikvergleich, Robustheit, negative Befunde, Grenzen und externe Validität.
- Diskussion abweichender Literaturbefunde, Schlussfolgerungen, empirisch prüfbare Frühindikatoren und Bedingungen für eine Revision der Schlussfolgerungen.
- Literaturverzeichnis, mathematischer und technischer Anhang, Daten- und Codeverfügbarkeit, KI-Nutzung, Beiträge, Finanzierung, Interessenkonflikte und ethische Fragen. Markiere menschlich zu ergänzende Angaben.
- Deutsche Kurzfassung für Öffentlichkeit und Politik sowie englische Zusammenfassung für Fachleser. Erstelle eine statische Projektseite mit interaktivem Szenariovergleich auf Basis geprüfter Läufe. Zeige Annahmen, Datenstand und Unsicherheit direkt neben Ergebnissen. Kennzeichne Interpolationen.

Erzeuge Tabellen, Abbildungen und zentrale Zahlen im Text automatisch aus versionierten Resultaten. Jede Grafik nennt Grundgesamtheit, Zeitraum, Einheiten, Quelle, Referenz und Bedeutung der Unsicherheit. Verwende barrierearme Farben, Vektorgrafiken und maschinenlesbare Begleitdaten. Hinterlege eine Zuordnung von Aussage über Tabelle und Lauf-ID bis zu Code, Parametern und Daten. Prüfe PDF, Formeln, Querverweise, Zitate und Layout visuell.

## 12. Repository und Reproduzierbarkeit

Passe die folgende Struktur an bestehende Konventionen an. Erstelle Verzeichnisse mit tatsächlichem Inhalt.

    README.md, AGENTS.md, RESEARCH_BRIEF.md, STATUS.md, DECISIONS.md
    CHANGELOG.md, CITATION.cff, CONTRIBUTING.md, REPRODUCING.md
    research/       Protokoll, Literaturmatrix, Belegregister, KI-Nutzung
    paper/          LaTeX, Bibliografie, Anhänge, generierte Tabellen
    data/           Quellenmanifest, Beschaffung, Wörterbuch, Testdaten
    src/            Datenpipeline, Schätzung, Modelle, Analyse, CLI
    configs/        Parameter, Szenarien, Policy-Pakete, Seeds
    experiments/    Design, Startbefehle, Laufregister und Status
    results/        Kennzahlen, Verteilungen, Abbildungen, Prüfprotokolle
    tests/          Unit-, Integrations-, Regressions- und Replikationstests
    reviews/        Gegenprüfungen, offene Befunde und Antworten
    docs/           deutsche Kurzfassung, Methodik, Projektseite
    .github/workflows/  Tests, Paper-Build, Replikation, Release

Verwende bevorzugt Python mit gesperrten Abhängigkeiten, typisierten Schnittstellen und einem reproduzierbaren Container. Nutze etablierte numerische Bibliotheken. Begründe zusätzliche Frameworks durch konkrete Anforderungen und Benchmarks. Halte wissenschaftliche Logik aus interaktiven Notebooks heraus. Dokumentiere Betriebssystem, Architektur, numerische Bibliotheken, Threads, Hardware, Speicherbedarf, Laufzeiten und deterministische Toleranzen.

Implementiere und teste folgende Befehle oder dokumentierte Äquivalente.

    make setup       # reproduzierbare Umgebung
    make data        # Quellen abrufen und prüfen
    make test        # automatische Tests
    make smoke       # kleiner, klar gekennzeichneter Testlauf
    make estimate    # Schätzung und Kalibrierung
    make simulate    # vollständige Experimentmatrix mit Wiederaufnahme
    make analyze     # Auswertungen und Sensitivität
    make paper       # Manuskript als PDF
    make reproduce   # kompletter Replikationspfad ab sauberem Checkout
    make verify      # Prüfsummen, Identitäten, Belege und Referenzwerte

Trenne schnelle CI, vollständige Replikation und Wiederaufbau aus archivierten Ergebnissen. Nutze minimale Workflow-Berechtigungen. Teste die Replikation in einem frischen Checkout. Dokumentiere erforderliche Zugänge und erwartete Ergebnisse. Ein erfolgreicher Smoke-Test ersetzt keinen vollständigen Lauf.

## 13. GitHub als vollständiges Forschungsarchiv

- Versioniere alle Arbeitspakete in nachvollziehbaren Commits. Nutze Arbeitsbranches und Pull Requests gemäß Repository-Regeln. Vermeide Force-Push, Überschreiben fremder Arbeit und eigenmächtige Änderungen an Schutzregeln. Sichere nach jedem geprüften Meilenstein den Stand auf dem autorisierten Remote.
- Hinterlege **alle veröffentlichungsfähigen Ergebnisse auf GitHub**, einschließlich negativer, insignifikanter und widersprechender Ergebnisse, Sensitivitäten, Replikationen, Pilotläufe und Fehlerdiagnosen. Führe einen zentralen, maschinenlesbaren Index und eine lesbare Übersicht im README. Verlasse dich für die Archivierung nicht auf temporäre CI-Artefakte.
- Lege kleine Ergebnisse in Git ab, umfangreiche Ausgaben komprimiert und gegebenenfalls partitioniert als versionierte GitHub-Release-Assets. Prüfe tatsächliche Größenlimits vor den Produktionsläufen. Plane die Ausgabegranularität so, dass relevante Verteilungen und Laufresultate archiviert werden können. Wenn Grenzen eine vollständige Ablage verhindern, dokumentiere exakt die fehlenden Dateien und mögliche Lösungen. Behaupte keine vollständige Archivierung.
- Jeder Lauf erhält eine eindeutige ID, Code-Commit, Konfigurations- und Datenhashes, Seed, Umgebung, Befehl, Zeitstempel, Status, Diagnostik und SHA-256-Prüfsummen der Ausgaben. Verknüpfe Ergebnis-Commit und zugrunde liegenden Code-Commit ohne zirkuläre Hash-Abhängigkeit.
- Veröffentliche keine Zugangsdaten, personenbezogenen Mikrodaten, geschützten Volltexte oder lizenzwidrigen Rohdaten. Prüfe Ergebnisse auf Offenlegungsrisiken kleiner Gruppen. Ersetze gesperrte Daten durch Metadaten, Zugangsweg, Beschaffungsskripte und separat gekennzeichnete Testdaten. Dokumentiere Rechte für Code, Text und Daten getrennt. Lizenziere nur Material, für das die Rechte und Freigaben vorliegen.
- Veröffentliche im freigegebenen Ziel versionierte Forschungsstände mit PDF, Kurzfassung, Replikationsanleitung, Laufindex, Ergebnissen, Prüfsummen und bekannten Grenzen. Prüfe Remote-Commit, Links sowie den Download und die Integrität der Release-Dateien. Verweise aus README und CITATION.cff auf den korrekten Stand. Externe Einreichungen, DOI-Registrierung und Veröffentlichung außerhalb des freigegebenen Ziels benötigen einen eigenen Auftrag.

## 14. Reihenfolge und Abnahme

| Phase | Nachweis für den Abschluss |
|---|---|
| 0 · Bestandsaufnahme | Ziel, Rechte, Umgebung, Ressourcen und bestehende Arbeiten geprüft |
| 1 · Forschungsdesign | Literaturmatrix, Forschungslücke, Hypothesen, Datenzugang und versioniertes Protokoll |
| 2 · Referenzmodell | Herleitung, getestete Minimalimplementierung, Benchmark-Replikation und dokumentierte Abweichungen |
| 3 · Empirie | Nachvollziehbare Datenpipeline, Schätzungen, Parameterregister und Identifikationsgrenzen |
| 4 · Modellintegration | Makro- und Mikroergebnisse abgestimmt, Identitäten und Validierung geprüft |
| 5 · Hauptläufe | Vollständiges Laufregister, Präzisionsprüfung, Fehleranalyse, Robustheit und Politikvergleich |
| 6 · Publikationsentwurf | PDF, Anhänge, Kurzfassung, interaktive Darstellung und geschlossene Belegkette |
| 7 · Replikation und Archiv | Frischer Checkout, Gegenprüfungen, offene Mängel, Remote-Nachweis und geprüfte Release-Dateien |

Führe in STATUS.md jede Anforderung als offen, in Arbeit, bestanden, fehlgeschlagen oder blockiert mit konkretem Nachweis. Trenne fehlende Evidenz von Evidenz für einen Nulleffekt. Veröffentliche bei nicht bestandener Validierung einen transparenten Zwischenstand mit begrenzten Aussagen. Erfinde keine Resultate, um eine Phase abzuschließen.

**Beginne jetzt.** Prüfe zuerst Repository und Datenzugänge. Erstelle im ersten Arbeitsabschnitt den versionierten Forschungsauftrag, die erste verifizierte Literaturmatrix, den Protokollentwurf und einen durchgängig ausführbaren Referenzfall mit Test, maschinenlesbarem Ergebnis und daraus erzeugter Abbildung. Kennzeichne den Referenzfall ausdrücklich als Demonstration, bis er empirisch kalibriert ist. Setze anschließend die übrigen Phasen fort.

Berichte nach jeder Phase knapp, was tatsächlich berechnet, geprüft und auf GitHub hinterlegt wurde. Nenne Commit, Links und verbleibende Unsicherheit. Schließe mit einer Abnahmetabelle, den belastbaren Antworten auf die Forschungsfragen, den wichtigsten Gegenbefunden und einer Liste aller noch nicht erfüllten Anforderungen.
