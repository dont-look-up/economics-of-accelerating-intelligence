# WP04-F2 and WP05-T2 · Internal referee report

**Review scope, 14 December 2026.** A separate AI reviewer inspected drafts in the two sibling work folders. For F2 the available materials were design, code, observations and results, with no manuscript yet. For T2 they included the English note and source ledger. The review was informed by those documents before the separate calculation. It is an adversarial cross-check, not blind independent human review.

**Verdict.** Retain both as conditional exercises. Fix vintage attribution in T2 before public release, state F2's demand closure and stable paired-portfolio restriction prominently, and report conditional sensitivity to weaker assumptions. The checked arithmetic passes. The models do not identify global AI incidence.

## T2-1 · Material source issue and recovery

The listed OECD country links serve different releases under the same URLs. Indexed search extracts for the February 2026 PDFs, p. 2, Figure 3c adjoining industry text, do support the four transmitted 2022 pairs. On direct opening on 14 December, all three links instead returned November 2026 notes with 2024 industry values. The [India landing page](https://www.oecd.org/en/publications/trade-in-value-added-country-notes_f5cbfae2-en/india_d9085309-en.html) is dated 19 November. The [OECD GVC dataset description](https://www.oecd.org/en/data/datasets/global-value-chain-data-across-trade-multinationals-and-services.html) reports 50 TiVA industries, projections for 2023 and 2024 and 41 AMNE industries through 2023. Accordingly, the second comparison changes both edition and reference year. It cannot identify same-year revisions or changes in firms' sourcing. Save dated extracts, source filenames and checksums from a fresh acquisition if legally and technically available. Avoid calling the cached records archived local PDFs.

The four source pairs D/F are in points per 100 of national gross exports. Parentheses after break-even fractions are display sensitivity intervals. The second release prints Israel computer D as 21%, so the audit allows ±0.5 there and ±0.05 for other numbers. This models half a printed unit, without any guarantee of the underlying rounding rule.

|Economy and sector|Feb 2026, 2022 D/F|Break-even fraction|Nov 2026, 2024 D/F|Break-even fraction|
|---|---:|---:|---:|---:|
|[India](https://www.oecd.org/content/dam/oecd/en/publications/reports/2026/06/trade-in-value-added-country-notes_b71e7fb9/india_af59602f/d9085309-en.pdf#page=2) computer|16.6/1.5|.3186 (.3105–.3267)|18.7/1.2|.2526 (.2453–.2599)|
|[Israel](https://www.oecd.org/content/dam/oecd/en/publications/reports/2026/06/trade-in-value-added-country-notes_b71e7fb9/israel_19b2d8e1/e4291e28-en.pdf#page=2) computer|19.7/1.8|.3211 (.3143–.3279)|21/1.9|.3189 (.3079–.3303)|
|Israel professional|11.6/1.4|.3912 (.3799–.4024)|12.8/1.4|.3646 (.3543–.3748)|
|[Costa Rica](https://www.oecd.org/content/dam/oecd/en/publications/reports/2026/06/trade-in-value-added-country-notes_b71e7fb9/costa-rica_12bc4b43/a52f5a90-en.pdf#page=2) professional|11.8/1.2|.3462 (.3349–.3574)|13.7/1.2|.3118 (.3020–.3216)|

Recover older primary search extracts with country, "February 2026", "2022" and exact D and F values on site:oecd.org, plus "Computer and information" or "Professional and scientific". Changing search caches may erase the older evidence. India's 18.3-point 2022 information and communication aggregate in Figure 3b is broader than computer and information in 3c. The computer thresholds overlap under rounding in the 2022 extract. A precise ranking there is unwarranted.

## T2-2 · Alternative derivation and economic interpretation

At fixed quantity multiplier q, the saving needed per initial revenue unit is 1−p+z(1−u). Hence ΔD=(q−1)D−qX[1−p+z(1−u)]. This gives

    u* = 1 + [1−p−(1−g)(1−1/q)]/z,    g=F/X.

At q>1, the slope with respect to g is (1−1/q)/z, positive. Thus the break-even condition varies across countries only through foreign intensity when the common scenario is fixed. Export scale determines the level change. At q=1 the fraction becomes invariant to g. For 0<q<1 the sign of the slope reverses but u*>1 for the price-cut case. The solution is economically admissible only if u lies between zero and min(1,g/z) and domestic value is positive. Corner evaluation of the ratio is exact by monotonicity in g. At q=0 or z=0 a substitution threshold is undefined. With stronger autonomous demand an already profitable additive case can have a negative break-even value. Do not silently clamp such values to feasible fractions.

Foreign content retirement means upstream *foreign value added* displaced per new foreign value-added unit. Purchasing an imported contract with substantial domestic content would require decomposition. A simple reduction of an invoice can overstate retired foreign content. Domestic value added embedded in one gross export flow is neither national GDP nor a direct domestic wage payment. The same upstream component can cross multiple borders. Residency concerns accrued factor receipts. The T2 decomposition exhausts both countries' receipts on a chain with fully distributed profits. It cannot deliver national GNI growth absent accounting for other chains, net primary income and possible repeated attribution. Compensation sufficiency assumes exogenous consumption prices and no adjustment costs or missing claimants.

[Israel Innovation Authority and Chief Economist Division, 2024](https://innovationisrael.org.il/en/wp-content/uploads/sites/3/2024/08/Report-High-Tech-contribution-to-state-revenues-1.pdf), PDF pp. 28–29, diagrams 15–17: 187 and 68 thousand jobs, monthly salary 25,042 and 33,885 NIS, monthly income tax 5,438 and 9,072 NIS. Multiplication gives 12.202872 and 7.402752 billion NIS annually, consistent with adjacent prose 12.2 and 7.4. The group label denotes firm class. No controlling-owner, ultimate-beneficiary or individual household income inference follows. Company counts conflict between graphic and prose and were correctly excluded. Note 27's cost-plus qualification is material. If losses concentrate within either employer class the linear mean-pay bounds no longer apply.

## F2-1 · Output, residence and access

Let Q be physical output, p domestic price in imported consumption units, f imported intermediate coefficient, W wages, R residual profits, C resident cash expenditure, b domestic budget share, l pension payout. For a one-period benchmark without depreciation, taxes, retained corporate profit or other foreign flows,

    GDP=(p−f)Q=W+R
    GNI=GDP−.2R
    C=W+.4(1+l)R
    institutional net acquisition of foreign assets = GNI−C=.4(1−l)R
    exports−imports=pQ−bC−fQ−(1−b)C=GDP−C.

Hence exports less imports less foreign profit equal investment abroad. These identities pass. Future returns on acquired assets are absent. Do not present the comparisons as a time path with compound accumulation. Double-deflated output (1−f)Q values the same-quality product at baseline price one and assumes a unit reference price for the new imported service despite zero baseline purchases. Call this a stipulated valuation. Consumer purchasing power instead scales cash by p to power −b. Pension non-payment affects spendable resources without reducing accrued national income. The cash criterion omits subsequent entitlements, redistribution and leisure.

**Demand closure.** The quantity schedule is imposed on total sales, with exports as residual. At fixed p and Q an additional unit of domestic cash raises domestic expenditure by b and reduces exports by b. If foreign buyers actually have independent demand at fixed p, varying the payout invalidates fixed Q. Treat this as a rationing or residual-buyer assumption. A rival comparison could fix foreign demand and solve (p−bα)Q=X_foreign for cash per unit α. That changes output and exports across payouts even when ownership assignments still only redistribute a given payout.

## F2-2 · Sharpness, pairing and a stress experiment

The check uses every stable paired assignment and compares medians in levels within the same assignment. No ties in the initial minimum occurred. The reported extrema and witnesses agree across all 54 settings. Twelve settings have strictly positive median growth throughout, eleven strictly negative and 31 admit both signs. The eleven negative settings also have higher double-deflated output. These counts describe the selected design, without probability weights.

**Post-hoc sensitivity.** Separate the direct and retirement vectors while keeping every household's two assigned ranks stable across dates. There are 60 distinct direct permutations because two entries coincide and 120 pension permutations. For each of 7,200 assignments evaluate

    median growth factor = p^(−e−b) median_i(.42 L_i + (p−.55)H_i) / median_i(.80 L_i + .20 H_i),
    H_i=.4(direct_i+l pension_i).

This relaxation widens the range in 18 settings. None changes sign class on this grid. At markup 1.50, e=2, l=1 and b=.35 the upper endpoint rises from +30.10% to +62.66%. Report sharpness conditional on stable bundled ranks, not on separate holdings marginals alone. A finite set of attainable outcomes need not fill the interval between extrema. Equal holdings alter marginal distributions and sit outside the permutation exercise.

## F2-3 · Financial data and support

The [Federal Reserve 2022 SCF release, Box 2, Figure A text and Table A](https://www.federalreserve.gov/publications/october-2023-changes-in-us-family-finances-from-2019-to-2022.htm) confirms 34, 78 and 95 percent participation by usual-income group and 58 overall. Conditional means 81.5, 217.4, 2138.2 and 491.8 and medians 12.6, 53.2, 608 and 52 are thousands of 2022 USD. Reweighted subgroup aggregate 284.8128 versus overall 285.244. Estimated upper-decile share .71320 uses subgroup reconstruction. The SCF concept includes indirect holdings. With one-quarter of bottom-half families stressed, an annual 2,000 USD need and payments capped at 5% of holdings, at most half of holders can clear the implied 40,000 threshold given median holdings of 12,600. Taking .34 as exact, at least .25−.17=.08 of the group cannot fully offset. This is a conservative conditional bound, subject to survey uncertainty and rounding. Annual 5% is a hypothetical cash rule.

The [ECB HFCS 2021 July 2023 tables, PDF p. 22, C5 euro area column](https://www.ecb.europa.eu/home/pdf/research/hfcn/HFCS_Statistical_Tables_Wave_2021_July2023.pdf#page=22) agree with all seven participation and standard-error observations, including 3.0 (.4) percent bottom quintile and 31.7 (1.3) top decile. The participation concept and geographic population differ from SCF. Neither source identifies receipts of technological rents. For exposure fraction e and holding fraction h in one bin, excluded exposure lies in [max(0,e−h),min(e,1−h)] by nesting or separating events. Only holding a relevant claim is tested. This is neither an income loss nor a guarantee that holders receive enough benefits. If e=.10 within **every** income bin then the joint lower bound from HFCS strata is .2(7+5.8+2)=2.96 points across all households, compared with zero when imposing .10 only in the population at large. These are different assumptions. A row labeled “all” should say which is used.

## Reproduction

Run `python3 -B check.py` and `python3 -B pairing.py` in this directory with the two source folders as siblings. The first independently computes 40-digit decimal benchmarks with tolerance 5.01e−10 for displayed outputs. The second writes `unbundled.csv` using ordinary double precision. No study module is imported. These checks audit model outputs and selected reported data, not underlying administrative records, survey microdata or vendor-supplied weights. Source verification used targeted searches and primary PDFs or indexed extracts. No copies of source documents were stored.
