# RD-01 · Precision audit of two published calculations

Exploratory reconstruction from public summary statistics, 14 December 2026. A separate Codex agent derived the arithmetic from the sources. This is neither external validation nor a microdata replication. Input literals live in [audit.py](audit.py). The IDs refer to the [evidence ledger](../evidence/evidence_matrix.csv).

Run from this directory using standard Python 3, with no network or private files.

    python3 test_audit.py
    python3 audit.py | diff -u checks.json -

Outputs in [checks.json](checks.json) use percentage units except for counts, implied baselines and level intervals. Precision of output is for comparison only. The rule is agreement within half a last printed digit under nearest rounding. We use closed intervals for conservative outer bounds and preserve trailing zeros. This rule is editorial, not an inferential test. We knew the printed results before designing these checks.

## E03 · Rounding before aggregation

[Acemoglu, May 2024 manuscript](https://shapingwork.mit.edu/wp-content/uploads/2024/05/Acemoglu_Macroeconomics-of-AI_May-2024.pdf), PDF pages counted from the cover. Page 27 combines 0.23 and 0.200 into an exposed weight of 0.046. Page 30 converts 0.27 labor savings through a 0.535 labor share. Page 31 uses 0.144 for overall savings in the first-pass calculation and 0.193 for an alternative. Pages 33 and 35 introduce hard tasks and a wage-weighted easy fraction of 0.726.

|Ten-year TFP gain|Displayed target|Reconstruction|Comparison|
|---|---:|---:|---|
|Baseline with displayed savings|0.66%|0.6624%|agrees|
|Baseline retaining 0.27 × 0.535|0.66%|0.66447%|agrees|
|Higher savings variant|0.89%|0.8878%|agrees|
|Mixed using displayed equation|0.53%|0.5233%|rounds to 0.52%|
|Mixed retaining upstream products|0.53%|0.5296072%|agrees|

The last two rows isolate intermediate rounding. Page 35 gives 100 × [0.033 × 0.144 + (0.046 − 0.033) × 0.037]. Reconstructing from the preceding parameters gives 100 × 0.046 × 0.535 × [0.726 × 0.27 + 0.274 × 0.07]. Both use the same conceptual calculation. For easy weight a, total weight b and savings c > d, the formula a(c−d)+bd increases in all four inputs for 0<a<b. Evaluating the lower and upper rounding corners thus gives an outer range of 0.513825% to 0.532825%. Some combinations may be infeasible because upstream quantities are shared. There is no need to posit a substantive error. This check does not validate the wage weighting, the classification of tasks or the economic interpretation of savings.

## E08 · Different denominators can look identical when printed

[Brynjolfsson, Li and Raymond, QJE 2025](https://doi.org/10.1093/qje/qjae044), Table II and adjacent paragraphs. Column 1 supplies 0.469 resolutions per hour (SE 0.0325), 13,192 observations, a stated pre-treatment baseline of 1.97 and 23.9% gain. Column 3 supplies 0.301 (SE 0.0329), 12,295 observations and 15.2%. The text gives the 1.97 denominator in connection with column 1. Reusing it for column 3 is our diagnostic assumption.

Taking 1.97 literally gives 23.807% and 15.279%. Using the respective dependent-variable means 2.123 and 2.176 instead gives 22.091% and 13.833%. These means do not target the stated pre-treatment denominator.

For positive coefficient B and reported percentage G, a compatible denominator lies in [100 B_low / G_high, 100 B_high / G_low]. Applying the stated rounding rule to both inputs yields:

|Column|Compatible baseline in resolutions per hour|Approximate 95% normal interval for the level coefficient|
|---|---:|---:|
|1|1.95616–1.96855|0.40530–0.53270|
|3|1.97049–1.99010|0.23652–0.36548|

Each baseline interval intersects [1.965, 1.975], yet the two do not intersect each other. A single exact baseline cannot reproduce both percentage statements under this convention. Different analysis samples could support different baselines, or the authors could have used another approximation. Without the underlying sample means and calculation code this remains unresolved. The normal intervals use B ± 1.96 SE. They do not address identification bias or denominator uncertainty. A test of the difference between specifications would require their covariance.

**Version control.** The [November 2023 NBER revision](https://www.nber.org/papers/w31161) reports 5,179 agents and 14% in its abstract. The journal abstract reports 5,172 and 15%. These are editions of one study. Counts of agents differ from regression observations. The change across abstracts does not identify a treatment trend. E03 used the earlier literature, so substituting a later estimate would constitute a new sensitivity experiment. A throughput increase g at fixed output translates into a time saving g/(1+g), not g. For example, 15.2% higher throughput corresponds to roughly 13.2% less time per unit under that restriction alone.
