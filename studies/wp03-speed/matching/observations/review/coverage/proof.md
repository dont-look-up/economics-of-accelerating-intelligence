# How many observations can one law retain?

Let l_i=max(0,p_i−e) and u_i=min(1,p_i+e). A date counts as covered if f(x_i) is in [l_i,u_i], including both endpoints. The dates are fixed pairs with the same admissibility conditions as the primary exercise. These results permit selection of dates after seeing the outcomes.

## Aggregate optimum and a checkable upper bound

Sort the observations by x. For a retained subset, the smallest order fit at x_i is zero or the maximum l_j over the subset with x_j≤x_i. For the ratio restriction replace each summand by l_j min(1,x_i/x_j) and include all retained j. These statements follow from the lower envelopes in the [static proof](../proof.md). Therefore a feasible retained set is always covered by a fit drawn from a finite list of possible levels at each knot. Include zero and all individual candidates from the full sample in that list.

Join consecutive knots if their selected levels are nondecreasing, equal at ties, and, in the ratio case, the later level divided by the later x does not exceed the earlier ratio. Any path extends to the required class by linear interpolation through the origin and a flat right continuation. The ratio along a segment is its fixed slope plus the intercept divided by x. The ratio edge condition makes the intercept nonnegative. Award one unit at a knot if the band contains the chosen level. Every maximizing path gives an attainable count. The finite representation above ensures no continuous choice can do better. `bands.scalar` solves the associated longest path.

For an independently inspectable upper bound, draw a directed conflict from j to i if l_j w_ij > u_i, with w_ij = 1{x_j≤x_i} in the order case or min(1,x_i/x_j) in the ratio case. Such a pair cannot both be retained. A directed conflict strictly lowers the required response and w_ij w_jk ≤ w_ik. Thus the relation is acyclic and transitive. A path of directed conflicts constitutes a set from which at most one date is feasible. `first/chains.csv` partitions all dates into disjoint chains. The number of chains equals the path's covered count in every reported count experiment. Verifying the partition and the pairwise strict inequalities suffices to certify optimality. No optimality claim for the bipartite matching routine that generated the partitions is needed.

## Simultaneous phase coverage

Associate each knot with one of the four phases and award a unit in just that coordinate. At a fixed knot and fitted level, store all componentwise nondominated count vectors attainable at this state. A dominated prefix can be removed because its dominating prefix permits precisely the same future levels. The union of predecessor sets followed by dominance removal is associative. Ordered predecessor ranges move weakly right, so a two-stack queue computes the needed unions efficiently. The final choice maximizes the smallest of the four covered fractions. A tie is resolved first by the aggregate count, then by the count vector. `first/path_order.csv` and `first/path_ratio.csv` show the actual fitted witnesses.

The reported floor is also certified without replaying the frontier algorithm. A strict improvement over share z requires at least floor(z N_g)+1 covered dates in every phase g. Consider just phases 1 and 4, with 84 and 11 dates. If a better fit exists, take any required number of covered phase-4 dates. The selected dates must be mutually compatible. Every covered phase-1 date must be compatible with all of them. The number possible in phase 1 is bounded by a conflict-chain partition of the remaining eligible dates. This check was designed after the initial independent calculation and uses no study code.

| Tolerance | Class | Need in phase 4 | Subsets | Internal conflicts | Other subsets | Largest remaining phase-1 upper bound | Need in phase 1 |
|---|---|---:|---:|---:|---:|---:|---:|
| 1 pp | Order | 6 | 462 | 322 | 140 | 38 | 39 |
| 1 pp | Ratio | 6 | 462 | 372 | 90 | 37 | 39 |
| 2 pp | Order | 9 | 55 | 44 | 11 | 60 | 62 |
| 2 pp | Ratio | 9 | 55 | 44 | 11 | 60 | 62 |

Every attempted improvement fails. `challenge.py` regenerates `challenge.csv` and checks the conflict chains internally. These upper certificates together with the fitted witnesses establish the exact floors. Under this separate certificate the middle two phases are unnecessary to rule out a better minimum. Their attainment must still be verified.

## Hard cap

For any nonempty retained set the smallest feasible parameters are a=max l_i and b=max l_i/x_i over that set. Replacing a feasible pair by these two minima preserves every retained point. Each coordinate thus belongs to a finite grid formed by all observations, with zero added for the empty case. The program evaluates the Cartesian product by bit operations, using the two lower inequalities together and at least one upper inequality. It skips a quota candidate only when its total is too small to reach the incumbent share. `certify.py` repeats the comparison on every grid pair without skipping candidates. The two grids contain 95,481 and 81,225 pairs respectively, counting zero. This supplies exact unconditional and simultaneous maxima in this restricted parameter family.

## Numerical assurance

The original verifier `replay.py` uses straightforward tuple comparisons for Pareto dominance. The optimized optional `certify.py --frontier` replaces that operation with integer rectangles on the last three count coordinates while scanning the first coordinate in reverse order. Its dimensions are those of these specific four phases. Both calculations recovered identical five output files. Six synthetic checks include duplicate tightness, an exact tolerance boundary and exhaustive subset enumeration on small random instances. No floating-point comparisons select retained dates or decide a quota.
