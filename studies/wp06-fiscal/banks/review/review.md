# Internal reconstruction of the US banking benchmarks

## Verdict and boundaries

The printed US outcomes rule out the particular common conversion and pass-through restrictions tested here. They do not identify a transition from wage pressure to household default, bank capital or credit supply. The independent ledger confirms the comparative calculations within their stated closures. A material qualification emerges from the one-sided theory. A locally growing capital gap can be followed by severe runoff and later survival. See [the separate dynamic review](dynamics/review.md) for a counterexample, the lag and balance checks, and the nonlinear equality case.

This is a second implementation and internal challenge within one project. It does not constitute external peer review, institutional validation or an independent source of real-world variation. Nothing in the US calculations calibrates the dynamic illustrations. The separate King reference calculation is outside this review. No study programs are imported or executed by these checks.

## Sequence

The first US pass used only the source and design notes, two input manifests and the four CSVs identified in `scope.md`. The compiler reported an Ally summary-label correction before the run. `first-note.md` preserves both hashes. No study output, proposed direction, implementation or manuscript was supplied before the first computation was sealed. The local record is 15 December 2026, 04:26:42 UTC. The digest of `FIRST.sha256` was `b3af05d4b0c8507737eca0618709f06cdabbb503a40f8a106f30983f3025dbdf`.

The first pass produced 16 tables with 4,845 rows and passed ten synthetic tests. The separate model implementation began after the US pass. It has a distinct plan, seal and comparison in `dynamics/`. All timing records and digests establish internal sequence only. After disclosure of the US calculations I inspected the original Board pages and checked every numeric position in the four US inputs. [Source notes](sources.md) document 5,424 positions, including 41 blanks, and explain the limits of this extraction check.

## Loan outcomes

The charge-off and delinquency rates run from 1990Q4 to 2026Q3. Conversion requires the previous quarter's delinquency, available across all three classes only from 1991Q1. Thus the first supported outcome is 1991Q2. My program retains the date index and encodes each reported rate in increments of 1/200 percentage point. Let C denote the annualized charge-off rate, D the one-quarter-lagged delinquency rate, w the reporting half-unit and e the maximum additive error, both in the same units. A candidate slope λ has to satisfy

    max(0, max_i (C_i−w−e)/[4(D_i+w)])
       ≤ λ ≤ min(1, min_i (C_i+w+e)/[4(D_i−w)]).

All D_i exceed w. Enforcing every lower bound against every upper bound and the two slope endpoints gives the exact minimum e without iterative tolerance choices. Negative net charge-offs can arise when recoveries exceed gross write-offs. Treating them as zero would change the accounting object.

Of 426 class-quarter pairs in each adjustment, 21 unadjusted and 16 adjusted annualized outcomes are negative. All are residential. Even allowing reported rounding in both variables and a different common slope every quarter, none of 142 quarters in either series admits a shared λ for all three classes. The smallest uniform errors under one fixed pooled λ are 6.670733 and 6.331000 annualized percentage points respectively. Card-only errors are still 2.842555 and 2.618109, so residential recoveries alone cannot account for all rejection. The nine-quarter sums divide annualized observations by four and allow the underlying balance to change. They cannot be read as losses on an unchanged initial portfolio.

The historical scoring experiment has 27 test quarters from 2020Q1. I used exact rational normal equations and verified every coefficient against its score equations. Restricting every fitted rule to dates with all four lags available matches the published study calculation. An additional version uses all observations supported by each fitted rule's actual one-lag requirement. Both score the same test dates. With flags excluded I omit training intervals touching 1999Q3 or 2008Q1. In `first/rate_scores.csv` there are 48 comparisons of lowest MAE across adjustment, exclusion, class or pool, and test subperiod. The leader changes once. In seasonally adjusted other consumer credit from 2022 with flagged windows excluded, the dynamic rule's MAE falls from .070281 to .064810, crossing the previous-quarter value .065789. The largest absolute change across individual MAEs is .042589 percentage point for the separate card slope in that same adjusted subsample. Neither a small lead nor this support sensitivity identifies a superior structural law.

## Conditional supervisory accounts

The dollar depletion implied by displayed CET1 ratios k and risk-weighted assets R is Z=(k₀R₀−k₁R₁)/100. Expressed in percentage points of opening RWA,

    100 Z/R₀ = k₀−k₁ + k₁(1−R₁/R₀).

