# SYN-G · Technical supplement

All numbers refer to the 15 December 2026 UTC information set. No record links workers over time. [Catalog](catalog.csv) gives row identities and table hashes. [Dictionary](dictionary.csv) defines the fields. [Claims](claims.csv) connects the interpretation to the evidence. Blank numerical entries denote unavailable quantities, undefined ratios or inapplicable calculations. A recorded zero remains a value. Boolean indicators use 0 and 1.

## Units, country keys and denominators

- The country frame in WP01-G contains 219 reporting areas plus WLD. The union adds COK, ESH, MSR, NIU, TKL and WLF. The ILO code CHA maps to CHI and KOS to XKX. WDI identifiers in the independent mirror map through its ISO field with exceptions for chanisl and kos. TWN, CHN, MAC and HKG remain distinct. ROW remains inside production but is never an extra country in the sums. Separate benefit, injury and investment rows outside the frame appear in [unmatched](results/unmatched.csv). No overlapping regional total enters as a national observation.
- The frame is a union of labels. Territorial conventions can differ between sources. Removing one French overseas entry or combining residual areas with a sovereign does not automatically reconcile the sources. GDP, population and employment refer to the documented 2024 benchmark year. They are annual levels in current USD, residents and people aged 15+ engaged in employment respectively. No purchasing-power conversion, seasonal adjustment or interpolation was added.
- Direct coverage is the sum of available weights on the selected labels divided by the independently reported world total or, for the named version, the sum across all observed labels. The difference between world and known totals is left visible, without assigning it to absent places. Within-group shares divide by available levels in that group. Counts of all members and measured members remain separate. One case per side of a split is the economy with the largest recorded later employment. Ties sort by code.
- The regional partition uses seven individual countries, the remaining EU, the ILO South-Eastern Asia group, two WDI regions, Arab States plus Iran and Israel, then other names. The extended Middle East adds Türkiye and Northern Africa. EU27, G7 and the extended region are checks only. [The partition](results/frame.csv) records the exact assignment of every label. [Signatures](results/signatures.csv) reports exact patterns of presence, whereas [coverage](results/coverage.csv) requires only the stated letters.
- Direct employment comes from the November 2026 issue and the older labor allocation from November 2024. Both measure 2024. Country levels can be model estimates. The two issues supply different nominal totals and different missing records. No old informal total is imposed on the new employment levels.
- The denominator in [dominance](results/dominance.csv) is unchanged in *fixed*. The two *rest* versions remove the stated observed weight from both numerator where present and the corresponding world or named denominator. This restatement is additional to the preplanned deletion.
- Monetary changes in the WP05-I subset are millions of the reference year's USD per initial USD million. Employment changes are people per initial USD million under the static annual accounting. Table 8 converts compensation to thousand USD. Neither a one-month job loss nor a wage bill per displaced person follows from these units.

## Eligibility and profile

Requirements are defined before outcome use. A selects the second-quarter 2026 Microsoft publication. Aclean removes labels marked as sharing an earlier series value. X requires high or medium WP01-X quality. Xrecent restricts the source year to 2019–25. Xwide permits the six low-quality entries. T requires all three sector employment coefficients in the 2022 order model. U requires a national unemployment cash-benefit entry in 2019–24. Urecent restricts it to 2022–24. H requires the first paired PC and farm tractor growth comparison. The [pre-run correction](clarification.md) supersedes the H shorthand in the original plan.

AXTU requires all four contemporary layers, while strict adds all three date or reliability filters. Informal and informal24 add the national SDG 8.3.1 requirement to AXTU. Neither imposes the rate as truth. A *strict* national **diagnostic** instead refers to 2024-only national rates, as distinguished by the column in each table. In [dates](results/dates.csv), sinceY means a U record from Y through 2024. Positive excludes observed zeros. Age_removed is the part of AXTU absent from the recent sample. Survey availability has no effect on a country's ability to carry a latent count under the model.

