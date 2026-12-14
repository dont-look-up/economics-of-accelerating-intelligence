# Do the displaced-worker results survive a change of period?

The January 2024 discrepancy motivated a retrospective check against every earlier verified US Displaced Worker Survey (DWS) wave since 1998. The aggregate target changed, the model did not. All twelve verified waves from 2000 to 2022 contradict the joint assumptions of unemployment at loss and subsequent transitions at pooled national rates. Allowing nonparticipation as another initial status leaves the minimum discrepancies unchanged. Allowing employment as an initial status fits every January wave. February 2000 supplies a counterexample to that repair.

This is a test of transporting one particular model to selected workers. The pattern predates widespread generative AI. It provides no estimate of a technology effect, displacement incidence, elapsed time to first reemployment or the effect of speeding up losses.

## The joint restriction

For every calendar month of qualifying job loss, put workers in each allowed initial state and propagate them through the survey month. Each monthly row divides seasonally adjusted US gross flows by the sum of its E, U and N destinations, conditioning on these three statuses. E is employed, U unemployed and N outside the labor force. Employment is reversible. At lag zero a December loss contributes the January transition to a January survey. At lag one the state is assigned in January, leaving zero intervening transitions. In February 2000 there is one additional transition under either convention.

Let P be this finite set of endpoint vectors, H its convex hull and y the survey proportions divided by their sum. Each wave gets its own unrestricted joint distribution over loss dates and initial states. We minimize total variation over H. Separately, we minimize the fraction alpha for which y = (1−alpha)x + alpha z with x in H and any probability vector z. Alpha measures how much of a distribution must receive completely unrestricted endpoints under this specific model of exceptions. It cannot be read as a fraction of workers who immediately found jobs.

| Survey | U, min TV (pp) | U, minimum exception (%) | U, lag 1 TV (pp) | E or U, min TV (pp) |
|---|---:|---:|---:|---:|
| Feb 2000 | 16.00 | 48.86 | 14.89 | 0.74 |
| Jan 2002 | 13.90 | 40.44 | 12.04 | 0 |
| Jan 2004 | 14.39 | 41.35 | 13.05 | 0 |
| Jan 2006 | 15.12 | 43.68 | 13.70 | 0 |
| Jan 2008 | 14.81 | 42.84 | 13.65 | 0 |
| Jan 2010 | 11.57 | 31.37 | 8.80 | 0 |
| Jan 2012 | 13.32 | 35.18 | 10.89 | 0 |
| Jan 2014 | 15.06 | 39.17 | 13.02 | 0 |
| Jan 2016 | 15.53 | 40.51 | 13.99 | 0 |
| Jan 2018 | 14.93 | 39.10 | 13.66 | 0 |
| Jan 2020 | 16.14 | 43.22 | 15.45 | 0 |
| Jan 2022 | 11.31 | 30.57 | 10.31 | 0 |

All unlabelled statistics use lag zero. U or N reproduces the U minima for both objectives and both lags. All three statuses reproduce the E or U minima. At lag one E or U fits even February 2000. For January waves the unrestricted three-state lag-one fit is mechanical because all three unit vectors are available. The two-state fits are feasible with arbitrary weights, some potentially implausible. No dates, initial shares or transition mechanisms have been identified by a fit.

**Why marginals mislead.** In January 2010 the observed employment and unemployment shares each lie inside the respective range of U predictions. N misses its range by only 3.58 pp. Yet every possible mixture obeys E + 0.7188604 U ≤ 0.6310208 (shares, rounded coefficients), whereas the normalized observation scores about 0.74676. Matching U by putting 48.92% on January 2007 and the rest on December 2009 reaches the optimum with only 37.18% employed versus 48.75% in the normalized target. At lag one all three separate ranges cover the observation, while the joint miss remains 8.80 pp.

**Why February matters.** Even allowing all three initial states at lag zero, every separate range covers February 2000 but 0.4038986 E + U is at most 0.3927071 versus about 0.40006 observed. A December 1999 mixture of 56.04% E and 43.96% U attains the 0.735 pp gap to displayed precision. With one fewer transition this discrepancy vanishes. The timing convention matters for the expanded model. A single February survey cannot isolate month effects from the contemporaneous labor market.

## Sharpness and uncertainty

For any score a with entries in [0,1], let c be its maximum over P. The score excess a·y − c lower-bounds TV since positive deviations sum to TV. Dividing by 1−c when c < 1 lower-bounds alpha since a·z ≤ 1. We search coordinate scores and outward edge normals rescaled to [0,1]. For each objective we also find an attaining mixture by searching hull edges or triangulating an interior fit. Equal upper and lower bounds certify sharpness independently of the search algorithm. A zero score certifies the trivial lower bound when feasible.

Published percentages can sum to 99.9 or 100.1. Normalization alone need not produce a point rounding back to those numbers. With three statuses TV equals the largest absolute coordinate deviation between distributions. Subtracting 0.05 pp plus the largest normalization shift therefore gives a conservative lower bound on distance for any target compatible with nearest-tenth rounding. Across waves the U minimum remains above 11.19 pp, and the February E or U minimum above 0.61 pp, at lag zero. As a supplementary check after seeing results, every vertex of the simplex intersected with the rounding box fits wherever E or U has zero miss. Convexity extends this to that entire box. These checks cover only target display precision.

The survey selects recalled job losses among current respondents aged 20 or older with substantial prior tenure. Pooled transitions cover a much broader population and use seasonally adjusted estimates, whereas the supplement reports survey-month status without an indicated equivalent adjustment. Calendar timing, selection, recall, longitudinal attrition, population controls, unobserved duration dependence and survey error can all matter. Adjacent three-calendar-year windows share a year of losses and reuse transitions. The surveys and gross flows share the CPS framework. Neither independent draws nor independent data systems can be assumed. No survey-design variance, covariance or transition estimation uncertainty is modeled. These are deterministic incompatibilities at published estimates. The data do not establish which assumption failed. A next test would restrict the mixture by individual loss year and measure the first observed post-loss state separately before transporting any pooled kernel.

## Replication

Run `python3 -B history.py` and `python3 -B test_history.py` in this directory with assertions enabled. Requires adjacent `../validation/validate.py` and `../data/flows.csv`. No downloads or third-party packages. Read `ledger.md` and `targets.csv` for source details. `results.csv` has 96 rows including component distances to separate ranges and the rounding floor. `proof.csv` has two certificates per row. Each mixture contains loss month, state and probability. x is its endpoint. For alpha, z is the unrestricted endpoint. For TV, z records y. Scores a, support and lower bounds use fractions. The tests reconstruct the saved witnesses and verify the inequalities directly against every allowed endpoint.
