# WP03-C · Forecast audit H1 · Initial internal protocol

14 December 2026. Freeze this file and `holdout.py` together before exposing this implementation to any evaluation rows or study scores. Record their hashes and the parent repository commit separately. No external registration or human blind review is claimed.

## What is being tested

How far can a constant population transition kernel travel across calendar time, and how much does updating it improve the predicted duration of nonemployment after a synthetic displacement into unemployment? This is a retrospective pseudo-out-of-sample exercise on one current data vintage. It is neither a real-time vintage study nor evidence on observed displaced people. Prior authors in this project have already analyzed the sample. The present evaluator has seen the calendar protocol's methods, the source manifest and training data through December 2007. No holdout row, score, fitted outcome from other studies or related source-page observation was consulted while designing this comparison. US crisis dates and the documented October–November 2025 interruption are known. This is process-level outcome masking for a new scoring exercise, not a historically untouched dataset.

**Input.** Use the existing WP03-C calendar input `data/flows.csv` and its `data/manifest.csv`. They contain monthly seasonally adjusted BLS Current Population Survey gross flows in thousands of persons by status. E means employed, U unemployed, N outside the labor force. A cell XY runs from X last month to Y this month. Build each row by dividing by its three-cell origin sum. Population boundary flows are outside this conditional kernel. Start January 1995 to match the calendar protocol's post-redesign window. The training reference ends December 2007, 156 months. Hold out January 2008 through September 2025 inclusive, 213 monthly transitions. Stop before the known break. Exclude the remainder permanently. No imputation, stitching, event alignment based on realized outcomes or crisis-specific estimation. Seasonally adjusted retrospective data can contain later revisions and future information. Assume the origin month's flow is available before making each forecast. No claim of calendar release timeliness.

## Timing, targets and scoring

At each origin t, from December 2007 through August 2025 inclusive, fit using observations dated no later than t. Freeze its projected path before computing any target. Forecast the next 59 monthly transitions without updating inside that path. The next origin may use newly available data. No pooling of model parameters fitted on future dates.

* **Co-primary kernel target.** Absolute error in the next month's U to E conditional probability, in percentage points. Also equal-cell absolute error across all nine transitions and across the six U and N transitions. One date is one observation regardless of population size.
* **Co-primary duration target.** Restricted expected months before first employment over H = 12 status observations, including the known arrival month in U. At t start row vector (1,0) in U,N. Multiply successively by the U,N transient submatrices for t+1 through t+H−1. Sum the two masses at ages 0 through H−1. Employment absorbs, and U to N is not an employment exit. Apply the identical procedure to projected and observed aggregate kernels. Report absolute prediction error in months per arrival. Secondary H = 6, 24 and 60, with corresponding final survival errors in percentage points. Only complete windows. Expected score counts for H = 6, 12, 24, 60 are 209, 203, 191 and 155 per model. Also compare all tasks on the common 155 origins to separate follow-up from calendar composition.
* The target is an implied first-passage functional under aggregate Markov transport. It is not individual spell length, marginal layoff risk, AI exposure, the causal effect of pace or a labor-demand forecast. No effect on job capacity or other workers is modeled. First-spell tracking omits later unemployment.
* Report equal-origin MAE, RMSE, signed bias (forecast less target), mean actual and forecast, nearest-rank 95th percentile and worst absolute error with earliest tied date. Record missing windows as empty, never as zero error. Decompose the signed duration error by averaging over both replacement orders of the U and N rows in the whole path. State E has no direct first-passage contribution.

## Locked predictors

Every method produces a probability path. The first four have constant future kernels. Pooled means sum raw counts by cell before row normalization. Named durations and thresholds are design choices, not estimates.

