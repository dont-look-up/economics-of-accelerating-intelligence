# WP01-G · When does the international adoption gap widen?

**Internal design freeze · 14 December 2026 · first international extension.**

## Scope and prior information

The 2026 Q2 Microsoft AI Diffusion report describes a widening divide. We know the headline, leading economies and the published list of countries before choosing this design. We have inspected the file structure, dates, some individual values and aggregate metadata. This is a prospective specification for a descriptive reanalysis of an existing release. No external preregistration, causal assignment or independent surprise is claimed.

Use Microsoft's AI User Share, a vendor-constructed proxy for use of a generative product among people aged 15–64 in 147 economies. This mixes work and non-work. It does not measure employer adoption, paid hours, job destruction or welfare. Most relevant biases include device coverage, corrections for internet penetration and unobserved products. Assess what follows from the reported estimates before drawing conclusions about behavior.

## Primary contrast

Fix a reference year of 2024 for economic size and population. Use World Development Indicators NY.GDP.MKTP.CD divided by SP.POP.TOTL, current exchange-rate USD per resident. No purchasing-power interpretation. Draw the lowest and highest country quarters by this predetermined income proxy in the complete matched frame. Take floor(N/4) in each tail and break ties lexicographically by ISO3. No official income categories implied.

Primary endpoint is the change in the absolute high-minus-low gap in percentage points from 2026 Q1 to Q2. Both columns come from the same publication and use quarter labels. Earlier half-years are separate horizons and not assumed to be equally long. Primary weights are equal across economies. Secondary endpoint is the change in the log ratio of group means. On the percentage scale, simultaneous absolute widening and relative catch-up are possible. Show the inequalities for this to occur. Always report endpoints, gaps in levels and relative terms, and the number of included and excluded economies. Never substitute zero for missing data.

## Robustness, validation and failure

* Repeat with fixed 2024 population weights and, if available, 15–64 projections and employment weights. Weights change the estimand. Employment weighting does not turn the underlying data into use by employees. Keep income bins fixed as weights change, document lost observations, and report a strict common sample.
* Compare extreme thirds, median halves, leave-one-economy-out values with bins fixed, and 2025 H1 and H2 baselines. Show deletion of the largest demographic economies. Recompute the unweighted primary contrast using the four largest economic or demographic powers omitted together (US, China, India and Germany). Report coverage relative to aligned world totals including population, GDP and, where possible, employment. Preserve unmatched rows and explain all mappings.
* Bound error by allowing independent perturbations of each displayed rate by 0.05, 0.25, 0.5 and 1 percentage point, respecting [0,100]. Distinguish rounding from hypothetical systematic measurement biases. Calculate the smallest common bound permitting the sign to flip. Test robustness to time-invariant additive offsets and to limited changes in measurement bias. Use exact algebra or endpoint enumeration. No model-based confidence intervals absent appropriate survey design or vendor covariance. The set of economies is not a random sample.
* Audit at least one reported aggregate or published change and evaluate how strongly inference depends on normalizations, coverage and definitions. Distinguish conventional inequality measures from any official regional grouping. Examine revisions to earlier estimates if available from an archived release.
* Check key uniqueness, support, duplicate aggregates, raw-file integrity, coverage denominators, exclusion reasons and table reproduction. Withhold an endpoint rather than silently mixing periods or non-comparable data. Reject interpretation of a one-quarter gap as evidence of long-run convergence or employment loss.
