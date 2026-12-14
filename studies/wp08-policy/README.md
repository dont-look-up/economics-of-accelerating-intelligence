# WP08 · Relief while eligibility is being verified

*Policy methods note 0.1 · research draft · 14 December 2026*

How should a government divide a fixed appropriation between an immediately available equal payment and a screened payment after a delay? A central ambiguity is whether a later transfer can repair an earlier loss. We give an exact solution under a monthly income-floor objective. These are **synthetic stress tests** of an allocation rule. The shares do not prescribe a tax rate, program or benefit level.

## Motivation and scope

* [IMF Staff Discussion Note 2024/002, key findings and policy recommendations](https://www.imf.org/en/Publications/Staff-Discussion-Notes/Issues/2024/06/11/Broadening-the-Gains-from-Generative-AI-The-Role-of-Fiscal-Policies-549639) discusses fiscal responses to uncertain AI disruption and the role of social protection. It gives no calibration for this exercise.
* [Aiken et al. (2022), Nature 603, 864–870, abstract](https://doi.org/10.1038/s41586-022-04484-9) study targeting of emergency support in Togo. The setting motivates examining exclusion and inclusion errors. Their program and results cannot be transferred directly to displaced workers in another setting.
* [OECD C/MIN(2017)3, Figure 24](https://one.oecd.org/document/C/MIN%282017%293/en/pdf#page=54) illustrates winners and losers under a budget-neutral basic income reform. Our program supplements existing payments. Replacing them would change the initial distribution and therefore the problem.

Targeted source checks, 14 December 2026. A full review of policy alternatives and country-specific legal or fiscal analysis remain pending.

## P8.1 · Accounting

The population has mass one. For H=12 months a fixed group of mass q=0.25 has a monthly net income shortfall of one unit after existing insurance. Everyone else is above the floor. A stylized levy on incremental rents of one unit per capita collects r=0.20 times a collection factor, either 0.4 or 1. Taxpayers remain above the floor after taxes. Uncollected rents remain private. The levy redistributes existing income. It creates no output. The partial-equilibrium exercise holds labor supply, prices, investment and rent location fixed.

Choose one share u before seeing the state. Every month ur is spent equally across everyone, leaving uU per person after operating costs, U=0.98r. The balance accumulates without interest in a dedicated reserve. After d months the screened program spends (1−u)rH/(H−d) each remaining month, using current receipts and reserves. Among those in need a fraction s qualifies. Among the rest f qualifies. Membership stays fixed. The payment per qualifying person after costs is (1−u)T where

$$m=qs+(1-q)f,\qquad T=\frac{0.90rH}{(H-d)m}.$$

At t≤d, the end-month reserve is t(1−u)r. At t>d it is d(1−u)r(H−t)/(H−d). Both expressions are nonnegative. At H the reserve is zero and cumulative transfers plus operating costs equal Hr exactly. No borrowing, administrative fixed costs, transfers from abroad or pre-existing cash buffer are assumed. Reserves count as a public asset while awaiting disbursement. Only this program's budget closes, with no claim about the full government balance sheet.

## P8.2 · Delay and the welfare criterion

Measure total **uncovered monthly income gaps per person**. Surplus support cannot compensate for a past shortfall. This normative convention models a binding monthly need and no borrowing. It gives no extra weight to depth or duration. With w=(H−d)qs and U<1, loss in each state z is

$$L_z(u)=(qH-w)(1-uU)+w\max\{0,1-uU-(1-u)T\}.$$

For u=0, screened relief removes min{(H−d)qs,0.90rHqs/m} from qH. Therefore delay has no effect on measured total relief until the screened payment exceeds the monthly gap. Additional delay then costs qs per month. This kink comes from the objective. If households could perfectly shift transfers across months at zero cost, they could pool annual payments and the delay term would disappear for **every** u under the fixed-membership assumption. Under a convex hardship penalty, postponement could instead cause losses even before saturation. Data on missed rent, arrears and access to bridging credit would distinguish these mechanisms.

With accurate screening and full collection the screened-only loss is 0.9683 after either zero or three months of delay and 2.2875 after nine. The immediate-only loss is 2.4120 in each case. Under perverse screening an affected person is less likely to receive payment than an unaffected one. Such a failure is a stress case for emergency preparedness, never a recommended eligibility design.

## P8.3 · Robust decision under a finite state set

For each state compute the oracle loss J_z=min_v L_z(v) over the same feasible allocations. The oracle can see z. The government instead minimizes the largest regret L_z(u)−J_z. This objective caps losses relative to a state-specific alternative. It places no direct limit on absolute hardship. We also divide regret by J_z>0 to test how the normative scaling changes the decision. No state frequencies or expected returns are inferred.

Each function is convex piecewise linear. Its one possible interior knot is (T−1)/(T−U) when T>1. Each oracle is attained at a feasible endpoint or knot. Between successive knots the upper envelope of affine regrets attains a minimum at an endpoint or pairwise crossing, including the endpoints of any flat minimum. Enumerating all such points solves the continuous problem to floating-point precision. For the independent 0.001 grid check a valid loss Lipschitz bound is qH(U+T). Take its maximum across states and divide by the smallest oracle loss for proportional regret. The grid optimum cannot exceed the continuous optimum by more than this bound times the grid spacing.

**Synthetic results.** Delays are 0, 3 and 9 months. Screening pairs (s,f) are (0.95,0.02), (0.65,0.15) and (0.25,0.35). The baseline crosses all three rules with the two collection rates and three delays. The columns express the share of the appropriation paid through the immediate channel and the largest regret within that design.

|Design|Immediate share|Worst regret|
|---|---:|---:|
|18 states|20.08%|0.2898|
|Only accurate screening|16.52%|0.2385|
|Exclude perverse screening|16.99%|0.2453|
|No delay|10.68%|0.1542|
|Low collections only|10.68%|0.0617|
|Minimum immediate payment|57.00%|0.0863|
|Proportional regret|9.66%|14.40%|

In the full grid, accurate screening with little delay and perverse screening after nine months bind at the optimum, each at full collection. Both pure programs have larger worst regret (0.4005 for screened and 1.4437 for uniform). The numerical ranking shifts when the state set or loss measure changes. Restricted-set and constrained-oracle regret values use different benchmarks and cannot establish a welfare ranking across rows.

## P8.4 · Guarantees, rights and implementation

An illustrative guarantee of at least 0.04 immediately to everyone requires u≥0.04/(0.98×0.08)≈0.5102 across these states. A guarantee above 0.0784 is infeasible without changing the budget or funding source. These thresholds are mathematical consequences of arbitrary inputs. Rights must be specified separately from the optimization. A formally equal transfer may exclude residents without identification, banking access, a fixed address or digital connectivity. A screened program requires accessible claims, human review, correction, appeal, privacy protection, non-digital alternatives and scrutiny of differential coverage. Include resulting delays and costs before country-specific evaluation. No legal sufficiency is asserted.

This stylized levy assumes enough taxable rents accrue domestically. A service exporter can lose wages while a foreign owner receives the gain. If locally collectible rents vanish, the budget collapses even as need rises. Future work should link the tax base to the [trade module](../wp05-trade/), distinguish profit shifting from incidence and compare international revenue sharing, existing insurance, bridge finance, ownership funds and supply-side measures. A serious evaluation needs joint country-specific stress sets for revenue, need and administrative capacity. Correlated collection failure and displacement could overturn these rankings.

## Reproduction and challenges

[Design](protocol.md) · [Code](policy.py) · [18 state outcomes](synthetic_losses.csv) · [7 decisions](synthetic_regret.csv)

Run `python3 policy.py` here with Python 3.10+ to compare all archived entries and run three checks covering monthly flows, the optimization grid and the immediate floor. Use `python3 policy.py --write` to regenerate the synthetic tables. No stochastic draws, external libraries or private records. The column min_uniform_regret reports the worst regret at the lowest feasible immediate share.

|Criticism|Assessment|
|---|---|
|Retroactive payments may repair loss.|Confirmed. Perfect smoothing removes this delay mechanism.|
|The comparator may violate minimum entitlements.|The floor experiment constrains both the oracle and the common policy. Actual entitlements require separate review.|
|The state space drives the answer.|Confirmed by the seven specifications. Observational bounds remain open.|
|The decision could adapt to revealed revenue or delays.|Open. A contingent policy could dominate the fixed allocation.|

The same AI process produced the derivation and code. External review remains pending.

## Kurzfassung

Das Modell vergleicht eine sofortige Zahlung an alle mit späteren gezielten Hilfen bei gleichem Gesamtbudget. Eine Verzögerung wird im gewählten Maß besonders teuer, wenn spätere Zahlungen den laufenden Bedarf übersteigen und frühere Not nicht mehr ausgleichen können. Bei perfektem Zugang zu Überbrückungskrediten entfällt dieser Mechanismus. Der rechnerische Anteil der Soforthilfe ändert sich stark, je nachdem, wie Fehlentscheidungen gewichtet werden und welche Mindestzahlung garantiert ist. Die synthetischen Zahlen begründen keine reale Transferhöhe.
