# T5 · Criticism, corrections and responses

15 December 2026 UTC. This public log separates the initial question, implementation, review and later tests. Both analyst and numerical reviewer were distinct Codex agents using GPT-6 in the same working environment. They were assigned different tasks. They share model family, initial design and transcribed inputs. The reviewer independently wrote and froze a program before reading the analyst's output. No human referee or separate extraction audit has taken place.

## Sequence

|UTC on 15 December 2026|What was available and what changed|
|---|---|
|03:32:15|[Design](design.md) frozen after inspecting disclosures, including signs and levels, before running panel calculations. [Design hash](DESIGN.sha256) is a local record.|
|03:32:42|Four [input hashes](DATA.sha256) fixed.|
|Around 03:36|First run of [supply.py](supply.py). The signed recognition equations closed. Fourteen other equality comparisons failed the rounding test. These included incompatible definitions.|
|03:37:41|After examining the cash and tax notes and doing preliminary arithmetic, the [cash amendment](cash-amendment.md) and [supplement](supplement.csv) were frozen. These were outside the blind inputs.|
|03:42:19–03:44:12|The reviewer had the four tables and original design only. The [scope](review/scope.md) records prior exposure. [First memo](review/independent.md), [code](review/independent.py) and [numbers](review/first.txt) are covered by [BLIND](review/BLIND.sha256). The reviewer used a different loss-rate optimization, without seeing the parallel attempt below.|
|Around 03:44:10|An attempted extreme counterexample in an early test run failed one of 30 tests. The required 2024 accelerator costs exceeded the entire budget. The failed proposition is now a negative test, detailed below.|
|03:44:29|The [first analysis and cash scripts with their eleven tables](RUN.sha256) were sealed. This file list was created after the reviewer's first output. It provides a reproducible record of the compared files, without independently certifying the initial time of computation.|
|03:45 onward|[Post-freeze scope](review/post.md), [comparison](review/compare.py), [findings](review/followup.md) and [follow-up hash](review/FOLLOWUP.sha256). The reviewer saw the study outputs at this stage. The cash and tax checks were now visible. The [loss extension](loss-amendment.md) implements the reviewer's finding by eliminating margins in a different order.|
|03:55:44|The [funding amendment](financing-amendment.md) records a fresh read of two additional ZEISS notes and preliminary calculations. This test followed the review.|
|03:58:56|The [precision amendment](precision-amendment.md) records the alternative TSMC tabulation and selection of its US customer group following exploratory arithmetic. It comes from the same filing. The fixed-2024 denominator check in section 3 was also added after review. Neither is a held-out test.|

These times come from the running environment. They do not imply a public timestamp, uninspected levels or external preregistration. The review began after the main computation, with the reviewer shielded from its outputs. Its role was to reconstruct the core comparisons and test their limits, not replicate source retrieval.

## Record of objections

### The ownership percentage may be right while the profit base is wrong

**Objection.** Sales to an affiliate, the operating company's income, partnership earnings and adjusted investor income could all be treated as the denominator. The operating company's sales nearly reproduce the summarized investee sales in 2024.

**Response.** The 2024 match does not recur in 2023 or 2025. The profit of the partnership alone also differs from the lagged summary in every year. The [ledger](results/ledger.csv) keeps both failures. Each share of investee income is consistent with the contractual percentage. A second test asks whether a single unknown percentage can fit three years simultaneously. The compatible intervals overlap for the share of income and are pairwise disjoint for the liability divided by the holding entity's profit. [Reviewer calculations](review/compared.txt) establish this even allowing for percentage rounding. No change in the stake follows. Reserve decisions, statutory and group definitions or timing can alter the distributed amount.

**Remaining issue.** The data cannot recover a transaction-level markup or a marginal equity offset. The price arrangement itself depends on financial performance. Statutory profit and the date of the corresponding payment should be obtained before extending the attribution.

### Did an omitted flow or reversed sign create the result?

**Objection.** A positive 2024 intercompany-profit elimination looks odd. A calculation based only on current profit, other comprehensive income and cash does not reproduce the carrying account. The payment and receipt discrepancies also appear to have opposite signs in the two programs.

**Response.** Use the signed IFRS table. Reversing 20.8 generates a 41.6 miss. The investment residuals are real failures of the simple equation. The [amended check](results/supplement.csv) uses the cash reconciliation's bundled adjustment. It closes within rounding for all three years without identifying each component. The two implementations differ in subtraction order for the payment gap. Both report an excess September liability of EUR 56,000 over the calendar receipt in 2025. The 2025 receipt should remain the published amount. The verified fall in every comparison in the first review refers specifically to **recognized income per 100 of purchases**.

