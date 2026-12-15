# Independent numerical review · WP05 T5

15 December 2026 UTC. A second Codex agent reconstructed the calculations from the design and four tables before consulting the main analysis. [Code](independent.py) uses rational numbers, with certified enclosures for the one interior square root. Run `python3 -B review/independent.py` from the study. The comparison is conditional on shared data. It cannot verify the underlying disclosures or stand in for external peer review.

## Recognition, balances and cash

All amounts in this section are EUR millions. At fixed 24.9% the displayed proportional earnings less ownership times lagged net income are +0.0163, −0.0407 and +0.0265. Each is compatible with nearest rounding. All three signed income bridges add exactly.

| Years | Proportional change | Changes in policy, basis, elimination | Recognised change | Ratio of changes | Cash change | Recognised change per 100 of purchases |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| 2023–24 | −1.8 | +6.1, −0.7, +14.9 | +18.5 | −1,027.78% | +7.4 | −0.436 |
| 2024–25 | +91.5 | +14.9, −2.3, −97.2 | +6.9 | 7.54% | +95.1 | −0.399 |
| 2023–25 | +89.7 | +21.0, −3.0, −82.3 | +25.4 | 28.32% | +102.5 | −0.835 |

The first ratio has a small negative denominator and describes opposite movements. The purchases ratio falls in every comparison. These are time and perimeter comparisons, with no estimated incremental recovery rate. A lagged consolidation cannot simply be replaced by the holding company's profit or the GmbH's sales. The latter happen to match within rounding only in 2024.

Cash less the same September payable is −0.023, +0.009 and −0.056. The last gap exceeds the combined rounding allowance 0.0505 by 0.0055. Both observable subsequent fiscal-year payments equal prior payables. Timing is consistent with that pattern, but no transaction-level link follows. The investment closing balance less opening, earnings and OCI plus distributions leaves +11.1 and +9.3, far above a 0.25 rounding allowance. In 2025 advances declined 223.8 while loans rose 466.7. Across the four asset-side fields the arithmetic change was +92.8, against +53.1 in the two obligations. Keep gross columns separate. A sum may double-count any overlapping classifications.

## Geography and contracting

All cell totals reconcile. The two named regions accounted for 50.50% of 2025 sales and 4.11% of the specified assets. Omitting both from both years changes 2024–25 growth from +4,404.4 to −1,330.3. Each omission alone leaves positive growth. The joint omission leaves positive growth over 2023–25. A fraction immobilised times one minus the fraction rerouted must reach 26.70% of the pair's final sales or 46.27% of China's to remove 2024–25 growth. Applying a common haircut to both years requires 76.80% for the pair and cannot erase growth via China alone. Geography of customer facilities need not locate capital ownership, final uses or alternative demand.

For price shock `x` and substitutable share `z>0`, give up downstream recovery on the switched units. With fixed cost `F` and redeployed fraction `r` of incumbent base contribution `m`, indifference requires premium `p = (1−rho−theta*alpha)x − theta(1−r)m − F/z`. With full supplier recovery, zero pass-through and no redeployment, the 24.9% owner can pay 7.51 on a 10 increase if m is zero, but only 5.02 if m is 10. Retaining downstream recovery when switching would raise both thresholds by `rho*x`. With no incumbent supply, a replacement instead saves lost downstream contribution. If both choices forgo the same equity contribution, that loss cancels in the replacement comparison. The script checks transfer conservation, ties, fixed costs and zero capacity.

## Downstream result and an additional loss test

At 20% of 2025 net revenue, activity income cannot reach half of operating income under nonnegative allocated net costs. The gap is NT$206,235.2 million. Even attributing the entire positive net operating credit of 447 separately leaves 205,788.2. Unbounded offsetting gross credits or negative common cost allocations would break this cap.

For the change, the six vertices of the two-margin unit square cut by the difference cap give the sharp nonnegative-profit limits. Other income is residual and feasible because each activity sales cap is below group profit and net cost. Group growth is NT$614,039 million. Minimum caps for half and all growth are respectively 0 and 0.48944 under wide shares, 0 and 0.60726 under narrow shares, and 0.12792 and 0.83510 under the illustration.

**Allow losses while retaining the cap.** To maximise favourable minus adverse year earnings, call the two sales ranges `[a,A]` and `[b,B]` and the adverse year's total net cost `C`. Mixed signs contribute at most `d max(A,B)`. If both margins are negative and the adverse loss rate is `u`, the most it can lose is `u min(B,C/(1+u))` for `u≤C/b−1`. The favourable year needs a loss rate of at least `max(0,u−d)`. Use its lowest feasible sales `a` and verify its cost cap. For `u≥d` maximise

    u [ min(B,C/(1+u)) − a ] + a d.

The candidates are endpoints, the kink `C/B−1` and the stationary point `sqrt(C/a)−1`. The code bounds the relaxed maximum and exhibits feasible values within 10⁻⁹ million. Across these inputs the upper change bound remains unchanged throughout 0 to 1. The lower bound falls sharply. For wide shares its worst case uses 2025 sales `sqrt(1,872,962 × 289,430.8)`, strictly inside the share interval. At equal margins the lower change is −689,853.646 against −197,956.2 under nonnegative profits. Checking share corners alone would miss this endpoint. A cap of one no longer exhausts possible differences once margins can be negative.
