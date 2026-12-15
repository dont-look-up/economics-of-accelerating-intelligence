# Same monthly flows, different job histories

**WP03-C4 · Technical appendix to the calendar study · 15 December 2026 UTC**

Suppose we know the status transition probabilities in every month perfectly. Can we conclude whether compressed displacement increases waiting to the next job? We give a counterexample and a positive result. A single change in the allocation of jobs within observed statuses reverses **86 of 251** timing comparisons at once, without moving any aggregate conditional row. Yet a higher peak under faster entry survives throughout this family **when the same rule applies across dates**. Scheduled changes of the rule can even reverse the peak. Overlapping historical dates are model inputs. Counts of cases are not estimated probabilities of economic disruption.

[Primary plan](design.md) · [External history plan](linked-design.md) · [Survey fit plan](pooled-design.md) · [Transport stress](transport-design.md) · [Peak plan](peak-design.md) · [Band amendment](band-note.md) · [Sources](sources.md) · [Computation and proofs](methods.md).

## Main comparisons

Uniform losses over 12 months versus 60 at a common midpoint, identical total losses, one hypothetical entrant per unit mass. Every entry starts in employment before displacement and in unemployment in the loss month. That month counts. Measure waiting until first observed employment, up to 60 observations including entry. For survey status, restore later job losses and returns. In the table, comparisons count sign changes relative to a first-order model. The last column counts changes in the size of the contrast regardless of sign.

| Allocation parameter | Reversed | Opposite result over 0.10 month | Contrast moves by ≥0.10 month |
|---:|---:|---:|---:|
| −1 | 24 | 2 | 82 |
| −0.75 | 18 | 0 | 65 |
| −0.50 | 12 | 0 | 14 |
| −0.25 | 5 | 0 | 0 |
| 0 | 0 | 0 | 0 |
| +0.25 | 4 | 1 | 30 |
| +0.50 | 22 | 7 | 73 |
| +0.75 | 46 | 26 | 136 |
| +1 | 73 | 33 | 177 |

Positive parameters allocate a larger fraction of next-month jobs to people working one month before their current nonemployment. A compensating reduction applies to others in the same observed state. The median among the slow schedules changes from 10.29 waiting months at zero to 1.11 at +1 and 11.52 at −1. Interpreting the upper endpoint as an empirical estimate of job search would be an error. It is deliberately extreme.

The two endpoints together reverse 91 distinct contrasts. The [continuous check](continuous.json) finds **106** if the rule can be chosen separately for each window and **86** simultaneously. This distinction is about quantifiers. Four starts have two interior crossings on the positive half. At +1 the contrast vanishes in 23 starts because the first transition brings every affected entry into employment. A zero is counted separately. Requiring an opposite result exceeding 0.10 month leaves **35** individually and **33** simultaneously. The materiality cutoff is a reporting choice.

The main example is not driven by the initial aggregate stocks. Replacing the population in the first month with equal shares retains 24 and 73 endpoint reversals. Rebuilding reverse employment probabilities separately from each dated flow table gives 24 and 70. Starting as an anonymous person in U rather than a new entrant from work gives 4 and 54 in the coherent benchmark. These checks change the model or the population and cannot be pooled.

## Why the peak has a different answer

With any one rule fixed throughout the calendar, the smallest fast-minus-slow peak gap across all windows and parameters is between **4.5860 and 4.5961 percentage points** of the hypothetical cohort (outward display). An upper witness starts in November 2004. Its slow peak occurs in October 2009, its fast peak in October 2007. Their difference compares two maxima. Neither peak measures national unemployment.

The proof also gives a sufficient range allowing the parameter to vary by month and by origin. No negative peak gap is possible in the specified family at absolute parameter up to 0.37974. This is a conservative sufficient condition. At 0.37976 the same relaxation already approaches its limit. Failure of a sufficient condition supplies no counterexample.

For a counterexample choose the positive endpoint exactly on the twelve first-transition decisions for the compressed entries and the negative endpoint otherwise. Apply the same calendar to every member of both schedules and the background population. If the high interval is moved with each comparison, 251 of 251 gaps are negative, with magnitudes 4.46–13.40 points. The example does **not** give one calendar reversing all 251. Fixing the interval at the first, middle or final start instead reverses 2, 4 and 2 comparisons. Lowering the switching amplitude to 0.75 gives no reversal in the aligned experiment. In the January 2009 start chosen for its especially large negative result at full amplitude, 52/64 is the first tested step producing a reversal. [Full grid](switch-paths.csv) · [Switch amplitude](onset.csv) · [Sufficient band](bands.csv).

## Can a single history rule fit the surveys?

With unrestricted date probabilities within each wave the measured distance can be small even when the implied dates are implausible. At +0.5 three of thirteen survey compositions are feasible, yet January 2010 misses by 8.69 points. Optimizing one common parameter against the largest survey discrepancy gives the following [global bounds](pooled.csv).

| Status at loss | Surveys | Minimum largest TV error in pp | Lower bound with survey rounding |
|---|---|---:|---:|
| U after E | All 13 | 5.90267–5.90274 | 5.85267 |
| U after E | Omit January 2010 | 3.41967–3.41976 | 3.36638 |
| E or U | All 13 | 0.06701–0.06711 | 0.02028 |
| E or U | Omit February 2000 | 0 | 0 |
| E or U | Omit January 2010 | 0 | 0 |

A near-minimizer in the U model assigns all losses in the January 2010 survey to two months, September and December 2009. The small E-or-U discrepancy is vulnerable to ordinary date or survey error beyond rounding. These are deterministic restrictions from selected observations on the same CPS system. No model was selected for prediction on the basis of this fit.

## What linked observations add

If rates use the same calendar weights within each group, current E/U/N alone requires at least an 18-point maximum miss in the reported 1994–2016 US history table, even after rounding. Remembering employment one month ago leaves 11 points, using the exact previous status leaves 7, and remembering employment versus no employment at both prior dates leaves 4. The latter two partitions need not be nested.

Even allowing each published history to select its own most favourable month does not rescue the first extension. In the sequence E–U–N, the published next-month employment rate is 25%. Outside the labor force now and not employed one month earlier, the entire such stratum could have at most a 6.12% rate under the linked aggregate rows. Respecting even the 24.5% lower display edge would require shifts of at least 13.82 points in a common absolute tolerance on next-employment probability and stratum share. Distinguishing U from N last month removes that particular upper-bound contradiction but E–N–N still misses by at least 10.24 points. This comparison assumes that the adjusted flow population can represent the four-month matched panel. It does not establish which measurement or behavioral assumption fails.

## Reproduce

From this directory with Python 3.11+ and assertions enabled, using the fixed files in the adjacent calendar directories, run

    python3 -B replay.py

The complete replication regenerates twenty files in a temporary directory, compares the bytes and performs thirteen tests. A shorter version, `python3 -B replay.py --quick`, omits regenerating the six peak and band files but still checks representative interval bounds and switch examples. The individual scripts rebuild their corresponding tables in place. They have no network, nonstandard Python packages or random seeds. The original calculations used Python 3.14.1. Exact comparisons include floating-point display fields. A different interpreter or platform may require numerical rather than byte comparison. See [methods and field definitions](methods.md) for units, certificates and failed attempts.
