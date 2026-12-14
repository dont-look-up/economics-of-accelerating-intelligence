# WP03-R2 | Independent shape check

14 December 2026. I read gains-design.md and previously checked the linear paper. I have not examined the R2 solver or outputs. No primary fitted cost is inferred here. For the stationary separable environment, let C be the excess discounted fast cost at the chosen delay, independently of G. All sign comparisons use g times the benefit contrast minus C. The distinction between restoring a positive benefit contrast and restoring a preference for speed matters.

## Rank representation and endpoints

At speed one, define normalized time x and completed remaining share u=(1−exp(−x))/(1+9exp(−x)). Its inverse is x=log[(1+9u)/(1−u)]. Write a=.04, b=.04/.30, z=exp(−.04d), h=.024. A unit gain arriving when u is reached contributes

    K(u) = [z exp(−ax) − exp(−bx)] / h.

Layer integration of G over ranks t uniform on (0,1) therefore gives ΔB=∫K(Q(t))dt, Q(t)=inf{u:G(u)≥t}. Changing the value at a single interior jump has no impact. A right jump at 0 means the gain starts immediately after onset, never during a pause, even though G(0)=0. A left jump at 1 means the corresponding gain never arrives, with K(1)=0. Such a jump satisfies the literal endpoints but defeats constant long-run realized gain. Require G(1−)=1 for that interpretation. These distinctions also affect band minima.

K rises from (z−1)/h to its unique peak c at x=log[b/(az)]/(b−a), then falls to zero. For positive delay it changes sign once inside at x=−log(z)/(b−a). The monotone upper bound K(c) is attained by a step at c. The lower bound K(0) is attained by G(u)=1 for u>0 under literal endpoints. With continuity both are sharp limits by short ramps. The unqualified term increasing should be read as nondecreasing. Strict increase follows in the closure by mixing any candidate with a vanishing fraction of the identity.

At the equal mean date the extremizing threshold is c=.999998065290. It releases all the productivity value in the last few millionths of adoption. An extremum in this class is no evidence for the plausibility of such a technology. K(c)=12.377922504 and K(0)=−8.850711130. If C>0 the strict-preference set of g is open above C/K(c). There is no least successful gain. At g=0 the result is −C on every clock.

## Concavity

Subject to monotonicity and endpoints, a concave G has no upward jump at 1. Its decreasing nonnegative density on the interior mixes uniform densities on [0,r] with weight measure −r dG′(r), plus G′(1−) at r=1 and an immediate jump of size G(0+) at r=0. Equivalently, approximate by piecewise-linear concave chords and use the downward changes in slope. Thus the relevant extrema are those of A(r)=∫₀ʳK(u)du/r, extended by A(0)=K(0).

The numerator of A′ times r² is rK(r)−∫₀ʳK. Its derivative rK′ is positive before c and negative after c. At 1 the numerator equals −ΔBlinear. If the linear contrast is nonpositive the maximum is precisely the identity, even when the linear contrast is zero. Otherwise the optimum is strictly interior beyond c. The distances from 1 are about 3.80×10⁻¹⁸ at common onset and 2.16×10⁻⁴⁵ at matched .50, easily lost in binary64. Solve in x or log tail mass. Numerically the maxima are indistinguishable from the corresponding linear contrasts at the requested precision, but the maximizing shapes differ mathematically. At matched mean every concave shape loses in benefit alone, the largest value being −.511585252.

## Band |G(u)−u|≤e

The quantile restriction is L(t)=max(0,t−e) ≤ Q(t) ≤ R(t)=min(1,t+e). The upper integral chooses c projected onto [L,R]. This choice is sorted. For the lower integral choose the cheaper of L,R in K units. Ranks with R≤c choose L and those with L≥c choose R. Across the straddling ranks K(L)−K(R) is nondecreasing. Switch once at q, or set q=1 if no switch occurs. This verifies simultaneous feasibility rather than adding unrelated pointwise extrema. The corresponding minimizing CDF on the interior is min(u+e,q)+max(0,u−e−q). For the maximum use max(0,u−e) below c and min(1,u+e) above c.

Under literal endpoints these shapes attain the bounds. For e>0 the upper CDF jumps at c, yet has no endpoint atoms. The lower generally needs immediate gains and sometimes a jump at 1. With continuous G the same bounds follow by linear interpolation on ever finer partitions including both endpoints. Chords stay in the band and bounded convergence applies away from the jumps. With only G(1−)=1 any optimal lower CDF requiring mass at 1 yields an infimum. For simultaneous onset both endpoint contributions vanish and a tie can allow nonunique choices. At e=0 the sole shape is linear. For strict preference use gU(e)>C. U increases strictly until e=c, then stays flat at K(c). A positive solution of gU(e)=C gives the boundary only if larger e can actually exceed the target. No e works when gK(c)≤C.

At matched mean the benefit interval is [−.770971706,−.301355356] for e=.01, and [−1.580886702,.503695724] for e=.05. The latter restores a positive benefit but may fall far short of covering costs. As a sensitivity exercise only, the independently derived linear-paper margins C=.33422 to .42708 imply gain boundaries .02700 to .03450, and band boundaries .43609 to .58190 at g=.05 and .21031 to .26891 at g=.10. These are illustrative costs from the earlier published-margin audit, not a bound on a newly refitted solver.

## Power family and verification

For G=u^p, divide ∫u^(p−1)K(u)du by u₀^(p−1), with u₀ the interior zero at positive delay. The integrand after division increases in p on both sides of u₀. The contrast is negative as p approaches zero, and positive eventually since any fixed positive interval above u₀ dominates the negative part at high p. Hence there is one sign switch. The benefit itself tends back to zero as p tends to infinity by concentration at 1. Persistent improvement in the sign does not imply persistent improvement in welfare. The mean-date switch is p=1.161426812828. At p=2 the benefit is 1.715139447 and at p=10 it is 5.455290195. A sufficiently large power cannot pay any strictly positive fixed cost.

Run python3 -B check.py and compare log.txt. The first calculation expands (1−.9v)^−r in powers of v=1−u for r=a or b, integrating powers over the tail or beta moments over the whole interval. The ratios of successive terms are at most .9, so 330 terms leave less than 10×.9^330 per transform before scaling, ignoring roundoff. The second check directly integrates discounted G in normalized time, splitting at band kinks and jumps and using an exponential tail with the actual left limit at 1. For powers it integrates G−1 after x=y⁴. Across the five clocks and seven bands the two methods differ by less than 10⁻⁹. This agreement checks the calculations and is not a statistical confidence statement.

A calendar-specific technology path, accumulation during the pause, country heterogeneity in the index, or complementarity that moves wages, congestion or stopping values invalidates the common-kernel comparison. The restriction on G concerns cumulative flow realization, not a band on a discounted present value. Attributing estimated probabilities or an optimal policy to the feasible shapes would require additional evidence.