The profile uses fixed cutoffs rather than an index. The age thresholds are independent. The income grouping is the inherited FY2027 classification. Ratios use positive denominators, annual WDI entries and 2024 only, except outage and insurance data. For those and for national ILO eligibility use the latest 2019–24 value. An unresolved proxy belongs to the question-mark category. The seven- and eight-variable gates require all primary contexts except and then including U, respectively. Their 24 variants restrict the two survey dates to 2024 where applicable. Eligibility is applied within each named screen in [complete](results/complete.csv).

Grades assess what a measure can stand for. Grade A is direct for the named statistic. B is indirect but measures the stated component. C is a weak proxy for the economic concept. A grade does not guarantee accurate country measurement.

| Dimension | What is classified | Grade and limitation |
|---|---|---|
| Income | Four WDI groups | A for the classification. It reflects GNI per capita and year-specific thresholds. Within-country distributions disappear. |
| Informality | National SDG 8.3.1, at least 50% | B for labor composition. Survey definitions, model revisions and dates can differ. |
| Demography | Under 15 at least 25%, age 65+ at least 15% | A for these shares. B for workforce pressure. Check youth's share of employment against the older issue's world value. |
| Exports | Services at least 25% of goods and services exports | B for trade composition. This omits affiliate sales and includes transport and travel. ICT at least 10% of services is a narrower alternative. |
| Technology | Net payer of intellectual-property charges | C for dependence. IP mixes trademarks, content, licenses and other rights and misses capabilities embodied in goods. |
| Foreign capital | Inward or outward stock larger by more than USD 1 million | C for control. Stock, debt, conduit activity and valuation all matter. Positive net inflow relative to GDP is a different and volatile test. |
| Electricity | Population access below 99% | C for production capacity. Check at least half of surveyed firms reporting outages separately. Neither captures grid queue times or computing load. |
| Social insurance | Unemployment cash recipients divided by unemployed, below 10% | A for the reported ratio, C for timely replacement. Injury coverage at 50% and ASPIRE social insurance at 25% use distinct populations. |

## Disjoint allocation

The labor levels in thousands have three decimals. Multiply by 1,000 before testing any identities. A subregion with all country levels observed has each level scaled by the printed subregion total divided by the national sum, only if the difference fits rounding. In an incomplete row, leave reported levels fixed. Let $M$ be the nonnegative residual and $C$ the sum of known levels in selected areas of that row. If some missing member can lie outside the selected area, the lower bound on its employment is $C$. Otherwise it is $C+M$. If any missing member lies inside, the upper bound is $C+M$, otherwise it is $C$. These endpoints are attainable by assigning the balance to one permitted member. Employment is a continuous mass. This operation does not create published country observations.

For the 22 rows, isolate China and India by subtracting informal totals X04−XA1 and X03−X99, using the national employment counts. Subtract their levels in X45 and X56. With one whole-world row use printed X01. With 20 or 22 rows sum the detailed levels, including their one-person disagreement with the world's informal count. The modern version uses only employment margins.

For a row with free formal and informal capacities $F,I$ and selected employment in $[a,b]$, the low formal endpoint is
$(\max(0,a-I),\min(b,I))$. Choose the selected total equal to $I$ clamped to that interval. The upper endpoint is $(\min(b,F),\max(0,a-F))$ at the analogously clamped $F$. The fractions are monotone in the first component and antitone in the second when the denominator is positive. Therefore each attainable pair optimizes both the level ordering and the ratio after adding across independent rows. A share at zero mass stays undefined.

A national rate $r_j$ as a fraction and allowed error $e$ force at least $E_j\max(0,r_j-e)$ informal and $E_j\max(0,1-r_j-e)$ formal workers. Subtract these locks from capacities and from selected totals, solve for free masses, then add back the selected locks. The locks never exceed national capacity. The remaining group capacity can be filled in any order. An excess of either sum of locks over its status total is necessary and sufficient for row failure.

## Overlapping restrictions

Each proposed group has a concrete list in [hypotheses](results/hypotheses.csv). Membership checks use employment, unemployment and employed youth. For a group containing an entire set of missing places within a subregion, use the subregion balance and allow for the rounding of the inputs to that balance. A partial set is unresolved by that individual check. A three-quantity pass is necessary evidence in this audit. It is insufficient for independent confirmation. The full arithmetic stress supplies simultaneous feasible vectors for employment, informal employment and separately the two auxiliary quantity systems. No additional relationship among modeled youth, unemployed and informal counts is needed to define the projected employment bounds.

