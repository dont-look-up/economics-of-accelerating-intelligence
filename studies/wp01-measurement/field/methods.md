# Identification, units and verification notes

Read with [the manuscript](paper.pdf), [variable dictionary](dictionary.csv), [claim index](claims.csv) and [review](review.md). Equations 1–8 and the proof on p. 17 appear in the manuscript. Here we specify additional conditions for moving between units and reconstructing the calculations.

## The timing of a firm comparison

~~~mermaid
flowchart TD
    U["Demand, skill and expected adoption before access"] --> S["Jobs and cases still present at enrollment"]
    U --> A["Employer investment and training"]
    U --> Y["Later pay, hours, hiring and exits"]
    S --> T["Offer in the eligible group"]
    A --> T
    A --> W["Routing, supervision and coworker learning"]
    T --> D["Use and uptake"]
    D --> W
    D --> C["Time to first submission"]
    W --> Q["Inspection, failure and repair"]
    W --> Y
    C --> Q
    Q --> H["Labor through acceptance"]
    H --> Y
    Q --> V["Cases with reviews and ratings"]
    U --> V
    Y --> N["Next-period adoption and surviving jobs"]
~~~

This diagram describes plausible paths. An individually randomized offer severs selection paths into assignment within its randomization population. It leaves the choice to use the tool, work passed to coworkers and whether a case receives a rating endogenous. Conditioning on a rating can induce an association between case difficulty and assignment. A corresponding field experiment would preserve a register of all eligible tasks before access, identify missing ratings by arm, randomize independent review of unrated work and report bounds for unresolved cases.

For example, for a rating in a known range $[L,U]$ observed with arm-specific probability $p_z$, observed mean $m_z$ gives whole-arm bounds $[p_z m_z+(1-p_z)L,\ p_z m_z+(1-p_z)U]$. Subtract opposing endpoints for the effect. This cannot be evaluated from the single overall response count and adjusted F07 contrasts. Similar response frequencies by arm alone fail to identify the missing means. The regression uses worker-day averages. Plugging a chat-level response rate into its adjusted contrast would mix units.

The incentive channel can run in both directions. A firm expecting demand growth can adopt first and hire faster even at unchanged production requirements. A firm expecting weaker demand might instead adopt to avoid replacement hiring. Both mechanisms affect the same hours comparison. Calendar effects cannot remove firm-specific anticipatory behavior. A staggered launch requires comparisons over event time with comparable groups still untreated, support by cohort and a separate check for shared team learning. The F02 authors implement several timing estimators. We have no worker records to repeat them. Team membership and rollout-unit clusters would be important additional uncertainty checks.

## Two Danish estimands and a test of their disagreement

F01 compares changes relative to November 2022 across people or workplaces classified by a later survey. F08 compares firms reporting new broad AI use to continuing nonusers. The June F08 specification first removes firm-specific seasonality and a pre-2023 linear trend, then estimates monthly event coefficients with industry, size and time effects. The September summary is much less detailed. See [the version audit](sources.md).

Why withhold an earlier year when fitting trends? In an ideal balanced panel, let residuals $u_{it}$ from the pre-period trend satisfy $\sum_t u_{it}=\sum_t t u_{it}=0$ for each firm. Any difference $D_t=\sum_i c_i u_{it}$ with fixed firm weights inherits both zero moments. Subtracting a reference period leaves its linear slope unchanged. A flat estimated **linear** pre-trend then has little independent diagnostic power. This result does not force each monthly difference to zero. Unbalanced panels, time-varying weights or a different residualization can remove the exact identity. It is a reason to check the fitted specification, not a claim about undisclosed code.

A sharper comparison would use the intersection of linked establishments and legal employers, occupations, dates through 2024 and alternative baseline weights. Classify each matched employer by both encouragement and broad first use. Withhold the final untreated year from fitting the firm-specific trends. Evaluate forecast error by later treatment, calendar month, size and occupation before examining subsequent effects. Then hold sample and weights fixed while switching trend models, switch the treatment definition on the same panel and finally extend through 2025. Test staggered start dates if exact timing becomes available. Record which firms are dropped at each join. Compare sector totals as well as within-sector differences. Inference would need to include the first trend-fitting stage, clustering at the adoption decision and spillovers across linked firms. The required identifiers, full F08 specification and joint sampling frame are unavailable here.

## Contract, prices and measured work

The series' fixed-basket autonomous share would require baseline hours of each comparable task and the fraction performed without human execution at a given date. No reviewed case identifies that vector through time. A supervised chat with no takeover can consume monitoring minutes even if the machine produced every message. A shorter application session can coexist with extra writing elsewhere. A count of readings gives work only after adding durations and deducting overlap with consensus work.

A projection for a fixed basket requires four distinct quantities.

1. Use a baseline case list with task frequencies and human time weights. Keep failed, refused and unfinished cases. Watch for case splitting and supplier effort.
2. Apply a quality and deadline rule to both workflows. Draw a fee and time boundary encompassing training, monitoring, correction, appeals and returned cases even when a different firm performs them. Count active minutes once. At unchanged completion quality, human capacity released is the difference between baseline and assisted minutes.
3. Apply avoidable wages or separately justified shadow values by activity, and price any residual harm, machine services, energy, licensing, integration and additional liabilities. When an invoice already includes energy or machine rental, count the bundle only once. Fixed wages are a cost reduction only to the extent staffing costs can actually be avoided.
4. Model output response, work moved into the available time and schedules. With unchanged nonparticipants and no spillovers, adoption changes baseline hours through the product of adoption and savings **within** tasks. A cross-task product of averages misses their covariance. New tasks need a supplementary account outside the initial basket.

