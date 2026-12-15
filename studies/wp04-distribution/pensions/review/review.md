# WP04-P · Internal replication and adversarial checks

**Scope.** A second AI implementation shared the chapter question, data and [blind specification](../blind.md). It received no code, numerical targets or draft findings before fixing [its first solution](FIRST.sha256). The initial [plan](plan.md) records what had already been observed. This is an implementation check. It provides neither external peer review nor a new sample. [Primary-source checks](sources.md) describe coverage gaps.

**Conclusion.** The gross equity comparison survives demanding changes in wrapper weights. Type allocation and the step from resource ownership to early cash remain weakly identified. The observed 150 UF summaries contradict universal maximum requests under the stated same-population valuation model. That contradiction persists if both statistics exclude the same people. None of these calculations identifies an AI return, worker incidence, actual household payments or compensation for wage loss.

## 1. Through the pooled vehicle

For wrapper \(j\), multiply the Chilean instrument position \(X_j\) by the issuer market value divided by the same legal series' total net assets, \(w_j\). Match dates exactly. The three terms sum to \(S\). The comparator \(D\) covers **all issuers** in the direct foreign share and ADR category. The scopes differ, so \(S/D\) is a comparison of disclosure categories. Adding the look-through values to wrapper values would double count assets. A 10% change holding all other marks fixed also differs from a predicted portfolio return.

At the seven dates, \(S\) ranges from USD 579.96m to 971.07m. \(S/D\) ranges from 6.24 to 21.56. The smallest ratio still exceeds 6.16 under adverse errors of a full displayed unit in each calculation input. Replacing all ratios by schedule ratios changes any sum by less than USD 0.40m. Removing any one term at each date leaves a larger amount than \(D\). The March-to-March increase of USD 201.68m splits into −22.44m from changes in wrapper amounts and +224.12m from changes in weights under the equal interaction split. A wrapper amount can move with valuations or exchange rates as well as trades.

Outputs include [position matches](first/positions.csv), [joint sensitivity](first/materiality.csv), [changes](first/movement.csv) and [row checks](first/sum_checks.csv). The December 2025 foreign subtotal fails its independent sum check. None of the headline comparisons relies on that field.

### Can types C to E hold the measured exposure?

Let \(z_{tj}\ge0\) allocate \(X_j\) over five types. Total placements in each type are limited by reported ETF capacity \(C_t\). A scenario caps each listed provider's placements in the type at \(kF_t\), with \(F_t\) a proxy for the entire type's assets. Unlisted holdings can fill unused ETF capacity with no further restrictions. VTV and any other unpriced named positions use capacity at **zero objective weight**. Their true exposures need not be zero.

The objective sums \(w_jz_{tj}\) over the priced wrappers and the target types. Route each wrapper through eligible provider-type pairs to the final type node. Integral cost scaling preserves the exact ordering of weights. The code uses rational capacities and shortest augmenting paths, checks a separating cut on failure and residual reduced costs on success. A negative residual cycle would improve a fixed flow. Without such a cycle the terminal cost is optimal, since any alternative differs by a circulation. Fractional filling independently checks uncapped extrema. Convex mixing permits any intermediate exposure between feasible endpoints.

For each nonempty set of wrappers \(U\), let \(d_t(U)\) count distinct providers eligible to place some member of \(U\) in type \(t\). Forcing the entire measured exposure to one side restricts the three priced wrappers alone. A cut keeps \(U\) on the source side. Eligible provider-type nodes must follow those wrappers if these connecting arcs are given infinite capacity, which does not change feasible flows. At each type the smaller cut is either \(C_t\) or \(kd_t(U)F_t\). Hence feasibility is equivalent to

\[
\sum_{j\in U}X_j\ \le\ \sum_t\min\{C_t,kd_t(U)F_t\}
\qquad\text{for every }U.
\]

