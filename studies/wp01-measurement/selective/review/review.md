# WP01-S · Independent internal review

15 December 2026 UTC. The first implementation was completed at [03:50:11 UTC](first-time.txt) and the [file hashes](FIRST.sha256) were sent for comparison. I had the three design files, their hash list and the pinned input. The design describes a known trial and anticipated analysis. I saw no study results, supplementary plans, authors' code or other study calculations before the freeze. The [method note](method.md) records the calculation choices. The supplements, original source display checks and comparison with the main tables were completed after disclosure. This is a separate AI-assisted calculation in the same research environment. Human review remains open.

## Finding

The first implementation and the main analysis agree on the main regression, marginal distributions and decision contrasts. I found a conservative step in projecting the randomized assignment bands. The original projection remains valid under the design assumptions. A correction to the use of known zero outcomes and a shared constraint on the hidden assignment counts recover information already present in the experiment. The [revised analysis](../refinement.md) reproduces the independent tightening. It leaves both policy comparisons unresolved.

The [comparison record](comparison.csv) covers 17 tables, 250 rows, 1,095 integer and 1,597 real-valued checks, including the directional and null exercises. The largest numerical discrepancy was below 5 × 10⁻¹¹ at ten displayed decimals. Any failure of an exact integer or rank check or a real error above 10⁻⁸ stops the comparison. A comparison with a printed coefficient uses the stated half-unit reporting tolerance instead.

## What the replication establishes

**Regression.** The private input passes both origin hashes and contains 110 disallowed and 136 allowed issues. Review time is blank for 7 and 9 respectively. The 53 and 56 explicit zeroes remain observations. The log-time treatment coefficient is 0.1726078151. Orthogonalizing the predictor within arms and separately inverting the three-column Gram matrix reproduce the fitted value and standard errors. The coefficient transforms to an 18.84% increase while the unadjusted ratio of arithmetic means gives 33.67%. They answer different questions. The developer-clustered standard error is 0.0798092. Under a t reference with 15 degrees of freedom the transformed limits are +0.25% to +40.88%. Initial-only timing or the 60/0-minute treatment of blank reviews gives a clustered normal interval including zero. Plug-in imputation treats estimated review means as if fixed. These conventions cannot establish the uncertainty of an incompletely observed endpoint.

**Effect incidence.** For a nonzero savings fraction s, consider the thresholds X = T₀ and Y = T₁/(1−s). At any t, controls with X ≤ t cannot succeed if paired with Y > t. Thus a fraction at least F_X(t) − F_Y(t) must fail. Conversely Y ≤ t and X ≥ t forces success, providing the lower bound F_Y(t) − F_X(t−). Maximize each nonnegative discrepancy over cuts. A greedy assignment attains each bound separately because the sets of compatible partners are nested. For any initial segment the shortage equals its size less the size of its available partner set. More general subsets have no larger shortage than the segment ending at their last member. At strict positive savings the permitted comparison changes to Y < t. Exact rational arithmetic preserves equality at 20% and excludes ties at zero. The [frozen tables](first/distributions.csv) and exhaustive small couplings check both directions.

**Value of perfect information.** Integrate the probability of C₁ ≤ t < C₀ over the cap. The lower and upper integrands are the positive part of F₁−F₀ and the smaller of F₁ and 1−F₀. Common ranks or reversed ranks attain the respective integrals at every t. The directional accounting identity holds under each joint choice of missing times and ranks. Subtracting bounds obtained at incompatible choices can give an incoherent net change. With review time unrestricted and a cap of 240, the empirical 20% incidence is in [0%, 75.80%] and the ideal saving in [0.078, 51.481] minutes. Removing the cap makes the upper saving and upper loss unbounded. Neither the perfect selector nor its two potential outcomes is observed.

**Implementable policy.** The primary forecast rule selects 130 of 246 issues. Under unrestricted missing reviews the descriptive product contrast is −15.003 to −2.602 minutes per issue against denial and +9.469 to +15.135 against blanket access. The standardized contrasts are −13.108 to −0.665 and +11.382 to +17.077. The unstandardized break-even amount per new permission against denial is negative even at the favorable endpoint. That endpoint cannot justify a positive fee. Small unknown additions to the frame matter. Giving 13 additional issues unrestricted bounded contrasts widens each of these two product comparisons across zero in [the omission sensitivity](first/added.csv). These are separate outer limits. One issue contributes to only one of the two comparisons, so simultaneous attainability of both outer endpoints is not implied.

## Information retained by the independent calculation

**One-sided developer and forecast cells.** Four of 29 cells lack one arm, covering six issues across four developers. The prespecified full-target calculation grants each omitted issue up to 240 minutes of ideal saving. A tighter descriptive calculation keeps its observed side. If only denial is observed, the maximum gain is at most the mean of upper C₀ values in the cell. If only permission is observed, it is at most 240 less the mean of lower C₁ values. Attach the missing side at zero in the first case as a limiting value, or at 240 in the second. Zero gain remains possible. Aggregate with the same issue weights. The lower bound is unchanged.

|Review assumption|Overlap, 240 issues|All 246, conservative|All 246, retaining observed side|
|---|---:|---:|---:|
|Arm mean|12.269 to 34.663|11.970 to 39.671|11.970 to 35.891|
|Unrestricted|11.152 to 41.737|10.880 to 46.573|10.880 to 42.793|

See [the first cell table](first/cells.csv), column one_side_gain_max. With strictly positive durations the zero endpoint may be approached only as a limit. The numerical comparisons hold conditional on the empirical distributions and chosen weights. A weighted collection of within-cell empirical distributions can change the pooled arm marginals when observed treatment fractions differ by cell. Arithmetic apparent tightening is not a population estimate of the benefit from extra covariates.

