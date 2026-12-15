# Independent continuous-time calculations

The inputs and clock are in `design.md`. All integrals without endpoints run from zero to infinity. Define

    u = b−B,    q = V−B,    E = w(f+ka),    X = f+a,
    G = u+X,    L = u+E = S−B,    C = X²/(B+X),
    δ = (S−V)/(S+V),    J = (S−V)²/(S+V).

Here G is the excess number of ordinary and exposed applicants and L is the corresponding excess in effective search units. Write I_g for the time integral of g. The dates compare the same ramp mass D, with no second assignment of a person already in X. Replacements displaced after reemployment are tracked by the y balance.

## Stock accounting and total burden

Adding the two exposure states and employment gives (X+y)′ = D c and therefore X+y = D A. Reentry has lifetime mass

    I_R = r ∫ c (D A−X) = r(D/2−∫ cX).

This is between zero and rD/2 because the three stocks are nonnegative and A is continuous from zero to one. It need not rise with faster exposure. A path keeping many exposed people in X while c>0 can instead have few reemployed people available to lose jobs again.

The match flow and per-unit hazard satisfy

    m = h(1−δ),     2M/h = S+V−J.

Consequently G′=Dc+R−h(L+q−J)/2. The recruiting law gives I_q=β I_L+ρ I_C+η/h after the initial recruiting stock returns to baseline. Combining the two balances gives

    (1+β) I_L = 2(D+I_R)/h + I_J − ρ I_C − η/h,
    I_G = I_L + (1−w) I_f + (1−kw) I_a.

These equations use the same B throughout. On a finite interval ending at t the first equation has D A(t) in place of D, η A(t) in place of η, and the additional right-hand terms −2G(t)/h+τ q(t). A common date before ramp completion compares different delivered masses, and discarding the residual tail after T suppresses balances that depend on speed.

For any two complete schedules with the same parameters, the fast-minus-slow comparison is thus the sum of four terms. They are repeated-loss mass times 2/[h(1+β)], the difference in I_J divided by 1+β, the difference in I_C times −ρ/(1+β), and the difference in the two composition terms. The direct boost integrates to the same amount in both schedules. It still changes the wedge J and other states. J is nonnegative even when vacancies exceed effective applicants. It measures a mismatch between those stocks, without a direction. Nonnegativity gives a level bound when offsets are absent. By itself it gives no ordering of the wedges on two paths.

Two further checks follow by integrating X′ and a′,

    I_E = (D+I_R)/h + ∫ E δ,
    kw I_a = z I_f/h + ∫ kw a δ.

## A sign restriction for ordinary applicants

A separate identity makes the ordinary burden more informative than a proportional split of the total. Since b′=hB−mb,

    hB/m = b + b′/m = b + (b²)′/(2hB) + (b′)²/(hB m).

The left side is B + B(S−V)/(2V). Using the recruiting rule gives

    S−V = (1−β)L − ρ C − η c/h + τ V′.

When τ>0 the last term divided by V integrates to τ times the change in log V, which is zero. For τ=0 that term vanishes identically. The integral of the b² derivative vanishes too. The result is

    I_u = (B/2) ∫ [(1−β)L−ρ C−η c/h]/V − ∫ (b′)²/(hB m).

The second term is always nonpositive with its indicated sign. In particular, when β=1 and ρ,η≥0, the lifetime change for ordinary applicants is weakly negative. At β=1, τ>0 and ρ=η=0 it is strictly negative for the assigned nonzero pulse. Otherwise b would have to be constant, implying m=h and V=S at all times, hence V′=0, inconsistent with positive exposed search. At the same parameters with w=k=1 and no reentry the total burden equals D/h+I_J/2 and is strictly greater than D/h. Ordinary applicants can gain in the signed integral even when they temporarily face a higher stock and the total burden rises. This does not identify a welfare improvement for these workers.

## Two analytic controls

### Recruiting tracks effective search immediately

With β=1, τ=0, w=k=1 and all other nonbaseline channels zero, V=S, m=h and b=B throughout. Let d=D/T. Then

    X(t) = (d/h)[1−exp(−h min(t,T))] exp(−h max(0,t−T)).

The peak is at T and strictly larger for shorter T. I_G=I_X=D/h exactly for every schedule and I_u=0. A common calendar date can order the stocks differently from the peak because exposure that arrived earlier has had longer to leave X.

### Fixed recruiting

With β=τ=0 and all other channels at the base values, V=B and S=B+G. During the ramp

    G′ = d−h B G/(2B+G) = (2Bd+λG)/(2B+G),   λ=d−hB.

The trajectory is increasing towards a possible stationary level during the ramp. After T it strictly declines. Since m=2hB/(2B+G) falls throughout the ramp, the instantaneous targets hB/m for b and d/m for X rise. The initial b equals its initial target and X starts below its target. The positive peaks in G and X occur at T. For b after T the target falls, but immediately after the switch b can still be below that target. The peak of u therefore requires a separate check, given below.

