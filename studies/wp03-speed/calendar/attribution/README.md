# Which changes in the calendar matter?

**WP03-C · Mechanism appendix C6**. The question concerns a hypothetical jobless entrant who faces the published US employment status flows. The timing and direction of a change in those flows matter even when the number of entrants cannot affect the labour market. The [dated design](design.md) records our knowledge of the overall timing results when we specified the decomposition. [Inputs](../data/manifest.csv) · [Original calendar design](../design.md) · [Reconstruction and objection](review/README.md).

## A schedule selects a set of cohorts

Compute the expected restricted time to the first recorded job for entrants starting in each of 310 consecutive months. In each 60-month window take the middle twelve cohorts' mean and subtract the mean across all 60. The difference also equals a weighted sum of the negative second differences of the 60 waits. The weights are strictly positive inside the window and sum to 144. This follows by writing the 60 waits as an initial level, a linear trend and a sum of hinges. Level and trend cancel. The contrast on a hinge at offset j gives the negative of the weight at j. The [audit](review/README.md) gives a second derivation and verifies the identity on every basis impulse.

## Which rates move together?

Pool the observed counts by origin from January 1995 to September 2025. Split each row out of unemployment (U) or nonparticipation (N) into the job probability and the chance of U conditional on no job. All rows used here have strictly positive probability of no job. Transfer each of the four calendar series from the constant reference to its observed path in all 24 orders, recalculating waiting times for all combinations. Average each series' increments over orders.

* In 197 of 251 starts the employment probability out of U makes the largest individual contribution by magnitude. Its sign coincides with the full gap in 241. Moving this series alone has the same number of agreements. A pooled reference ending December 2007 changes the leading component on three dates.
* For 188 absolute gaps at or above a tenth of a month, the corresponding counts are 165 and 187. The exception in March 1999 is informative. The U job probability alone implies +0.016 month. Once all the series move, the answer is −0.127. Conditional movement into U among those with no job from U contributes −0.156.
* Under the original coding for December 2006 the U job term contributes +1.147 months and the other U term −0.478. These terms can exceed the total of +0.708 because employment and participation move together.

## Response to the independent check

The internal reviewer changed the order in which probabilities are **defined**, separately from the 24 orders in which they are introduced. If one first splits off those staying in the same state, the other rate becomes the chance of employment among movers. The origin of the single largest term changes for 44 starts. We accept the objection to interpreting any single term as a unique underlying driver. We carry the check with whole rows into the article. In the two-row calculation the U contribution exceeds the N contribution in magnitude for 191 starts, including 161 of 188 above the materiality cutoff. Each row then moves as a unit. The two contributions are invariant to re-expression inside the row. Even the sum of the two U terms in the original decomposition can differ from that grouped value because interactions are shared differently. The [derivation and direct comparison](review/README.md) make this difference explicit.

## Files and offline tests

With Python 3.11 or newer and assertions enabled, run in this directory

    shasum -a 256 -c DESIGN.sha256
    python3 -B -m unittest -v
    python3 -B review/verify.py

The tests rebuild all six primary tables in temporary storage. The second program replays the separate implementation and checks all 21,430 reported fields. Their largest numerical disagreement is about two trillionths of a month. The independent implementation uses the same data and status definitions. Neither calculation checks the appropriateness of these transitions for displaced workers. See the [external restriction](../validation/paper.md) for a failure.

| File | Unit or key |
|---|---|
| [curve.csv](curve.csv) | Birth month, time in months and centered second difference. |
| [kernel.csv](kernel.csv) | Offsets 0–59. Divide both weight columns by 60. |
| [masks.csv](masks.csv) | Both references, starts and 16 gaps in months. Bits from least to most significant are U to E, N to E, U split, N split. |
| [channels.csv](channels.csv) | Reference-only gap (base_gap), actual gap, one-series gap, leading term and four mean contributions with their extremes over orders. |
| [reference.csv](reference.csv) | Here base_gap denotes the full observed gap under the main reference, shared by both decompositions. The other columns compare the references, including the largest shift in months. |
| [summary.csv](summary.csv) | Counts, mean absolute and signed contributions, ranges and sensitivity to order. The singleton is a separate change from baseline. |
