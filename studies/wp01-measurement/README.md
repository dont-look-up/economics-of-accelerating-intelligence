# WP01 · Can more workers use AI while fewer hours receive assistance?

[English research note](paper.tex) · [Selected inputs](selected.csv) · [Computed contrasts](changes.csv) · [Verification](check.py)

**Exploratory US measurement note, version 0.1.** Only one country is covered. International measurement, worker-level inference and task validation remain open. No preregistration or human peer review. Codex selected the observations, derived the accounting, implemented the checks and drafted the note.

## Kurzfassung

Von 2025 Q3 bis 2026 Q3 stieg unter den befragten US-Erwerbstätigen im Alter von 18 bis 64 Jahren der geschätzte Anteil mit beruflicher Nutzung generativer KI in der Vorwoche von 32,01 auf 34,84 Prozent. Der veröffentlichte Mittelwert aus Unter- und Obergrenze des unterstützten Arbeitszeitanteils fiel zugleich von 5,73 auf 5,31 Prozent. Die selbst geschätzte Zeitersparnis stieg von 1,76 auf 2,08 Prozent der Arbeitsstunden.

Diese Angaben messen unterschiedliche Vorgänge. Ein kurzer KI-Einsatz kann viel Arbeit sparen. Langer Einsatz kann auch auf aufwendige Korrekturen zurückgehen. Über den längeren Zeitraum seit Ende 2024 stiegen alle drei Indikatoren. Die beobachteten Unterschiede sind deskriptiv. Uns fehlen für eine Signifikanzprüfung die Stichprobenfehler und die Kovarianzen zwischen den Erhebungswellen.

Eine Hilfestellung und eine vollständig automatisierte Teilaufgabe können dieselbe Zeitersparnis bewirken. Selbst unter strengen Annahmen lässt sich aus den Angaben kein eindeutiges Vorzeichen für die Veränderung des autonom erledigten Anteils ableiten. Ausgeschiedene Beschäftigte fehlen in der Grundgesamtheit. Die Umfrage erlaubt keine Hochrechnung auf weltweit weggefallene Stellen.

## Verification and acquisition

Inside this directory run `python3 check.py` (tested Python 3.14.1, standard library). Compile with `pdflatex paper.tex`. The tests verify a hash-pinned extract and regenerate the contrast table. The deliberately separate `--write` option replaces that table and its hashes after a reviewed input change. The manuscript tables were manually compared to computed output. No random draws.

Source for all four selected quarterly dates: Alexander Bick, Adam Blandin and David J. Deming, Real-Time Population Survey, Generative Artificial Intelligence Adoption Tracker, via FRED, Federal Reserve Bank of St. Louis. See [The Rapid Adoption of Generative AI](https://doi.org/10.1287/mnsc.2025.02523), Management Science (2026), as referenced in tracker metadata. Use the tracker vintage for these estimates rather than figures from a different paper version.

|CSV column|Original table and series identifier|Unit and construction|
|---|---|---|
|users_pct|[RPSGENAIUSAGESHARELWWORK](https://fred.stlouisfed.org/data/RPSGENAIUSAGESHARELWWORK)|Percent of employed adults 18–64 using generative AI for work last week|
|assisted_mid_pct|[RPSGENAIASSISTWRKHRSALL](https://fred.stlouisfed.org/data/RPSGENAIASSISTWRKHRSALL)|Percent of work hours, midpoint based on day and time brackets|
|savings_pct|[RPSGENAITSALL](https://fred.stlouisfed.org/data/RPSGENAITSALL)|Percent of work hours, self-reported counterfactual additional hours|

Read the DATE and VALUE rows of each linked table for the four quarter-start labels in selected.csv. Accessed 2026-12-14, all last updated 2026-10-20, quarterly, US, not seasonally adjusted. The linked live pages may change. The selected numeric observations were extracted from the source tables, without imputation. SHA256SUMS covers the local extract, code and result, not the upstream pages. Rights retained by the source providers. No redistribution rights over full series or microdata are asserted.

**Challenge to the interpretation.** Rapid adoption can coincide with a larger volume of actual assisted work even when its published midpoint falls. The bracket endpoints are unavailable in the selected tables. The paper tests co-movement of the reported indicators only. Independent replication from microdata with survey weights and redesigned questions on human intervention would strengthen the exercise.