Put s=t/T. During exposure dG/ds=D−T h B G/(2B+G). A shorter T gives larger G(sT) at every positive common progress value by scalar comparison. Integrating the derivative of G+G²/(4B) over the whole path yields

    I_G = 2D/h + D/(hB) ∫₀¹ G(sT) ds.

The shorter schedule strictly raises the lifetime total and its peak in this closure. The proof does not rely on comparing equal calendar ages.

For an independent calculation put u₀=log[1+λ G/(2Bd)] and solve the scalar equation

    λ² t/(2B) = d expm1(u₀) − hB u₀.

Use the branch with the sign of λ. No assigned T gives λ=0. Recover G from expm1(u₀). The exposed balance is a linear differential equation in G with solution

    X = d/(d+hB) [ G + B(1−exp(−2hB u₀/λ)) ].

Integration over 0 to t≤T gives

    I_G(t) = (2BG+G²/2−2Bdt)/λ,
    I_X(t) = d/(d+hB) [ I_G(t)+Bt−B H(t) ],
    H(t) = (2B/λ²) [d F(1−2hB/λ)−hB F(−2hB/λ)],
    F(v) = expm1(v u₀)/v,     F(0)=u₀.

After T, write g=G(T), x=X(T) and Δ=t−T. The scalar solution has G=g exp(−v) and X=x exp(−2v), with 2Bv + g[1−exp(−v)]=hB Δ. The remaining integral of G is (2g+g²/(2B))/h and that of X is x(1+g/(3B))/h. The ordinary deviation on this segment is g exp(−v)−x exp(−2v). Thus its peak occurs where exp(−v)=min(1,g/(2x)). In general b peaks later than T even in the fixed-recruiting case. The derivative of b does not jump with the disappearance of the inflow into f.

## Convergence and stability

All assigned paths start nonnegative. The vector field points inward on the zero faces of b, f, a and y. Since m≤2h, b≥B/2. The recruiting target is at least B/2, giving V≥B/2. Conservation bounds X≤D and E≤1.6D. During any finite interval b′≤hB and the recruiting target is bounded by a finite affine function of the time horizon.

After T, the two algebraic cases converge by the preceding solutions. For positive τ and β, integrating the recruiting equation over the preceding τ months gives

    V(t) ≥ (1−exp(−1)) β [ b(t)−hBτ ],   t≥T+τ,

because b′≤hB, and the remaining target terms are nonnegative. If b were sufficiently large then V would be at least a positive fraction of b, so m would be bounded below and b′ strictly negative there. This bounds b, and hence V and S. Because V is bounded away from zero, m is bounded away from zero. Now X′=−mE and E≥.5X imply exponential decay of X.

For a direct stability argument use coordinates l=1−B/b and v=1−B/V. The limiting system with X=0 has

    l′ = − h B V [l+v]/[b(b+V)],
    v′ = β b [l−v]/(τ V) − (1−β) B v/(τ V).

The maximum of |l| and |v| cannot increase. If only one coordinate attains a positive maximum, its absolute value strictly decreases. At ties with the same sign the first strictly decreases, leaving the second to decrease as well. At opposite signs the second strictly decreases and then the first. Thus no nonzero trajectory can stay on a fixed maximum level. The actual equations differ by O(X) on the bounded region. The upper derivative of the maximum is therefore bounded by an integrable multiple of X, so its value has a limit. To see that the limit is zero, take a convergent subsequence of states at dates tending to infinity. Over every fixed time interval starting at those dates the vector fields approach the limiting field uniformly. Continuous dependence then puts the limiting trajectory on a constant maximum level. The only such level is zero. This establishes convergence to b=V=B, X=0 and y=D under this closure.

### Quantitative tail bound

The following estimate covers the assigned τ>0 cases. Let θ=√[hτ/(2β)]=√.75, r₀=√(u²+θ²q²) and W=r₀+20X. Write

    u′=−h(u+q)/2 + hJ/2 + h(1/2−δ)E,
    q′=(βu−q)/τ + (βE+ρC)/τ.

The weighted norm cancels the cross term in its linear derivative, giving decay of at least min(h/2,1/τ)=.125. At W≤10⁻⁴ we have |S−V|≤2.235W, S+V>.11978, |δ|<.00187 and C≤X²/B. The upper derivative therefore satisfies

    r₀′ ≤ −.125 r₀ + .00053 W + .664 X,
    X′ ≤ −.1247 X,     W′ ≤ −.08 W.

These inequalities include r₀=0 via upper one-sided derivatives. The region cannot be left, and the integral of |G|, |u| or X from that time on is at most W/.08. For the algebraic cases the exact nonnegative residual total bounds the component integrals. The simulation stops only after month 60 and ramp completion, with a residual bound below 10⁻¹¹. The bound is analytic for a given terminal state. Step-size comparisons and analytic controls assess the earlier numerical trajectory without a formal interval-arithmetic error certificate.
