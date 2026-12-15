# Independent analytical check of the closed mortgage book

## Stationarity and valuation

Fix no pressure, fixed policy rate, reference rent u₀ = b r₀, no new investment, no worker deposits and no transfer. Prehistory has W = 1 and T = 0. Suppose M ≤ 1−b r₀. For any n > 0 and K = κ b n the net charge on workers is r₀ b n + u₀(1−n) = u₀. Accordingly C = 1−u₀, X = 1/α₀, W = 1 and q = 0. The owner demand O₀ = 1/α₀−1+u₀ closes the goods account. Earnings before distributions equal m b n per year. For m ≥ 0 they are paid out. Proportionate owner deposits h_j[G+(1−κ)bn] are stationary. This describes a continuum of equilibria with different inherited n. Changing n does not restore the original number of borrowers. The statement assumes a proportional portfolio, comparable rent and no unpaid prior fiscal claim. Other stationary portfolios, including an initial deposit imbalance that grows at the policy rate, are not being asserted.

Financial net positions after settlement are

- workers `D_w−bn`,
- owner j `D_j+h_j(K+J)`,
- government `−G−J`.

Their sum vanishes by the bank balance sheet. Property shares n and h_j(1−n) add to one. With V = V_H+V_F, current-value net worth is P + pV. Its one-step change is ΔP + Δp V_old + d(I−.10 p V_old), excluding sale transfers. The computation checks separate deposit transactions, the sum of financial positions, title and price changes, goods demand, public issue and foreign flows. The bank's claim on government is inside the bank balance sheet, so adding G again to private net financial assets overstates wealth.

Let B = (1−f)D_F − f D_H. Proportional rents, fees, taxes, profits, principal purchases, dividends and subscriptions drop out of its change. The exact currency identity is

    ΔB = d [ i B + f I_H − (1−f) I_F ].
    Δ[D_F + f(K+J)] = d [ i B + f I_H − (1−f) I_F + f T ] − f nq max(F,b).

To see the second line, the aggregate owners' financial claim equals G + bn − D_w + J. Its change is d T − nq max(F,b) since worker sale surpluses become worker deposits. The foreign claim is f times this aggregate plus B. An owner can hold a positive bank share and nevertheless lack spendable deposits. With an exogenous spending schedule, a small uncompensated portfolio imbalance B can compound even under stationary rates if i > 0. This financial direction is outside the restricted shortfall system below.

## Direct and delayed effects

Set g = κ−K/(bn), ℓ = max(0,1−F/b), and m = r₀−i₀(1−κ)−c. From D = G + bn − K, bank earnings per unit of opening principal are

    r(1−q) − i(1−κ+g) − c.

The gap to target after earnings and settlement per unit of opening principal, before payouts or new subscriptions, is

    H = (1+d i)g − d[m+(r−r₀)−(i−i₀)(1−κ)] + q(ℓ−κ+d r).

Independent cash flow checks reconstruct equity including coupon, public securities, deposit interest, services, principal write-downs and distributions. H < 0 means a distribution of −bn H. At positive H the baseline shortfall is bn H in currency and g_next = H/(1−q) on surviving principal. A full private subscription sets the accounting shortfall to zero even if capital before subscription was negative.

On an active interior branch with the linear hazard, holding prior wage, collateral, transfers and policy fixed, q_r = d μ b(1−q). Therefore

    H_r = d(1−q) [−1 + μb(ℓ−κ+d r)],
    ∂g_next/∂r = d [−1 + μb(ℓ−κ+d r+g_next)].

These are distinct derivatives. A smaller currency gap can coexist with a larger gap per surviving loan. With an inactive hazard, a marginal coupon increases current receipts without this hazard term. At the strain boundary use a directional derivative. At a coupon cap or floor a change in the proposed rate need not change the applied rate. The next-period wage response requires the physical one-month lag.

## The one-sided benchmark

With no pressure, no transfer or worker surplus, fixed underwater collateral, u = b r₀, M = 1−b r₀, zero margin, no cap binding and policy fixed, define χ = b α₀/(1−α₀), h = ℓ−κ+d r₀. Measure positive wage loss by w. For nonnegative g, exact equations near the stationary state are

    q_t = 1−exp(−d μ [bρg_t + w_(t−s)]),
    w_t = χ ρ n_(t+1) g_t,
    n_(t+1) = n_t(1−q_t),
    g_(t+1) = [(1+d(i₀−ρ))g_t + (h+dρg_t)q_t]₊/(1−q_t).

