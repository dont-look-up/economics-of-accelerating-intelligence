# WP02 · Can employment growth reveal a hiring freeze?

**Evidence note DE-01 · 14 December 2026 · exploratory research draft**  
Germany, establishment observations from 2015–2019. This note audits published coefficients. The international study of first jobs remains open.

## Why this evidence matters

An establishment with stable staffing may have kept recruiting while losing workers, or retained its workforce while cutting hiring. A small coefficient on employment growth cannot distinguish the two. We ask two narrower questions. How much does the association between AI-related vacancy posting and employment growth move across specifications? Can the published estimates establish different associations by qualification without assuming an unknown covariance?

### Data and scope

[Peede and Stops, IAB Discussion Paper 15/2024](https://doku.iab.de/discussionpapers/2024/dp1524.pdf#page=37) link German Federal Employment Agency job ads to administrative employment records. Their Table 10 relates the **2015 share of AI-related vacancies** to subsequent establishment employment growth between 2015 and 2019. The exposure measures advertised skills demand. Neither technology deployment nor task completion was observed by this measure. The period precedes the contemporary generative AI rollout. The advertised positions include only those with full agency support, observed in October 15 cross sections. The authors exclude temporary work agencies and the highest 5% of growth rates. Trimming on growth restricts external validity, especially if AI use is related to rapid expansion.

We retain all nine specifications for all four outcomes. Column 1 is bivariate. Column 2 adds establishment size and the average AI vacancy share over 2016–2019. Columns 3–8 add, separately, vacancy count, AKM effects, establishment age, sector, state or occupational shares to column 2. Column 9 combines these controls. The 2016–2019 control occurs during the outcome window. If initial AI demand predicts later AI investment, adjustment may block part of that pathway. If later investment responds to a demand shock that also affects growth, adjustment can create selection bias. The AKM measure also spans 2010–2017. Thus column 9 answers a different conditional question from column 1. Its controls do not establish causal identification.

## DE01-A · Results across specifications

Units are percentage points of employment growth per percentage point of 2015 AI vacancy share, following p. 31 and the qualification extension on pp. 36–37. Ranges cover estimates from nine specifications. Intervals use the published robust standard errors, rounded inputs and a normal approximation. They describe estimation uncertainty within a model, excluding unmeasured confounding.

|Outcome|N|Column 1|Range over 1–9|Column 9|Pointwise 95% interval, column 9|
|---|---:|---:|---:|---:|---:|
|Overall|33,771|0.055|−0.030 to 0.055|−0.030|[−0.118, 0.058]|
|Unskilled|34,210|−0.043|−0.101 to −0.043|−0.101|[−0.299, 0.097]|
|Qualified|33,918|0.036|−0.049 to 0.036|−0.049|[−0.137, 0.039]|
|Highly qualified|33,611|0.203|0.037 to 0.203|0.037|[−0.079, 0.153]|

The signs for the highest and lowest qualification groups persist across the nine specifications. Yet each interval in column 9 includes zero. For highly qualified workers most of the change between columns 1 and 9 appears on adding size and later AI demand together (0.203 to 0.074, a drop of 0.129 out of the 0.166 total change to column 9). These published columns cannot separate the two controls’ contributions. The different sample counts also prevent reconstructing the aggregate slope as an employment-weighted average of these rows.

[All 36 intervals](results/intervals.csv) include a sensitivity check using the critical value Φ⁻¹(1−0.05/72) for simultaneous Bonferroni coverage across this table. Only the highly qualified column 1 estimate excludes zero after this adjustment. The same cell also excludes zero under a 1.96 cutoff. The specifications reuse observations, so a count of positive signs is not a sample of independent replications. The family was selected after reading the paper. These calculations are exploratory and provide no adjustment for searching across publications.

## DE01-B · What the missing covariance changes

For coefficients b₁ and b₂ with reported standard errors s₁ and s₂, uncertainty about their difference depends on the correlation ρ of the estimators. By Cauchy–Schwarz,

    Var(b₁ − b₂) = s₁² + s₂² − 2ρs₁s₂
    |s₁ − s₂| ≤ SE(b₁ − b₂) ≤ s₁ + s₂.

These are pairwise bounds under an unknown positive semidefinite covariance matrix. Different pairs need not attain their extremes jointly. For a two-sided pointwise normal test, zero is excluded if ρ exceeds (s₁² + s₂² − ((b₁−b₂)/1.959964)²)/(2s₁s₂), subject to rounding. These are diagnostics, with no causal interpretation.

* **Highly qualified minus unskilled, column 9.** The estimated gap is 0.138. Its possible standard errors span 0.042 to 0.160. The widest 95% interval is [−0.176, 0.452]. Exclusion of zero requires ρ above approximately 0.732. Inferring a qualification gradient from the two signs alone would overstate what the table supports.
* **Highly qualified, column 9 minus column 1.** The change is −0.166. Setting ρ to zero would exclude zero at 5%, but the widest interval is [−0.389, 0.057]. The cutoff for ρ is −0.103. Two different significance labels alone cannot establish that the estimates differ.
* **Job complexity versus worker qualification.** Table 8 column 9 gives 0.132 (SE 0.072) for highly complex jobs. Table 10 gives 0.037 (SE 0.059) for highly qualified employees. The difference of 0.095 has a widest interval [−0.162, 0.352]. This comparison changes the outcome definition and estimation sample. It cannot isolate a classification effect.

See [all six contrasts](results/contrasts.csv). Resolving the uncertainty requires joint influence functions or a joint bootstrap across linked establishments including the trimming step. Rounded marginal standard errors alone cannot supply the covariance.

## DE01-C · A stock-flow identification limit

For total employment, define B as first-job hires, H as other external hires and S as separations in an interval. Abstract from boundary changes. Then ΔE = B + H − S. Given any feasible solution, increasing B and S by the same feasible amount leaves ΔE unchanged. Holding S fixed and reallocating hires between B and H also preserves ΔE. Thus even a precisely known change in employment need not identify the direction of a first-job hiring change. Within qualification groups one must also account for internal transitions.

If S is observed, gross hires equal ΔE + S and the logically feasible range of B is [0, ΔE + S] in the absence of other restrictions. Given a defensible ceiling Hmax on experienced hires, the lower bound rises to max(0, ΔE + S − Hmax). These accounting bounds apply to levels within matched establishment boundaries. Published regression slopes on growth cannot be substituted into them.

### Implications for the next design

Link establishment hiring flows, separations and vacancy duration to worker histories and independently dated deployment. Distinguish the first recorded job from a first-ever job, test alternate lookback windows and handle immigration, apprenticeship and left truncation explicitly. Estimate an entry probability among a defined risk set of recent graduates alongside hires per baseline employee. The latter can fall mechanically with cohort size. A relative novice decline after rollout requires testing against pre-trends, experienced hires, local demand, interest rates and offshore substitution. Track workers across employers because a drop at one firm may reflect hiring elsewhere. If linked histories cannot be obtained, report the observed flow bounds and leave first-job effects unidentified. No German coefficient here enters a global calibration.

## Reproduction and limits

Run from this directory with Python 3.14 and the standard library.

```sh
python3 analyze.py
python3 -m unittest -v
shasum -a 256 -c SHA256SUMS
```

[Source record and extraction](data/README.md) · [Inputs](data/coefficients.csv) · [Code](analyze.py) · [Tests](test_analysis.py)

The code recalculates intervals and bounds from fixed published cells. It does not re-estimate the underlying regressions. Codex extracted the cells, checked the printed table, wrote the analysis and tests. Independent human verification, microdata replication and journal-version reconciliation remain open.

## Deutsche Kurzfassung

Welche Betriebe stellten weniger Berufseinsteiger ein? Aus der untersuchten Tabelle lässt sich das selbst bei exakt bekanntem Beschäftigungswachstum nicht ableiten. Sinkende Einstellungen und geringere Abgänge können einander ausgleichen. Auch bei gleich vielen Einstellungen können erfahrene Beschäftigte Berufseinsteiger ersetzen.

Für deutsche Betriebe im Zeitraum 2015–2019 weisen die Schätzwerte bei Hochqualifizierten und Ungelernten in allen neun Varianten in entgegengesetzte Richtungen. Ob sich die beiden Zusammenhänge statistisch unterscheiden, hängt von einer unveröffentlichten Kovarianz ab. Die Studie misst den Anteil der Stellenanzeigen mit KI-Bezug. Für die spätere Untersuchung des Berufseinstiegs brauchen wir zusätzlich Erwerbsverläufe, tatsächliche Einstellungen und den Zeitpunkt, zu dem Betriebe KI eingeführt haben.
