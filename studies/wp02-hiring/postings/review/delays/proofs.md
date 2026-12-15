# Certificates and adversarial tests

These arguments apply to [P2](../../delay-design.md), [P3](../../cohort-design.md) and [P4](../../bridge-design.md). Unless indicated otherwise, levels are monthly arithmetic means, obtained from the seven weekday sums of new advertising and the number of calendar days. A common index scale cancels. The six markets have equal weight. Let S and I denote software and installation. The favorable direction raises the end-to-start growth of S relative to I. Swap the direction for minima. Keep every denominator positive, taking limits when necessary.

## P2 · A certificate using polynomial coefficients

Two delay laws whose total variation is at most r share at least \(1-r\) mass, since the sum of their coordinatewise minima equals one minus their total variation. Extract exactly that much shared mass. This represents the laws by three independent simplex coordinates for the shared part and the two residuals. Omit any zero-weight parts.

In one market form the six end-S and start-I levels \(N_i\), and the six start-S and end-I levels \(D_i\). Each is positive affine in the three simplex coordinates. The objective is \(\prod_i N_i / \prod_i D_i\). For the opposite direction exchange the two vectors. The mean log change is the log of the product across markets divided by 18.

**Elimination.** Move weight in any one simplex from lag j to k. The directional derivative of the log objective is

\[
\sum_i \Delta N_i/N_i-\sum_i \Delta D_i/D_i.
\]

Each signed numerator is constant along the entire feasible product domain. Bound each term below by using the largest attainable denominator for a positive term and the smallest for a negative term. Those ranges come from vertices. If the sum is nonnegative, moving the weight cannot hurt. Repeat after removing dominated choices. The implementation stops if the remaining domain has more than one nontrivial simplex. In the actual grid at most a triangle remains. At the two pre-period threshold endpoints all six maximizers reduce to points.

**Remainder.** On the surviving simplex each level is linear in barycentric weights. Expand numerator and denominator products as homogeneous polynomials of the same degree. The ratio at any point is a weighted average of the ratios of matching coefficients, with weights proportional to denominator coefficient times monomial. Denominator coefficients are strictly positive. Use the largest coefficient ratio as an upper bound and the largest attained vertex value as a lower bound. Bisect a longest edge if the gap is too large. This argument also works for each piece of P4A below. Exact arithmetic tests a product against one before displaying logs.

For the 0–3 pre-period comparison the final bracket has endpoints \(5676299/8388608\) and \(1419075/2097152\). In AU the common lag and residual S lag are both 2 and residual I is 3. For FR the triple is (2,2,1). In CA, DE, GB and US it is (3,3,0). Everything here varies independently by country. A figure near 0.677 therefore imposes a ceiling on the most separated market. It does not estimate an average delay.

## P3 · Conservation and the order of aggregation

A cohort t can contribute once at any date in \([t,t+L]\). Rank its destinations 1 if in the favored window, −1 if in the disfavored window and zero otherwise. Choosing the largest rank maximizes the numerator and minimizes the denominator jointly, even if a cohort can reach both disjoint windows. The favorable destinations therefore cover all eligible cohorts of the first window. Only compulsory cohorts of the second enter it. Given the resulting flexible totals and q, a stationary mixture produces a denominator-weighted average of pure-lag growth ratios. A pure lag suffices for each occupation separately. The code also verifies 64 small cases by exhaustive enumeration.

At q = 1 a zero compulsory total can make the ratio unbounded. Mix the extremal routing with a small positive share of no delay to approach the endpoint with positive denominators. Nestedness in q follows because part of any stationary schedule can be relabeled flexible and routed identically. Interpolating feasible schedules fills intermediate positive ratios. These conclusions concern ratios of sums. Changing the order of averaging and taking logs generally changes the answer.

## P4A · Preserving the monthly functional

For a favored quarter and L = 3 there are six eligible input cohorts. Let their flexible masses be \(c_0,\dots,c_5\) in chronological order. With fixed stationary contributions \(b_j\) to the three destination months, every desired flexible vector z must satisfy

\[
\sum_j z_j=\sum_i c_i,\qquad
(c_0,0,c_5)_j\le z_j\le \sum_{i=j}^{j+3}c_i .
\]

These bounds suffice. Cohorts 0 and 5 must use the first and last slots. Send cohort 1 to the first slot up to remaining demand and send its residual to the middle. Mirror this for cohort 4 and the last slot. Either residual alone fits in the middle by the opposite endpoint's upper bound. If both have residuals, their sum fits by total mass. Cohorts 2 and 3 reach all slots and fill the remaining gaps. Flexible cohorts can avoid the disfavored quarter because it has just three months and all lags from 0 through 3 are allowed. The two relevant sets of eligible origins are disjoint.

Maximizing \(\sum_j\log(b_j+z_j)\) subject to this box and total condition equalizes the unrestricted final levels. Concretely, clip a common level to the three intervals \([b_j+\ell_j,b_j+u_j]\), choosing it to attain total mass. The first-order marginal returns \(1/(b_j+z_j)\) give sufficiency by concavity. Each resulting level is monotone in every component of b. Raising any baseline weakly reduces required flexible inflow at a given common level, so the clearing level can be chosen weakly higher. This bounds optimal levels throughout a stationary simplex by solving the clipped problem at the coordinatewise baseline minima and maxima.

