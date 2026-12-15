# WP04-P · Independent reconstruction of the manager extension

This is an internal AI replication with shared input tables. There is no external referee or new population sample. The first numerical solution preceded access to the primary implementation. I knew the motivation, some disclosure entries and my previous system-level work. All subsequent diagnostics below retain their own chronology.

## What survives the audit

**The six reporting managers have positive accruals in A and B.** Every manager and type shows positive programmed retirement debits in each January–September window, even after subtracting one CLP thousand per entry. The amounts in A and B were CLP 42,159,768 thousand of 1,845,878,922 thousand in 2025 (2.2840%) and 51,535,392 of 2,028,743,283 in 2026 (2.5403%). Annuity premiums, a distinct transfer, have A/B shares of 16.9940% and 17.6064%. Neither quantity counts recipients. Equity, fund choice or mobility rules alone cannot justify assigning zero accounting activity to A and B in these data.

**The coverage and dates limit the claim.** The six managers account for 98.2723% and 97.6727% of the monthly system assets using the corresponding statement numerators. Unlinked Uno assets enter the feasible holdings. Its flows are unknown and have no weight in the reporting-manager statistic. Coverage of assets does not establish coverage of retirements. The 2025 observations in the 2026 reports are retrospective. In 2025 all 30 total asset comparisons fit the half-unit displays. In 2026 the statement minus monthly differences for Cuprum D and E are +262,126 and +228,515 CLP thousand. Even a whole display unit on both sources falls short. Habitat E, Modelo D and PlanVital A fail half units but pass whole units. Closing equity for Cuprum C in 2025 differs by −1 CLP thousand between statements, within two half-unit errors. The seven benefit rows add exactly. No cause is inferred for the residuals.

**Positive exposure need not be substantial.** For the measured NVIDIA component through VUG, VOO and IVV, the all-asset reference is 43.6630 bp. The sharp 2025 programmed-debit-weighted ranges conditional on the margins are as follows. The contrast uses the same placement for both weights.

| Placement assumption | Gross intensity, bp | Net equity denominator, bp | Gross programmed minus premium, bp |
|---|---:|---:|---:|
| Gross room | 0.3831 to 99.5277 | 0.3876 to 100.7846 | −39.1594 to 43.6430 |
| Gross and 5% per named wrapper | 2.1066 to 75.1810 | 2.1315 to 76.2111 | −22.6646 to 19.7635 |
| Proportional within fund type | 2.4669 to 70.9803 | 2.4974 to 71.9567 | −27.1863 to 13.8270 |

The simple gross reference remains inside every displayed gross interval. Independently optimizing the two sides and subtracting would give −74.8783 to 98.2366 bp in the first row, allowing different portfolios for the two terms. A 10% isolated mark change multiplies the intensity by ±0.1 with reversed endpoint order for a loss. This exercise leaves unmeasured positions, rebalancing, liabilities, fees, receipt dates and statutory recalculation open.

**An independent robust lower certificate** avoids relying on a small numerical endpoint. Give Uno as much room as possible at the adverse exchange rate, capped by the type total and, when required, three single-wrapper limits. Subtract that from the smallest aggregate of the three measured positions. Multiply the remainder by the smallest adverse issuer weight and the least reported programmed debit per gross dollar per unit of total observed debit. Allow one display unit on the input marks and debit rows, one cent on the matched securities positions and NAVs and one dollar for the fallback schedule. This deliberately generous combination still gives 0.26178 bp without, and 0.38423 bp with, the 5% ceiling. See [positive.csv](first/positive.csv). These are conservative certificates under stated errors, without a sampling interpretation.

**A second statistic gives a different warning.** Minimize the total share of 2025 reported programmed accruals in portfolios containing any of the three wrappers, however little. The uncapped minimum is 1,232,081 / 1,845,878,922 = 0.06675%, attainable with Modelo B as the sole occupied reporting cell. The 5% stress gives 34,684,355 / 1,845,878,922 = 1.87902% in ten A/B cells. The identities of these cells describe witnesses. They do not establish the true holders. Other weights and complete assignments are in [support](support/).

## How the constraints were challenged