For every subset \(T\) of types cutting their \(C_t\) arcs, divide the positive residual \(\sum_{j\in U}X_j-\sum_{t\in T}C_t\) by \(\sum_{t\notin T}d_t(U)F_t\). The largest quotient is the minimum cap. A positive residual with a zero denominator rules out placement even without caps. The [cut file](first/critical.csv) stores the binding numerator and exact rational denominator separately. The review verifies feasibility at every finite threshold and infeasibility just below it.

- Without provider caps, all measured exposure could lie outside C–E on every date. All could also lie inside except in June 2025. That date lacks USD 349m of wrapper capacity in C–E. Its maximum share of \(S\) is 97.19%.
- With the four recurring wrappers and a common 5% provider cap, March 2026 permits 8.43% through 100% in C–E. Such a cap can have bite even when each listing separately passes.
- Extending the same cap to every observed named wrapper makes December 2025 infeasible. Adding VGT puts the minimum feasible provider cap at 5.2457%, or 5.2499% using the CLP-scaled type assets. The shortages at 5% are USD 525.66m and 534.21m. A conditional restriction can break when coverage expands. This gives no evidence of a regulatory breach.

[Extrema](first/capacity.csv) and [allocations](first/witnesses.csv) treat each date separately. Identifying types with a retirement option does not identify the beneficiaries in those types, their other accounts, or the amounts liquid within a given horizon.

## 2. A public reserve

Both years pass the [entity controls](first/entity_checks.csv). For FY2025 the entity recognized investment income of JPY 41.400tn. Net profit was 41.333tn and retained earnings rose 40.629tn after treasury transfers. Principal redemptions and treasury transfers sum to JPY 0.7134tn. Subtracting new entrusted principal changes the sign to −2.5118tn. The same distinction holds in FY2024. In both years national-account net outflows coexist with larger employee-account net inflows. The [scheme bridge](first/account_bridge.csv) prevents a single aggregate from concealing that difference.

The [trust residual](first/reserve.csv) is intentionally measured before deducting operating receipts. It is exactly the negative of that cash item in each year. This closes the bridge from investment income, placements and recovered principal to the change in trust assets. Neither recognized gains nor gross remittances trace a payout from a specific issuer to a particular worker.

NVIDIA units fell while its yen mark rose JPY 1.4522tn. With equal interaction splits the quantity contribution is −70.49bn and repricing contributes +1,522.69bn. [Ratio changes](first/jp_changes.csv) further split the effects of moving denominators using the average reciprocal denominator. [Perimeter comparisons](first/ownership.csv) use the annual report's rounded managed assets, distinct from the chapter's exact trust assets. The omitted-line ceiling is a displayed top-ten comparison for a single comparable security.

US prices times share counts and displayed exchange rates fall short by JPY 162.46m and 160.90m. The displayed yen mark alone allows only ±50m. Allowing a half-unit in the last decimal of displayed FX suffices for FY2025 alone. Also allowing a half cent on the US prices would fit both dates. Such a wider stress does not establish the valuation convention. [Price tests](first/price_check.csv) report all three assumptions.

## 3. From a legal maximum to early cash

Of 10,836,205 request records, 67,699 lack the necessary balance information. For the 10,768,506 classified people, the person-weighted interior slope of the maximum is 0.246485 UF per extra UF. Allowing missing cases slopes in [0,1] gives [0.244945,0.251192] overall. Under the stronger stylized calibration using reported mean amounts as weights, the elasticity to proportional balance changes is 0.496806, or 0.409610 for the first installment. The requested status means miss their combined mean by 105.58 CLP. The analogous paid discrepancy is 0.68 CLP, within joint display rounding. Such totals cannot automatically serve as consistent weights. See [moments](first/moments.csv) and [status checks](first/request_checks.csv).

With \(W(B)=\min(B,\max(35,\min(B/10,150)))\), early contracted cash is \(W\) at or below 35 UF and \(W/2\) above it if the second payment is still outstanding. Raising a 350 UF balance by 1% raises eventual cash by 0.35 UF but reduces this early amount by 17.325 UF. Holding a past request fixed subject to the new maximum is a continuous comparison. The operational integer rule can preclude that choice.

