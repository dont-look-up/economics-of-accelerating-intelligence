# WP05 / WP04 · T2 — Imported services and income incidence

Exploratory research extension. See [design](design.md), [English manuscript](note.tex) and [source and rights ledger](sources.md). From this directory use Python 3.14, the standard library and optionally TeX Live.

    python3 -B reproduce.py
    python3 -B test_model.py
    shasum -a 256 -c SHA256SUMS
    pdflatex -halt-on-error note.tex

The first command verifies both CSV outputs, adding --write regenerates them. No network, random seed or original source PDFs required. Human re-extraction of source values remains open. AI-assisted research draft. No human peer review.

The 16 cells of scenario.csv are conditional examples. k is autonomous orders, u is the fraction of the new foreign charge offset by displaced foreign content. Amounts are in units per 100 initial national export units. Only embedded_foreign_pct is in percent. break_k, break_u and break_r are raw zero-change thresholds even outside feasible ranges. b20 means 20% of domestic factor receipts flow abroad. min_delta and max_delta vary D and F by ±0.05, independently. incidence.csv uses fractions and thousands of jobs. Reported digits support checks only.

## Deutsch

Bei indischen Computer- und Informationsdiensten entfielen 2022 laut OECD 16,6 Prozentpunkte der gesamten nationalen Bruttoexporte auf inländische und 1,5 auf ausländische Wertschöpfung. Auf die Branche bezogen beträgt der Auslandsanteil damit rund 8,29 Prozent. Er misst weder KI-Ausgaben noch ausländischen Aktienbesitz.

Im Rechenbeispiel sinkt der Preis um zehn Prozent. Bei einer Nachfrageelastizität von 1,5 wächst die Absatzmenge um rund 17 Prozent. Eine neue ausländische KI-Dienstleistung kostet annahmegemäß fünf Prozent des ursprünglichen Stückerlöses. Für einen Zuwachs an inländischer Wertschöpfung muss sie im indischen Beispiel mindestens rund 32 Prozent ihrer Kosten an bisherigen ausländischen Vorleistungen ersetzen. Für die professionelle und wissenschaftliche Dienstleistungsbranche Israels liegt die Grenze bei rund 39 Prozent. Schon drei Prozent zusätzliche autonome Nachfrage reichen in allen vier Fällen auch ohne Substitution. Bei einem autonomen Auftragsverlust von 20 Prozent scheitert selbst der vollständige Ausgleich der neuen Auslandsrechnung. Das sind Bedingungen unter gewählten Annahmen, keine gemessenen KI-Effekte.

Eine getrennte Steuerstatistik aus Israel zeigt, warum die Verteilung der Verluste wichtig ist. 2020 entfielen in der untersuchten Hightech-Firmengruppe auf ausländische Arbeitgeber rund 27 Prozent der Stellen und rechnerisch rund 38 Prozent der Lohnsteuer. Die Folgen eines hypothetischen Stellenverlusts hängen somit auch davon ab, wo er eintritt. Die Daten erlauben keine direkte Zuordnung zu den OECD-Branchen oder zu einzelnen Haushalten.
