# Independent internal check of C4f

15 December 2026 UTC. The first pass was limited to the original calendar design, the linked-flow data and the three designated persistence, peak and adverse designs. These disclose earlier sign tests and the intended strategy. No other study calculations or results were read before the [first solution](first.md) was frozen at [03:38:46 UTC](first-time.txt). The [nine first-pass digests](FIRST.sha256) preserve the inputs, exploratory failures, two programs implementing the laws and the first solution. The review used the same AI environment as the research and is internal. No independent human or external assessment is claimed.

## Verdict

The main lower certificates and the strict upper schedules pass. The infimum can be enclosed more closely. The one-percentage-point check below was undertaken **after** reading the main margin amendment, code and witness patterns. Its independent arithmetic and all-start bounds use the frozen state propagation. At that stage I also tested the earlier 1e−9 convention and the limits of an endpoint shortcut.

Let G be fast peak minus slow peak, in fractions of the scheduled cohort. Each row gives a lower budget where the displayed event is impossible for every start and every admissible calendar, followed by an upper budget allowing it. The separation of 10⁻¹⁸ concerns computations on the stored inputs. The historical, modeling and behavioral uncertainties have no such precision.

|Control by month|Event for at least one start|Lower|Upper|Limiting start|
|---|---|---:|---:|---|
|Separate U and N|G < +10⁻⁹|0.612977462019050076|0.612977462019050077|May 2015|
|Separate U and N|G < 0|0.612977463661522152|0.612977463661522153|May 2015|
|Separate U and N|G < −10⁻⁹|0.612977465303994226|0.612977465303994227|May 2015|
|Separate U and N|G < −0.01|0.629151734296121190|0.629151734296121191|May 2015|
|Common U and N|G < +10⁻⁹|0.783181425098357204|0.783181425098357205|January 2005|
|Common U and N|G < 0|0.783181427027636846|0.783181427027636847|January 2005|
|Common U and N|G < −10⁻⁹|0.783181428956916484|0.783181428956916485|January 2005|
|Common U and N|G < −0.01|0.802274260956624766|0.802274260956624767|January 2005|

The original common-control upper grid point 13,139,604 / 2²⁴ yields a strict gap of about −9.7532 × 10⁻¹⁰. It lies inside the earlier tie convention. The distinction between strict sign and material size is important.

## Challenges to the calculation

1. **Early dates.** Write the old slow-only stock as H and the faster stock as F, each with one arrival per active month before normalization. At offsets 24–35, S = H + F. Since H decreases, a single upper bound on H at offset 24 controls the entire overlap when compared with four times a lower bound on F at 35. For dates before 24 use five times that bound. The resulting minimum comparison slacks before and during the overlap at the strict lower budgets are, respectively, 0.06981 and 0.02894 for separate controls and 0.04099 and 0.01181 for the common rule. Even at the common one-point lower budget the unadjusted overlap bound is positive by more than 0.003.
2. **Common control.** In the shared interval the all-plus trajectory dominates the earlier slow remainder from above. Its two fast coordinates lie below both alternative endpoint images on that trajectory at every step. This is a data-specific inequality. At the strict lower budget the smallest verified coordinate difference is above 0.048 in unscaled arrival units. With positive transition maps the resulting induction permits the all-plus comparison. It need not apply at different budgets, data or horizons.
3. **Separate controls.** Hold the N decisions fixed. On the all-plus trajectory the old U component stays below the linked-population ratio of earlier nonemployment to earlier employment within U. The smallest strict-budget slack exceeds 1.82 in unscaled units. Since any other N sequence reduces that component with U plus, U plus minimizes the shared fast stock and maximizes H at the reference date. Beyond that date each old fast unit can add at most one to any future S and enters the fast reference with weight five. Branch only over N decisions at offsets 24–34. In addition to pruning, I evaluated all 2,048 N endpoint sequences at the limiting start for each main objective. The minimizing N pattern switches to minus at offset 30 for the strict sign and at 31 for the one-point margin. Their respective second-best comparison floors exceed +0.00004069 and −0.009916. The latter cannot achieve the target of −0.01.
4. **Convexity and rounding.** The exact suffix value at a fixed decision path is affine in the state. Its maximum over paths and dates is convex. Apply the chord argument to those exact functions and then enclose vertex images outward. A rounded integer step itself need not be affine. The review uses exact population numerators, 2⁹⁶ fixed-point scale for state enclosures and integer cross-products on their outer hull. The [first proof](first.md) details why an outer hull is sufficient even without a feasible policy attaining every point in it.
5. **Peak dates.** A last-arrival reference is a lower bound for the fast peak. The successful witnesses were checked against both actual maxima. With b below one, all baseline job probabilities strictly positive and both history strata supported, positive waiting stocks fall strictly after arrivals end. This also justifies dates reported by code that omits the declining fast tail. For the four strict and one-point upper schedules, a separate five-state population implementation follows every entrant for 60 observations and verifies the 119-date maxima.
6. **Substantive scale.** In the main strict witnesses, the largest fraction of U and N returns to employment reassigned between history groups is 53.84% under separate controls in July 2017 and 70.46% under common controls in April 2009. The maximum change in the recent N employment hazard relative to its undivided row reaches about 58.50 and 74.53 percentage points. A monthly dependence parameter is a fraction of distance to an admissible endpoint. These figures are properties of particular optimized schedules. They give no lower bound on the redistribution of any specific history or on the economic plausibility of other schedules.
7. **Transfer to other starts.** The same 59 dates, same signs and zero deviation elsewhere reverse only one start in each of the four main cases. Repeating the pattern at new starts changes the data-generating law. At the one-point upper budgets the shifted patterns give 32 and 15 strict reversals but only one beyond a percentage point in each family. Those counts describe the specific witness. They cannot bound the number of starts that might reverse under a different fixed law.

