# Do reported business uses predict staffing?

## Verdict of the second calculation

The published margins support a much narrower conclusion than an economy-wide employment effect. A business can report using AI, changing its workflow, and keeping the same headcount. A staffing questionnaire can also miss cuts to intended recruitment. Neither fact identifies paid hours or the staffing path an establishment would otherwise have chosen.

The first reconstruction used the shared design and inputs. The review was conducted by another AI agent in the same research project. The primary analyst supplied source locations and flagged a disputed sector assignment before the first calculation. The reviewer raised the Brazilian routing issue before the primary input lock. The implementation was separate. Data selection, several transcriptions and knowledge of the source reports were shared. This is internal computational review.

[Verification](README.md) reproduces 33 review tables and compares 35 named tables by key. I found no remaining arithmetic disagreement on the same definitions. The substantive qualifications below remain. The independent scripts and findings for later extensions were recorded separately. [Source checks](sources.md) identify partial or secondary access and a source-table correction.

## Canada · distinguish forecasting adoption from forecasting labour demand

Across the sixteen industries, plans beat carrying the previous rate forward in both comparisons. Mean absolute errors in percentage points are 3.469 versus 6.263 at the first origin and 5.350 versus 6.931 at the second. At the second origin a common increase equal to the previous national gain gives 3.981. Removing any single industry leaves that comparator ahead by 0.907 to 2.040 points. Removing the mean error also leaves the second plan with a larger root mean square error than persistence, 5.099 versus 4.600. The second plan missed much of the common growth and did not improve that measure of cross-industry discrimination.

The original CSBC respondents' twelve-month plan and the later retrospective reporting windows can overlap for only 238–307 days at the first comparison and 238–308 days at the second. The timing and establishments can differ. Matching the later total by converting 9.09% or 24.87% of the undecided group is an accounting example conditional on unchanged affirmative and negative groups. It supplies no transition frequencies.

**Staffing.** The retrospective instruments offer an unknown category. Three published responses exhaust 100% in each Q2 comparison. If unknowns were excluded and answered oppositely to the published net, missing mass of just 2.44% and 1.96% of an enlarged base would erase the respective signs. These are sensitivity thresholds. No missing share is observed. For task reduction of at least moderate extent and explicitly unchanged headcount, the minimum overlap is 24.1 and 27.1 per 100 reporting users *if the two items use the same population and weights*. This follows by subtracting 100 from the sum of the two margins and truncating at zero. It gives no overlap of affected employees.

**July payroll.** I calculated slopes from all weighted industry pairs and checked the centred-regression identity. With equal weights on the twelve industries, ten more plan points correspond to −0.532 and −0.178 points of subsequent annual log payroll growth. The largest single-deletion results are +0.250 and +0.276. Using the first publication of each endpoint gives −0.617 and −0.353, still unstable under deletion. Subtracting prior growth gives −0.642 and +0.387 with the same-release convention. The prespecified stable negative pattern fails. The sign of a growth level can reflect persistent differences among industries.

[Annual estimates](first/ca_slopes.csv) include repeated specifications under the alternative assignment even when unchanged. I compared all 432 chapter models and their omission endpoints. For all 372 level models I checked the covariance root by bisection on the following piecewise-linear function, independently of the primary interval scan. For fixed outcomes let $g_i=w_i(y_i-\bar y_w)$ and $C=\sum_i g_i x_i$. To minimize the signed covariance at radius $h$, move each $x_i$ by $-h\,\mathrm{sign}(Cg_i)$, truncated at 0 or 100. The first zero gives the smallest common error radius. Each witness retained predictor variation. The error choices are unrestricted across industries and chosen using the outcome. The radius is a diagnostic, with no probability interpretation.

### What survives a check on the calendar?

The following diagnostic was specified after the July estimates and before examining the additional months. The outcome is the mean annual change in the published vacancy rate for **August and September only**. Each row fixes the same industry plans and weights across both dates. Values are percentage points per ten plan points on the strict sample with cautions retained.

| Plans | Industry weights | 2025 | Joint rounding limits | 2026 | Joint rounding limits |
|---|---|---:|---:|---:|---:|
| 2024 | Equal | +0.066 | +0.052 to +0.084 | −0.214 | −0.232 to −0.203 |
| 2025 | Equal | +0.105 | +0.085 to +0.113 | −0.199 | −0.207 to −0.180 |
| 2024 | Fixed payroll | +0.017 | +0.022 to +0.046 | −0.129 | −0.148 to −0.126 |
| 2025 | Fixed payroll | +0.043 | +0.043 to +0.065 | −0.123 | −0.134 to −0.113 |

