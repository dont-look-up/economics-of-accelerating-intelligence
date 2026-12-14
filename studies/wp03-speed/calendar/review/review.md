# WP03-C · Blind backward-recursion audit

Exploratory internal AI check on 14 December 2026. Only design.md and data/{flows,manifest}.csv were consulted. No reference results or model code were inspected. No independent audit of raw CPS records or source revisions. Reproduce with `python3 review.py /path/to/calendar/data`. SHA-256 of flows.csv is 4c62726f9d2b7f00060176e8d7dae3206a16d196fbc2ac8c3da4d050b12830b2.

## Independent calculation

Normalize each origin over the three destinations using the named columns. Let V(t,h) be the remaining expected number of status observations outside employment from month t for h observations, including the current one. In U or N set V(t,1)=1 and iterate backward using V(t,h)=1+P(t+1)V(t+1,h−1). Set V(E)=0 at every step for first employment. For direct U exit also set V(N)=0. For the unrestricted calculation let E continue with instantaneous reward zero and subtract V(E) from V(U) on entry. Sixty observations imply 59 transitions. Each schedule is the average of these values over the entry months. This differs from a forward cohort stock simulation.

The 369 calendar observations support 251 starts, January 1995 through November 2015. The final entrant is October 2020 and its last observation September 2025. All 251 comparisons start before the public ChatGPT launch. Missing October and November 2025 were preserved outside the sample. In every state treatment, the slow expectation equals the average of five 12-month block means. Under pooled constant transitions the midpoint gap vanishes to numerical precision. This is a linear accounting restriction. It neither constrains the one selected block to zero nor extends to calendar maxima.

|Fast minus slow, months per entrant|Minimum|Median|Maximum|Positive starts|
|---|---:|---:|---:|---:|
|First employment|−0.624620|−0.064464|0.708358|106|
|First exit from unemployment|−0.203840|−0.012201|0.322136|111|
|Unrestricted incremental nonemployment|−0.348647|−0.009040|0.343228|123|

The primary minimum occurs for October 2004 and the maximum for December 2006. Scoring withdrawal as a match reverses the sign in 25 starts. For April 1999 the first-employment gap is −0.07646 versus +0.04844 on direct exit. Mean fast levels across calendar starts are 10.341 and 2.151 months respectively. The difference includes both time in N and subsequent U before a job. Do not equate it with N alone. Continuing all transitions and differencing against E changes the primary sign in 23 starts. See comparison.csv.

## Aggregate transition forecast

Training ended December 2017. Across 93 months from January 2018 to September 2025, the three-month pooled predictor has the smallest U-to-E MAE at 1.736 percentage points (RMSE 2.580, matrix MAE 0.927). Lag one yields 1.779, twelve months 2.052, fixed training shares 3.718. This ordering is not stable. The twelve-month rule leads in 2018–19 at 0.857, lag one leads in 2020–21 at 2.938 and three months lead since 2022 at 1.403. See forecast.csv for all 16 cells. The tiny average edge of the three-month forecast over lag one is descriptive. These errors test aggregate transitions, not re-employment after displacement.

## Principal threats

* The highest-risk assumption is the pooled N row. Someone recently displaced and leaving search inherits transition behavior of all nonparticipants, including groups structurally distant from work. A duration- and reason-specific N kernel could change both magnitude and sign. Validate against longitudinal job-loss cohorts with job quality and reentry histories. A scalar multiplier cannot capture such sorting.
* Conditional flows exclude transitions outside the population universe. Composing adjusted marginal ratios over 59 transitions does not follow the same people. Status misclassification, rotation and matching losses can generate apparent spells or exits. Re-entry between interviews is invisible. The estimand counts observed statuses in a synthetic chain.
* Age censoring is identical, calendar exposure differs by design. Starts overlap substantially, endpoints are selected by sample availability and the midpoint is only one possible alignment. No frequency or probability of AI-related damage is identified. Each simulated release is too small to alter labor demand or congestion. The 60-month restriction leaves later outcomes unidentified.
* Forecast windows use final-vintage series and retrospective shocks. Release lags, revisions and later seasonal information make these scores unsuitable as real-time validation. No equal accuracy across occupations, countries or demographic groups follows from aggregate performance.
