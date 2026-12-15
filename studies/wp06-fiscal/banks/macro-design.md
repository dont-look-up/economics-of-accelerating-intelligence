# WP06-B · Incremental economic information in realised charge-offs

15 December 2026 UTC. Exploratory addition after the main FFIEC and stress-test results, international comparisons, model, extension and internal review. The FFIEC outcomes, scores of the six original forecasts, general economic history, the availability and definitions of source tables and some recent and historical unemployment and house-price observations are already known. No primary holdout claim is made. The merged official data, new regression coefficients, errors and omitted blocks have not been calculated.

## Source and clock

Use the US BLS seasonally adjusted monthly U-3 rate (LNS14000000) and the FHFA all-transactions quarterly US house price index (national, not seasonally adjusted) directly from the US government agencies. Take 1990Q1 to 2026Q3. Both include post-publication revisions. Omit any quarter lacking one of the three unemployment observations. In particular, the 2025 federal shutdown removed October from the CPS. As sensitivity use the mean of published months if at least two exist. Distinguish all-transactions from purchase-only, risk of refinancings and appraisal timing, nominal national levels and loan-specific collateral. No graph-derived data, FRED series extract or borrower values enter this calculation.

A statistical question is whether recent aggregate labour and housing history adds useful predictive information to recent net charge-off and delinquency rates. These are retrospective date-indexed predictions conditional on the released-vintage data, with measures taken at different dates. They cannot establish loss attribution or test the particular substitution shock in the dynamic model. An extra release delay or overlapping cost channel can destroy an apparent advantage.

## Rules fixed for this comparison

For each portfolio and each of unadjusted and adjusted FFIEC, keep the same forecast targets as far as supported. First possible estimation target is 1992Q1. The comparison is the existing dynamic linear model on a constant, C and D lagged one quarter and current Q2, Q3 and Q4 indicators, separately estimated by asset class. Retain the previous C as a second baseline. Add each of the following to that model, with unconstrained coefficients.

* The one-year increase in the quarterly mean unemployment rate ending one quarter before the target, in percentage points.
* The percentage change over one year in the house index ending two quarters before the target. A rise is positive.
* Both.
* Both plus their product.

Use identical complete training dates and prediction dates across all six models. Use ordinary least squares with deterministic pivoting and rank checks. No clipping. If a model fails its rank check record that failure. Refit each expanding window through the previous quarter, predicting the next, starting in 2007Q1. Separately freeze a fit through 2019Q4, predicting from 2020Q1 onward. Report bias, root mean squared error and mean absolute error (MAE) in annualised percentage points by class and pooled with equal cell weights, 2007–2012, 2013–2019, 2020–2021, 2022 onward and full applicable period. The pooled unadjusted expanding forecast, both covariates relative to the recent-credit dynamic rule, is the lead comparison. Retain a second exercise shifting both economic regressors one additional quarter back. That also shifts the first complete date if necessary. Repeat both clocks allowing only the published two months for a missing quarter, as specified above.

Use paired mean absolute loss changes, splitting the exclusion of every contiguous four-quarter calendar block, with already-computed predictions unchanged. Identify the range under deletion and its dates rather than assigning a significance level to serially related, selected, revised and overlapping periods. Do not call a comparison prospective, causal, a test of leverage-triggered foreclosure or a bank-specific model. No coefficient from this check will enter the simulated economy.
