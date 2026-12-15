# Independent model review

## Scope and chronology

The separate model brief was the sole initial dynamic input. The US benchmark calculations and some US original results were already visible. No US number enters the dynamic implementation. `plan.md` was recorded at 04:32:39 UTC on 15 December 2026. The first model pass closed at 04:36:29 UTC. The digest of `MODEL-FIRST.sha256` was `445214c600669249f889596af3678746ad24384cd59118860a99f154478c7e99`. These local timestamps document sequencing within the project. They do not provide independent certification.

The first pass generated 1,652 records in five files, with nine synthetic tests. `derivation.md` gives the frozen analytical argument. Its opening stationary statement concerns proportional portfolios. A deposit imbalance that compounds at a strictly positive rate is nonstationary, even when aggregate shortfall is stationary. Positive book shares lie in (0,1] and the numerical survival cutoff applies separately. This clarification matters when discussing stability of all net worths.

## Interpretation of the two schedules

The reviewer matched cumulative pressure of 7.5 years over the fixed ten-year window. The shorter ramp ends at month 36 and the longer one at 60. Hence ages at measurement still differ. In these scenarios flows use a shock and adaptation average on each substep. The wage lag and lagged fiscal support are one physical month old. The previous year's sales exclude the settlement currently being calculated. A rate reset responds to the opening shortfall. Repricing after the current sale or replacing the lag with one substep changes the model.

At four steps per month, the primary paired quantities of the separate implementation are as follows. Worker loss is the integral of the reduction in real spending from 0.91 per year. Negative values indicate a gain. Peak shortfall and written-off principal are in units of opening principal.

| Setting | Months to change | Worker loss | Peak shortfall | Surviving share | Principal loss |
|---|---:|---:|---:|---:|---:|
| Reference | 12 | −0.101160 | 0 | 1 | 0 |
| Reference | 60 | −0.100990 | 0 | 1 | 0 |
| Fragile | 12 | 0.101861 | 0.007751 | 0.880813 | 0.032061 |
| Fragile | 60 | 0.086374 | 0 | 1 | 0 |
| No price or investment offset | 12 | 0.250319 | 0 | 0.791853 | 0.013994 |
| No price or investment offset | 60 | 0.251139 | 0 | 0.922415 | 0.001429 |

In the reference paths the small undiscounted advantage of the shorter ramp reverses under the stated 3% discount. In the last two rows the larger principal loss and smaller worker loss belong to the same schedule. An earnings cushion and the release of required equity on loans that leave the book can absorb losses without a positive reported shortfall. Workers also lose homeownership when sales occur. The spending integral alone cannot rank total welfare.

Of the 512 binary corners at one step per month, 482 complete both schedules, 15 stop under the short ramp alone, two under the long ramp alone and 13 under both. At four steps the counts are 483, 16, one and 12. All these stops involve capital. Of the latter 483 completed pairs, the shorter schedule has higher worker loss in 259, higher peak shortfall in 138, higher surviving share in 46 and higher principal write-off in 189, with ±10⁻¹⁰ treated as a tie. These counts depend on the design, grid weights, policy closure and clock. They supply no probabilities of real-world failures. The failed paths have no assigned continuation.

## Counterexample to a stronger stability claim

The local experiment fixes a homogeneous underwater book and removes external pressure. It has unbounded mathematical time, no new borrowers, no initial transfers and zero prehistory of wage losses. The following numbers describe nonlinear iterations in `first/local.csv`, without a stop at g = .02. The seed is 10⁻⁶ and the opening share is one. Rates and loss severity here are imposed examples.

- With P₀ = 1.20 and four steps per month the per-step positive root is 1.018947. The first equity breach occurs at month 152.50.
- With P₀ = 1.35 and four steps the current coefficient is .995807 and the lag coefficient is .009505. Their sum exceeds one, with a root of 1.005120. The gap nevertheless peaks at .036453, then falls below display precision. After 500 model years n ≈ .031830. Enough borrowers have left to reduce the lagged wage coefficient. This is severe runoff, never a restoration of the original book.
- With P₀ = 1.35 and only one step per month the trajectory instead breaches at month 604. A quantitative boundary statement requires a clock sensitivity check. These distant horizons are diagnostic iterations only.

