# Independent coverage extension

15 December 2026 UTC. This request arrived after the initial static approximation results had been sealed. I had seen my own shape calculations, but no other matching code, results or proposed solution. My only inputs are the primary 308 pairs recovered from the initial `first/calendar.csv`. Those paired observations have distinct tightness values. No new inputs or source data are needed. The lead specified the two samples, laws, tolerances and common-function question.

## Questions and counting units

At uniform errors of one and two percentage points, inclusive, determine the smallest number of paired **target dates** that must be removed for exact feasibility of each residual band. Use the order, order-plus-nonincreasing-f/x and hard-cap families from the first protocol. Use both the full paired sample of 308 and the 284 pairs outside calendar years 2020 and 2021. Keep the constructed ratios fixed after deleting a pair. Do not recompute adjacent observations.

Separately maximize the minimum fraction covered within four phases by a **single** law of the chosen class. Use the original target windows outside 2020–21 with denominators 84, 144, 45 and 11. The 2025 gap is still excluded. A phase quota means the proportion actually within the tolerated response band for that phase. There is no separate aggregate-retention constraint in this maximin comparison. The pandemic block is unrestricted and contributes no quota. Independent per-phase fits would answer a different question.

## Procedure

1. Work with rational bands l=max(0,p−e) and u=min(1,p+e). For each of the first two laws represent any feasible retained set by the smallest lower envelope from its selected anchors. At any tightness, this gives a finite list of levels. In increasing tightness order construct a path through those lists, awarding one point at an observation precisely when the level is in its band. Consecutive levels must be nondecreasing. For the second law they must also have nonincreasing ratios to tightness.
2. Use a longest-path recursion for aggregate coverage and a componentwise nondominated count frontier for common-phase coverage. If needed use attainable bounds on quota vectors to control resource cost. A separate check of optimal aggregate coverage uses the strict partial order of conflicts and a disjoint chain cover. Every fitted set contains at most one observation per chain.
3. For hard saturation enumerate the minimum possible cap and slope setters among retained observations. Use exact support masks and select a best total and best common fraction separately. Supply explicit witnesses, attainable counts and phase scores. Verify on small synthetic samples by brute-force subsets. If simultaneous feasibility cannot be established exactly, retain the best constructive lower and justified upper bounds separately.
4. Keep the diagnostic descriptive. No sampling test, policy or intervention is inferred from these ex post deletion choices. Any unresolved numerical or identification issues will be reported.

The static input seal has digest `5c2dd324f35d5223cc6c31fc118f43bdd399e82d253bf4b00f4a9a59f138836c`. The extension will receive its own output hashes before comparison.
