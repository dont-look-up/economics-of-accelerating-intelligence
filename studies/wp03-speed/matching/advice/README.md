# WP03-L · Do recommendations create more matches?

Five experiments bear on different parts of the question. A recommendation can help its recipient by changing the order of a queue. It can also bring an overlooked applicant together with an overlooked firm. Even a correctly identified gain to the recipient will not separate these sources. The most informative variation here changes the advice received by other job seekers as well.

These are targeted reanalyses of published coefficients and a sensitivity study, dated 15 December 2026 UTC. No regressions have been refit. The five designs use different assignments, exposure mappings, outcomes, observation units and horizons. Some concern online information rather than generative AI. We make no meta-analytic estimate and do not use a coefficient to fit the speed experiment. See the [initial plan](design.md), [extension with results in view](weights.md), [Danish inputs](inputs.csv), [other inputs](other.csv) and [response counts](response.csv). Numeric rows are transcribed from the tables listed below. The archived hashes protect these transcriptions. They do not establish that a mutable PDF at the original address will always have the same contents.

## 1. Three comparisons in one experiment

[Danish draft, September 2023](https://www.robertmahlstedt.com/media/files/agms_search_advice.pdf), Steffen Altmann, Anita M. Glenny, Robert Mahlstedt and Alexander Sebald, *The Direct and Indirect Effects of Online Job Search Advice*, Tables 1, 2 and 5, Figure 1, §2.3 and §5.2. The [2026 journal abstract](https://doi.org/10.1093/restud/rdag112) reports attenuation of gains as the intervention spreads and heterogeneous spillovers on untreated job seekers. We do not assign the old table to the journal version. The ministry of employment funded the draft study, which acknowledges the Danish labour market agency's help with implementation. We saw no separate completed declaration audit.

The experiment assigned 10, 44 and 44 municipalities to offer a form of advice with probabilities 0, .60 and .90. Within each positive regime the three active arms had equal probability. The control received generic material. Do not treat the overall design percentages of 32.5% and 22.5% per active arm in Table 2 as the observed proportions. Applying the municipal rates to 10,100, 45,232 and 36,766 participants gives 34.60% expected controls. Table 3 actually lists 31,966 controls and 19,990, 20,225 and 19,917 in the three arms. None of those four totals gives the mix within an exposure tercile. Local exposure weights the treatment of other places using commuting before the experiment. It ranges from .30 to .86 with a median of .65. The categorical model uses terciles. A 90% assignment probability does not put every resident in an exposure of .90. Comparing a high local intensity with no programme would require information beyond this range. Table 5 uses 92,098 people, ten strata and standard errors clustered on 98 municipalities. The measures are any job finding, cumulative hours and cumulative earnings over twelve months. Read DKK as the unit for earnings. In one extracted header the currency appeared attached to hours. The variable descriptions, means, magnitudes, table note and Figure 3 resolve this ambiguity.

Let $\alpha_a$ denote arm $a$ relative to control in the low tercile, $\delta_{aj}$ the incremental arm difference at intensity $j$, and $\gamma_j$ the control shift. Low intensity is the reference for both shifts. The same names with continuous intercepts and slopes are separate estimates. An untreated person's control shift need not be zero.

| Comparison at higher intensity $j$ | Formula | Occupational recommendations, high versus low, any job |
|---|---|---:|
| Offer versus control within the higher tercile | $\alpha_a+\delta_{aj}$ | $1.0-1.9=-0.9$ pp |
| Change for recipients of the same offer | $\gamma_j+\delta_{aj}$ | $0.6-1.9=-1.3$ pp |
| Change in the offer advantage | $\delta_{aj}$ | $-1.9$ pp |

The first two sums are often conflated. Only the third has its standard error printed directly as a single interaction. The low comparison is +1.0 pp (SE 0.7), the high-versus-low change in the relative effect is −1.9 pp (SE 1.1). For the same arm, relative hours change from +31.3 to −11.5 and relative earnings from DKK +6,428 to −1,782. These are point estimates. A null estimate for a **relative** advantage would still allow a common loss or gain.

For standardized populations, let $p_a,q_a$ be shares of everyone in each arm in low and higher exposure, with the residual receiving generic information. Holding the fitted background constant, the contrast is

$$
 \gamma_j+\sum_a q_a\delta_{aj}+\sum_a(q_a-p_a)\alpha_a .
$$

For equal arm proportions among recipients and total shares .60 and .90 this gives a change of −0.59 pp, −21.43 hours and DKK −3,283.5, respectively. The occupation mix and commuting environments in different municipalities need not match those standardizations. This calculation is not an estimate of welfare or of the number of jobs a national expansion would create. A person can receive multiple offers, an employed person can change jobs, and the same job can be filled by someone outside the sample.

## 2. What missing covariances and weights permit

For a linear contrast first combine repeated uses of each coefficient. Let $\ell_i=|w_i|s_i$ for weights $w_i$ and printed standard errors $s_i$. Positive semidefinite covariance with that diagonal is a Gram matrix. The standard error of the sum is the length of the resultant of vectors of lengths $\ell_i$. Alignment attains the upper bound. If the longest vector exceeds the sum of all others, oppose it with the others to attain the lower bound. Otherwise a closed polygon exists. Equivalently, add segments successively and let each final angle vary continuously, which fills the interval of feasible lengths. The resulting bounds are

$$
 \max(0,2\max_i \ell_i-\textstyle\sum_i\ell_i)
 \ \leq\ {\rm SE}\ \leq\ \textstyle\sum_i\ell_i.
$$

These bounds are sharp conditional on **just** the diagonal, for one comparison at a time. A single covariance matrix need not attain every endpoint. Exact cluster scores, joint tests, covariance across fitted contrasts, and plotted uncertainty may rule out some completions. In particular the authors report 90% intervals for selected comparisons in Figure 3 and joint significance tests in Table 5. We ask what a reader reusing *only* the reported coefficients and marginal errors could infer for new comparisons. This deliberately throws away information and does not supersede inference in the original study.

To allow rounding, expand every coefficient and every SE by half of the unit of its last printed digit. Use the weighted absolute sum of the coefficient radii, plus 1.96 times the weighted sum of the upper errors. This is an outer sensitivity interval with a normal multiplier. Cluster-robust sampling approximations and uncertainty in the exposure definition remain separate. For the high relative job finding effect the SE range is 0.4 to 1.8 pp at the printed values. Allowing rounding gives a total interval from −4.724 to +2.924 pp. The standardized .60 to .90 contrast spans −5.1296 to +3.9496 pp by this construction.

### A sign robust to all shares can be fragile to uncertainty

For each group let total advice shares move from zero to one, and consider arbitrary splits within each. The fitted high-tercile control shift is −0.6 hours. The fitted arm advantages there are −11.5, −0.1 and −3.1 hours. In low exposure they are +31.3, +36.2 and +14.6 hours. Consequently every weighted high group has fewer hours than every weighted low group at these estimates. The full range is −48.3 to −0.6 hours. Allowing the displayed rounding gives −48.5 to −0.55. Even the least negative high arm rounds up only to zero. But adding the marginal-error sensitivity expands the range to −146.5 to +87.996 hours. With equal arm proportions the corresponding outer range is −89.676 to +73.932. The estimate is robust to mixing and fragile to sampling assumptions. Differences in earnings and any job finding can cross zero even at the printed coefficients.

[Weight results](results/weights.csv) also restrict total shares to .90 or order the two shares. Under free mixtures and fixed totals the feasible arm shares form two simplexes. Each pair of pure arms leaves a rectangle in totals or a triangle if ordered. For equal mixtures the same rectangle or triangle applies directly. Linear contrasts attain extrema at vertices. The upper bound including rounding and uncertainty is convex in weights, and the lower bound is concave. Their respective extrema also occur at vertices by Jensen's inequality. [The calculation](weights.py) uses rational arithmetic, checks all 96 common points with the first implementation, and challenges every vertex result with a lattice with one-fifth steps in each total. Columns ending in _at give a witness. Each side of the arrow lists the recommendation, vacancy and combined shares, in that order, separated by colons. A slash within a number denotes a rational share. The input data and relative units are described above.

### Different reference sets

The high-versus-low recommendation interactions for hours and earnings have ratios of estimate to SE of −2.95 and −3.01. Using a two-sided Student reference with 97 degrees of freedom, approximate p-values multiplied by nine are .0357 and .0301. Multiplying by eighteen gives .0713 and .0602. Rounding does not change these decisions at five percent. A normal reference gives .0473 for earnings even after multiplying by eighteen. The families are three outcomes by three active arms, or both nonreference terciles on those nine endpoints. They were chosen for exposition after the underlying evidence was known. The degree of freedom is also a sensitivity choice. The construction is not the authors' prespecified test or a substitute for randomization inference. The separate continuous lines cross zero at exposures .750 for any job, .717 for hours and .719 for earnings in the recommendation arm. Their central estimates must not be interpreted as precise congestion thresholds.

## 3. Sweden and the meaning of a month

Thomas Le Barbanchon, Lena Hensvik and Roland Rathelot, [July 2023 preliminary paper](https://www.oecd.org/content/dam/oecd/en/events/2025/11/5th-iza-oecd-workshop/How-can-AI-improve-search-and-matching.pdf), §4, §5.1 p. 19, Table 4 p. 46. See also [SSRN 4604814](https://ssrn.com/abstract=4604814) for version identification and the [2026 abstract](https://jobsearchstudies.ilr.cornell.edu/papers/4dec4257-dd5d-4585-9bde-dbf989dd3955/). The draft acknowledges ERC grant 758190, the Swedish public employment service and IFAU, and gives AEARCTR-0003616. Access to assignment code, registers and separate declarations was not verified. The later abstract reports 0.4 percent higher market employment and 0.8 percent higher employment among treated unemployed job seekers. Those relative estimates have different denominators from the earlier column. They are not added to it or treated as an independent experiment.

Registered active users number 245,209 in Table 4. Users were assigned with probability one half. The experiment also randomized vacancies and later added a market-level layer. The sample is defined partly by post-assignment activity. The draft mentions an activity check in Appendix Table T2. A user-day click measure cannot by itself establish the probability of ever being active. Equal activity rates by assignment alone would not prove that the same people would have been active either way. Job-level reallocation, effects on active users and the response of an entire market require different contrasts.

For column 1 the raw, controlled and double-debiased coefficients in percentage points are +0.389, +0.378 and +0.313. Approximate 1.96 intervals from the reported errors are [0.003, 0.775], [0.029, 0.727] and [−0.034, 0.660]. These are alternative analyses of the same users. The control mean is .606 in the table. The text says 60.5%. We retain the tabular value. The meaning of the column matters more:

* Section 5.1 describes column 1 as receipt of any earnings during the window and column 3 as the fraction of months with earnings.
* The table note describes column 1 as the fraction of months with earnings and column 3 as the fraction of months continuously employed in the same firm.

The third column has mean .389 in controls and an unadjusted contrast of .00265 with robust SE .00158. The labels for SE4a to SE4c in [other.csv](other.csv) follow the note and were recorded before this conflict was recognized. Treat them as conditional. Neither reading proves how many months of employment were created. The reported first-column contrast need not have the same share interpretation across versions.

### What the second moments can settle

We conducted a [post-result test](outcomes.md) using [the unadjusted reported statistics](printed.csv). Suppose a constant and a treatment indicator are the only regressors, each person has equal weight, the robust errors use HC0 or HC1 and the outcome $Y$ lies in $[0,1]$. Write $N$ for sample size, $p_g=n_g/N$ for realized group proportions and $\mu_g$ for group means. Set $a_g=\mu_g(1-\mu_g)$ and $r_g$ equal to the within-group mean of $Y(1-Y)$. Variance with divisor $n_g$ is $a_g-r_g$. For reported standard error $s$ and correction $f=1$ or $N/(N-2)$,

$$
 Z=\sum_g\frac{a_g}{p_g}-\frac{Ns^2}{f}
   =\sum_g\frac{r_g}{p_g},\qquad
 p_{\min}^2 Z\le \overline r=\sum_g p_g r_g\le p_{\max}^2 Z .
$$

These are empirical moments. The equations do not require independent responses, only the indicated formula for the *reported* error. They do not justify that formula for design-based inference with interference. We minimize the first sum over all shares by $(\sqrt{a_0}+\sqrt{a_1})^2$, and maximize it at an endpoint of a proposed share interval by convexity. First allow the control mean, effect and error to vary throughout rounding intervals independently. This gives conservative outer bounds for both variance conventions. Percentage impacts impose an additional check on the exact examples, and are omitted only from the outer inequalities. Already the lower bound for column 3 is $Z>0.335$ at every share, ruling out a binary outcome in that column under either variance convention. In column 1 zero remains possible.

If the split differs by only the odd person, $\overline r_1\le.001753$ and $\overline r_3\ge.083853$. For the first column the fraction in [.2,.8] is at most $.001753/.16$, or about 1.10%. If each outcome records a share of at most fifteen integer months, every strictly interior value contributes at least $14/225$ to its moment. The experiment covers April 2021 to March 2022 with register data through June 2022. Fifteen allows the first month to be included. Conversely no interior value contributes more than a quarter. The following outer limits use the less restrictive of HC0 and HC1, rounded outward.

| Allowed departure of assignment from half | Column 1 interior at most | Column 3 interior at least | All months in 1 and only some in 3, at least |
|---|---:|---:|---:|
| Odd person only | 2.82% | 33.54% | 30.72% |
| 1 percentage point | 3.11% | 32.21% | 29.11% |
| 2.5 percentage points | 4.21% | 30.27% | 26.07% |
| 5 percentage points | 8.18% | 27.16% | 18.99% |
| 10 percentage points | 27.26% | 21.46% | 0% |

The last column uses the unrounded within-convention bounds. It requires $Y_3\le Y_1$ for every individual with common denominators. An interior value of $Y_3$ then forces $Y_1>0$. If $Y_1$ is outside its own interior it must equal one. Thus under the table-note reading, balanced assignment and the stated timing choices, a large fraction would have earnings throughout but only partial continuous employment at the same firm. The same inequality under the text reading just counts people with some but incomplete earnings. Neither the realized assignment share nor the coding of a month of continuous employment is supplied by this calculation.

### A compatible pair of histories

[Exact synthetic counts](results/ticks.csv) take 122,604 controls and 122,605 offered users. The column 3 ticks are 0, 2, 3 or 6 out of six. Column 1 equals one precisely when the tick count is positive. In one reading the positive users earn only in the indicated months. In a second reading they earn in all six, with the indicated run at a common employer. For example, a person earning in two months and a person earning in all six across three successive two-month jobs can both give $(1,2/6)$ under their respective rules, with the latter using longest continuous run. This illustrative coding is one possibility for the note. The study's own implementation cannot be inferred. We impose neither actual six-month windows nor this run definition on the original data.

Both constructions give identical first and third column statistics. In controls they yield .60570618 and .38850010, and differences .00388560 and .00264626. The implied percentage increases .64149957 and .68114809, and both sets of robust standard errors, fit all displayed digits. The [exact check](results/moment_check.csv) works with squared errors, avoiding a rounding guess at the boundary. It tests the two columns and the specified sample summaries only, not the entire article or its covariate-adjusted regressions. A preliminary nearest-tick trial missed the balanced case by searching only the treated tick closest to the published difference. The retained [code](outcomes.py) enumerates the interval satisfying the joint rounding conditions. [Outer bounds](results/outcomes.csv) vary the share without claiming actual assignment frequencies.

**A second population check.** Table 2 p. 44 shows approximately 123,000 treated and 122,000 controls under nearest-thousand rounding. An exactly balanced split of 245,209 does not reproduce those two cells. Table 2 refers to registered unemployed people at randomization, while §4.2 allows registration at any point in a longer period and Table 4 labels active registered users. Treating the two tables as the same population is an extra hypothesis. Under it the one-percentage-point row above is conservative. The independent [review](review/) also finds feasible histories at 121,710 controls and 123,499 offers, allowing nonbinary column 1. It checks an additional inequality which requires neither a monthly grid nor nesting. With $D=|Y_1-Y_3|$, $u=E D$ and a positive lower bound $r$ on $\overline r_3-\overline r_1$, the pointwise quadratic identity gives $r\le u-E D^2$. Cauchy–Schwarz then gives $P(D>0)\ge u^2/(u-r)$. A lower bound on the absolute difference of the means exceeds $2r$ here, beyond which this expression increases. Under the balanced illustration, at least 34.88% must have different column values. This conclusion distinguishes two outcomes. It cannot decide their labels.

## 4. An early US advantage and the people outside the response file

Achyuta Adhvaryu, Sofía Calderón, Jean-François Gauthier, Parker Howell, Anant Nyshadham and Jorge Tamayo, [Directed Search with AI](https://anantnyshadham.com/papers/directed-search-with-ai.pdf), 23 November 2026, §§3.2 and 5.3, Table 4 panels A and B, Appendix Tables A.4, A.5, A.9 and A.12. This working paper acknowledges Good Business Lab support. Adhvaryu and Nyshadham disclose unpaid executive and board roles there. The following analysis uses published summaries. Individual observations and estimation files were not used.

Job seekers could see the same vacancies ranked using a preference score, an AI fit score, both, or neither. This is assignment to a display, even when a person never engaged. Employment at baseline was possible. The paper's Table 4 column 1 pools 1,723 follow-up records for adjusted regressions with participant-clustered errors. The AI-score coefficient is +6.0 pp (SE 2.8 pp). Separate assignment arm comparisons with control are +2.3 pp (4.2) for AI alone and +7.0 pp (3.9) for both. The pooled main effect, arm-specific effects and a difference between the latter are distinct tests. Approximate unadjusted-for-multiplicity 1.96 intervals are [+0.512,+11.488], [−5.932,+10.532] and [−0.644,+14.644] pp. Table 4 column 3 restricts days to the new job to records reporting one. The estimate −9.655 days has an approximate interval [−23.34,+4.03] and conditions on an outcome that treatment could change. It does not estimate completed waiting for all applicants.

### Recovering what can be checked without records

Across 1,117 enrollees, Appendix Table A.4 rounds uniquely to 196, 208, 194 and 217 people responding at least once. A total of 815 people is compatible with many distributions across the three waves. The paper reports 1,725 follow-up observations, including repeated people. Appendix Table A.9 uses this unit, A.12 gives 1,724 observations for a preference analysis, and the adjusted employment result uses 1,723. A one-observation difference is not necessarily a mistake. No step here assumes these are the same records.

Can the four reported means of employment, applications, interviews and offers per wave all come from unweighted integer data on common respondents? We impose positive counts no larger than the number enrolled in that arm, binary employment, nonnegative integer activities and nearest rounding to each printed precision. A pooled mean uses all wave records in that arm. Each wave denominator $n$ must admit integer totals between the ceiling of $n$ times a displayed lower endpoint and the floor of $n$ times its upper endpoint. If any interval is empty, reject the candidate. For surviving triples, the three intervals for each variable add to another contiguous interval of integers. It must intersect the pooled interval at the sum of the denominators. Conversely these intersections suffice for the column totals under the restrictions, because nonnegative integer totals can be allocated freely and the binary counts are within each wave's size. The calculation uses no SD or total response count as an input. The released [16 summary rows](summaries.csv) give a single solution in each arm. This conditional result independently reproduces a separate AI reconstruction. Neither common item response nor integer recording under the hypothesized conventions can be certified from the rounded means.

| Assigned display | Enrolled | Employed / observed, wave 1 | Wave 2 | Wave 3 | Observations in all waves |
|---|---:|---:|---:|---:|---:|
| Generic | 274 | 79/157 | 69/123 | 83/141 | 421 |
| Preference | 282 | 77/158 | 68/124 | 85/151 | 433 |
| AI | 271 | 77/142 | 62/112 | 90/149 | 403 |
| Both | 290 | 102/171 | 81/129 | 106/168 | 468 |

The response counts in the last column independently match A.9. Follow-up opportunities differ with enrollment timing. Only the first wave is used for the following completion exercise. Its respondent contrast is $179/313-156/315=7.665$ pp. There are 248 and 241 missing outcomes among 561 and 556 enrollees. With arbitrary missing employment the full descriptive difference ranges from $179/561-397/556$ to $427/561-156/556$, or −39.50 to +48.06 pp. With equal missing employment proportions in these two pooled groups it stays above 3.84 pp. The other group must exceed the AI-offer group among the missing by at least 8.88 pp for a continuous completion to erase the advantage. With whole people the smallest such gap is 22 of 241 versus 0 of 248, about 9.13 pp. That is a boundary example. Completions near ordinary employment rates need a larger gap. These are descriptive contrasts by randomized assignment under missingness, without a sampling interval or a market-level interpretation.

### How much differential response would it take?

The [post-result extension](missing.md) uses a different sensitivity model. In each of four arms let $y$ of $n$ observed respondents report employment, out of $b$ enrollees. Write $\lambda$ for the odds of employment among the missing divided by those odds among respondents. The completed proportion is

$$
 \pi(\lambda)=\{y+(b-n)\lambda y/(n-y+\lambda y)\}/b .
$$

Vary the multiplier independently in $[1/G,G]$. Each arm response is increasing. Hence sharp lower and upper endpoints of any linear contrast follow by assigning the two limiting multipliers according to the sign of the weight. If whole people are required, round feasible counts inward first and check nonemptiness. The endpoints use all allowable records, without imputing a single preferred value. $G$ measures odds ratios, not differences in probability. The two mechanisms give different lessons.

* **Shared selection.** If $\lambda$ is common to all four arms, either extreme of selection is allowed. Multiply each arm's linear numerator by the other three denominators and combine with the assignment weights. Divide each resulting coefficient by the corresponding coefficient of the common positive denominator. In order of increasing powers the five ratios for the main comparison are 3.850, 7.326, 8.574, 7.654 and 4.711 pp. For any nonnegative multiplier the contrast is a weighted average of these ratios, with weights proportional to the denominator terms. It stays positive even in the limit. [Coefficients](results/common_odds.csv) also give a positive lower bound under equal preference weights. These enclosures need not be sharp extrema.
* **Differential selection.** Allowing different multipliers gives a positive interval [+2.66,+12.29] pp for $G=1.25$ and a range [−1.27,+16.05] for $G=1.5$. For the original allocation the first continuous value admitting zero is about 1.414. Requiring attainable counts on each arm's integer support first permits both signs at $5467/3770$ or 1.450. If each side gives the preference factor a half weight, the analogous values are 1.406 and 1.419. The separate AI-only versus generic comparison is already sign-ambiguous by 1.25. The both-versus-generic comparison is still positive at 1.50. A single headline estimate can obscure substantial differences in sensitivity.

The [threshold check](missing.py) bisects the continuous threshold to a bracket of width below $10^{-10}$ using exact arithmetic. With whole people the allowable set changes only as an integer enters a feasible interval. For each possible interior number employed among the missing, compute its implied ratio and reciprocal and scan the sorted maxima of the two. Endpoints of zero or full employment require the limiting category. Empty integer sets have blank entries in [odds.csv](results/odds.csv). [Critical values](results/critical.csv) record both exact brackets and first discrete cases, and [support.csv](results/support.csv) lists the counts. Neither $G$ nor selection commonality is identified. No sensitivity restriction above replaces a correction for interference, controls, overlapping responses or sampling variation.

## 5. Two different meanings of a small average

**France.** Aïcha Ben Dhia and coauthors, [NBER working paper 29914](https://www.nber.org/system/files/working_papers/w29914/w29914.pdf), April 2022, Table 9 panel A columns 1, 5 and 7. The 212,277-person experiment concerns access to Bob Emploi. The administrative outcomes include any employment episode within six or eighteen months and cumulative unemployment days. Regressions absorb agency by month effects and cluster by agency. The control mean of 59.128 for the eighteen-month employment episode establishes the percentage scale. The 18-month assignment coefficient is +0.022 **percentage points**, SE 0.213, or approximately [−0.395,+0.439] pp. Cumulative unemployment days change by −0.382 (0.833), approximately [−2.015,+1.251] days. This rules against a large average gain from the offer as implemented, while leaving uptake and individual gross gains distinct. [Funding and disclosure](https://www.nber.org/papers/w29914) include Fondation La France s'engage, ANR-17-EURE-0020 and A*MIDEX, cooperation with Bayes Impact and Pôle emploi, and Vincent Pons's disclosed role as cofounder of eXplain.

A different French experiment varies placement assistance across 235 labour markets and finds transient recipient gains with evidence of displacement. See Crépon, Duflo, Gurgand, Rathelot and Zamora, [10 November 2012 draft](https://economics.mit.edu/sites/default/files/2022-08/121106%20jd%20paper.pdf), abstract and design. The assignment intensities and the young educated applicant population distinguish this comparator from the website and the Danish experiment. We use it for the mechanism and do not re-estimate it.

**Mozambique.** Sam Jones and Kunal Sen, [The Gendered Impact of Digital Jobs Platforms](https://doi.org/10.1093/wber/lhae019), 2024 online article, Table 3(a) column I and discussion in §4. Text messages encouraged graduates of technical and vocational colleges to use digital platforms. The estimate is an encouragement effect, not an effect of actual use. Its 5,325 observations form a panel with individual and time-related fixed effects and person-clustered errors. For any encouragement and paid work it is −.01 (SE .02), in fractions. The authors report [−.05,.04]. Naive arithmetic from the rounded figures gives [−.0492,.0292]. Allowing half of the last printed unit puts the outer limits at [−.064,.044]. The article's interval fits. It leaves material effects in both directions, with additional differences by gender and take-up. The project acknowledges the two platforms' partner UX, collaborating universities, UNU-WIDER, Mozambique's economy and finance ministry and programme funding by Denmark, Finland, Norway and Switzerland. A separate conflicts audit is open.

The [comparison table](results/comparators.csv) stores fractions, percentage points or days as indicated for each row. A common significance label cannot substitute for endpoints and precision. The French exercise distinguishes small average changes from sizeable ones much more tightly on its own scale. Different follow-up windows and different programmes prevent estimating a France versus Mozambique treatment interaction from these two estimates.

## 6. Reproduction

From this directory, the first command verifies inputs and recomputes all four analyses into a temporary directory. The remaining commands illustrate the component entry points, each writing to the same new location.

~~~sh
python3 -B ../replicate.py --only advice
python3 -B examine.py ../build/advice
python3 -B weights.py ../build/advice
python3 -B outcomes.py ../build/advice
python3 -B missing.py ../build/advice
~~~

The [independent audit](review/review.md) and its [source check](review/sources.md) give alternate derivations, the record-count bridges and the Swedish overlap proof. The packaged comparator is run automatically. Read the dates of the checks before inferring independence.

The 45 direct, 96 mixture, 27 continuous, 36 reference-test, four response and eleven comparator rows in the first stage use the units of [inputs.csv](inputs.csv), [response.csv](response.csv) and [other.csv](other.csv). In the interaction diagnostics the lower and upper p-values vary the rounding interval. Family columns cap the adjusted values at one. The Student reference is obtained by substituting $t=\sqrt{97}\tan\theta$ and integrating the resulting power of cosine by reduction. The other three stages store point and interval witnesses. No missing treatment is turned into a documented zero. The displays use rounded numbers. Conclusions condition on source definitions and any stated observation restrictions.