Three of the four positive 2025 estimates can reach zero under independent rounding of the vacancy rates alone. A stronger assumption is testable for internal consistency. Suppose the unrounded rate equals $100V/(V+E)$, where the vacancies $V$ and filled employment $E$ come from the *same* JVWS release. Both counts are in thousands. At printed values $v,e,r$, intersect the rate interval $r\pm0.05$ with

$$
\left[100\frac{v-0.05}{v+e},\quad100\frac{v+0.05}{v+e}\right].
$$

The endpoints use opposite count errors. Every available cell passes this intersection check. For fixed predictors and weights the slope is linear in the rates, so each contrast coefficient selects the corresponding endpoint for each industry and year. Averaging the bounds is valid for these two disjoint month pairs. A slope calculated directly from displayed rates can lie outside the joint interval because displayed centres need not satisfy the underlying ratio exactly. These are bounds on display error only. They ignore sampling error, revisions and predictor uncertainty. See [the full limits](calendar/rounding.csv).

The same direction at either fixed plan profile is compatible with a change in industry conditions common to both exercises. It weakens attribution to a new plan vintage. Monthly rates and annual differences share economic shocks and seasonal adjustment. They are dependent observations.

### Earlier vacancy conditions as a rival explanation

The cycle test followed the calendar results. I used exact weighted projections with training-only refits, then verified the held-out error $e_i/(1-h_{ii})$ independently in every fold. A subsequent direct solve in the equivalent basis of 2023 and 2024 Q3 levels reproduces all 1,020 predictions and the available omitted slopes. After residualization the independent variation in 2025 plans is limited. The earlier controls absorb 69.0% of plan variance under equal weights and 70.9% under payroll weights on the strict sample.

| Strict Q3 sample | 2025 plan slope alone | With prior cycle | Cycle-only held-out MAE | Cycle plus plan MAE |
|---|---:|---:|---:|---:|
| Equal | −0.209 | −0.008 | 0.268 | 0.310 |
| Fixed payroll | −0.133 | +0.061 | 0.287 | 0.327 |

The controlled equal-weight fit has maximum leverage 0.740. Its slope ranges from −0.115 to +0.064 after removing one industry. A 0.126-point radius permits a zero partial coefficient. Applying the earlier support calculation to residualized outcomes works because those residuals are orthogonal to the controls. All 32 adjusted witnesses retained variation outside the controls. Under both weights the controlled 2025 plan fails to improve either held-out loss. The controls could absorb prior technology-related changes as well as unrelated demand. These are retrospective rival predictors. They cannot settle causality. See [cycle fits](cycle/fits.csv).

## Brazil · who could report adoption?

The H9 eligibility rule changes between 2023 and 2024. Even in 2024–25 published whole-frame rates and behaviour among those outside the screen are different objects. Reconstructing the no-department denominator as the explicit negative answer reproduces the primary calculation. Using all other answers than yes is closer to the F8 questionnaire flow. A tabulation rule could still differ.

In the medium-size 2025 row, displayed P03 percentages sum to 99. Explicit negatives give 66.96% eligible, the complement gives 67.07%. The national central estimates coincide under both definitions. A 6.810% use rate outside the 2024 gate would erase the four-point measured rise if outside use in 2025 were zero. The rounding minimum is 5.032% under the explicit negative route and 5.041% under the complement. Both are feasible sensitivity calculations. I would retain both and avoid treating a skipped enterprise as a known nonuser. A threshold exceeding 100% in an extreme size-specific rounding case means reversal is infeasible there.

The implied HR reach gain is 0.44 points, with +1.04 from wider use and −0.60 from conditional incidence. Display rounding alone gives +0.03 to +0.85. The analogous workflow increase is +3.37 and physical movement +0.02, the last spanning zero under rounding. The task categories can overlap. Sampling error can swamp small changes. The frame products require compatible survey bases. See [reach](first/br_reach.csv), [eligibility](first/br_gate.csv) and [outside-screen sensitivities](first/br_skips.csv).

