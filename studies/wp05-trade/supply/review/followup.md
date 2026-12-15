# What changed after comparison?

15 December 2026 UTC. The [first analysis](independent.md) was frozen in [BLIND.sha256](BLIND.sha256) before receiving the primary results. After that exchange I checked the analyst's initial run with manifest SHA-256 `6d2455b55e425e5f60acb0a97df350aa8dd6e1a165db3fe61561877be6b207f6`. Run `python3 -B review/compare.py` from the study. The [comparison script](compare.py) reads the archived [first output](first.txt) and the analyst's result tables. The cash and tax amendment and the following joint-rate check were visible or formulated only after the blind phase.

## Agreement and limits

* The shared numerical fields agree at displayed precision after aligning signs and percentages. Comparisons include all 21 flow-change rows, 30 geographic exclusions, nine group margins, 12 nonnegative-profit frontier rows, six minimum-drift rows and the 192 synthetic switching and restoration cases. The ratio falling in all three periods in the first memo is **recognised income per 100 of purchases**. The other two numerators move differently.
* The September payable minus ASML's receipt is **+0.056** million in 2025. The first memo subtracts in the reverse direction. Reporting dates and apparent settlements do not identify the reason for the discrepancy.
* The amended indirect cash statement reduces the investment residual to 0.0, −0.1 and +0.1 million, within an independent ±0.2 allowance. Resolving a bundled accounting identity neither identifies each movement nor converts it into cash. Gross stated loan principal of 825.5 million can include an advance repaid that year. The parity charge of 48.5 million depends on the stated 2024 proxy and the unobserved composition of the 2025 tax row.
* Differences between asset and sales locations survive the arithmetic audit. Cross-period timing and allocation matter. One cannot infer production exposure from customer location, or the effect of a technology prohibition from immobilising all receipts at a location. A common haircut in both years answers another question from a loss confined to the last year.

## One percentage for all three years

An unknown but constant percentage is a stronger restriction than a separate percentage each year. For a positive numerator `x` and denominator `y` printed to the same half-unit tolerance `e`, the compatible percentage interval runs from `100(x−e)/(y+e)` to `100(x+e)/(y−e)`. The proportional income and investee profit allow a common **24.89724% to 24.90233%**, including 24.9%.

| Year | September payable divided by holding profit, possible percentage after rounding |
| --- | ---: |
| 2023 | 24.891184–24.891326 |
| 2024 | 24.897751–24.897889 |
| 2025 | 24.914592–24.914689 |

Each interval lies inside 24.85% to 24.95%. No two intersect. Even allowing for imprecision in a common ownership rate cannot reproduce these payables simply by multiplying that rate by the holding profit. Payment bases, payout decisions or timing may differ. This calculation supplies no evidence that ownership itself varied.

## Why the extra frontier is useful

Unrestricted losses and a margin cap of one are different experiments. If activity margins can be negative, a change greater than one is possible. The blind loss construction separately imposes the cap. With equal margins and wide shares, assign the accelerator 10% of 2024 sales and about 19.32946% of 2025 sales. Give it **all** 2025 net operating costs and the same negative margin in 2024. This yields the lower change of approximately −689,853.646 million NT dollars. Moving 2025 sales to 20% instead gives −688,997.326 million. A search restricted to share endpoints misses the worst loss.

Conversely, even this added flexibility leaves the largest increase unchanged over every cap from zero to one in the three selected share ranges. The adverse loss-rate envelope in [the first memo](independent.md) has an affine upper bound after adding the cap times minimum favourable sales. Mixed signs add another linear bound. Here the nonnegative upper frontier is affine too, and dominates these bounds at both endpoints. The ordering therefore holds throughout the interval. This argument depends on the chosen sales ranges and group cost totals. It cannot be assumed for a different downstream firm.