There is no market-clearing assumption, latent diffusion rate, elapsed-to-paid-hour conversion constant or cross-country wage conversion. A contrast can be causally credible at the first stage and uninformative at the last stage.

## Arithmetic and inferential scope

**Consulting.** Let $a$ be the minutes saved before review and $d$ the success probability lost. The central estimate at repair time $r$ and extra verification $v$ is $a-rd-v$. For fixed costs its estimated variance is $s_a^2 +r^2s_d^2-2r\rho s_as_d$. Varying correlation over its feasible range gives the two conservative standard-error endpoints on p. 4. The maximum bounds the standard error even if binary outcomes constrain the correlation further. Bonferroni projection of four approximate 95% familywise marginal intervals propagates to every nonnegative repair time simultaneously. The margin rectangle covers the two original time contrasts and two correctness contrasts only. It gives no protection against censoring, extrapolation, the quality rule or the choice of the exercise. Neither the ratios in [levels](results/levels.csv) nor inspection policies carry formal ratio intervals.

At a residual error target $\tau$ with detection probability $\rho$, write $q=(e-\tau)/\rho$ for the mass of errors to inspect. Feasibility needs $q\leq e$. Under non-adverse targeting any inspected mass in $[q,q/e]$ is achievable by an appropriate randomization among correct cases. The lower endpoint presumes error ranking without damage or information cost. A random sample attains the upper endpoint. When $\rho=1$ and $\tau=0$, random review checks everything. At $\rho<1$ with any initial errors, the same zero target is impossible under one inspection per case. [The detection diagnostic](results/detection.csv) checks feasibility exactly before calculating times. Empty durations denote infeasible targets.

**Danish table.** All ten transcription columns are integers in thousandths, including the fraction of a 480-minute workday. Let $Y$ denote daily coded minutes. Solver units are $26Y$, for which the two extreme non-top values become 3 and 975 and the extreme top values 36 and 2340. Fractional masses are possible because we know neither survey weights nor subgroup denominators. Closure permits zero weight for an occupation. The one-percent floor is an explicit sensitivity. It cannot be inferred from the source. There is no imposition of mutually exclusive response options.

For each margin with total row interval and occupation-specific intervals, a non-target response is unconstrained within each occupation except for its total incidence. Its attainable total is the sum of the occupation-specific intervals, weighted by the relevant population. Overlap with the total row interval is necessary and sufficient. For saving destinations the weights are masses of savers. For benefits they are masses of ever-users. This difference explains the factor on conditional columns in [solve_weights](quality.py). At exact centers the 11 linear equations including adding-up imply three negative weights. This is an inconsistency of **exact-center** restrictions, compatible with ordinary rounding of a valid survey.

For E.2 let $m_j$ be user masses in nested daily, at-least-weekly and ever groups and let $[l_j,u_j]$ be their reported population fraction intervals. A common respondent total $R$ exists precisely when $\max_j m_j/u_j\leq\min_j m_j/l_j$. The program imposes all pairwise cross-products. Frequency bins retain endpoints within their own classes. E.2's denominator ambiguity makes this a sensitivity. Repricing the top category also modifies the denominator of the target. It leaves the original 90-minute accounting restriction unchanged. Neither operation purports to recover actual hours.

**Exact optimization.** [destinations.py](destinations.py) compares both directions of a closed-form solution with separate linear programs for 48 occupation-by-response rows, then re-solves 36 occupation-by-width checks. The 27 main settings and ten extensions each have two optimization directions. [lp.py](lp.py) uses a fraction-free simplex dictionary with an origin feasible for the homogeneous constraints, falling back to Bland's pivot rule if a basis repeats. Output is checked against the original integer inequalities using rational numbers. Feasible primal and dual vectors, nonnegative entries and equal objective values certify global optimality. The proof is independent of pivot selection. The fast verifier rebuilds constraints with the same matrix generator, so a shared semantic error can survive. An additional test reconstructs moments from normalized population weights without matrix multiplication, and a two-dimensional test enumerates vertices.

Each nonzero certificate row is either a worker-coordinate entry indexed from zero in the cell list or a dual entry keyed by the constraint name. Other coordinates are zero. Joint primary keys give target, width multiplier, restriction set and direction. Auxiliary keys name the scenario and direction. Maximizing complement minutes gives the lower bound after subtraction from one. At an infeasible center system, a zero optimum certifies that no positive normalized population exists since both event and complement have strictly positive lower shares and coded minutes among savers. The stored infeasible rows retain that diagnosis. [Witness rows](results/witness.csv) display the main rounded endpoints rescaled to a unit mass of users.

**Other contrasts.** Back-transforming an estimated log coefficient gives $100(\exp(b)-1)$ with normal limits transformed in the same manner. This is a multiplicative change on the modeled log scale. It does not convert an average logged chat duration into the arithmetic mean of labor time. The F07 rating mixture assumes constant stratum slopes and an externally specified eligible share. F11 differencing needs additivity and identical designs. F05 inverse variance arithmetic uses independent site errors, treats displayed standard errors as fixed and tests each site omission. These calculations do not estimate heterogeneity across a population of locations.

No simulations, confidence bands on the Danish survey population, multiple-testing claims across studies, or new statistical power calculations are implied. The table bounds are conditional identification results. The duration and coverage exercises are deterministic. Normal intervals summarize published standard errors under the stated assumptions. The null designs are discussed with explicit precision where available. Future field work needs a chosen minimum benefit, a separate quality noninferiority margin and a sample-size calculation based on pilot cluster variance and attrition.