## A counterexample to searching only the vertices of the two-peak problem

Consider five slow arrivals and three centered fast arrivals at offsets 1–3. Use the three-state population (.4, .4, .2) at date zero. From U, failures always stay in U. From N, .2 move to E and .8 remain in N. The E row is (.6, .3, .1), except at the transition from offset 1 to 2, when it is (.725, .175, .1). The U job probability is .30 through the transition from offset 2 to 3, then .13. These choices imply a recent-employment share of .2 among U at offset 2. Use the same history rule, with only the control from offset 2 to 3 variable. All other controls are zero. At this date a common adjustment for N leaves the illustrative U-only waiting paths unchanged.

|Free control|Fast peak minus slow peak|
|---:|---:|
|−1|10807/80000|
|0|44629/500000|
|28/33|−1217/825000|
|+1|13787/1200000|

At 28/33 the fast peak occurs at offsets 2 and 3. The comparison reverses at this interior choice, while the two endpoints and zero all suggest a positive sign. This provides a concrete failure of an unqualified vertex search. The actual C4f lower proof fixes a fast reference date, and the upper construction verifies the full peak. Neither relies on that invalid shortcut.

## Replication

Run the following from this folder using Python 3.11 or newer, with assertions enabled and the neighboring study files in place.

~~~sh
python3 -B verify.py
~~~

[The verifier](verify.py) checks the active manifest and the first-pass digests, including the byte-identical copy of the [calendar flows](../../data/flows.csv). The original data attribution and terms apply to this copy. [Small tests](small.py) cover the example above, 511 point clouds, and exact four-step transition enumeration over 3⁴ common and 9⁴ separate controls. [The critical-budget program](critical.py) generates [pilot points](pilots.txt) for the eight objectives. Verification uses these points only as conjectures. It recomputes [bounds.csv](bounds.csv) from a full 251-start lower cover at each lower budget and a direct construction at each upper budget. No monotone dependence of a particular witness is required.

In the output, margin_billionths is added to G in units of 10⁻⁹. The lower and upper slack numerators must be positive and negative, respectively, over slack_denominator. The three minimum-date-group columns and the second endpoint floor use gap_denominator. The dominance column uses Q. Separate-control dominance tests the population ratio, common-control dominance tests both transition coordinates. The pilot transcript can be regenerated with python3 -B critical.py. Floating sketches are historical only. No result uses the preliminary floating hull.

The [study comparison](cross.py) reads the five adjacent CSVs and imports no main-study code. All 1,004 lower-cover signs match. For all 2,008 calendar applications, the study’s printed integer intervals contain the independent gap and peak enclosures, peak dates agree and the eight summary rows reconcile. The largest discrepancy over 472 hazard rows is below 5.0 × 10⁻¹¹ percentage point, consistent with decimal rounding. These checks establish conditional arithmetic. They cannot validate an unobserved history law or provide sampling inference.
