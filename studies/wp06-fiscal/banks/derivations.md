# WP06-B · Analytical restrictions before dynamic runs

15 December 2026 UTC. These notes precede the dynamic code and its scenario results. Definitions follow [model-design.md](model-design.md). The US calculations, the King comparison and discussions about source reliability already existed. No restriction below is an empirical law.

## Accounts and reset margins

Use L=bn, ℓ=max(0,1−F/b), g=κ−K/L, χ=α/(1−α). Let B be the bank's shortfall before distributions per **opening** loan balance. Substituting D=G+L−K gives

    B = (1+i d)g + d[(i−i0)(1−κ)−(r−r0)−m] + (ℓ−κ+d r)q.

The end shortfall per **remaining** loan is max(0,B)/(1−q) absent fresh equity. An equity injection just sufficient to meet the target sets it to zero. At n=1, W=1, K=κb, i=i0 and x=0, baseline cash strain is zero if M≤1−r0b. There is no loss. For m≥0, d m b goes to owners and the balance sheet is stationary at u=r0 b. More generally no pressure, a constant remaining share and rent equal to the original coupon keep aggregate worker payments unchanged. The pool of contract holders can shrink permanently even when the gap closes.

For positive strain with the linear hazard and no gate, q_r=d μ b(1−q). Holding prior income, current asset prices and monetary policy fixed gives the following derivatives with respect to the coupon.

    dB/dr = d(1−q)[−1+μb(ℓ−κ+dr)]
    (1/L) dK*/dr = d(1−q)[1−μb(ℓ+dr)]
    dC/dr = n'b[−1+dμ(br−u)]/(1−α)

In the active branch the per-surviving-loan derivative replaces ℓ−κ+dr in dB/dr by ℓ−κ+dr+g' and divides by 1−q. At zero strain the left and right derivatives can differ. A currency shortfall and a dollar of capital respond differently because an exit lowers the target.

Foreign ownership adds an independent test. Let M_F=D_F−f(D−D_w) be the difference between foreign deposits and the ownership share of owner deposits. Subtract f times the two-owner combined flow from the foreign owner's equation. Then

    M'_F=(1+i d)M_F+d f(1−f)(1−r_F)v_I x.

Interest compounds the deposit imbalance. If investment and spending asymmetry persist, i≥0 and f is interior, M_F grows without bound on an unconstrained extension. But D_H=(1−f)(D−D_w)−M_F, and D−D_w≤G+b while the bank has nonnegative equity. Consequently the closure would eventually exhaust domestic cash even absent a banking crisis. Every experiment stops at a liquidity failure. A perpetuity cannot be inferred from a finite-horizon result.

## Local shortfall dynamics

Let h equal the number of grid steps in one month. In the local benchmark of the design use positive g with zero prehistory, constant i=i0, κ>0, M=1−r0 b, no public transfer and no worker deposit surplus. For the initial mortgage fraction n*=1 or any nearby constant use ηP0<b. Put A=ℓ−κ+d r0 and a0=1+(i0−ρ)d. For the main local result take A>0, ρ>i0, a0≥0. For small g the coupon cap is slack. Wage clearing gives 1−W_t=χ bρ n_(t+1) g_t. Thus

    H_t = d μ b ρ [g_t+χ n_(t−h+1) g_(t−h)]
    q_t = 1−exp(−H_t),     n_(t+1) = n_t exp(−H_t)
    g_(t+1) = a0 g_t + [A+(1+i0 d)g_t] [exp(H_t)−1].

The last formula follows by dividing B by 1−q. Along the zero-gap family n does not return to one. Only the shortfall can have a local contraction. At a given n* the transverse linear terms have coefficients

    a = a0+A d μ b ρ,     c = A d μ b ρ χ n*.