## China · what fraction is within observed firms?

Using rounded rates as if each respondent had unit weight and full item coverage yields one numerator per wave. That uniqueness is conditional. The matched share of the full change is 33.14%, 48.77% or 64.39% under early, midpoint or late allocation. Moving each of four active counts by at most one case produces 44.84–52.91% for the midpoint. A conclusion based on a majority threshold would be arbitrary here.

The 154 three-wave cases show 48 entries and 35 exits over two intervals. The same firm may contribute twice. Let $a$ count temporary users and $b$ returning users. Endpoint exits are $35-a-b$, endpoint entries $48-a-b$, with $a+b\le35$. This permits 48–83 distinct switchers and 22–105 active at the middle date. The larger paired group includes another 134 endpoint-only firms. For that combined matched group the largest conditional two-sided sign probability is 0.01653 under exchangeable, independent directions of discordant pairs. The corresponding balanced-group maximum is 0.18746. These bounds concern a model inside the observed matches. They cannot resolve selection or correlated moves. See [the accounting decomposition](first/cn_growth.csv) and [switching bounds](first/cn_pairs.csv).

## United States · a narrow precision claim

An exhaustive three-way distribution implies $\mathrm{var}(U-D)=2\,\mathrm{var}(U)+2\,\mathrm{var}(D)-\mathrm{var}(S)$ if the variance estimator respects adding up. Every corner of the rounded standard-error boxes satisfies the triangle inequalities. The firm-weighted balance is +0.3 points, with standard error 0.09695. The nominal normal lower limit is +0.110 at the displayed centres but can fall to −0.034 under rounding. Employment-weighted estimates give +1.3 points with standard error 1.811. A positive count of affected establishments says little about the magnitude of staffing movements. In the absence of compatible covariance estimation even the tighter formula is unavailable.

The apparent discrepancies in the two-week status mixtures can all be reconciled with a single vector of group weights. Add 1/30 point to each of the three displayed shares summing to 99.9. Each outcome then admits a common shift of its subgroup rates within 0.05 point to meet the rounded overall figure. [The explicit witnesses](first/us_mixture.csv) establish compatibility only. Comparing raw groups with the positive-use indicator under controls changes definitions as well as adjustment.

## India · the cost of asking only about layoffs

In the public file the four employment items each have 520 coded responses. The adopter indicator lacks a frequency split. Equal counts cannot establish identical respondents. The observed affirmative counts are 63 hires, 12 layoffs, 25 slowdowns or freezes, and 59 reassignments. For the hiring and layoff comparison each count is binary per case, irrespective of the number of workers.

Without a routing assumption, the layoff and slowdown union is 25–37, so counting layoffs alone misses 52.0–67.57% of this union. If the 31 coded occupation follow-ups exactly exhaust it, six report both and 19 report only slowdowns or freezes. Allowing two route discrepancies in either direction gives a missed share of 58.62–63.64%. The follow-up label mentions hiring freezes while the screen explicitly includes slowdowns. This is a concrete reason the tighter result is conditional. The matching count of 63 hire follow-ups does not prove a different route. Likewise the 237 chatbot or agent follow-ups would imply 53 shared users and 15 agent-only users under their own union assumption. [All route checks](india/route.csv) preserve these distinctions.

For affirmative sets of sizes $A>B$ with overlap $K$, the smallest allowed ratio of maximum to minimum positive case weight permitting a tie is $(A-K)/(B-K)$. The common cases cancel. If $K=B$, no finite ratio suffices. Under the proposed exact occupation route the first attainable tie is 19/6 for slowdowns versus layoffs and 63/31 for hires versus the union, the latter requiring disjoint sets. Without the route these ratios fall to 25/12 and 63/37. Actual survey weights are unknown here. Even allowing every explicit unknown and inapplicable answer on the smaller side to count as yes leaves unweighted gaps of at least 8 and 17 cases respectively, keeping system missings outside the exercise. [The weight thresholds](india/ties.csv) and [item stress](india/items.csv) concern file counts alone.

## Implication for the series

The most informative missing design would link the same eligible establishments to a stable use measure, payroll hours, hires, separations, vacancies, subcontracting, output and quality over time. The reported margins cannot identify hours per worker, shifts to contractors, displacement within a firm or foregone expansion. Cross-country agreement in reported adoption would still leave each of those channels open.