Near the point n̄ the positive branch of the last line has current coefficient A = 1+d(i₀−ρ+μbρh) and delayed coefficient B = d μ h χ ρ n̄. This fixes the timing of the companion polynomial r^(s+1)−A r^s−B. One update uses the wage loss s updates earlier. Replacing it by the current wage, or by a single-step delay at all s, changes the growth rate. For A ≥ 0 and B > 0 its positive root solves r = A+B/r^s. The strict decrease on the right gives uniqueness. The triangle inequality bounds the modulus of any other root by this root. It exceeds one exactly if A+B > 1. The surviving share contributes a separate unit root. These arguments do not apply unchanged to a negative delayed coefficient, a tax adjustment, a moving collateral rule or deposit accumulation after a surplus sale.

If A+B < 1 with positive coefficients there is room for a strictly contracting comparison recursion in a sufficiently small positive neighborhood. The gap decays geometrically in blocks of length s+1. The cumulative change in n is finite and vanishes with the perturbation. At A+B > 1 continuity supplies a lower comparison with coefficient sum strictly above one so long as the trajectory remains near the equilibrium. A positive seed with zero delayed history grows out of that neighborhood in the gap or runoff direction. This does not prescribe the fate of an already depleted book. With smoothing, q is second order at the boundary. The gap multiplier becomes 1+d(i₀−ρ), which is inside the unit interval for the benchmark values. For m > 0, the fixed −dm term makes the next gap zero for sufficiently small perturbations. Bounded lagged losses then clear and the stationary book may have lost some borrowers. Either argument concerns local behavior on this restricted family.

## Equality at a fixed update step

The unit root is inconclusive by itself. There is a sharper statement for this particular one-sided benchmark, with h > 0, a = 1+d(i₀−ρ) > 0, B > 0, n̄ > 0, no initial wage gap, baseline zero transfer and strictly underwater collateral. Start at g₀ = ε > 0 and prehistory g = 0. Assume A+B=1 and a fixed finite s. For this proof choose the local neighborhood below the reset cap and the capital-failure boundary. For the survival result n̄ must also be above the numerical book cutoff. Define

    v_t = d μ ρ [b g_t + χ n_(t−s+1) g_(t−s)],
    S_T = sum of g_t for 0 ≤ t < T.

The delayed term is zero for t < s. Writing 1−q_t = exp(−v_t) gives n_T = n̄ exp(−Σv_t). Positivity of a and h eliminates the projection locally. The exact gap recursion can now be decomposed as

    g_(t+1) = a g_t + h v_t + R_t,
    R_t = h[exp(v_t)−1−v_t] + (1+d i₀) g_t [exp(v_t)−1].

In a fixed small neighborhood, 0 ≤ R_t ≤ c(g_t+g_(t−s))² for a finite c. Define E_t = g_t + B Σ_(j=1 to s) g_(t−j). Since A+B=1,

    E_(t+1)−E_t = −(B/n̄)(n̄−n_(t−s+1))g_(t−s) + R_t.

Fix a small cumulative bound δ and first consider any horizon with S_T ≤ δ. Because B > 0, E_t dominates a fixed positive multiple of g_t+g_(t−s). Dropping the negative term, the multiplicative bound E_(t+1) ≤ E_t [1+c₁(g_t+g_(t−s))] yields E_t ≤ ε exp(2c₁δ) up to T. Hence ΣR_t ≤ c₂ ε S_T there. The accumulated exponent Σv_t lies between two strictly positive multiples of S_T. Thus n̄−n_(j+1) is between two positive multiples of S_(j+1) for j<T. Summing the negative term gives

    0 ≤ E_T ≤ ε + c₂ ε S_T − c₃ S_(max(T−s,0))²,

using Σ_(j<N) g_j S_(j+1) ≥ S_N²/2. The last s increments sum to at most s ε exp(2c₁δ). These estimates imply S_T ≤ c₄ sqrt(ε) prior to the first crossing of δ. For sufficiently small ε such a crossing cannot occur, since each additional increment is O(ε). Nor can the trajectory leave the chosen gap or survival neighborhood before that crossing. This closes the argument for all horizons.

As a consequence the positive gap is summable and tends to zero. The total decline in n is O(sqrt(ε)). Conversely E_T tends to zero, while ΣR_t is nonnegative. The summed negative term must absorb at least ε. Bounding it above by c₅ S_infinity² gives S_infinity ≥ sqrt(ε/c₅), so the permanent decline in the book is of order sqrt(ε) for this initial seed. The book approaches a nearby equilibrium, generally distinct from the original one. The constants depend on s and the other parameters. This proof does not exchange a time-step limit with the infinite-horizon argument or remove the assumptions about transfers, sale proceeds and lag history.