With c>0 the positive root r of r^(h+1)=a r^h+c is unique and at least the modulus of every other root, by absolute values and strict monotonicity of r−a−c/r^h on r>0. Its position relative to one has the sign of a+c−1. Increasing h at fixed physical delay also changes d and A. Avoid changing the delay accidentally.

When a+c<1 the nonlinear recurrence on a sufficiently small interval is bounded above by (a+ε) times the current gap plus (c+ε) times the delayed gap. Use n≤n* and the Taylor remainder of exp on a compact interval. The maximum gap in a block of h+1 dates then contracts across blocks. The sum of gaps is small and n stays arbitrarily close to n* for small positive initial perturbations.

When a+c>1 choose a small haircut to n* that leaves a+c above one. So long as n is above that reduced value and g is small, the nonlinear map dominates the corresponding nonnegative linear system, since exp(H)−1≥H. The latter has a strictly positive left eigenvector with eigenvalue r>1. Its weighted history V therefore grows by at least r each step. Total mortgage runoff through date t is bounded by a constant times the sum of prior gaps, itself bounded by a constant times V_(t−1) through the geometric inequality. By choosing a sufficiently small fixed gap neighbourhood, n cannot leave the permitted band before a gap exits. Every sufficiently small positive pulse leaves this neighbourhood. This establishes local amplification to a fixed scale, not systemic default, permanent amplification or loss of solvability at all dates.

At the boundary a+c=1 with c>0, set g0=z², small z>0, and initial n*. The linear calculation alone is inconclusive. The nonlinear positive part has an additional runoff effect. Write V_t=g_t+c times the sum of gaps from t−h to t−1. For gaps at most z we have

    V_(t+1)−V_t ≤ C(g_t+g_(t−h))²

for a fixed C. Until n falls by J z for a large fixed J, the sum of gaps is O(z), since n_t=n* exp(−ΣH) and H≥d μ b ρ g_t. Include the crossing observation and h more steps to allow the lag, adding at most (h+1)z. The preceding inequality then bounds V by O(z²), contradicting a first exit above z before then. If the crossing never occurs, summability implies convergence to zero. Otherwise the lagged n is henceforth at most n*−J z. For sufficiently large fixed J the reduction of c dominates both O(z) nonlinear coefficient errors and the coefficient sum is at most 1−c₁z, c₁>0. The block maximum contracts from O(z²), the sum of remaining gaps is O(z) and n remains within O(z) of n*. The statement is for a positive capital pulse at fixed n*, no persistent external shock. This boundary argument needs independent scrutiny.

If A<0 the additional term above is nonpositive sufficiently near zero until clipping, giving a contraction for 0≤a0<1. For A=0 the term is second order. With a quadratic positive-part hazard the loss term is likewise second order. With m>0 there is a positive baseline earnings cushion, so sufficiently small pulses are absorbed before the next period, including during the finite lag. A calendar with large shocks may still differ.

## Additional numerical decisions fixed here

Use a 1 basis point gap and gaps 10⁻⁶, 10⁻⁸ and 10⁻¹⁰ of opening principal as pulses in the local benchmark. When any initial equity other than κb is supplied, adjust owner deposits in the opposite direction at fixed owner shares. Use 0.5, 1 and 1.5 times the analytical critical μ at each update frequency (s=1,4,16), and s=4 for the quadratic hazard and an annual earnings cushion m=.006. Repeat the local numerical comparison for 120 years or until g≥.02, loan exhaustion or other failure. The long window here is a mathematical iteration diagnostic under initial zero investment, not an economic forecast. Compare the linear system and the actual dynamics at early horizons, test coupon derivatives for negative and positive strain, and report errors or finite-window non-crossings honestly.

Use a zero reference mortgage share only in analytical limits. Define approximate display equality at ±10⁻¹⁰ and include one-sided differences when comparing near zero. The sale price never carries a separate transaction fee in the owner account. The difference P−F is the bid discount. All fiscal interest taxes are paid pro rata across owners. No metric called “unemployment” enters these calculations.

