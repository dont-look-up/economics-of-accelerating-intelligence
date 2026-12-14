# WP04 / T1 · Can a service export boom leave most residents worse off?

**Exploratory analytical note · 14 December 2026 · synthetic economy · awaiting human review**

In a five-household economy the same increase in resident income can coexist with a falling or rising median, depending on pre-existing equity ownership. A uniform dividend can lift the median and still leave households worse off even when targeted compensation is feasible. A consumption-price shock can eliminate the resources needed for compensation. These statements describe possibilities under specified institutions.

## 1. Link to the international accounts

Take the [WP05 / T1 service chain](../wp05-trade/README.md) with unit initial wage and labor requirement, quantity one, cost markup 40%, demand elasticity 2.25, no external demand shock and no redeployment. The new technology uses 0.55 hours and 0.25 imported fee per unit. The foreign supplier retains an 80% operating margin. Foreigners own 80% of the exporter and residents hold 25% of the supplier. Exogenous equity shares avoid modeling financing. Conditional on these shares, residence and location of production differ.

The wage bill falls by 0.09132 while residents gain 0.02574 in downstream and 0.08261 in upstream dividends. Total resident income rises from 1.08 to 1.09702 (+1.58%). All households spend all disposable income on imports. With distributed profits and zero net taxes, consumption imports equal export receipts minus imported intermediate services plus net primary income from abroad. This closes the exporter's current account. Exogenous world prices and foreign demand preclude a global equilibrium interpretation.

## 2. Who owns the gains?

One household of each type, equal population weight, no within-type variation. All shares below are synthetic. Wages shrink proportionally at the fixed wage. Households hold shares of the resident-owned portion of each firm. In the equal alternative, each owns one fifth of both resident portfolios before and after the technology change. Compare changes against each regime's own baseline.

|Type|Wage share|Downstream share|Upstream share|Budget share of good A|Income change at unchanged prices, concentrated holdings|
|---|---:|---:|---:|---:|---:|
|1|9%|0%|0%|45%|−9.13%|
|2|16%|0%|0%|35%|−9.13%|
|3|20%|3%|0%|25%|−8.64%|
|4|25%|17%|5%|15%|−5.43%|
|5|30%|80%|95%|10%|+19.69%|

Household i has Cobb–Douglas preferences with share $a_i$ on good A and remaining expenditure on the numeraire. The relative price of A moves from one to $p$. Utility maximization gives an exact cost-of-living index $P_i=p^{a_i}$, since the unit expenditure function is proportional to that power. A is a distinct imported consumption item. Its price shock is independent of the export cost shock. With initial income $y_i$, nominal disposable income $n_i$, and dividend changes $D_i,U_i$, the following decomposition is exact.

$$n_i/P_i-y_i=\Delta w_i+D_i+U_i-T_i+R_i+n_i(1/P_i-1).$$

Here tax $T_i=t(D_i+U_i)$ funds equal receipts $R_i=\sum_j T_j/5$. All dividend changes are nonnegative in this example. The last term assigns price-income interactions to prices. No saving responses, leisure utility or equilibrium reactions to taxes enter.

## 3. Contrasting outcomes

|Holdings|Price p|Levy t|Change in median real income|Median individual percentage change|Households losing|
|---|---:|---:|---:|---:|---:|
|Concentrated|1|0|−8.64%|−8.64%|4|
|Equal|1|0|+1.58%|+1.58%|2|
|Concentrated|1|1|+1.68%|+1.68%|2|
|Concentrated|0.75|0|−1.83%|+0.49%|2|
|Concentrated|1.15|1|−1.81%|−1.81%|4|

The fourth row exposes a reporting problem. Households 1 and 2 gain disproportionately from cheap imports and household 5 gains through equity. Household 3, still in the middle by level, loses. The median of household-specific growth rates is positive while the growth rate of the cross-sectional median is negative.

## 4. A feasibility bound

Let $x_i$ be post-shock income before redistribution. Define shortfalls $L=\sum_i\max(P_i y_i-x_i,0)$ and surpluses $S=\sum_i\max(x_i-P_i y_i,0)$. A budget-balanced lump-sum allocation weakly preserving each household's baseline utility exists exactly when $S\ge L$. Necessity follows by summing the minimum expenditures. For sufficiency, pay each shortfall and collect fraction $L/S$ of each surplus when $S>0$. When both vanish use zero transfers. This construction allows household-specific transfers and complete information.

With concentrated ownership and fixed prices, L is 0.05465 and S is 0.07167. Collecting 76.25% of the sole winner's net surplus suffices. Even a 100% levy on incremental dividends rebated equally leaves two losers. Raising the price to 1.15 instead leaves a shortfall of 0.01475 after exhausting all surpluses. Ownership, tax incidence and imported inflation therefore answer distinct questions. Feasibility implies no recommendation for actual taxation.

## 5. Evidence and empirical limits

- [Cazzaniga et al., IMF Staff Discussion Note, January 2024, summary](https://www.imf.org/en/publications/staff-discussion-notes/issues/2024/01/14/gen-ai-artificial-intelligence-and-the-future-of-work-542379) discuss labor complementarity and capital returns. Here proportional wage changes suppress labor heterogeneity to isolate ownership.
- [Fajgelbaum and Khandelwal, NBER 20331, August 2015 revision, abstract](https://doi.org/10.3386/w20331) estimate differential price exposure using non-homothetic demand. Our fixed heterogeneous shares admit exact cost indices but cannot capture changing budget shares with income.
- [World Inequality Report 2022, Figure 1.1](https://wir2022.wid.world/www-site/uploads/2022/01/WIR_2022_FullReport.pdf#page=29) distinguishes income and wealth concentration globally. These aggregates do not measure domestic household claims on the two firms.

Targeted search on 14 December 2026, limited to cited locators. No estimates borrowed. Estimation requires joint evidence on earnings, equity including pensions, spending and realized price changes. Separate marginal distributions do not identify their dependence. Test alternative couplings of holdings with wages and budget shares before generalizing. Repeated cross sections alone cannot identify individual percentage changes. This note excludes joblessness duration, debt, public services, portfolio revaluation and unpaid work.

## Reproduction

See [protocol](protocol.md). Run from this directory in a checkout containing WP05, using Python 3.14 and the standard library.

    python3 -B distribution.py
    python3 -B test_distribution.py
    shasum -a 256 -c SHA256SUMS

[Household accounts](synthetic_households.csv) report the concentrated untreated fiscal case at unchanged prices. [All 18 combinations](synthetic_scenarios.csv) give fiscal and price sensitivities. In both files need and surplus are pre-transfer, first group refers to initial type 1, and losers count real declines beyond floating-point tolerance. Household need is signed. Aggregate need sums positive shortfalls only. Deterministic calculations, no random seed.

## Deutsche Zusammenfassung

Im konstruierten Beispiel steigt das Einkommen aller Inländer zusammen um 1,58 Prozent. Bei konzentriertem Aktienbesitz verlieren dennoch vier von fünf Haushalten, das Medianeinkommen fällt um 8,64 Prozent. Eine gleichmäßige Ausschüttung sämtlicher zusätzlicher Dividenden hebt den Median über den Ausgangswert, lässt aber zwei Haushalte schlechter gestellt. Gezielte Transfers könnten hier alle Verluste ausgleichen. Eine Verteuerung des importierten Konsumguts um 15 Prozent macht dies unter den gewählten Bedingungen unmöglich. Die Rechnung liefert keine empirischen Länderwerte.
