# Reading the accounts

All local tables are UTF-8 comma-separated files with a header. The only compressed file is `arrears/histories.csv.xz`. Monetary quantities in synthetic experiments use one baseline quarter's output as their common unit. Each quarter starts with a debt stock, receives a new separation cohort, collects payments and closes with the new stock. A stock sum multiplies that unit by quarters. A transfer sum or a sale is a flow total with no extra factor. Private and public holdings refer to a single claim on the same borrower. A write-off extinguishes the corresponding liability.

## First two designs

**Pooled table.** Match four- and twenty-quarter paths within the first six columns. D is the affected worker fraction. claim_ratio is the promised instalment as a share of net baseline worker resources. Each named regime fixes coverage, replacement and its delay. worker_incidence is the worker fraction of an additional levy, levy_lag is measured in quarters, and eta is the slope of the quarterly interest rate per excess debt unit. Opening public debt is twice quarterly GDP. Flows and stocks use one quarter's baseline GDP as unit.

The area columns sum opening excess stocks in quarterly-output units times quarters, either over 4,000 quarters or the first twenty. The peak is the highest opening gap. Nonemployment is the sum of worker-quarters per initial worker. Transfer, calls, credit_loss, raw, clipped and convex_cost are sums of replacement, guarantee payments, residual creditor losses, positive pre-cap shortfalls, amounts above the cap and the quadratic financing term. Worker and owner floors are separate minima of group consumption. Errors are absolute residuals. The bound on omitted tail area excludes round-off. The long horizon tests convergence.

**Calendar.** In window.csv the fast ramp starts after offset idle quarters, the slow ramp starts immediately, and horizon counts quarters from the common origin. Direct includes the labour fiscal loss, transfers, calls and premium. Boundary equals minus the closing stock plus the lag carry. All amounts are differences. In trajectory.csv N begins at one and the two opening columns refer to quarter N, so the stock index is N−1.

**Households.** Sorting identifies p, the share of households with both members ever affected. Disjoint gives zero, independent gives D squared and matched gives D. Timing names free_low and free_high allow the joint onset law to change between speeds. The four rank rows use common quantiles. They report the minimum, coincident-start maximum, independent ranks and half-turn benchmark. Overlap is summed household-quarters with both earners out per initial household. Calls and debt are per initial worker. Gap is the exact expression converted to float. The direct comparison error is below 6e−15 and maximum period budget error below 3e−16. The bound on omitted debt area is below 3e−61 for the checked cases.

**Exact certificate.** For slow dates i,j, multiply the difference in overlap kernels from Section 8 by 20 to the power 19. This gives an integer cost. At each index i the certificate stores the matched date, selected scaled cost, row potential and column potential at i. For every cell check that the row and column potentials sum to at least the cost and that matched cells attain equality. Divide the optimum total by 20 times the scale. The rational check in test_extensions.py uses the archived file without calling the optimizer.


[inputs.csv](inputs.csv) contains 36 facts under inherited [source codes](evidence.csv). A blank standard error indicates no value used. `source_checks.csv` recomputes the arithmetic for the wedges, family bounds and selected effect scales. `summary.csv` counts signs to tolerance 1e−9 across 240 contrasts. The headings in the earlier material use “F2” for the pooled exercise and “F2-P” for the household extension.

## Arrears grid

|Table|Observation and scope|
|---|---|
|`arrears/histories.csv.xz`|One row per history. The first seven fields identify the case. Nominal horizon 1,600 quarters with analytical tail checks.|
|`arrears/contrast.csv`|432 differences. Four quarters minus twenty within the first six fields. Differences of peaks compare separate maxima.|
|`arrears/focus.csv`|96 of those differences for the two main masses and low payment, keeping all sensitive-rate terms and one fixed-rate term.|
|`arrears/calendar.csv`|216 severe low-claim records with 10% write-off. Six durations, two payer rules, two premium slopes and three maturities under three calendar alignments.|
|`arrears/path.csv`|First 100 periods of eight severe cases. The two durations, two payer rules and either immediate fixed-rate rollover or twenty-quarter sensitive-rate rollover.|
|`arrears/plot.csv`|One hundred plotting rows labelled by duration suffix 4 or 20. The columns with prefix `settle` give settlement debt. The rest describe advances.|
|`arrears/invalid.csv`|Header-only failure register for the original nonnegative arrears exercise. Any inadmissible history aborts the build.|

