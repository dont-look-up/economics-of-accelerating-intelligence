# A separation argument for overlapping release schedules

## Proposition

Define $b_m$ as the infimum of $b$ in $[0,1]$ for which at least one admissible start and one calendar with absolute controls at most $b$ give a fast-minus-slow peak gap below $-m$. Use either a control per origin and month or one common control per month. Within the [C4 family](../persistence/methods.md) and the finite US calendar, the lower and upper fractions in [threshold.csv](threshold.csv) bracket $b_m$ for $m=0,0.01$. The analogous claim holds for the restricted start set in [exclusion-result.csv](exclusion-result.csv) at $m=0.01$. Both claims are about an infimum. A strict inequality need not hold at its infimum.

We give a proof with finite certificates. Its key step is a comparison at **one** fast date, followed by taking the two actual maxima for the counterexample. Optimizing a maximum by testing only control vertices can give a false negative. See the short [independent counterexample](review/review.md).

## Reduce the horizon

An entrant is counted during the arrival month and no longer counted after the first observed job or at the age ceiling. No stock can increase after the last arrival. In particular every candidate slow peak has a representative date in offsets 0 through 59, and every candidate fast peak in offsets 24 through 35. Through the last slow arrival no age ceiling has yet removed anyone. All the witness budgets here are below 1, all observed job hazards are interior, and the live probability is strictly positive. The stocks strictly decline after the last arrivals until exhaustion. Peak dates in the witness check are verified by comparing lower and upper bounds within each candidate range.

Normalize each arrival to one on active dates. Multiply the fast stock by five, and divide both stocks by sixty at the end. Write the older live vector as $x=(x_U,x_N)$, excluding today's new arrival. The next vector is

$$
T_t(x)=c\,v_{Rt}+x_Uv_{Ut}+x_Nv_{Nt},
$$

where $c$ is one or zero according to today's inflow. The two-coordinate rows give probabilities of remaining in U or N next month for a new entrant from E currently in U, an older U and an older N, respectively. In an active month total stock before this step is $1+x_U+x_N$. All rows are nonnegative, and the two old rows are substochastic. Thus a nonnegative increase $q$ in the input cannot lower either component or add more than $\|q\|_1$ to any future total under fixed decisions. This remains true when taking a maximum over future decisions and dates.

On either half of the signed control range each transition is affine. The exact next vector is a convex combination of the vectors given by controls $-b,0,b$ with fixed input. If there are two controls the coefficients can be multiplied. No fresh entrant arrives in N, so the N contribution lies on a single ordered line segment, for which $-b,b$ suffice. The two active origin rows share their decisions across all prior entry dates, including in the population that generates the observed rows.

## Separate early and late dates

Use the fast stock at offset 35 as a lower bound for the fast maximum. Consider first a slow peak at or before offset 34. An independent upper bound on the slow stock at those dates and a lower bound on the fast stock at 35 suffice. All 251 early comparisons clear the required margins at the corresponding lower budget. This step could fail if the loose bounds overlapped. The failure alone would have no implication for the actual sign.

For a slow date at or after 35, split the old stock at 35 into two parts. Let $D$ be survivors from offsets 0 to 23 and $F$ survivors from 24 to 34, measured in unscaled arrival units. The latter are **exactly** the old fast stock in the same units, since all overlapping entrants experience identical laws. There is a fresh unit at 35 in both schedules. If $V(x)$ is the maximum slow stock from offsets 35 to 59 starting at old vector $x$, optimized over future controls and dates, then an unscaled lower bound for the gap against any of those slow dates is

$$
G(D,F)=5(1+\|F\|_1)-V(D+F).
$$

For each fixed continuation and date the slow total is affine in the initial vector with slopes between zero and one. The maximum is convex, nondecreasing and Lipschitz with constant one for the one-norm. Consequently $G$ is jointly concave, nonincreasing in $D$ and increasing in $F$. In particular adding a nonnegative vector of mass $q$ to $F$ raises $G$ by at least $4q$. The opposite signs permit a safe relaxation. Enlarge $D$ and shrink $F$ separately. This is tighter than maximizing the whole slow trajectory while separately minimizing the fast stock. It still needs an attaining timetable for the converse.

## Separate controls in U and N

Let $r$ be the share previously employed in U, $a$ its conditional probability of both recent and next employment, and $p$ the aggregate U-to-E probability. The live mass from U is

$$
c(1-a/r)+x_U\left[1-(p-a)/(1-r)\right].
$$

Its slope in $a$ is $x_U/(1-r)-c/r$. The destination split is fixed, so the same endpoint maximizes both live coordinates. For N only older workers matter and positive controls weakly increase both survivor components. Applying the coordinate maxima recursively bounds all pre-24 stocks, including $D$ at 24, and bounds $V$ for any given vector at 35. Coordinate minima give a lower path for $F$.

During offsets 24 to 34 each unresolved decision is shared. In the $D$ process no one is new and positive controls in both origins maximize this component. In the $F$ process everyone arrives at unit rate. If an upper bound for $F_U$ before a step is at most $(1-r)/r$, then raising the U control simultaneously increases $D$ and decreases $F$. Keep the upper endpoint for this origin. This replacement holds for the **late bound** against the date 35, by ordering and the subsequent monotone transitions. It need not improve the actual fast maximum. Otherwise retain the three U vertices. The N vertices are both retained. This visits at most eleven shared decisions per branch. Concavity of $G$ and affine interpolation with other controls held fixed justify removal of interior choices for the late comparison. The extension to all dates uses the separate early comparison.