By the envelope theorem, or directly by differentiating with the unique maximizing z held fixed, the stationary shift derivative is the P2 expression with these optimized numerator levels. The disfavored window contains only stationary inflow. Elimination leaves at most two possible lags in each actual solve. Along an edge, enumerate the three slots' lower, free and upper statuses. At fixed statuses the common level and attained monthly levels are affine. A flat interval of common levels can use a boundary slot at equality. [The verifier](bridge.py) checks coverage of the entire edge, actual feasible routings and coefficient bounds on each piece. The 16 directed grid products have coincident rational inner and outer values. No subdivision was needed.

The main crossing bracket is \(80733/1048576\) to \(645865/8388608\). Both rational signs were resolved strictly. At q approaching one, the disfavored quarterly monthly levels can all approach zero while positive flexible inflow is spread across all three favored months.

## P4B · A uniform bound independent of the chosen q grid

For one window W the ratio of the two total occupational signals is a denominator-weighted average of the stationary and flexible ratios. If common flexible timing contributes zero to one sector it contributes zero to both, so omit that pair. An outer bound for the stationary ratio is the maximum shifted numerator sum divided by the minimum shifted denominator sum, allowing separate lags in this window alone.

For the common flexible part retain every compulsory cohort and choose a subset of optional origins. To maximize an x/y ratio, admit optional origins in decreasing order of \(x_t/y_t\), including the empty prefix if the compulsory set has positive mass. Given the resulting best R, the [certificate](common.py) verifies

\[
\sum_{t\text{ compulsory}}(x_t-Ry_t)
 +\sum_{t\text{ optional}}\max(0,x_t-Ry_t)=0 .
\]

No fractional choice can do better. Use the larger of the two component bounds in each window. Multiply the bound for end S/I by that for initial I/S and take the equal-market geometric mean. This relaxation can choose incompatible stationary lags across windows, so its bound need not be sharp. It permits any q in each market and covers tied or untied stationary distributions. The 50 main designs in [common.csv](common.csv) include lags 0, 1, 2, 3 and 6. Every upper product is below one, including after any single market omission. The same outer argument can cover overlapping origins because it optimizes windows separately. The sharp exercise below requires disjoint origins.

For the separate target solver, a tied stationary distribution maximizes a product of two ratios of linear forms. Fix the first ratio at its optimal value. This adds one equality to its simplex. The remaining ratio attains its maximum at a vertex of that slice, with support on at most two lags. Verifying all edges therefore suffices. For each claimed ceiling U, [compare.py](compare.py) checks the minimum on [0,1] of the quadratic U times denominator minus numerator, considering both endpoints and any interior minimum. It also verifies every continuous-share ceiling by the same test on the segment joining stationary and flexible outcomes. A vanishing pair at q = 1 retains its stationary ratio only as a limit.

## A sharp extension · Flexible laws separated by at most δ

Hold q fixed. Each optional cohort can either be admitted to W or miss it. Total variation at most δ implies \(|x-y|\le\delta\) for the admission probabilities of the two flexible laws. Conversely, realize any such pair by using the same two dates, one inside and one outside, assigning masses \(x,1-x\) versus \(y,1-y\). This uses exactly \(|x-y|\) total variation. Mandatory cohorts use the same feasible date. Disjoint origin sets permit the two windows to use these constructions independently.

For the end ratio S/I, larger x helps and smaller y helps. Hence an optimum lies on \(x=\delta+(1-\delta)h\) and \(y=(1-\delta)h\), \(0\le h\le1\). At baseline reverse roles. For fixed stationary lags all optional terms independent of h join the fixed totals. The remaining coefficient of h in numerator minus R times denominator is \(q(1-\delta)(S_t-RI_t)\). The same sorted-prefix test applies. For fixed admissions, the optimal stationary choices occur at pure lags separately in each occupation. Enumerating those lags and the two sets of prefixes therefore suffices. Feasible sets are nested in δ for fixed q. No common-q monotonicity is needed. All reported designs can implement negative growth with zero delay. Continuity on positive masses connects such a schedule to a certified positive endpoint.

The code checks feasible positive-mass schedules at the upper end of every nontrivial bracket. In the ordinary 3-month example with q = 0.077254, the exact δ bracket runs from \(4194271/4194304\) to \(131071/131072\). Read δ as a conditional restriction on flexible routing. It is neither the P2 distance between stationary laws nor a distance between whole cohort schedules.

### Open boundary at q = 1

Take the two 3-month windows in 2022 and 2026 with L = 3. Every eligible cohort can miss both windows. Admit a fraction \(\varepsilon\) of each eligible software cohort at the end and \(\varepsilon/2\) for installation. At baseline swap those probabilities. Place the remainder outside both windows. All totals are positive and within-cohort distance is \(\varepsilon/2\). Reversing the assignments gives the opposite ranking. Relative growth equals four times, or one quarter of, the ratio calculated from full eligible sets. In these data this gives 2.75670 and 0.17229 at both \(\varepsilon=0.01\) and \(10^{-9}\). The two laws can be mixed to obtain equality for any strictly positive δ. Exact common timing still precludes equality. This discontinuity requires the ability to let retained window mass vanish. A strictly positive volume floor closes that route.