**Inverting the path bands.** Let M be the number of fair assignments, h in the observed arm, B the number of unrestricted assignments, and b the unrestricted count in that arm. At a threshold let a be the count in the observed arm at or below it. Among the fair assignments let s be the selected count and k the total count at or below it. Under the exact bridge event |M s − h k| ≤ d, the population count is a + (k−s) + u, where 0 ≤ u ≤ B−b. The lowest possible bound on k−s uses s = max(0,a−b). The highest uses s = min(a,h). This follows from the positive slope (M−h)/h after rearranging the path inequality and intersecting with [0,M−h]. Counting paths over every prefix gives the critical values. Small complete enumerations verify the integer endpoints. The union bound on the six possible coverage failures requires no independence between the statistics.

**Why the two projections initially differed.** If K issues have a structural zero product, including j observed in the arm, then a cut at t ≥ 0 containing a observed products must contain at least K+a−j products in the population. Setting only the first K quantiles to zero misses this implication at positive cuts. In addition, both potential arms must have complementary assignments among the same B hidden observations. Forming contrasts for each b and then taking their union retains that restriction.

|Main assignment scenario with unrestricted missing reviews|Ideal saving|Rule vs denial|Rule vs blanket permission|
|---|---:|---:|---:|
|Original conservative projection|0 to 92.797|−71.402 to +57.449|−50.325 to +69.126|
|Use all mandatory zero information|0 to 92.797|−65.807 to +54.636|−46.187 to +63.061|
|Also retain the same hidden split|0 to 89.000|−65.807 to +54.636|−46.187 to +63.061|

All entries are minutes per released issue. The [sealed projections](first/confidence.csv) with force_zeros equal to one use the second and third conventions. The rows with force_zeros equal to zero deliberately omit even the first K restriction and are looser stress comparisons. The unmodified main projection was reconstructed after disclosure. The registered decision requires both policy lower endpoints to exceed five. No refinement above satisfies that requirement. Neither pointwise inversion nor retention of the split is claimed to exploit every joint restriction.

## Two checks after disclosure

**Null calibration.** I grouped identical initial durations, counted treated assignments by binomial multiplicity and retained cumulative counts only until each threshold's controlling comparison became known. For a duration vⱼ, retain the permitted count through vⱼ until the last observed duration w satisfying 4w < 5vⱼ. The delayed calculation subtracts only controls strictly below the threshold. Summing means and independent cell variances with the preset weights gives the following results. Small assignment enumeration, including ties, verifies the distribution.

|Cells|Observed lower fraction|Zero-effect mean|Zero-effect SD|
|---|---:|---:|---:|
|Developer|0.163185|0.199175|0.039180|
|Developer × forecast eligibility, overlap only|0.224932|0.250053|0.041626|

Every issue in the calibration has zero true savings. Both observed statistics are below the respective hypothetical mean. A positive within-cell empirical lower endpoint therefore cannot by itself establish positive individual incidence. This exercise is conditional on hypothetical uniform reassignment within cells. It does not recover the trial’s hidden block assignment process.

**Directional statistic.** I counted paths by their first forbidden control step. With h permissions and l controls in the fair subset, after j permissions the first crossing of d occurs at floor((d+l j)/h)+1 controls. Subtract previously crossed prefixes and count their continuations. For each candidate failure count the hypergeometric tail can instead be generated by drawing failure labels from the two assignment classes. For a candidate score d and count K, sum the two upper tail probabilities rounded up separately to thousandths. Some split on the specified grid suffices exactly when the integer sum can reach 50 or less. This procedure agrees with all 54 split rows, including the previous and current cutoffs.

The first prototype reversed a stopping condition and exhausted its permitted failure counts. The guard stopped the run. I corrected it to continue while the minimum critical value is strictly below the observed score. Direct small-grid enumeration then agreed, including ties and hidden-row removal. No first-pass calculation changed. With unbounded review time and 25 unrestricted issues, zero failures cannot be excluded. With fully fair assignment the minimum count is 14. The arm-mean sensitivity yields 4 and 25 failures respectively. A supplementary statistic selected after reading the original results cannot support a new confirmatory claim.

## Remaining threats

The assignment bands require a fixed roster and fixed ordered potential outcomes. Conditional uniform assignment in a genuinely fair subset is essential. A decision to submit the next issue, change a forecast or discontinue work after observing earlier assignments can violate that experiment. Allowing 25 arbitrary assignments does not repair arbitrary selection among the other 221. The completion sensitivity only augments the fixed roster. It cannot identify differential completion or selective recording. An assignment-based comparison in this roster supplies neither a random sample of developers nor a complete measurement of reviewer time, later quality, spillovers, paid hours or operating profit. The operational decision remains unresolved.

## Reproduction

Run from the chapter directory with Python 3.11 or newer, assertions enabled and no external dependencies.

~~~sh
python3 -B review/verify.py
python3 -B review/verify.py --without-source
~~~

The default path is build/source/data_complete.csv in the chapter. The --source option accepts a private path to the same checksum-pinned input. The second command deliberately omits data-dependent reconstruction. It checks both hash records, synthetic exact examples, 27 path count rows and eight projections against the sealed aggregates. No records are downloaded. The full command additionally regenerates nine first-pass aggregate files in memory, checks a separate matrix calculation and compares all 17 numeric study tables. The script imports no main-study program. The first-pass program [replay.py](replay.py) remains available for a separate replay with the path as a positional argument. No original individual records or issue links are distributed here.
