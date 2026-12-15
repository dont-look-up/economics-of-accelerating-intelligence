# WP01-B · Retrospective transfer review

A separate AI agent computed the transfer and interpolation exercises after the earlier within-year analysis. The source margins, earlier checks and target periods were known. Each calculation preceded inspection of the corresponding primary results. See [scope](scope.md), [the first lock](LOCK.sha256), [the additional protocol](../shrinkage.md) and [the second lock](ORACLE.sha256). These are local records of reproducibility. No external review or independent forecast period is claimed.

Run `python3 -B review-transfer/verify.py` from the chapter with Python 3.11 or newer. The standard-library replay checks the frozen inputs, reruns both implementations and compares 96 forecast score rows, 440 paired differences in mean absolute error and all 440 rows of interpolation diagnostics. The comparison uses a numerical tolerance of 2e−9 absolute or 2e−11 relative. For a separate working directory pass the chapter root as the sole argument. Check local files by running `shasum -a 256 -c SHA256SUMS` from here.

## Methods and findings

I used 48-digit decimal arithmetic and the log of the product of monthly payroll ratios divided by three, scaled by 100. Only Q3 2023 through Q3 2025 release dates enter the history, and only 2024 and 2025 plans in A5 Table 2 enter the design. Fits solve the normal equations anew on the retained industries and check orthogonality of training residuals. Each omission changes both estimation and evaluation. No forecast vacancy level broke its rate bounds. The target history is complete across both samples. This checks the date restriction on the prescribed files. Earlier access to the outcomes means that it cannot remove researcher selection.

Labels a–f follow [the protocol](../transfer.md) in order. They represent zero, persistence, a constant, the two histories with intercept, plans with intercept and histories with plans and intercept. The gap is baseline MAE less augmented MAE. Model e adds plans to c. Model f adds plans to d. In the strict sample with all grades retained, f gives the following gaps.

| Outcome | Equal | Payroll | Positive gaps in 12 omissions, equal | Payroll |
|---|---:|---:|---:|---:|
| Vacancy changes | −0.19227 | −0.26723 | 0 | 0 |
| Payroll growth | −0.01176 | −0.02939 | 1 | 0 |

The controlled plan addition also increases root mean squared error in all four rows by weight and outcome. In those four full samples even an oracle choosing the convex mixture of the two complete forecasts selects zero weight on the augmented forecast under both losses. For absolute loss the optimum is the smallest weighted median of baseline residual divided by forecast difference, with weights multiplied by the absolute difference and the median clipped to the unit interval. Terms with zero difference are constant. I checked every in-range breakpoint. The oracle saw the answers and can overstate attainable gains. Changing the intercept would change the feasible set.

The case against extra information is weaker outside these restrictions. Under equal weights without histories, the payroll oracle in the strict sample can lower RMSE by 0.00981 with weight 0.331. Under equal weights after removing cautioned training industries, the controlled plan lowers payroll RMSE by 0.00302 while making absolute error worse. [Scores](loss.csv), [paired losses](gap.csv), [omissions](omit.csv) and [all oracle results](oracle.csv) retain the additional cases, including contrary signs.

The source key, use restrictions and missing-data caveats are inherited from [the main source evidence](../data/locators.tsv) and [monthly locators](../monthly/locators.tsv). This small exercise has no repeated independent evaluation years. Even if every difference had the same sign it would not establish a causal staffing mechanism or stable performance beyond this period.
