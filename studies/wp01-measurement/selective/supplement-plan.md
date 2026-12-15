# WP01-S · Two calibration checks after the primary run

**Exploratory only.** The v1.0 protocol was posted at [bc79fd8](https://github.com/dont-look-up/economics-of-accelerating-intelligence/commit/bc79fd872fadcbc25dd891e44b57060bac2e5122) before analysis. The eleven initial tables are fixed in `BASELINE.sha256`. This note is dated and hashed before executing the following two additional algorithms, after seeing those tables and assessing computational feasibility. It is a local audit record without third-party time attestation. Neither exercise replaces a registered endpoint, changes the primary six-ordering family or licenses a deployment recommendation.

## A. A directional rank check on the original threshold

The six-band family with 25 unidentified block assignments gave a vacuous projected incidence interval. Can a single directional statistic exclude any part of the upper tail? Following the rank-inference literature including Caughey and coauthors and Du and Li, build a separate conservative bound on the fraction saving at least 20%. This direct argument uses only one endpoint. Its coverage is pointwise for this fixed procedure under the conditional design assumptions in `design.md`. Its post-result selection means it is not valid to use it as a fresh confirmatory test or combine favorable parts of two reported intervals.

Set `X=4 T0` and `Y=5 T1`. Saving at least 20% means `Y≤X`. In a fixed fair subset with l control and h permitted assignments, m=l+h, define

    D = max_t [ h #control(X≤t) − l #permitted(Y≤t) ].

The maximum includes zero. For any r failures of `Y≤X`, replacing permitted outcomes by their unobserved X under control can lower D by at most `l K` where K is the number of failures assigned permission. On those common X ranks, assigning h permissions uniformly gives a random bridge with one-sided maximum `U=max_k(h k−m s_k)`. The number `s_k` counts permitted among the first k. Fixing a tie order before assignment only enlarges this maximum. Thus `D≤U+l K`. K has a hypergeometric law and can be conservatively bounded as though all r failures in the whole frame were in the fair subset, truncating at m. K and U need not be independent.

For each possible h calculate a critical value by enumerating error splits `a=0,.001,...,.050`. Take the smallest `q_U(1−a)+l q_K(.95+a)` where q is the least integer covering the indicated probability. This choice uses only design quantities and r. The union bound at the selected split gives a one-sided 95% test. Include as a check the simpler deterministic `K≤min(h,r)`. Invert by finding the first nonrejected r at each split of the 25 block assignments and retain the smallest such r across splits. Simultaneous inversion follows because rejection at the true r would be necessary to report too high a lower bound on r.

At each split remove the smallest observed control X and largest observed permitted Y among the candidate arbitrary assignments. This minimizes D over their identities at every threshold. Permit all missing controls unlimited review time and all missing allowed outcomes zero review. These choices also minimize D. Report the first nonrejection for this case, plus the arm-mean point convention and the all-fair scenario as references. No assumption makes arm-mean replacements invariant under reassignment. Keep a vacuous interval if that results.

## B. How informative is a positive subgroup lower bound?

Within-developer plug-in lower bounds were positive, while the pooled lower bound was zero. A narrow cell can make unmatched samples look different even without treatment effects. Use the complete initial-time endpoint only. Take each observed duration as both potential outcomes. Hold the original two arm counts within each developer fixed. Hypothetically reallocate labels uniformly within developer. Repeat for developer by forecast-rule cells on their overlap. This calibration is a counterexample under an explicit assignment model. It is neither the exact unreleased trial protocol nor a significance test of the actual data.

For each cell with n0 control and n1 permitted, compute the exact distribution of the smallest empirical fraction saving 20%. In order of thresholds t, accumulate `n0 #permitted(5 T≤t) − n1 #control(4 T<t)`. Process additions before subtractions at a tie. The nonnegative peak divided by `n0 n1` equals the threshold matching lower bound. Use a dynamic program retaining the number assigned, bits for rows with just one endpoint processed and the running peak. Verify by exhaustive assignment of small examples, including ties. Combine independent cell means and variances using the same issue weights as the observed overlap estimates. Report mean, standard deviation and observed lower bound. True individual savings are zero by construction.

## Computational checks and stopping

Verify the one-sided recursion, hypergeometric quantiles, block deletion and null calibration against small exhaustive designs including ties. Quantities based on exact counts and ranks must agree exactly. Compare real-valued outputs to absolute 1e-8. Halt on any discrepancy until documented. Do not try other endpoints to find a stronger positive result. No Monte Carlo uncertainty.