The exact programs use real concentrations in half-person units. For each of 189 economies write $E_j=(l_j+z_j)/2$ and $I_j=u_j/2$ with $z,u\ge0$. The floor $l_j$ is twice the printed employment minus one when observed and zero otherwise. Require $z_j\le2$ when observed, $u_j\le z_j+l_j$ and each aggregate sum within half a person of its printed value. Thus the dimension is 378. There are 184 national upper limits, 189 status capacities and four inequalities per aggregate. The 26-pair program can differ slightly from the 22-row normalization. Both use the same broad geography. The 26-pair program explicitly imposes world, exclusion and income totals and allows each input to round separately. It need not contain the normalized point.

For selected $K$ with $E_K>0$, test an upper formal share $p/q$ with objective $(q-p)E_K-qI_K$. For a lower share reverse its sign. The common scale factor two is immaterial. Write the translated objective $c'z+c_0$ using $z$ here for the full variable vector. At an optimum the verifiable conditions are

$$
Az\le b,\quad z\ge 0,\quad y\ge 0,\quad A'y\ge c,\quad
c'z+c_0=b'y+c_0=0 .
$$

They give a feasible point attaining the endpoint and an upper bound for every feasible point. Any $y\ge0$ with $A'y\ge0$ and $b'y<0$ instead proves infeasibility. A grid minimum is certified by a feasible point there and an infeasibility certificate one step lower, together with monotonicity. Unemployment and youth replays use their own translated vectors of length 189. These are auxiliary consistency tests, not the exposure denominator.

The [certificate checker](polytope.py) constructs restrictions and evaluates the evidence by substitution using arbitrary precision integers and exact fractions. The optional [solver](simplex.py) uses a sparse dictionary, initial dual feasibility at zero objective and Bland order. [Fractional optimization](optimize.py) updates the objective at each attained ratio, following the parametric idea of Dinkelbach. Failure to finish within an iteration limit is an error. No estimate depends on a convergence tolerance.

- The main JSON certificates contain *cases* indexed by error grid in thousandths of a point. Each endpoint gives fraction *x*, primal vector *v* in sorted country order with employment before informal counts, and sparse dual *y* keyed by zero-based inequality number. The ordering and sign convention are in [polytope.py](polytope.py). The country order is lexical on the roster codes. Infeasible cases carry Farkas multipliers.
- [pivots.json](certificates/pivots.json) stores triples of fraction, vector and dual by method or individual extra row. Suffix −1 (ASCII minus) is the lower endpoint, 1 is the upper. An empty sample has neither. [small.json](certificates/small.json) stores the same triples for follow-up combinations. All single additions were screened. The pair and triple list is selective. No claim relies on exhaustive enumeration of combinations larger than one.
- [vintage.json](certificates/vintage.json) stores the competing national-rate tests. The separate root file of the same name identifies the older data objects. [slack.json](certificates/slack.json) stores witnesses for the aggregate error problem. The last variable is the uniform rate allowance as a fraction. Columns *binding* and *used* in [slack.csv](results/slack.csv) distinguish tight constraints from positive verifying multipliers. Neither list is claimed unique.


## Stress calculations and timing

For equal risk, the composition among those displaced equals the employment composition $f$. Given a common ratio $k$ of formal to informal displacement hazards, use

$$
x = kf/(1-f+kf),\qquad
R = 0.80x-0.50,\qquad
D = \min(0.80x,B/1.05)-\min(0.50,B/1.20).
$$

Both quantities are fractions of the respective total shortfall or worker population. Multiply by 100 for percentage points. When $B=0$, contact capacity remains hypothetical and nobody is paid. The reader distinguishes potential reach from actual income restored. Expected world loss is 10% by choosing the common informal probability $0.10/(1-f_W+kf_W)$. Under unequal risk by status, a subsample can lose a different share. An alternative geography-only test uses equal risk across statuses, and an omitted-to-included risk ratio $\lambda$ of 0.5, 1 or 2, normalizing to the same worldwide loss. At $\lambda>1$ the composition of world displacements moves against an increase in the selected formal count when selected employment is fixed. Selected and complementary counts always move together.

