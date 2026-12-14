# RD-01 · Adversarial review of the identification strategy

**Review date:** 14 December 2026. **Status:** Internal AI-assisted methods review. A separate Codex agent received the program brief, pilot and earlier discussion, including suggested priorities. It independently reconstructed the arithmetic. Shared context and model family preclude blind review or independent human peer review. This review assesses design choices and the historical pilot, not later manuscripts.

**Recommendation.** Keep the original demonstration as a regression test. Make measurement feasibility the first empirical decision. A controlled theoretical study of timing can progress in parallel, provided it states just how little a timing contrast alone identifies.

## R1 · The peak ordering is a theorem under the pilot assumptions

The [archived protocol](https://github.com/dont-look-up/economics-of-accelerating-intelligence/blob/cfdc49ecb9342c254ad63d740be3403b09294736/research/protocol.md) specifies 12 versus 48 months. The original [brief, section 2, question 1](https://github.com/dont-look-up/economics-of-accelerating-intelligence/blob/cfdc49ecb9342c254ad63d740be3403b09294736/RESEARCH_BRIEF.md) asks about one versus five years. The 60-month *observation window* does not supply a 60-month ramp. The README correctly describes the implemented 48-month comparison and the fixed-hazard caveat. Preserve it as a historical version.

More generally, let S(a) be the probability of remaining out of work a months after displacement, S(0)=1, and x(s) a nonnegative inflow at date s. Assume S is common across cohorts, fixed with respect to the schedule and has a finite sum. Interchanging nonnegative sums yields

$$
U_t=\sum_{s\le t}x_s S(t-s),\qquad
\sum_{t\ge1}U_t=\left(\sum_s x_s\right)\left(\sum_{a\ge0}S(a)\right).
$$

For n consecutive equal inflows totaling D, the peak is D times the mean of the first n survival terms. During the ramp the sum gains a nonnegative term each month. Afterward no cohort grows. This mean weakly declines with n because S is nonincreasing. Peak equality can occur with flat survival through the longer ramp. With geometric survival and positive re-entry it declines strictly. A failure of this strict ordering in the original positive-coverage case would diagnose a specification or implementation error. The stronger point is that introducing arbitrary duration dependence alone cannot overturn the lifetime equality under the stated assumptions. With permanent non-reentry the undiscounted lifetime sum can diverge.

## R2 · Window bias and a common hiring shock

The independent check uses D=0.1, a 0.1 monthly re-entry probability, a unit cohort and first re-entry opportunity one month after displacement. All values are synthetic. Stock columns are percentages of initial cohort. Sums are months per initial cohort member. Each row has lifetime sum exactly one, adding the remaining nine times month-60 stock in shares.

|Months of inflow|Peak %|Month 60 %|Sum through 60|
|---|---:|---:|---:|
|1–48, archived|2.07008|0.58465|0.94738|
|19–30, archived|5.97975|0.25349|0.97719|
|1–60, corrected slow|1.66367|1.66367|0.85027|
|1–12, same start|5.97975|0.03805|0.99658|
|25–36, same midpoint|5.97975|0.47698|0.95707|
|49–60, same end|5.97975|5.97975|0.46182|

The aligned-midpoint comparison has peak difference 4.31608 percentage points and a positive truncated cumulative difference. Aligning the end date makes that truncated difference negative. Neither statistic estimates a loss in utility. Discounting, wage losses or convex social costs would define distinct estimands.

**Counterexample.** Use the corrected slow and midpoint-matched fast paths. Both have mean inflow date 30.5 and cumulative coverage 6.1 exposure-months at coverage 0.2. Change re-entry only at month 37 from p to q for both paths. The old stock changes the next stock by (p−q) times its size. This perturbation subsequently decays geometrically. Let F and L be the fast and slow stocks and W the lifetime stock sum. Then

$$
W_F(q)-W_L(q)=\frac{p-q}{p}\left(F_{36}-L_{36}\right).
$$

The quantity in parentheses is positive. Both signs therefore occur without any interaction between jobseekers.

|Month 37 re-entry q|Fast W|Slow W|Fast minus slow|
|---:|---:|---:|---:|
|0.05|1.029899|1.008146|+0.021753|
|0.10|1.000000|1.000000|0|
|0.15|0.970101|0.991854|−0.021753|

A shared calendar shock interacts with different stocks at risk. Holding the macro path fixed across scenarios leaves that interaction intact. Before attributing differences to congestion, vary launch dates over common historical cycles, report a calendar-only null and compare with a model that also allows vacancy responses. Include every launch date in the prespecified window. A single shock placed for illustration has no estimated probability.

## R3 · Population and displacement outside the observed cohort

The denominator includes only the original employed cohort. It excludes new entrants, other jobseekers and nonparticipants. Suppose each extra placement displaces another applicant from a fixed number of jobs. The cohort can recover faster with zero gain in total hiring. With newly created positions the same observed cohort history can coexist with higher total hiring. Record vacancy creation, fills, unsuccessful applicants, entrants, separations, participation and external hires before inferring aggregate unemployment effects. Permanent re-entry also removes repeated automation by construction.

## R4 · What was independently checked

The original five tests passed, the reference run completed, and all eight archived checksums matched in an isolated extract of the initial tree. The check below reconstructs each month from the survival of each inflow using exact rational arithmetic without importing the simulation. It verifies all 244 monthly records to 1e−12 and 20 sensitivity rows within half a last printed unit at seven decimal places, including first-peak dates. Run from the series root with Python 3.10+ and an existing pilot checkout or worktree as the optional argument.

~~~sh
python3 series/reviews/check_pilot.py
python3 series/reviews/check_pilot.py /path/to/pilot-checkout
~~~

The historical tree ID was a939bd92dd8bf8ed35d78365274e32f7ea428c34. The [public pilot snapshot](https://github.com/dont-look-up/economics-of-accelerating-intelligence/tree/cfdc49ecb9342c254ad63d740be3403b09294736) preserves the old layout. The archived Makefile checks the stored run record, it does not regenerate the timestamp or prove causal validity. For reuse, derive chart labels, bounds and observation months from configuration. The archived chart hard-codes a 10% rate and its output code assumes at least 60 months. Keep the historical files intact.

## R5–R7 · Challenge to the portfolio

|ID|Challenge and rival priority|Evidence that would change the recommendation|
|---|---|---|
|R5|Leading with WP03 rewards tractability. The fixed-inflow experiment leaves the conversion of task adoption to separations unrestricted. Prioritize a WP01 measurement audit. Give WP02 priority if usable linked worker and employer records are available.|Move WP03 first as a theoretical paper if it distinguishes mechanisms that fit the same calibration moments and specifies an observable separating prediction. Otherwise retain it as a methods supplement.|
|R6|Two national series and a bilateral flow demonstrate access. Trade values can increase under higher demand, rising prices or reclassification. An importing country may also re-export the service. A global effect requires more than a partner label.|Move WP05 forward if consistent bilateral product definitions, pre-shock weights, exposure validation and a credible disruption contrast survive price, currency, common-demand and destination checks. Report coverage lost to missing partners and sensitivity to excluding a dominant importer.|
|R7|A closed WP07 feedback model can reproduce its assumed acceleration while fitting the same short trend as a saturating process. Passing that path into WP06 or WP08 multiplies shared assumption risk.|Keep WP07 as a stress module until research inputs and subsequent efficiency gains can be measured separately over a held-out period. Delay integrating WP04–08 until income flows, foreign ownership and government balance sheets reconcile. Run favorable and adverse paths through the same accounting checks.|

The critical sequencing decision concerns the weakest empirical link. If validated task data remain unavailable, bound their conversion to net hours, publish the limits and pursue the analytical counterexamples. Do not select an unmeasured mapping because it produces an interesting threshold.