|Code|Information and rule|
|---|---|
|fixed|Pool January 1995 through December 2007 once. This is the stability reference.|
|last|Persist the latest monthly kernel.|
|pool3, pool12|Pool the last three or twelve observed months. Both are primary comparators.|
|damped|At forecast step j starting at 1, mix pool3 with the trailing 60-month pool. The pool3 weight is 2 to the power −(j−1)/12.|
|ridge|Expanding-window regularized multivariate autoregression. Six log odds of each off-diagonal flow relative to its own stay cell. Add 0.0005 thousand persons to each count in the log transform only. Regress next log odds jointly on the latest, trailing 3 and trailing 12 arithmetic mean log odds for all six series. Averages include the latest.|
|ridge_un|Same six responses, excluding all E-origin predictors. Isolates whether E helps forecast the other rows.|
|blend|Equal probability average of pool3, pool12 and ridge at each step. No learned combination weights.|

For both ridge models, fit using predictor dates from the twelfth training observation through t−1. Center each feature and divide by its within-fit population standard deviation with a 1e−10 floor. Center responses and retain their mean as unpenalized intercept. Solve standardized cross-products with 24 added to each diagonal, a fixed two-year penalty on unit-variance signals. Recursively append predicted log odds, clipped coordinatewise to the origin's historical range. Track clipping counts. Normalize with a row softmax against the stay category. No crisis indicators, external regressors, tuning, model selection, sampling or random seed.

## Comparisons, decision rule and dependence

Primary comparison asks whether both pool3 and pool12 beat fixed in full-sample MAE by at least **0.5 percentage points** for the kernel and **0.10 months** for H = 12. Those illustrative tolerances correspond to five transitions per thousand U and one person-month per ten arrivals. Four passes imply material forecast instability under this operational criterion. A mixed result is inconclusive under it. Failure is not evidence of a constant true matrix. Separately ask whether ridge clears the same four hurdles against both rolling pools. Report all predictors even if a declared model fails. The rule has no inferential size or power interpretation. No tests of a null hypothesis, p-values or independence-based intervals.

Use paired absolute-error reductions (reference minus candidate) for fixed against pool3, pool12 and last, each pool against ridge, ridge_un against ridge, and pool3 against blend. Record mean, median, ties within 1e−12, share positive, same-origin correlation of absolute errors and lag-one correlation of the paired reductions. For each task show all phase means on disjoint target windows spaced H−1 months apart, or every 12 months for the one-step task. Retain every phase. Delete each successive two-calendar-year block anchored January 2008 in turn (last ends September 2025), excluding every forecast whose evaluated transitions intersect it. This evaluates concentration of error, without erasing information from later training. Phase and deletion ranges describe sensitivity, not confidence intervals. Shared calibration and serial dependence remain. Also report contemporaneous U-to-E correlations with E-to-U, N-to-E, U-to-N and N-to-U in levels and within-period first differences.

Calendar windows by first forecast month are 2008–09, 2010–17, 2018–19, 2020–21 and January 2022–September 2025. These are descriptive bins, not official cycle dates. Also tabulate only target windows wholly contained in each bin, the subset touching neither 2008–09 nor 2020–21, and full-span summaries. Inspect December 2007, December 2017, February 2020, December 2021 and the last feasible origin for each task. Do not choose favorable windows in place of full results.

## Failure policy and replication

Abort on malformed or incomplete in-scope dates, invalid counts, empty origin rows, failed linear solves, mass errors or missed counts. Check probability and accounting identities to 1e−10, with no rounding until serialization. Verify constant, no-exit, immediate-exit, nonparticipation and other analytic cases plus a future-perturbation check before scoring. Keep failed trials and any correction description. No adjustment after viewing results. Any genuine software correction requires a separate dated amendment, preservation of the original frozen pair and a repeat reported as such. The same-vintage historical check cannot validate newly displaced cohorts or establish the unrestricted generality of a pacing effect.

## Pre-freeze dry runs

Before scoring, an orientation test failed because its manually typed January 1995 training fixture contained three wrong cells (EU, UN, NU). Re-reading that permitted input row corrected the fixture to 1,969, 1,678 and 1,892 thousand respectively. The named-column parser was already correct. All analytic and synthetic checks then passed. A separate full-length rehearsal extended the 156 training rows with 213 artificial rows cycling the same training observations. All scoring and tabulation paths completed, generating 1,704 monthly and 6,064 duration rows in temporary storage. No holdout outcomes or actual scores were accessed in either dry run.
