# Two unseen months and a known endpoint

C3 and C3b · Technical supplement to WP03-C · 15 December 2026 UTC

A missing transition can hide an arbitrary change in who is employed. Even with two unrestricted missing transitions, the **last two recorded months** imply an unusually strong restriction on the dates of job loss. This section tests a specified transport model. No population effect of AI is estimated. See the [initial design](design.md) and the [timing amendment](concentration-design.md).

## Observation and clock

The [BLS August 27 release](https://www.bls.gov/news.release/archives/disp_08272026.htm), Table 1, gives the January 2026 survey status of US residents age 20 or older who lost a job of at least three years' tenure in 2023–25 for qualifying economic reasons. There were an estimated 3,324 thousand. See [target](target.csv) and [source audit](sources.md). Percent employed (E), unemployed (U) and outside the labor force (N) are 66.1, 18.3 and 15.7. They sum to 100.1. Dividing by the sum moves the E entry to 66.034%, which would round to 66.0%. We therefore report **two** tests. One keeps the previously used normalized point. The other accepts any distribution consistent with the three printed figures under closed nearest-tenth rounding. The latter target is a triangle with vertices subtracting 0.05 percentage point from two coordinates at a time.

A person enters U in the month of loss (lag 0) or one month later (lag 1), then experiences all subsequent monthly transitions, including the survey transition. A person whose assigned status falls in the survey month makes zero transitions. Each later job can end. All monthly rows come from [the same seasonally adjusted flow vintage](../data/manifest.csv) as the main exercise. Both October and November 2025 rows are unobserved. All people passing through the same origin and date must experience one common row, irrespective of date of displacement. The location of the 36 calendar months of loss is known. The distribution among them is unknown.

## The last two months

Start with **no** restriction on either missing matrix. Call the observed December and January matrices D and J. Let b and c be the fractions first assigned U in December and January respectively. Let w be the November E,U,N mass of everybody assigned a status by November. Write e for unit unemployment. The survey distribution must obey

    y = (w D + b e) J + c e.

The point of this identity is the converse. Let m = 34 − lag be the number of loss dates that lead to an assignment before November. Without a date cap, allocate w to earlier entrants, make every November row w divided by its sum, and assign no new worker in November. Earlier observed transitions can remain fixed. If c is positive the clock must allow a January assignment. The December **loss** share is b under lag 0 and c under lag 1.

With each calendar weight capped at k, the sharp extra restrictions are b ≤ k, c ≤ k, wE + wN ≤ m k, and sum(w) ≤ (m+1) k. Necessity follows by counting the allowed dates. For sufficiency place the smaller of k and wU into U in November. The residual is distributed uniformly over m earlier dates. Set each November row to the residual distribution normalized by its total, or any row if the residual is zero. This constructs common rows and satisfies the cap. Both D and J are invertible in the fixed input. Eliminate w by solving two three-by-three systems. Optimize each linear objective over b, c, k and, under rounding, two target coordinates. The [certificates](concentration.json) include the attained solution and nonnegative multipliers of the active constraints whose sum, weighted by the multipliers, equals the objective up to its optimum. All operations before display rounding are rational.

| Clock | Target | Admissible December loss share | Minimum possible largest monthly share |
|---|---|---:|---:|
| lag 0 | divided by sum | 22.6244–33.0496% | 22.6244% |
| lag 0 | any rounding | 22.4904–33.0868% | 22.4904% |
| lag 1 | divided by sum | 0–16.9025% | 5.6411% |
| lag 1 | any rounding | 0–16.9215% | 5.6076% |

Even twice a uniform share (5.556%) fails both clocks at these inputs. The narrowest miss, 0.052 percentage point, is sensitive to survey and transition estimation error. For scale only, the 34 observed linked E-to-U flows total 53,336 thousand transitions. December accounts for 1,651 thousand or 3.10%, and the largest observed month, May 2025, accounts for 1,805 thousand or 3.38%. These broader flows count repeat transitions and lack the displacement, tenure, age and survey conditions of this exercise. The two missing months also change the denominator. These numbers cannot bound or substitute for displaced-worker calendar weights.

A further timing sensitivity follows by comparing intervals. Changing the convention for **all** persons is enough to make the two admissible December intervals disjoint. A mixture of conventions is a different model. The interval is a requirement of the proposed mechanism and the chosen clock, not an estimate of actual December losses.

## How much can the two missing rows change?

Let B be the observed origin-specific pooled September and December transition matrix, a reference chosen for this sensitivity. Each missing row independently lies in a total variation ball around the corresponding B row. Both missing dates have the same radius and can have different rows. Among three probabilities this distance is the largest absolute coordinate difference. For the normalized survey point, the immediate U model with free dates misses by **17.530** percentage points of total variation if the radius is zero. The discrepancy remains **11.081** points at radius 10 and **1.901** at radius 20. The first compatible radius is between **22.829347479 and 22.829351490** points, or **22.721045525 and 22.721049536** for any rounded target. See [results](results.csv) for machine endpoints after the final outward guards.

This is a conditional sensitivity, **not a reconstruction** of October or November. Hiding October and November in each year 1995–2024, the maximum departure from the same interpolation is 6.065 points (November 2024, U). These are like-calendar comparisons. They do not supply a confidence interval or a bound for 2025. Changing the center to September alone yields 23.65 points and to December alone 22.29 for the main normalized comparison.

Starting in U or N gives the same threshold as U alone. Immediate E or U fits the target at zero radius when dates and initial shares can vary freely. Conversely a flat distribution of 36 loss dates and U entry still misses the normalized target by 3.548 points even with unrestricted matrices, or 2.053 at lag one. No parameter choice was selected in response to these results.

## Proof and replication

At a fixed radius, form the polygon of status distributions at the end of September from the allowed earlier dates. Advance the polygon one month at a time. In three states every allowed row is a simplex cut by upper and lower coordinate bounds. Maximize a linear score by filling the highest-valued coordinate first up to its upper bound, then the second and third, starting at all three lower bounds. The same ordering works for every origin. Six orderings therefore suffice to trace each image polygon. Add a new allowed point for each arriving status, or its fixed share under uniform timing.

Why is a convex hull valid when different policies are used at its vertices? Given a mixture of paths, add the flows out of each origin at that date and divide by the sum of incoming masses at that origin. These normalized common rows are convex combinations in the same boxes. They reproduce the next mass vector. At an unvisited origin any allowed row works. Induction gives a single sequence of common matrices. Taking the convex hull of the differences between the survey and reachable polygons, distance to zero is the minimum required TV. A bounded score a in [0,1] with minimum survey score above maximum model score certifies separation.

The forward code brackets a first feasible radius with outward guards. An independent backward calculation enumerates row-box vertices with exact fractions at the saved scores. An exact positive separation proves infeasibility. The upper side uses saved basis labels, recomputes the corresponding path vertices, solves for mixture weights exactly and explicitly reconstructs both common matrices. Thus tiny tolerances in the search cannot turn an infeasible bracket into a reported feasible point. The tables between bracket endpoints are floating calculations. The cap calculation is a separate exact linear program.

From this directory use Python 3.11+ with assertions enabled.

    python3 -B gap.py
    python3 -B verify.py
    python3 -B concentration.py
    python3 -B -m unittest

The first and third commands rewrite the five derived files. Tests regenerate them in isolation. In results.csv columns min_tvX_pp use X in percentage points of per-row radius. All saved scores, rows and weights in proof.jsonl use fractions. A zero-radius pair has identical sides. A case excluded even at 100 points has only a lower certificate. In concentration.csv the first loss share is repeated m times. The final three masses refer to assigned statuses, with the January column equal to zero at lag 0. The last column converts the clock back to the December loss share. Vectors in concentration.json follow equations() in concentration.py. All percentages use one person as total mass. No design-based uncertainty or probabilistic frequency over missing months is attached.