**Remaining issue.** There is no complete investor tax breakdown or gross bilateral cash account. Both illustrative 2025 tax allocations fit the aggregate arithmetic. Any after-tax direction would require additional assumptions about the components.

### Can September and December reporting alone explain the loan figures?

**Objection.** Related-party repayments can contain other firms, and a named loan may appear as a prepayment on the other side.

**Response.** The new [classification check](results/assignment.csv) deliberately makes all gross repayment receipts available to the named relationship, with the main restriction reserving the November settlement. Allowing other counterparties uses some of that repayment capacity and makes the fit harder. Dropping the reserve admits the June amount, but July still cannot fit. Treating inflows as divisible gives the separate [coverage bound](results/coverage.csv). The [prepayment figure](results/prepaid.csv) is consistent with a different classification. Matching two figures by amount remains circumstantial.

**Remaining issue.** Gross reporting completeness, recognition dates and equality of principal concepts are assumptions. Settlements netted into trade balances, omitted repayments or differences between cash paid and principal recorded can defeat the test. The December book total sums to reported loan receivables. Even so, adding the discount to carrying amount fails to reproduce one new draw within rounding. The discrepancy is preserved.

### The sales stress changes if the starting year is affected

**Objection.** Removing an entire country's 2025 receipts overstates the identifiable policy shock. Removing both years describes a different exposure.

**Response.** The observed omission exercise, the end-year-only stress and the [two-year stress](results/persistent.csv) are separate. The latter was independently suggested during review. An area whose sales declined cannot account for the aggregate increase through a common proportional loss. Timing also changes the pair's result over 2023–25. No probability or policy effect is assigned.

**Remaining issue.** Order anticipation, product mix, service revenue, diverted customers, resource contention and changes in prices could all move the threshold. Sales classified mainly by a chipmaker's customer headquarters do not locate the equipment used for a particular order.

### Why would ownership make replacement less attractive?

**Objection.** The buyer might have earlier information, preferential capacity or improved credit terms. It might retain higher final prices after switching, turning the threshold around.

**Response.** Sections 7–8 hold these channels fixed to isolate the private opportunity cost of forgone incumbent profit. Preserving downstream pass-through raises the premium cutoff by the passed-through price change. An alternative that allows pass-through on its own premium divides the zero-pass-through threshold by one minus that fraction when it is below one. A fully offset premium requires direct comparison of the remaining terms. Both forms are tested. The example distinguishes voluntary switching from replacing output when the incumbent has already failed.

**Remaining issue.** Information and financing may raise feasible alternative capacity, while access restrictions may reduce it. The existence of an alternative is unverified. The result cannot identify aggregate welfare.

### The loss case defeats a corner search

**Failed construction.** With 20% of 2024 sales and 10% of 2025 sales, a constant margin of about −3.10 solves the equation for the entire income increase. The condition that 2024 cost fit inside group cost fails. The attempted witness is reproduced in `test_failed_losses_counterexample` in [tests.py](tests.py), replacing the original test's incorrect expectation of feasibility. The initial console log was not archived. The inputs, hypothesized inequality and failure are reproducible.

**Reviewer finding.** With a fixed margin difference cap and loss-making activities, the minimum change may occur at an interior sales share. The reviewer's independent construction optimizes the loss rate first. The subsequent [alternative implementation](loss.py) optimizes revenues after bounding margins. All 12 pairs of endpoints in both variants agree to within 10⁻⁸ NT$ million. Over the three chosen revenue ranges, the upper limit is unaffected by allowing losses at every drift cap between zero and one. Removing the cap altogether is different and gives the much wider interval in [thresholds](results/thresholds.csv).

**Remaining issue.** These results rely on the range and profit levels, including the condition on group costs in section 11. The upper endpoint allocates no costs to the activity in 2025. Positive minimum costs lower the ceiling. Conversely, large within-company credits or external benefits for other product lines can defeat an interpretation as the causal effect of AI on income.

### How much rounding is hidden in the TSMC summary?

**Response.** All 12 numerical TSMC summary entries match the finer filing within half a million NT dollars. The HPC floor changes by 0.6 million because it combines three entries. The accelerator and growth percentage conclusions at two decimal places survive the substitution. [All comparisons](results/finer_bounds.csv) are retained. The geographic cost exercise uses the detailed figures directly and selects a near-threshold case. It does not provide an out-of-sample validation.

## What would change the assessment

An independent reading of the underlying reports, including current amendments to the investment and pricing framework, would reduce source risk. A matched settlement ledger could resolve the liability and cash differences. A production and order panel with unfilled deliveries, capacity, qualification delays and measured alternatives could address physical constraints. Product revenues and attributable costs over a consistent period could replace the accelerator envelopes. Verified recipient residence and onward distributions would still be needed for national attribution. None of these missing links is supplied by repeated runs on the same inputs.