At a partially fixed branch first try the relaxed separate bounds on the remaining $D$ and $F$ paths. Stop when the resulting lower bound is sufficient. Otherwise extend that branch. The recursion cap is an explicit failure condition. No reported lower certificate met the cap. The proof of ordering uses the exact survival split and exact critical ratio, with downward rounding for the ratio cutoff. The numerical envelopes allow both component bounds separately when integer roundoff makes the two maximizing indices disagree.

## One control per month

A decision common to U and N can move the two coordinates in opposite directions. Keep a convex frontier of old stocks. For an upper bound every exact point is weakly dominated coordinatewise by some convex combination of retained points. For a lower bound reverse that order. This property holds with only $(0,0)$ initially. Apply the dated affine transition to all current vertices and control endpoints, including zero. For a given control, monotonicity carries the comparison through a convex combination of states. For a given state, interpolation carries it through a convex combination of controls. Apply these statements to the exact transitions **before** replacing images by directed integer bounds.

The new frontier eliminates dominated and collinear points and points on the wrong side of a supporting segment. This is a two-dimensional monotone convex chain, tested by integer cross products. Keeping the northeast chain gives the upper property and keeping the southwest chain gives the lower property. At offset 24 retain the upper slow frontier. Advance its older part to 35 with both controls at their common upper endpoint. Separately build a lower frontier for the fast process. Check $G$ for every pair of retained points, bounding $V$ by another upper frontier. Concavity makes the smallest such lower value valid on the product of the two convex hulls. All these frontiers are relaxations. Their upper and lower points have no automatic status as joint observations.

## Search and verification

Transitions originate as exact rational values from the linked counts. [control.py](control.py) imports the outward endpoints from [peak.py](../persistence/peak.py). Both coordinates and transition probabilities have scale $S=10^{24}$. Normalized stock differences have scale $60S$. Control budgets have denominator $2^{24}$. Floors or ceilings follow multiplications by nonnegative rows. The repeated integer orientation and ordering checks need no floating optimization tolerance. Real-valued paths remain inside the propagated bounds. For the feasible upper examples the two maxima are computed in both directions along **one specified sequence**. Upper fast minus lower slow is strictly below the target. The exact lower and upper decisions do not require any independently measured joint-status data.

The value of the worst feasible gap is nonincreasing as the budget expands because its feasible sets are nested. Individual signs need not move monotonically. Our optional search starts at exploratory paths and uses bisection to propose neighboring budgets. For the separate case a path at 40/64 first suggested seven positive N choices inside the shared interval. Near the strict boundary a six-month run gave a smaller gap. At the one-point scale the six-month path failed the lower test and was replaced by the seven-month path. For the common case a first feasible timetable came from the two-coordinate frontier. After the calendar exclusions that timetable was also insufficient. Three passes improved the candidate from November 2011 to January 2010 and moved the proposed upper budget from about 0.82712 to 0.82121. [search.py](search.py) and [calendar_check.py](calendar_check.py) retain these algorithms. The reported signs depend on a complete verification at the final two endpoints, independent of where the initial search went.

## Data dictionary and audit

* **threshold.csv** and **exclusion-result.csv** supply control numerators and their separate denominator. Their slack is the smallest gap lower bound plus the required margin. A positive slack excludes every permitted counterexample at the lower budget. The witness upper field bounds the unadjusted gap at the next budget. All gap, slack and peak numerators in all files use the stated mass denominator. The lower interval endpoints are conservative. Multiple starts might have the same true threshold.
* **cover.csv** and **exclusion.csv** report the lower bounds by start. Early ends at offset 34. Late includes offset 35. In the wider case the node counts separate terminations at depth eleven, origin reductions and other branches. Unexpanded positive nodes account for the remainder. In the common case max_pre, max_common and max_post are frontier-size diagnostics before the overlap, for the fast path and after the last fast arrival. A dot means inapplicable. The exclusion is based only on the dates in offsets 0 to 59. The same population initialization and transition data are retained.
* **hazards.csv** gives the four full-sample upper examples by calendar decision month and status. Multiply direction by the upper budget. Omitted decisions use zero. Stock is that status's fraction of the background population. Recent, base and the two conditional hazards are percentages with their respective denominators. The amount transferred within status is $100w_j|a-rp|$ points of the background population. Total is its sum over U and N. The share of transitions to E reallocated is that sum divided by $\sum_{j=U,N} w_j p_j$, in percent. These descriptive diagnostics use floating point. The separate-case witness code digits 1, 4, 5 mean $(-,+),(+,-),(+,+)$ in U,N order. Common-case digits 0 and 2 mean both negative or both positive. The full order is given by the choices function.
* **transport.csv** applies the corresponding decisions to each eligible start, once fixed at the original calendar dates and once shifted to its offsets 0 through 58. **counts.csv** gives strict sign and materiality counts. Reported dates are unique within each witness path. The extrema in the counts file are displayed in points to ten decimals. The integer columns in the underlying file resolve the sign.
* [Tests](test_controls.py) include short exhaustive enumeration, directional perturbations, convex support checks and a separate full-state forward calculation for all four main witnesses. The [review](review/review.md) checked the original bounds and application tables using a different integer scale, a different program and a tighter bracket. The post-result exclusion was added separately. The same source data underpin both calculations. All work is internal.