### Variables

* `D` is the share ever displaced. `claim` is c/Y, with Y=.45. `writeoff` is δ, a fraction of arrears left after attempted recovery. `expire` is a different control. `finance` is settlement or advance. `eta` is η. `maturity` is d in quarters. `n` is the number of quarters with arrivals. The two expiry labels coincide. At a zero premium slope, term still changes how much principal comes due.
* Opening values `x` and `z` are gross and net excess face stocks. The latter is written as x with a tilde in Sections 14–18. Section 2 has a separate variable z for a shortfall. `A` is the arrears stock, `u` the share out of work after new arrivals, `miss` the current missed payment q, `rec` arrears cash collected R, `loss` the final write-off Λ, and `cash` treasury payments less recoveries H. `new` and `redeem` are gross face placement V and principal due M. `premium` is excess interest on outstanding vintages. `workers` and `owners` measure consumption. Suffix `_next` marks closing values. `t=0` is the first possible separation.
* `gross_area`, `net_area` and `arrears_area` sum opening stocks. `gross_peak` and `net_peak` take the highest opening values. `missed`, `recovery`, `chargeoff`, `private_loss`, `treasury_cash` and `premium` in the history file sum flows. A negative net treasury payment on a particular date is possible under an advance. `nonemployment` sums worker-quarters per initial worker.
* `max_sale` and `min_sale` are individual quarterly extremes of gross placements including principal. `max_extra_sale` subtracts the constant 2/d. `min_worker` and `min_owner` record distinct consumption minima. `period_error` and `cumulative_error` are maximum absolute residuals among the respective identities, `tail` bounds omitted gross stock area, and `remaining_coupon` sums premium promises remaining on surviving bonds.
* In the calendar, `offset` places n consecutive arrival dates at the start, centre or end of an 80-quarter interval. `stock_area` and `net_area` sum opening stocks, `peak` is the largest opening gross gap, `close`, `net_close` and `unpaid` are closing values, and `out` and `not_yet_out` split total nonemployment into observed and future worker-quarters. The last column is a duration measure. It does not count people still to be displaced.

## Separate levy rule

`levy/histories.csv` fixes the lower claim, one-period fixed-rate debt, owner-only taxation and no replacement. `rule` is settlement or advance. `share` is the deduction fraction λ. The string `na` is structurally inapplicable because settlement holds no public claim. `gross`, `net`, `arrears`, `cash`, `disc_cash` and `disc_arrears` are full-response sums. The discount factor is 1/1.005 with date zero undiscounted. `min_x`, `min_z`, `min_levy`, `min_worker`, `min_owner` and `min_issue` are path minima. `x_negative`, `z_negative` and `rebate` flag minima below −2e−12. `error` measures identity discrepancies. `tail` bounds absolute residual area after runoff.

Suffix `_change` compares **advance minus settlement on the same schedule**. The `disc_change` field compares discounted treasury cash before levies. In `levy/contrast.csv` all metric columns compare **four minus twenty quarters**, so a change column there is a difference of two differences. `fails_corridor` and `any_rebate` report whether either path needs the signed extension. Tiny differences at the 1e−23 scale are truncation effects.

## Financing tables

The [institutional register](institutions.md) gives sources and publication details. For U1, March, April and October refer to 2026 plans for 2026–27. For S1 the 2025/26 budget and revision and 2026/27 estimate are separate columns of a single report. A negative `need` is reported as a use of funds, offset by positive `funded`. `fx_due` means the source's foreign-loan redemptions. It does not recover a currency distribution. Positive `balances` means use of cash and other balances. B1 is a percentage of Brazilian federal debt stock. No currencies are converted across countries.

`financing/inputs.csv` gives 80 entries, of which one is a structural dash interpreted as zero. `checks.csv` lists signed input terms, the published target and the exact decimal reconstruction. Residual = published minus reconstructed. `allowance` is half a last unit per independently rounded input and target. `witness.csv` contains hypothetical amounts inside slightly tighter intervals of ±.49 unit that jointly close all 24 sums. It never substitutes for `inputs.csv`. Each subtotal is the root of a tree of contributing values. The program intersects attainable intervals bottom up, then chooses feasible amounts top down. `revisions.csv` is later minus earlier within each fiscal year. `float_after_year.csv` reports the interval in Section 20, with a second row allowing .05 percentage points around each margin. No sampling probability attaches to either interval.