**Allocation.** Let $X_j$ be the six named ETF amounts, $C_t$ the type ETF totals, $H_i$ gross assets, $L_i$ the allowed room, $a_j$ a measured issuer weight and $W_i$ a reporting debit. Dollar quantities are in USD million. Type totals sum to 33,154 against 33,153 for the published system. The calculation conditions on the type totals with this display gap retained. Cost per dollar in cell $i$ for named wrapper $j$ is $10^4 a_j W_i/(D_i \sum W)$ with $D_i$ equal to gross assets or reported net fund equity. The contrast subtracts the two sets of coefficients. Zero target weight on the other three named instruments and the ETF residual defines the restricted component.

The network routes all supplies, including the explicit unpriced residual, through cells and types. Each cell has room $L_i$. For a common cap $b H_i$ per named wrapper, named feasibility requires the $k$ largest demands to sum to at most

$$
\sum_t\min\left(C_t,\sum_{i\in t}\min(L_i,k b H_i)\right)
$$

for every $k=1,\dots,6$. Without the cap the inner quantity is $L_i$. These inequalities suffice for the named flows by the max-flow min-cut theorem. For a given subset of wrappers on the source side, each type can cut its own outgoing edge or the cheaper of its individual cell edges and incoming named edges. Symmetric limits leave the largest $k$ as the worst subset of each size. Full completion also needs $\sum_{i\in t}L_i\ge C_t$ for every type and nonnegative aggregate residual. After named assignment, any remaining type demand can be placed in unused room in that type.

**A failed restriction matters.** All six named positions pass the cuts under the four-line foreign envelope. Completing the rest fails by a combined USD 4,275.2643 million over A–D. The test still fails after favorable one-unit rounding. Under a mechanical expansion $\min(H_i,L_i+\delta H_i)$ the smallest common relaxation is 3.48401933 percentage points of gross assets. B binds. The [room table](first/room.csv) and [full checks](first/feasibility.csv) show why. The distinct five-line model adds SP 10.250.20 and passes. Neither this fit nor the earlier failure resolves the reporting code mismatch in the [source audit](sources.md). The 5% ceiling is a stress assumption, with no compliance inference.

**Optimization.** Exact rational quantities and prices are separately converted to integers. Shortest augmenting paths use feasible node potentials. At each solution the code checks balances, bounds, original dollar costs and equality to the dual lower certificate

$$
v(p_T-p_S)+\sum_{e=(i,j)} u_e\min(0,c_e+p_i-p_j)
$$

for routed mass $v$, capacity $u_e$, signed unit cost $c_e$ and potentials $p$. Summing the reduced costs against any feasible flow proves the bound. Maximization uses sign reversal. The uncapped check additionally chooses the cheapest signed cell scores within each type and pairs the lowest scores with the highest nonnegative issuer weights. An exchange of any reversed pair weakly lowers the bill. Small exhaustive assignments exercise negative costs, cap limits and residual demand.

**Occupied support.** For each proposed set of reporting cells, include all Uno cells at zero cost and test the three priced-wrapper subset cuts. Ignoring the other three named competitors can only lower minimum cost. The branch search prunes with remaining-capacity tests and a fractional cost bound obtained by filling additional gross room at increasing debit per dollar, ignoring type bottlenecks. The minimum from this relaxation has an explicit six-wrapper plus residual assignment using precisely its selected reporting cells. This proves equality with the full optimum. Small examples are enumerated over all subsets.

## Cash-note diagnostic after the first seal

Habitat's 15 printed US dollar amounts admit integer share counts at the three reported gross distribution rates within half a cent. None of the uniform 90%, 85% or 70% receipt factors fits all five cells for any ticker, even allowing one shared true per-unit rate within half of the last published decimal. This grid test cannot establish actual tax treatment or rule out other factors.

A separate **one-step currency conversion fails** at half a CLP thousand. For display $u_i$ USD, $c_i$ CLP thousand, US dollar tolerance $d$ and local tolerance $m$, a common exchange rate must fall in every interval

$$
\left[1000(c_i-m)/(u_i+d),\ 1000(c_i+m)/(u_i-d)\right].
$$

