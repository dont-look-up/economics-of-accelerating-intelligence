# What the objections changed

**WP04 · 15 December 2026.** This is a public account of internal AI checks and follow-up calculations. The [first objections](../baseline/review/review.md), [first response](../baseline/review/response.md), [mathematical pre-reading note](../bounds/prereading.md) and [later report](../bounds/review.md) remain intact. No human referee, external validation or priority determination is implied.

The original [design](../baseline/design.md) selects two survey sources and 54 synthetic settings. It is internally dated. Additional demand, ownership, assignment and payment checks in the archived manuscript followed inspection of those settings. The further [revision note](../extension.md) is downstream of both reports. The particular counterexamples, compensation threshold, extraction of additional survey vintages and detailed choice of sensitivity radii were selected during the revision. The complete negative results and limiting cases are part of the release.

## 1 · The example could be sold as a finding about automation

The task replacement, import cost, hours per unit, price rule and demand elasticity enter as assumptions. The price rule is a restriction on pass-through. The firm does not choose adoption, negotiate wages or solve an optimal pricing problem. The main text gives the external balance and the cost-of-living index separately from volume measurement. Imported services require a reference price in the old period, where they were absent. A different reference can alter measured production without changing any household cash flow.

A calibrated heterogeneous-household model already addresses ownership and gains from automation. The comparison with Briglia, Luetticke and Rachel appears before the model. The claimed contribution here is conditional identification with the same missing assignment across states and a separate test of owner-only reach. Neither a new general displacement mechanism nor a first use of the surveys is claimed. The paper offers no evidence on the pace of capability growth, the productivity of a particular technology or the prevalence of the example.

## 2 · A rising median can trace a different person

The paper and first figure present the median level ratio, median of personal changes and income of the originally middle household together. A unique initial median makes assignment 51234 easy to interpret. Six of the 120 original assignments have ties at the initial median, including an upper witness. The calculation uses sets of tied slots. The fraction 60/120 for opposite signs is a count, without a population measure on possible assignments.

The [profile](../results/profile.csv) separates all five cross-sectional ranks from the five ranks in the distribution of individual changes. The minimum, 20th percentile and bottom-fifth average agree on indivisible assignments of five equal types. They can differ on a single split plan. A common endpoint for the first rank band follows by integrating its pointwise inequalities and using that a permutation's quantile function is constant throughout the band. Two different bands need not have the same optimising match.

## 3 · The first numerical check reused the proposed solver

The first threshold routine and one baseline test share code. They remain for provenance. The [second check](../bounds/check.py) solves the fractional two-count problem using slopes of a scalar dual, with 13,000 monetary tests at levels 0.5 and 0.6. The [separate sweep](../bounds/rank_hulls.cpp) uses exact hull arithmetic across every rank for one through seven groups. It visits 1,225,281,233 row multisets after deleting row relabellings. These finite checks support the proof. They cannot establish its extension to untested models.

Proposition 1 now requires a single column ordering for all rows at both dates, fixed positive cells, full support availability, equal marginal masses and the same lower quantile level. The strict second inequality stays strict. A proof by augmenting paths establishes the two-count condition. The alternative two-axis construction, one-axis proof check and exact failure examples remain in the mathematical report. Cases that fail include orderings that differ by row, excluded cells, changing both factor orders, different probabilities at the two dates, averaging central ranks and unequal masses at the original type level.

## 4 · Direct and funded portfolios may vary separately

All 7,200 pairs of distinct direct and pension arrangements remain fixed across adoption. With imposed sales the upper endpoint widens in 18 settings without changing any sign classification. With autonomous foreign orders the ownership restriction changes three classifications. Permutations alone do not solve the fractional three-way problem.

[Transport](../transport.py) solves the upper-threshold programmes for the full uniform three-way table. [Independent checks](../verify.py) reconstruct all columns directly and verify the margins, lower and upper witnesses, objective inequalities and excluded old thresholds. An exclusion at an earlier, smaller ratio remains an exclusion at the final candidate. Across the six price and payout pairs all 410 [certificates](../results/three_way_dual.csv) pass. Equality with the unbundled permutation endpoints holds in these six examples.

A [two-type construction](../results/counterexample.csv) at the same technology breaks the general claim. The .35 budget share was chosen after seeing the gap at .15 to show a sign reversal. The fractional example proves improvement. We have no need to assume it attains the global maximum.

## 5 · Heterogeneity can move the whole economy

The original foreign-demand check moved ten paired settings into different sign classes. In that calculation the common budget share still insulated aggregate conditions from the match. Varying shares by wage slot preserves the column order for fixed output. When foreign orders are independent, output also depends on the assignment. The theorem for fixed cells then cannot simply be applied to the final ratio.

[Basket bounds](../results/baskets.csv) include a limiting plan, a strictly feasible perturbation and an attainment flag. Five of twelve endpoints can only be approached. For each threshold problem a separate support enumeration checks the optimisation with one to three active permutations and all relevant equalities. In the last row of the paper's basket table the best indivisible gain is 8.82%. The supremum is 9.78%. Replacing a strict count by its closure without testing attainment would incorrectly report a maximum.

## 6 · Compensation can change demand, and utility requires judgements

With equal shares and fixed prices, the sum of surplus cash is the right upper bound for costless lump-sum protection. With different shares and autonomous foreign orders it matters who receives the transfer. Eliminating output from the budget gives weights equal to one less the marginal domestic cash supported by a unit of spending. The [720 comparisons](../results/transfers.csv) evaluate the correct threshold as well as the frozen calculation. At elasticity 1.5 both give the same verdict for every tested assignment. The illustrative failure at 1.56 for 54321 was deliberately selected near a disagreement boundary.

A feasibility result does not establish a collectible tax base or consent. Anonymous welfare comparisons value equal real resources using several curvatures. Cumulated lower-tail sums give only a partial order. Crediting retained retirement income at 0, 50 or 100% changes the resource concept and leaves actual cash access fixed. Neither the curvature, the value of released time nor the present value of deferred claims is estimated. The calculation omits risk sharing, welfare abroad, worker search and the cost of transition.

## 7 · Ownership statistics do not observe the loss

Survey-based results are conditional bounds. Switching from a quarter of US bottom-half families assumed exposed to 10% changes the premise. Switching from exposure in every European income bin to only an economy-wide rate can erase a positive lower bound. We now display the entire path between those restrictions, hold the overall exposure fixed and test the endpoints by filling exposure segments independently. The US conditional mean tightens the median-only restriction at large gaps. The Chilean category is deliberately broader than listed stock. A conservative lower bound remains possible even when an exact match of asset concepts does not.

The original source editions remain visible next to updated editions. We cannot infer bin-level wage shocks, qualifying firm exposure, realisable income from indirect holdings, an international average, or a confidence band from the available extracts. The [source ledger](../evidence/sources.md) documents publication and reference years, differing coverage and the limits of these checks. Household panels linking adoption, wages, portfolio beneficiaries, actual receipts and prices would permit a different empirical exercise.
