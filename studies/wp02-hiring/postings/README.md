# WP02-P · The timing of the software advertising correction

[Paper (PDF)](paper.pdf) · [TeX](paper.tex) · [Section and source map](records.md) · [Deutsch](DE.md)

**Research draft 0.2 · 15 December 2026.** Relative demand as expressed in the advertising on one platform was already falling before the public ChatGPT launch. The direction of a comparison ending in 2026 depends on the baseline. The actual first-job rate cannot be recovered from these observations. [Deutsch](DE.md) · [original design](design.md) · [clarifications](timing-amendment.md) · [independent calculation](review/review.md) · [response](review/response.md).

The new-postings Software Development index relative to Installation & Maintenance fell in Australia, Canada, France, Germany, the UK and the US from 2022 Q1 to Q3, before the launch. The equal-market geometric change was −15.59%. Over 2022 Q3 to 2026 Q3 it was −28.28%. Replacing the start with 2023 Q3 yields +9.56% while both component indices fall. These are differently sized intervals and retrospective comparisons. The annual 2025–26 Q3 comparison is almost flat in relative terms despite declining demand on both sides.

## Data and scope

Source [Indeed Hiring Lab Job Postings Index](https://github.com/hiring-lab/job_postings_tracker/tree/783e77fd9dde68e3144043dbc051fd327e05fe4c), update dated 11 December 2026, and the separate [AI Tracker](https://github.com/hiring-lab/ai-tracker/tree/f80c70685a53184b5e7c7b5744956517785fd74a), through October 2026. Data under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Custom aggregation, category and date filtering, log transforms and derived indicators by this project. [File versions, units, hashes and licenses](../../../shared/data/README.md).

The Job Postings Index is based on trailing seven-day averages relative to 1 February 2020, set to 100. “New” refers to listings on Indeed for seven days or less. “Total” includes recently posted jobs. It is not a second disjoint set. Only national seasonally adjusted (SA) series and separately adjusted occupation indices are used. Revisions can affect pre-event observations. The source identifies a November 2024 seasonal-method change. This vintage does not recreate the information set of a 2022 forecaster.

* [Scope](data/support.csv) counts 1,374,450 source rows, including the first four days of December 2026 used to audit the file. The analysis covers 82 full months, February 2020 through November 2026. One market, occupation, posting type and date per record. The national file stores SA and NSA on the same row. No subnational indices. Never pool index levels across categories or interpret them as national counts.
* [Crosswalk](data/categories.csv) lists every label, example titles when present, and market support. All six markets use identical English labels. The 27 common occupations include Software Development. The “Other common median” takes the median of changes in the other 26. Driving has only two markets. Missing categories remain missing.
* **Market CSVs** use a sector ID and n/t for new/total. The seven weekday columns are sums in hundredths of an index point. For a daily mean sum all seven, divide by the number of calendar days, then by 100. For a weekday mean divide just that column by the number of occurrences of that weekday and by 100. The complete daily spine, repeated keys, positivity, scale and coverage are checked against raw files in [prepare.py](prepare.py). Negative values are retained in the sums with a warning count. [147 nonpositive days](data/nonpositive.csv) exclude [12 monthly cells](results/suppressed.csv) in 2020 from logarithms. Neither focal occupation loses a month.
* [Keyword series](data/keyword.csv) uses the arithmetic monthly mean of trailing AI mentions as a percentage of *all* postings. The broad classifier is neither a generative-only measure nor an employer adoption series. [Annual Q3 means](results/mentions.csv) are separate from sector changes. [Canadian check](results/disclosure.csv) uses October–May changes after reading [Woessner and Bernard, July 2026](https://hiringlab.indeed.com/en-ca/2026/07/08/ontario-job-postings-highlight-the-widespread-use-of-ai-in-hiring-processes/). National figures here and province-level figures there have different units. [Ontario ESA §8.4](https://www.ontario.ca/laws/statute/00e41) and [Reg. 476/24](https://www.ontario.ca/laws/regulation/240476) illustrate why some advertisements disclose recruitment practices. No policy coefficient is estimated.

## Reproduce

Python 3.10+ standard library, inside this directory, without optimization.

```sh
python3 -m unittest -v
python3 analyze.py --out build/check
diff -r results build/check
```

With the [external originals](../../../shared/data/README.md) replace the path below.

```sh
python3 prepare.py /path/to/upstream build/panel
diff -r data build/panel
python3 review/audit.py /path/to/upstream
```

## Interpretation and traceability

The [primary record](https://github.com/dont-look-up/economics-of-accelerating-intelligence/commit/16b475adc5bf8ffdd36631dc122f430510e5891a) preceded calculation. [Post-inspection decisions](https://github.com/dont-look-up/economics-of-accelerating-intelligence/commit/7ae2f9937197b16f275bbfd14d8b9da98b0ba374) define the last two completely pre-launch months and separate the October–November inclusive check. The [event](https://openai.com/index/chatgpt/) is a public date, not a country-specific intervention. No assumption of equal trends.

* [Markets](results/markets.csv) and [windows](results/windows.csv) give the natural log change of the index ratio, its percentage transformation, the two separate component changes and, for means, the country subset and leave-one-out range. Names such as `2023base` denote Q3 starts. [Subsampling](results/weekday.csv) checks every weekday. Reported digits support replication.
* [Paths](results/paths.csv) rebases each country's *ratio* to a geometric mean of 100 in Q3 2022. [Rolling](results/rolling.csv) includes every three-month pair separated by six months from start to start. [Sector changes](results/changes.csv) and [software ranks](results/ranks.csv) use within-market mid-distribution percentiles.
* [Lag choices](results/lags.csv) and [conditional envelopes](results/identified.csv) explore alignment with potential hires. Shift the advertising windows back by a fixed zero to three months, including a common lag, a market-specific lag shared by sectors or distinct lags by market and sector. This range is exploratory. A log cap bounds the change in *relative effective advertising per hire*. It is not estimated. Endpoints of the union over discrete lags need not include its interior. A half-sample sum search separately computes distance to zero and attainability. Without restrictions on hiring, these indices alone cannot rule out either sign.

## What changes when the delay is a distribution?

[The first extension](delay-design.md) holds the distribution fixed over time. [distributed.py](distributed.py) searches over a pair of probability vectors in each market with a bound on their total variation distance. The code works in positive integer levels and uses exact rational products. The CSV files in [delays](delays/) include the inside solutions and outside enclosures, weights for each occupation from lag zero up, the minimum extra log radius needed for equality, market omissions, binary decisions at each step of the boundary search and a deliberately loose ex post diagnostic that can reuse past signals. The power before conversion to percentages is three per market or eighteen for the whole panel. The precision of the solver says nothing about observational uncertainty.

[The second extension](cohort-design.md) lets timing vary by advertising cohort subject to conservation. [cohorts.py](cohorts.py) works on **window totals** of monthly index mass, with calendar-day weighting as a separate check. [assignment.csv](cohorts/assignment.csv) gives the joint change bounds. In [country.csv](cohorts/country.csv), s and i denote software and installation, and the four stationary lags attain the single-sector minimum and maximum for software followed by those for installation. A minimum of −100% or maximum of +inf denotes a limiting case of the ratio with positive totals. [cutoffs.csv](cohorts/cutoffs.csv) includes every market exclusion, leaving the endpoints blank if equality is impossible. A common sensitivity fraction across markets places no behavioral restrictions on how sectors synchronize. None of the index units is a unique hire.

Run `python3 -B -m unittest -v` here for both fresh computations and the original checks. Run `python3 -B scope/check.py` for the separate [official recruitment and hours examples](scope/README.md). No linked longitudinal data enter that calculation.

## Does a change in the timing rule explain the result?

[Bridge plan](bridge-design.md) and [implementation](bridge.py). The original monthly outcome is retained in [monthly.csv](bridge/monthly.csv), with [sensitivity boundaries](bridge/zero.csv). A quarter has as many months as the maximum lag here. At q=1 all flexible units can avoid any one window, so the open positive ratio spans from arbitrarily close to zero to arbitrarily large. In [quarter.csv](bridge/quarter.csv), a minimum stores the maximum of the **reciprocal**, combining the two advantageous sector directions. The gain index starts at zero for February 2020. The three optimized levels have the common input factor 100 × lcm(28,29,30,31) and are further scaled by the denominator of the reduced q. The optimized stationary weights are ordered by delay.

[Common timing](bridge/common.csv) returns to window sums. Both occupations must route the flexible share at the same dates within country. “Free” allows different stationary delays, “tied” requires the same. Compare the [equal-month](bridge/equal_choices.csv) and [day-weighted](bridge/days_choices.csv) choices with [omissions at q=1](bridge/omit.csv). The free policy is the number of optional cohorts admitted to each favored and disfavored window followed by software and installation stationary lags. The common stationary case stores the cutoff counts and the probability vector separately. Ascending or descending order uses local software divided by installation, stable in chronological order for ties. Swap the two periods for a minimum.

**Post-plan extension.** [All fractions](bridge/any_share.csv) even allows each country to choose its own q in [0,1] and allows different stationary components. The columns lower and upper enclose that country's **supremum** of the ratio of relative growth factors, without percentage conversion. The q=1 limit indicator marks solutions approached by taking q up to one while the flexible share entering one window is zero. Both totals in that window vanish together, leaving the stationary ratio in the limit. At q exactly one these particular zero totals do not define a ratio. The edge argument with the two regimes as vertices bounds this continuous extension.

The first replay of a synthetic test incorrectly required a computed inner solution of exactly 9 despite a prescribed bracket. It fell just below 9. The regression test now requires both that the bracket encloses 9 within the original tolerance and that the optimizer uses two vertices. The precision target and production calculations did not change. A first, slower supporting-plane solver and the final two-lag calculation differed by less than 0.000001 percentage point in aggregate grid endpoints. A direct cross-check on small examples remains in the test suite.

## How different must the two schedules be?

The [volume plan](floor-design.md) addresses the case where the common rule routes almost everything away from a short window. [retention.py](retention.py) puts a floor under total proxy activity in every country, occupation and period, as a fraction of the same signal without delay. It caps total variation between the **whole** distributions within an origin month. The [full grid](floors/volume.csv) covers 924 combinations. The [separation boundary](floors/separation.csv) contains 132 base designs and 72 omissions. An open boundary means every strictly positive cap permits equality, yet identical routing precludes it. For positive floors the feasible set is compact with strictly positive window volumes. The accompanying tests include a separate rational polytope vertex enumeration, both earlier limiting cases, an overlap rejection and a fresh byte-for-byte comparison.

## Full chapter and source audit

Run `python3 -B replicate.py` from here for the complete offline chain. It checks all file digests, performs the numerical reconstructions, runs the independent delay reviewer in its own folder, runs the published-cell audit and regenerates every plotted series and table with the frozen pure-Python code. The deliberately separate raw-file audit above requires the originals in shared/data's pinned layout. Use `sh build-paper.sh` with the shared preamble and TeX Live for the typeset version. Compare the resulting build/paper.pdf with the distributed paper.pdf. Minor binary differences can arise on different TeX installations.

[The label audit](labels/design.md) is a separate sensitivity of one US paper's supplements. It uses transcribed published figures only. [Computations](labels/labels.py) and [alternative checks](labels/check.py) generate all five transformations of the published regressions, the compatible integer classification counts, model-based adjustments conditional on transferred error rates and auxiliary binomial diagnostics. The two printed ranges are explored separately. The reclassification exercise is unrelated to the numerical timing optimization. See [evidence and caveats](records.md) for scope.

All materials in this folder are part of one contribution. P1–P6 describe evolving internal analyses using common inputs. Their agreement cannot be counted as six independent replications.