`first/denominators.csv` stores the correction for recovering the ratio change from depletion, which is the negative of the last term. Restoring the opening ratio on terminal RWA instead requires (k₀−k₁)R₁/R₀ in these units. A minimum reported during the path can occur on a different date from either endpoint. Account comparisons based on a single minimum cannot reconstruct the joint path.

My implementation uses exact twentieths, a half-unit of .05 on each printed ratio and amount. The driver X and offset A satisfy a candidate restriction Z+A = λX with λ in [0,1]. For gross losses A=0. For the earnings variant X is negative pre-tax income and A is the change in accumulated other comprehensive income. The sign of X may change. No division by X is required. For each λ the unavoidable absolute error is the maximum of zero, the minimum signed lower residual and the minimum of the negative upper residual. For each sign optimize monotone cells first. The remaining signed expression has the form c + (u+vλ)/R₀. Its minimum occurs at an endpoint of the admissible R₀ interval. This retains the same opening RWA in capital and in the normalization. The finite set of all affine-line intersections, zero and the two λ endpoints contains a minimizer of the full envelope. The frozen `capital.minimax` uses this exhaustive approach. A second, post-disclosure convex-hull check in `compare_us.py` normalizes by maximum admissible R₀ to reproduce the conservative lower certificate.

The next table reports exact minima under favorable rounding, expressed in percentage points of opening RWA. Each model is allowed to refit one coefficient within each year. Loan components have a zero floor here. The last column counts pair reversals for all-loan losses that remain strictly ordered in opposite directions through all rounded cells.

| Year | Firms | Total loans | Household proxy | Income with AOCI | Robust reversals |
|---|---:|---:|---:|---:|---:|
| 2024 | 31 | 13.16612 | 13.98877 | 5.40103 | 193 |
| 2025 | 22 | 10.69591 | 11.25621 | 5.60229 | 75 |
| 2026 | 32 | 9.86605 | 9.86605 | 4.66862 | 188 |

The reviewer's primary half-unit implementation also allows signed departures around displayed zero. This reduces the 2024 household minimum only to 13.98752. A printed zero dollar amount can accompany a positive loss rate, making a point estimate of the exposure from that cell unreliable. Independent rounding boxes do not impose all simultaneous bank and aggregate identities. A rejection in this larger set survives additional valid restrictions. Feasibility in the larger set alone would not certify simultaneous consistency.

The account-based predictors use the same supervisory release for both sides. They measure compression of reported quantities. At the coefficient fitted on 2024 institutions, 2026 all-loan MAE is 2.7431 points versus 2.5988 for a zero prediction. Including pre-tax income and AOCI yields .9778 points, with many other capital entries still unobserved. This comparison cannot test real-time predictive power. Matching exact names across adjacent editions yields 22 institutions in each comparison, with composition, scenario and reporting changes still possible. The matched-prior-only mean is an additional benchmark. Treating nine-quarter losses as required repricing over a narrower portfolio is an imposed allocation. Neither that algebra nor a retrospective match estimates the rate at which a bank would actually reset loans.

## Reconciliation after disclosure

`comparison.csv` records 23 US comparison groups, 5,167 row comparisons and 35,333 checks. The largest numeric difference was 5.001 × 10⁻¹¹ or less, consistent with reporting precision. The tests include exact rational certificates, 1,192 bank-pair orderings, individual and joint lower bounds, train and test subsamples, matched composition, implied capital intervals and selected supplemental scale and residual calculations. There is no presumption of independent observations in those counts. Numerical checks cover the specified fields in `compare_us.py`. Text witnesses, the complete publication bibliography and any later empirical extensions outside these groups require separate review.

### Reproduction

From the chapter directory use Python 3.10 or newer with the standard library and assertions enabled.

```sh
python3 -B review/verify.py
```

The verifier checks the local manifest and the chapter's design and input digests. It then recomputes both sealed first passes, checks the source fingerprints and compares the corresponding published tables under `results/`, falling back to `build/` in a working copy. `--without-results` omits only the two table comparisons. `--chapter PATH` can specify the chapter directory for an external reviewer copy. Standalone commands are `first_pass.py`, `verify_sources.py`, `dynamics/verify_model.py`, `compare_us.py` and `dynamics/compare_model.py`, all run with Python. The first-pass programs create scratch outputs in temporary directories by default. The published checks do not download data, modify source files or require a spreadsheet.
