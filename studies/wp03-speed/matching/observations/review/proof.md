# Sharp approximation by four static matching laws

Let t index finitely many observations (x_t,p_t) with x_t>0 and 0≤p_t≤1. For now allow separate lower constraints j, with f(x_j)≥p_j−e, and upper constraints i, with f(x_i)≤p_i+e. In the primary problem these are the same observations. Minimize e≥0 over functions taking values in [0,1]. The general version is useful for display sensitivity.

Use the notation

    Φ(i,j,w) = (w p_j − p_i)/(1+w),   w≥0.

If shape implies f(x_i)≥w f(x_j), each admissible error is at least Φ. The positive part accounts for e≥0. Every class below has a least admissible lower envelope at a proposed e. Testing this function at all upper targets is therefore sufficient as well as necessary. This yields attainment and reportable opposing witnesses, independent of numerical tolerances.

## Order

For nondecreasing functions choose the cumulative maximum of 0 and all p_j−e with x_j≤x. Its values are in [0,1]. Taking all i and all j with x_j≤x_i, the radius is the maximum of 0 and Φ(i,j,1). Include both directions at equal tightness. Two observations with identical x and different p therefore require at least half their response spread. A nondecreasing linear interpolation of fitted values at distinct sample knots can replace the step function without changing any observed value.

## Order and declining response per unit

At x>0 each lower observation requires at least

    (p_j−e)₊ min(1,x/x_j).

To the right this is the order condition. To the left it follows from f(x)/x nonincreasing. Each such function satisfies both conditions and their pointwise maximum does too, as dividing by positive x commutes with a maximum. Set f(0)=0. The exact radius is the maximum of 0 and Φ(i,j,min(1,x_i/x_j)) over all pairs. A declining response per unit is a restriction on elasticities of this deterministic curve. The empirical x is not in itself a measure of all effective job search.

## Concavity with the origin

A nonnegative, nondecreasing concave function with f(0)=0 satisfies the ratio restriction by concavity along the segment from 0 to any positive x. Its least lower envelope is

    L_e(x) = max Σ_j λ_j (p_j−e)
        subject to λ_j≥0, Σ_j λ_j≤1, Σ_j λ_j x_j≤x.

Put unallocated weight on the origin. Any admissible f dominates this expression by monotonicity and Jensen's inequality. The zero vector is feasible. The expression is bounded by one, meets every lower constraint, vanishes at zero and is nondecreasing. Mixing two optimizer vectors is feasible at the mixed argument, proving concavity. These facts also hold after the largest observed x, where the function is constant.

A maximizing vertex has at most two positive weights. With only one, its highest relevant weight is min(1,x/x_j), or zero when the shifted value is negative. With two strictly positive weights and distinct abscissae both budget inequalities bind. Repeated abscissae can use just the highest lower observation. The only new candidate arises when x_j<x_i<x_k, with λ=(x_k−x_i)/(x_k−x_j). It implies

    e ≥ [λ p_j + (1−λ)p_k − p_i]/2.

The exact radius is the maximum of these bounds and the preceding ratio radius. To avoid enumerating every triple, consider all unit-mass vertices excluding the origin. The largest unshifted response at a given x-budget is the nondecreasing upper concave hull of the data without the origin, flat after its maximum. Subtracting e shifts this unit-mass part uniformly. Single-atom rays supply the remaining candidates. Build that hull by scanning increasing x, keeping the highest p at duplicates, dropping dominated observations and removing any middle point at or below the chord joining its neighbors. This removes no strict maximum. The resulting strictly falling positive slopes plus a horizontal extension dominate the raw data and each segment comes from a feasible mixture. The primal check rebuilds a different hull, this time after shifting by e and adding the origin.

## Hard saturation

Write P=max_j p_j. For f(x)=min(a,bx) both coordinates must clear every lower constraint, which gives componentwise minima

    A_e=max(0,P−e),   B_e=max(0,max_j (p_j−e)/x_j).

Choosing both minima simultaneously solves all lower restrictions and leaves the smallest possible response at every upper point. A_e≤1. At each i the upper constraint holds if A_e≤p_i+e or if B_e x_i≤p_i+e. Thus the exact error is

    max(0, max_i min{ (P−p_i)/2,  max_j Φ(i,j,x_i/x_j) }).

Here the argument of Φ can exceed one. Clipping it at one would replace the global linear branch by an observation-specific ray. The lower witness needs one target, a cap-setting observation and a slope-setting observation. The two setters need not coincide. The model is a member of the other three classes.

At the optimum the parameter set has lower bounds A_e and B_e and is cut by the disjunction at every i. The largest feasible a is the lesser of one and the upper responses p_i+e at points where B_e x_i>p_i+e. The largest feasible b is the smallest (p_i+e)/x_i at points where A_e>p_i+e, with infinity allowed for an empty set. These are projections. Jointly taking both upper endpoints need not work.

## Perturbations and leverage

If every underlying support x lies in [x⁻,x⁺] and p in [p⁻,p⁺], then any feasible nondecreasing fit to perturbed data satisfies the lower constraints at (x⁺,p⁻) and upper constraints at (x⁻,p⁺). Their optimum bounds every possible optimum from below. Reversing both corners supplies one function working uniformly across all perturbations, hence an upper bound. The actual perturbations of x and p can share cells. The bracketing remains valid for such dependence even when its endpoints are unattainable. The controls here are display perturbations only.

For the central data a binding certificate contains at most three distinct months. Deleting any other one month preserves the lower certificate, and restriction to fewer data cannot raise the optimum. Therefore the minimum attainable radius by a single deletion can be computed exactly by testing only certificate months. This statement conditions on the final paired observations. Removing a raw source month could disturb more than one constructed observation.

## What smoothness changes

On a finite sample, unrestricted smoothness without derivative limits need not create a larger **infimum**. For an order fit choose a continuous piecewise-linear extension through the fitted knots, including the origin. The ratio, anchored concave and cap envelopes above are already continuous. For each of the first three classes, average f(x exp(u)) against a smooth probability density supported on |u|≤δ. The result is smooth for x>0, remains in the same class by positive mixing of rescaled arguments and converges at the observed x values as δ→0. Each chosen extension is linear sufficiently close to the origin, so this smoothing preserves regularity there. Mixing in an arbitrarily small share of x/(1+x) also gives strict increase and, for the concave class, strict curvature. Strict shape or regularity can therefore turn an attained minimum into an infimum without improving the fit.

A smooth substitute for a positive cap and slope is a b x/[a^q+(b x)^q]^(1/q) for positive integer q. Its derivative is positive and decreasing, and its value lies between 2^(−1/q) and one times min(a,bx). Uniform deviation is at most a[1−2^(−1/q)]. A zero branch is the identically zero case. These functions are outside the exact hard-cap family. They approximate a hard cap arbitrarily closely and, at finite q, may also do better. A specified smooth parametric model, derivative bound or penalty is a different restriction.