Let $a$ be the lower formal share in the 47 and $b$ the upper share in a second set. A uniform material difference $m\ge0$ at $B=.40$ requires $x(a,k)$ at least $(1/3+m)/.80$ and $x(b,k)$ at most $(1/3-m)/.80$, assuming $m$ does not exceed the positive cap. Invert by $k=t(1-f)/(f(1-t))$. With $k=1$ and budget varying, portable delivery still binds below .60. The corresponding interval is

$$
\max\{1.20(0.80b+m),m/(1/1.05-1/1.20)\}
\ \le B \le\
1.20(0.80a-m).
$$

For $m=0$ insist on strict inequalities for strict signs. No positive gap in the 47 is guaranteed at or above .60, because the smallest formal reach is below .50. The gap interval tests each endpoint separately against its own threshold and guarantees both conclusions for every common vector. No claim about the largest feasible difference between the two groups is made.

The final stress [slack.py](slack.py) adds a nonnegative variable $d$ to allow a deviation of $0.5+d\bar E_g$ in each movable informal total, $d$ in fractions here. Impose the adverse share inequality for a tie or a one-point boundary. The negative of $d$ is maximized with the [dual simplex helper](margin_solver.py) starting from the unperturbed feasible basis. It carries the new column through the old basis using the transformed slacks and maintains dual feasibility after adding the unfavorable condition. The same rational check proves the cost bound. This quantifies coordinated errors relative to printed employment. Unknown membership, employment mistakes and systematic status definitions remain outside the allowance.

The [offline scenario reader](scenarios.html) uses exact integer endpoints from the verified proofs and rational rules in [scenario.cjs](scenario.cjs). Numerical labels show rounded values. Only plotting positions and displayed controls use floating point. The two displayed intervals have a common, adaptive, zero-centered scale. The additional year-by-year table keeps 84 memberships even when the two comparative cards change. Node tests cover all 801 risk ticks at 14 budgets for 16 bounded cohorts, exact ties and assumptions, and the controls through a simulated document.

## Re-reporting a fixed order

The WP05-I scope uses US gross fixed capital formation in C26, calibrated in each of 2019 and 2022. The electronics, other manufacturing and residual nodes maintain bilateral input requirements in 80 economies plus the international residual. WP05-I supplies the counterfactual under full pass-through and fixed expenditure, with US direct C26 employment and compensation coefficients cut by 20%. Neither the labor composition experiment nor a reporting rule alters that production system.

For an origin with employment or compensation observed on all three nodes, sum its three changes. If the outcome is missing from those nodes the origin contributes no measured change to that outcome. A missing quantity is never set to zero. Printed node values are added as decimals before storing twelve-place origin sums. Sign comparisons require magnitude greater than $10^{-8}$ in persons or USD millions per initial USD million. Each country code and each sector inside a year and elasticity is checked during extraction. The columns absent within a year must be invariant over the six elasticity values.

For signed contributions $z_j$ and desired direction $d\in\{-1,1\}$, rank omitted additions by $dz_j$ and deletions by $-dz_j$. At any fixed number of changes no subset can exceed the sum of that many largest gains, by exchange. Thus the first successful prefix is cardinality-minimal. For the necessity of a single addition, omit it and add every other contribution pointing toward the desired sign. For sufficiency under arbitrary other additions, retain it and add all others pointing against that sign. The five decisive-China comparisons survive both tests. These tests say nothing between the six sampled elasticities or beyond the reporting universe.

## Reproduction conventions

The 47 result tables use rational sums where applicable and round to nearest, ties to even, for display. Very small widths can round to a point. Welfare, statistical significance and assignment probabilities are outside the model. The main estimates are deterministic comparisons, with explicit failures where data or assumptions do not permit an ordering. Review claims in [review.md](review.md) distinguish the original arithmetic from the follow-ups.
