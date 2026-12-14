# The Economics of Accelerating Intelligence
## Global Working Paper Series

**Research draft 0.1 · 14 December 2026 · AI-assisted, awaiting human review**

Does faster technological change increase the total cost of adjustment, or mostly concentrate it in time? Do export gains accrue to local workers, domestic owners or shareholders abroad?

**[Read the 46-page collection](publications/Research-0.1.pdf)** · [Findings and German summary](synthesis/README.md) · [Research design](series/design/RD-01.md) · [Run the interactive experiment](synthesis/explorer.html) (download and open locally)

The first result is conditional. In a synthetic workforce a one-year rollout gives a higher peak than a five-year rollout. Total search time can increase, remain unchanged or fall. Averaging five differently timed rollouts isolates the effect of pooling under common matching rules. The data here cannot determine which rule applies globally.

## Studies

|Study|What the evidence or model can tell us|Boundary|
|---|---|---|
|[01 · Use and hours](studies/wp01-measurement/README.md)|US work use rose while the estimated share of assisted hours fell year on year in Q3 2026.|Descriptive survey aggregates|
|[02 · Hiring](studies/wp02-hiring/README.md) · [International comparison](studies/wp02-hiring/international/README.md)|Employment growth does not identify entrant hiring. Qualification contrasts require covariance information.|German published coefficients, US and Danish comparisons|
|[03 · Speed](studies/wp03-speed/README.md)|A calendar-balanced inequality separates timing from curvature.|Proof and synthetic cohorts|
|[04 · Households](studies/wp04-distribution/README.md)|A higher resident income can coexist with losses for four of five households.|Synthetic ownership experiment|
|[05 · Trade](studies/wp05-trade/README.md) · [India–US observations](series/data/README.md)|Trade margins leave delivery mode unresolved. Ownership can reverse the income result.|Survey bounds and separate theoretical accounts|
|[06 · Finance](studies/wp06-fiscal/README.md)|Who pays a tax can change the cost of a credit guarantee.|Synthetic fiscal stress|
|[07 · Innovation](studies/wp07-innovation/README.md)|A reuse delay and a capacity limit constrain different kinds of acceleration.|Analytical results and knowledge-growth check|
|[08 · Relief](studies/wp08-policy/README.md)|A delayed payment may not repair a past shortfall.|Synthetic regret minimization|

## Audit and reproduction

[Evidence screen](series/evidence/README.md) · [Numerical reconstruction](series/replication/README.md) · [Adversarial review](series/reviews/RD01-review.md) · [Catalog](series/catalog.yml) · [Status](STATUS.md) · [Series brief](SERIES_BRIEF.md)

From a clean checkout run **make series**. This recomputes or cross-checks the archived results and compares file hashes. The reference environment is specified in [reproduction instructions](REPRODUCING.md). **make paper** compiles the review volume. Files in the root demo remain compatible with the [original pilot](archive/pilot-001/README.md). That initial 12/48 comparison is superseded by WP03 for the one-versus-five-year question.

The collection includes no global unemployment forecast, causal country ranking or recommended benefit rate. Rights in underlying data remain with their providers. No external peer review or institutional endorsement is claimed.