Allowing $d=0.005$ and $m=0.5$ requires at least 961.24002880 and at most 961.23997576. Comparing every lower endpoint to every upper endpoint and to the printed rate band gives a minimum $m$ of 0.51665639 at 961.24001294. Replacing the displayed amounts with the integer gross-share solution gives 0.52307991. A full CLP thousand works. Intermediate rounding, recognition conventions or other adjustments remain possible. This discrepancy does not justify treating inferred positions as observations.

**Conditional carry-through.** A separate calculation assumes the fund notes bound the units entitled on 29 September and that a common proportion of those units remains at the 30 September close. The marks are independently reconstructed investor prices. For Habitat the full floor uses displayed USD divided by the rate. The other three managers require a CLP conversion. VTV consumes room but has no target weight. Deduct the scaled lower placements from each wrapper, cell, type and individual ceiling. Under a cap the symmetry across wrappers no longer holds. The solver checks all 63 nonempty residual subsets, updates the scalar at the exact root of any violated affine cut and verifies feasibility and dual equality at the final value. A synthetic case forces a cut before any direct ceiling. In the data a direct limit suffices.

| Assumed full retention | C–E share of measured component, % | Gross intensity, bp | Intensity under 5%, bp |
|---|---:|---:|---:|
| Habitat only | 10.4073 to 90.3143 | 6.9396 to 90.5019 | 8.1490 to 71.2527 |
| Four providers | 18.1618 to 75.2942 | 11.8738 to 75.7355 | 12.7570 to 62.8113 |

The C–E ranges are identical under the two restrictions. Without guaranteed retention they revert to 0–100%. The largest feasible scalar on the unrounded floors is 3.16446 for Habitat and 1.47571 for four providers, both limited by VOO. The 5% ceiling limits both to 1.08383 through Habitat A's VTV. Values above one quantify headroom on the assumed marks. They are not probabilities. [Sensitivity](retention/sensitivity.csv) also allows one cent less in the USD notes, one CLP thousand less in the others at 961.25 and an extra $0.000001$ USD per unit in the distribution rate. Positive entitlement, closing inventory, an ETF distribution, issuer exposure and a retiree's payment are distinct quantities. These accounts cannot isolate the effect of an AI shock on a worker's pension.

## Reproduction and scope

From the chapter directory run `python3 -B review-debits/compare.py` with Python 3.10 or later. The code uses only the standard library. Assertions must remain active. `--chapter PATH` supports a separately staged archive. No web access or writes to chapter outputs are needed.

| UTC, 15 December 2026 | Local record | Exposure and content |
|---|---|---|
| 05:45:28 to 05:47:52 | [Plan](plan.md), [first seal](FIRST.sha256) | Public margins and prior analyses known. Independent continuous optimization before primary results. |
| 05:49:38 to 05:51:10 | [Support plan](support-plan.md), [seal](SUPPORT-RESULT.sha256) | Continuous results known. Occupied support before consulting the other implementation. |
| 05:54:05 to 05:54:39 | [Note plan](note-plan.md), [seal](NOTE-RESULT.sha256) | Source entries and exploratory arithmetic known. Integer and currency checks. |
| 05:59:38 to 06:00:43 | [Retention plan](retention-plan.md), [seal](RETENTION-RESULT.sha256) | Shared assumptions and importance of VTV known. Computed before inspecting the other retention code or outcomes. |

Local times and hashes document the sequence without an independent time authority. `compare.py` regenerates 21 tables comprising 2,954 rows, compares bytes and checks the primary results without importing their code. All 50 original combinations of measure, scope and limit are checked. The first seal covers 25 of those combinations, including 10 infeasibility cases. The extra .20 line, equity-only and capped proportional cases follow disclosure. The four primary gross witnesses are evaluated exactly. The overall comparator made 3,171 field comparisons with maximum absolute numeric difference $5\times10^{-10}$ in published units on Python 3.10.8 and 3.14.1.

For supplementary coverage the comparison uses the unperturbed minimum-support rows, scope checks without the extra FX cut, all 120 note mark inputs, eight maximum factors and 32 common C–E and programmed-intensity rows. It does not independently replicate the later note-constrained occupied-support search, every alternative pricing and net-equity stress, or any household response. The numerical correspondence tests the computations under the chosen margins and hypotheses. The substantive limitations remain.
