# C4f referee · independent work log

Started 15 December 2026, 03:32:44 UTC. Access limited to the five assigned design or input files. Those designs include earlier C4e tests and the new proposed strategy. No other results, plans, data or code consulted.

## Before optimizing

Read the January 1995 flow as the transition into January, with its row sums defining the prior distribution. Reserve the first state for the current entrant, then track surviving older U and N. Write the survivor vector as a positive affine recurrence T(x,a), with x in the nonnegative plane and current arrival a in {0,1}. The coefficient of a in U survival has slope minus (1-r)/r times the slope on old U. The 60- and 12-month schedules have unscaled arrivals of one. Restore 1/60 and 1/12 in the comparison as (5 max F − max S)/60.

Rough floating tests in sketch.py found independent-date bounds crossing at about .56145 in May 2015. The simple common policy of minus before offset 24 and after 34, plus in between, first reversed near .79129 in April 2005. A trial broad policy with N negative only at offsets 26 to 34 crossed near .61803 in May 2015. None proves a minimum or a threshold.

## Separation argument to test · 03:34 UTC

For each start, let H be the common pre-fast prefix still waiting at 24. Compute a reachable upper convex envelope through this prefix. Up to date 23 it supplies an upper bound on S. From 24 through 34, S_t=F_t+H_t and H_t never increases. Therefore these dates cannot reverse the sign if S_pre < 5 L and H_24 < 4 L, with L a lower bound on F_35. The quick float hull in support.py passed both checks even at .62 broad and .8 common. The worst H_24 / L was about 3.504 and 3.901.

For a later slow peak the future payoff is nondecreasing in H_35 and nonincreasing in F_35 coordinate by coordinate. This follows because the old F vector enters any fixed later slow total with marginal coefficients in [0,1], while subtracting 5F_35. Thus use common plus in the shared interval if it gives componentwise least F_35 and greatest H_35 simultaneously. The preliminary calculation found the common lower hull a singleton with plus in every period. A direct certificate can compare T(x*,1) at each action on the plus trajectory by monotonicity in the old state. For the broad problem hold fixed N choices. Use plus on U through the shared interval if the trajectory with all N plus has x_U≤(1−r_U)/r_U at each date. Under fixed N this minimizes F while increasing H. We may then enumerate the 2^11 remaining N choices at endpoints, since for fixed dates the criterion is affine in each dated N survival coefficient. The post-overlap maximum is a maximum of affine payoffs, so the same endpoint argument works even after optimizing future actions. The candidate must still reproduce the actual fast maximum. Earlier dates require the separate prefix test.

For the common prefix and suffix propagate the upper convex hull of feasible states using three actions per step. For the broad version propagate a dominating point with N plus and the U endpoint chosen by the sign of x_U−(1−r_U)/r_U. Explore the resulting comparison, then verify with rigorous outward arithmetic. The first sketch used floating tolerance in hull pruning and therefore cannot certify bounds.