Here a locally amplifying perturbation can coexist with later capital survival. A bank may also have a zero shortfall and still lose nearly its entire mortgage franchise. The derivative of the signed shortfall covers a pre-distribution, pre-subscription balance. At a negative signed shortfall the actual gap after distribution remains zero locally. The benchmark cannot establish a response to AI in observed borrowers or lenders.

## Further analysis after disclosure

The main study and the reviewer obtained the same one-month lag, the restricted local stability criterion and foreign accounting identities. The first-pass proof in `derivation.md` bounds the permanent decline at equality above and below by fixed positive multiples of the square root of the initial seed. The following refinement was developed after the independent packets were compared. Symbols follow the reviewer derivation, where B is the positive delayed coefficient, χ = bα₀/(1−α₀) and h = ℓ−κ+d r₀. Hold s and all parameters fixed.

Write D = d μ ρ (b + χ n̄), and let ε = g₀ > 0. At A+B=1 with positive h and nonnegative direct persistence a, the proof gives S∞ = O(√ε), maximum g = O(ε) and n̄−n∞ = O(√ε). The following two expansions hold uniformly in j,

    Σ_(t=0 to j) v_t = D S_(j+1) + O(ε)
    n̄ − n_(j+1) = n̄ D S_(j+1) + O(ε).

Indeed, the lost final s lag terms total O(s ε). Replacing the changing share by n̄ costs at most a constant times (n̄−n∞) S∞ = O(ε). The exponential remainder has the same order. Sum the E increments to infinity and use ΣR_t = O(ε S∞). Since 2 Σ g_j S_(j+1) = S∞² + Σ g_j² and Σ g_j² = O(ε S∞), the result is

    ε = (B D/2) S∞² + O(ε^(3/2)),
    n̄−n∞ = n̄ √(2 D ε/B) + O(ε).

This is a statement about a fixed initial equity gap with zero wage-loss history. The total run-off includes the contribution of the lag. Holding n fixed in that coefficient would miss the leading nonlinear stabilizer.

A useful prospective tail check follows from monotone n. After at least s steps let M be the maximum g over k−s through k, ν = n_(k−s+1) and D(ν) = d μ ρ (b + χ ν). With M>0 and no clipping or other intervention active, define

    R = a + [h+(1+d i₀)M] expm1(D(ν)M)/M.

When R<1 and M remains in the local region, each block of s+1 further gaps is bounded by R times the previous block maximum. This follows by replacing the entering gaps by M, using monotonicity of the exponential and of expm1(x)/x for x>0, and then repeating on the smaller block. For M=0 all gaps remain zero. At positive M the remaining sum from k is at most U=M[1+(s+1)R/(1−R)]. The sum of remaining hazards is at most D(ν)U + d μ ρ χ ν s M. The last term accounts for the inherited lag. Applying one minus the exponential of the negative bound and multiplying by n_k gives a bound on future runoff. This argument uses exact real arithmetic. A tiny analytic tail does not certify roundoff in the simulated prefix.

## Numerical reconciliation

`compare_model.py` checks 41,201 entries and identities in 13 groups covering 2,467 row comparisons as recorded in `comparison.csv`. The maximum numerical difference was 9.50 × 10⁻¹¹. The tolerances account for 10-decimal publication rounding, including sums of two reported durable stocks. All tests use the reviewer's ledger or local reconstruction. The following distinctions matter.

1. Before disclosure the reviewer independently fixed the four settings over five clocks, 480 monthly records, 1,024 paired binary corners and local perturbations with fixed μ and varying collateral. The monthly stock comparison covers n, K, J, the gap, the capital ratio, three deposit balances, aggregate durables and the two cumulative loss measures. The reviewer's last substep flow is different from the chapter's mean flow over a month. These flows were excluded from the row-by-row match.
2. The reviewer integrates the exponential discount exactly within each constant substep. To compare the chapter's midpoint measure, multiply that integral by x/sinh(x), x=.03d/2. This is purely a numerical convention. For an interrupted schedule the comparison uses the attempted failure date and cause. The reviewer's last completed stocks precede the failed update.
3. After disclosure I also ran the same ledger under the published contract variants, timing alternatives and flagged clock refinements. For an initial departure from the equity target, the no-pressure control cancels from paired differences. The level comparison uses the common 0.91 reference where necessary. The added pulse check varies μ and applies the study's g=.02 cutoff and 120-year horizon using a signed gap recurrence computed in differences. These extra checks are distinct from the initial blind computations. They compare selected corresponding quantities, without certifying the entire chapter, parameter choices or external validity.