[Finite supports](first/finite_bands.csv) use knots at 35, 350 and 1,500 and the same knots divided by the shock multiplier. Each segment is affine in level changes or fractional-linear in changes relative to the old **total** request. Endpoints and one-sided limits suffice. The default allows open bands, while a closed-band stress includes the value at 350 even in the proportional band. This distinction matters for the timing discontinuity. [Aggregates](first/finite_totals.csv) give UF per person or relative changes weighted by implied requests, without using a single CLP conversion rate.

At +1%, the open-support range for mean first cash on classified people is −7.3768 through +0.2937 UF. The conditional median restriction narrows the loss to −3.6884 UF. In the flat 35 UF segment the reported ratio median of 27.0% places the middle balance well away from either threshold under full requests. At most half the people can occupy either extreme. For a positive shock the upper capped band contributes zero in any event. This is a conditional restriction on the 35 UF segment. Applying the full-draw rule to all observed CLP amounts is untenable under the following valuation assumptions.

### Additional challenge after the first comparison

At par even the lowest full 150 UF request exceeds the conditional mean. With a ±1% value change and ±1 CLP per individual, the mean alone fits but the displayed median requires the common-set mean to be at least CLP 4,278,065.20 at the reported count. The reported mean is 4,270,673. Under a common denominator, whole-percentage partial choices and no other departures, at least 1,270 cases must depart from a full request even with that stress. The file's `necessary_underpayment` label denotes this conditional count of departures. It makes no claim about incorrect payments.

The [denominator proof](denominator.md) directly tests whether different sample sizes could repair the contradiction. Under the stress, if the median uses all 723,701 people, the mean must omit at least 180,845. If the mean uses all, a conventional midpoint median must omit at least 241,090. Equal-sized samples allowed to differ must each omit at least 103,334. These thresholds are attainable for the two moments alone under continuous interval supports. See [constructive witnesses](extra/denominators.csv) and [moment tests](extra/cap_moments.csv). Neither different timing nor partial requests are individually identified by the inconsistency. The check is specific to the historical withdrawal, with no account linkage to the recent equity snapshots.

## Reproducibility and boundaries

Run `python3 -B review/compare.py` from the chapter directory with standard Python 3.10 or later. It verifies the review manifests, runs synthetic tests and regenerates the 17 original and two supplementary tables in temporary storage. It then compares selected chapter results. For the independent first pass alone run `python3 -B review/verify.py`. For the later cap stress alone use `python3 -B review/denominator.py`. An alternate chapter root can be supplied with `--chapter`. No optimization flags. No network calls or solver packages are needed.

The first numerical seal is dated 05:23:53 UTC on 15 December 2026. It contains 1,563 data rows. The denominator supplement was separately fixed at 05:26:57 UTC after inspecting the chapter's additional protocol and cap test. The checksums are local integrity records. Dates are the internal chronology.

The comparison passed on Python 3.10.8 and 3.14.1. Of 3,328 checked fields, 2,106 use the first-pass records. Later additions cover 1,120 fields for type-specific capped endpoints, 60 for payment choices and 42 for cap moments. The compared allocation results include all 280 chapter rows. All 126 cap thresholds agree, including exact fractions where finite. Numerical comparisons use absolute tolerance \(10^{-9}\) after unit conversion, except discrete and exact checks as indicated in code. Shared data, common mathematical methods and deterministic identities limit the information in the count of matches. Both flow implementations use shortest paths. Small exhaustive cases, exact cut inequalities and the uncapped independent filling argument reduce algorithm dependence.

No claim of complete chapter replication follows. In particular this review does not independently establish the expanded administrator-level monetary reconciliation, the dividend examples, all display-box envelopes, retirement rules or later labour-market implications.
