# WP01-G · Independent support audit

Internal mathematical review, 14 December 2026. A separate agent read the design, pooling amendment and frame and completed independent.py including a first numerical run before inspecting bounds.py, analyze.py or study outputs. This sequencing limits implementation anchoring. Shared context and model family remain limitations. The audit did not independently verify vendor methodology or country data provenance.

## B1. Independent dual derivation

Let w be strictly positive normalized masses, p and q the two specified pool means and c the signed contrast vector. Write r_i = c_i/w_i and let P be the square [0,100]² intersected with a ≤ z−x ≤ b. Feasibility is equivalent to (p,q) in P by convexity and the feasible allocation of the same pair to every member. The allowed difference interval is clipped to [−100,100]. For given difference d, feasible x ranges from max(0,−d) to min(100,100−d). Each endpoint is piecewise linear in d with only a possible break at zero. Thus evaluating linear forms on the two endpoints at the clipped limits and at zero if available captures every polygon vertex.

Introduce unrestricted prices L and M on the two mean constraints. The LP dual support is exactly

    max Σ c_i (z_i−x_i)
      = min_{L,M} [L p + M q + Σ w_i max_{(x,z) in P} { (r_i−M) z − (r_i+L) x }].

Every price gives an upper bound by substitution. Finite-dimensional LP strong duality gives equality since the primal is feasible and bounded. Reverse coefficient signs to obtain the lower endpoint. All intermediate values follow by convex combination.

The dual is convex and piecewise affine. Each change of the maximizing polygon vertex goes through a supporting edge. All edges are horizontal, vertical or slope one, hence possible break lines are L=−r_i, M=r_i or L+M=0. Subdivide further using the entire lines even if a particular edge is absent. This arrangement has pointed closed cells because it contains both horizontal and vertical lines. On each cell the bounded-below affine objective attains a minimum at a vertex. Intersections with the diagonal also lie on the finite grid {−r_i} × {r_j}. This proves a finite exact solver without sorting, assigning signed masses, or reconstructing initial shares. The argument covers degenerate polygons, tied coefficients and zero-width restrictions. With missing masses and both mean constraints expressly dropped, choose each change endpoint independently.

## B2. Numerical report

From this directory run Python 3.14.1 without optimization.

    python3 -B independent.py
    python3 -B compare.py
    python3 -B witnesses.py

* 500 exact two-member vertex-enumeration comparisons passed (seed 1214). Eliminate the second member and intersect the two axis strips and one difference strip. Bounds include asymmetric restrictions and endpoint means.
* 250 pools of one to six members, both signs, 500 exact solver/objective/witness comparisons passed (seed 822). Includes fractions, ties, zero and unrestrictive caps and increasing or decreasing means.
* 48 scenarios × 7 table values passed absolute tolerance 5.1e−11 percentage points. All 26 finite reported zero radii bracketed within ±1e−9. All 22 absent thresholds had a strictly positive unrestricted minimum.
* 2,496 serialized witness observations for 96 extrema passed support, membership, applicable monotonicity and mean checks (5.1e−11), and weighted objective checks (2.55e−10) using coefficients recomputed from the frame.

Independent fixed bins use 141 eligible economies and 35 per tail. The printed unweighted change is 177/175 points. Bounds on the signed difference of high-minus-low gaps, in percentage points, follow.

|Conservation assumption|Free changes|Nonnegative changes|
|---|---:|---:|
|C2, age|[−3.981335,5.881276]|[0.779245,1.080000]|
|C2, equal|[−0.748571,2.817143]|[0.988571,1.080000]|
|All candidates, age except C4 unrestricted means|[−30.075337,31.826859]|[−1.055661,4.102857]|
|All candidates, equal|[−7.862857,10.040000]|[0.920000,1.360000]|

## B3. Implementation assessment

For rational data I found no discrepancy. The projection used in bounds.py is valid. At given weighted changes y, the sum of starting shares in weighted units ranges from Σ negative magnitudes to 100 minus Σ positive magnitudes. Requiring p in this interval is precisely the budget Σ positive ≤ min(q,100−p) when Σ y=q−p. The unconstrained sorted solution fills positive and negative tails. If it exceeds budget, it has both signs, hence a<0<b. Shrinking both tail totals by the excess yields disjoint supports even with ties when tie order is reversed for the negative tail. The best separated-tail objective is nondecreasing until the unconstrained positive mass is reached, because each extra positive unit replaces a negative-side unit with weakly lower score. This justifies saturating the budget on that branch.

API caveat in the reviewed version: optimize([1,-1,0],[.27,.02,.95],17,19) raised ArithmeticError('conservation'). F(m)/sum(mass) re-enters floating arithmetic if the original masses are floats. Convert all masses to fractions before summation or document and enforce rational-only inputs. Actual study inputs already use Fractions. The bisection returns the first weak zero, which need not be a strict sign reversal. At a flat reported trajectory monotone forces all changes to zero, a stronger convention than an unconstrained equality of averages when conservation is dropped. None of the observed six groups is flat.

## B4. Limits

Use “change in the high-minus-low gap, measured in points.” A change in the mathematical absolute value of a gap is nonlinear when latent country allocations might reverse the level ranking. Do not equate these estimands without a separate level-sign bound. A missing C4 weight makes unconstrained means an outer relaxation of unknown positive weighting. For example, a pool in which every member starts at zero cannot yield a positive published mean under any positive weights. Sharpness pertains to the declared relaxation. All six pools are scenarios and the demographic and equal weights remain hypotheses. One cannot infer private pooling weights, causality or statistical confidence from these support intervals. Joint rounding or shared measurement errors would need additional constraints.

## Reproduction fingerprints (SHA-256 at audit)

    973815e3862b923ef222692a266e27c5fff9f83ac521cd8f072a15df83036c48  independent.py
    e60cccc0eb94eb3474beb565523802fea29b8558dd0bba16b99bda82918d4ad3  data/frame.csv
    c962c92cadffa86dc92855b1f889c68ed71bae5b17fb28d930d9e3888b13f3f2  bounds.py
    15a018fad1c4e9b0f233fa4427ac51494598ec7ac30de54ba9312c16c908539a  results/pools.csv
    3f40bbb55443ecc3536bfc4427237a06d639011bb7e059b7b22e406b01e15e53  results/witnesses.csv
