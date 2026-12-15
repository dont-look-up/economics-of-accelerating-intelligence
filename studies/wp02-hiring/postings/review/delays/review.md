# WP02-P · Independent check of timing assumptions

15 December 2026 UTC. Internal computational review by a separate Codex agent, identified as GPT-6 in the session. No independent external data or human peer review. The commission concerned the mathematical claims in P2, P3 and P4. The input was the study's monthly aggregation of [Indeed Hiring Lab's posting indices](https://github.com/hiring-lab/job_postings_tracker/tree/783e77fd9dde68e3144043dbc051fd327e05fe4c), as documented in the [study](../../README.md). Source data are attributed there under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This review reconstructs levels, ratios, bounds, assignments and sensitivity cases. It does not independently re-extract raw listings.

**Verdict.** The numerical results survived independent reconstruction. The sign of the advertising comparison is observable. Its extension to a proxy for hiring depends on what different cohorts and occupations may do near the dates used for measurement. The principal concern is how strongly the scenario synchronizes changes across occupations, countries and window boundaries.

## What replicated

|Question|Independent result|
|---|---|
|P2. How far apart must two time-invariant lag laws be to erase the January–March to July–September 2022 change?|With 0–3 month lags, the minimum maximum within-market total variation is in **[0.676667571, 0.676667691]**. At the threshold, four countries put software at lag 3 and move a share of installation to lag 0. Australia moves installation later than software. France moves it earlier.|
|P2. Does the main comparison cross at unrestricted separation?|The largest log change with 0–3 month lags is −0.308896. A change in relative effective advertising intensity of at least this absolute size would still be required to admit no change in the proxy if that were the only additional slack.|
|P3. How much cohort-specific flexibility permits equality using window totals?|For July–September 2022 to July–September 2026 with 0–3 months and equal index months, **[0.07725334, 0.07725382]**. Weighting by calendar days gives [0.07756137, 0.07756186]. Omitting one market gives thresholds ranging from 0.07355 to 0.08209. At 24 months and lag 3, omitting Germany admits equality near 0.98902. All six together preclude it.|
|P4A. Does retaining the original average of monthly logs erase the result?|The main threshold is **[0.0769929885, 0.0769931078]**. This lies about 0.026 percentage point below P3. The pre-period already permits zero at q = 0.|
|P4B. Can flexible timing common to both occupations erase the main change?|No, under the stated assumptions. The [all-q certificate](common.csv) allows different stationary laws and even a different flexible share in each market. Across both weight conventions and all main designs with L in {3, 6}, the least negative outer bound is −0.126851 log points, or about −11.91%. The largest bound after dropping any one country is −0.117672, or −11.10%. Both concern six-month windows and L = 6, day weighted. The latter omits Germany.|

[The comparison](compare.py) checks 5,067 target rows in 17 numeric files, including 264 P2 certificates, 420 P3 thresholds and omissions, 192 P4A allocations, 1,320 P4B sector-specific and tied policy records and 132 continuous-share solutions. The original 13 tests in test_assignment and test_bridge also passed. No conflict at the declared precision. Numerical agreement cannot validate the lag support, conservation assumption, counterfactual or choice of comparison dates.

## New challenge · How different must the flexible laws be?

Hold the allowance q fixed. Within each origin month and country, cap total variation between the two occupations' **flexible components** at δ. The stationary components remain free by occupation. This retains P3's sums and eligible cohorts. δ = 0 recovers P4B with separate stationary laws. δ = 1 recovers P3. The separate [volume test](../../floor-design.md) places its restriction on the **entire** lag distributions. Its thresholds answer a different question.

|Months ending in September 2022 and 2026|q = 10%|q = 25%|q = 50%|q = 100%|
|---|---:|---:|---:|---:|
|3|75.34%|25.10%|8.36%|Any positive δ|
|6|Infeasible|71.48%|31.53%|11.51%|
|12|Infeasible|Infeasible|83.44%|38.89%|
|24|Infeasible|Infeasible|Infeasible|Infeasible|

Entries are minimum δ for feasibility of equality, equal months, maximum lag 3. At q = 0.077254, only slightly above the unrestricted quarterly threshold, δ must exceed **0.999992**. Thus the first unrestricted crossing permits almost completely opposed flexible decisions. At q = 0.10, a flexible TV limit of 0.50 still precludes equality. At q = 1 a very small departure from common routing can matter if both windows capture almost nothing. [The proof](proofs.md) shows why and gives two explicit positive-mass examples.

Calling q the share of jobs that moved would misdescribe the calculation. For one occupation and market, given realized delay vectors \(p_t\) on a fixed set of cohorts, the smallest decomposable flexible share is \(1-\sum_d \min_t p_t(d)\). A stationary component cannot exceed those coordinatewise minima. Normalizing their common mass and assigning the nonnegative residuals to the flexible part attains equality, with endpoint cases by convention. This identifies a concrete measurement target. It would require linked posting cohorts, filled and canceled vacancies and actual start dates across several periods. Cohort overlap is unobserved in the aggregate index.

## Advice for the response record

1. Pair the 7.73% figure with the q = 10%, δ = 75.34% result and the 12-month test. State the score, window, supported delays and alignment of the sectors whenever citing a boundary.
2. Distinguish conservation of an index from conservation of unique vacancy counts. The underlying seven-day averages overlap, the series are seasonally adjusted and one advertisement can yield zero or several hires. A common q caps flexibility within each origin. It does not require changes to occur at the same time in the two sectors.
3. Report the open endpoint explicitly. With q = 1 and no compulsory origin mass, ratios may be dominated by tiny retained shares. A lower bound on retained volume and a restriction on the full laws address a different threat than a cap inside only the flexible share.
4. Keep the pre-event sign reversal as a falsification of unwarranted certainty about hiring. The constructs contain no information on first jobs, worker identity or treatment status. No sampling or causal claim follows from solving them accurately.
