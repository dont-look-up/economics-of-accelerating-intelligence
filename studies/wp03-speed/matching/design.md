# WP03-L · Hiring capacity, rival applicants and the pace of change

15 December 2026 UTC. Internal protocol before solving this dynamic experiment. The fixed-cohort calculations in T1, the calendar study, independent generalizations of T1, the published training model, the literature search and the first static tests in [observations](observations/design.md) are already known. A second implementation has the core equations and the eleven reference specifications. The analysis and review sides have already considered the algebra. Every numerical parameter below is synthetic. The proxy comparison supplies no structural calibration. No test of a sampled treatment effect is planned.

## Distinct questions and units

Would placing the same displaced mass into one search market over a year instead of five years increase the total extra time spent seeking work there? Count the targeted workers' spells, later losses of their new jobs and the waiting of everyone else. Compare the peak and the bill over a common calendar horizon with the completed undiscounted total. Then let the same task opportunity change incumbent and entry-level demand. In this second experiment even equal reductions in staffing do not ensure equal flows of laid-off workers or search.

The clock is continuous in months. One unit denotes the original mass of employed workers in the exposed activity. New applicants and continuing ordinary workers are measured in that unit. A person-month per unit can therefore exceed one. The ordinary pool is open, initially in a steady state. A new cohort flows into it each instant. Its stock b is a number of searchers. Never interpret the reported stocks as unemployment rates in a closed population. Matches take people out of search. The baseline is the identical market without the shock. Count losses relative to this baseline, including benefits to ordinary workers if recruiting expands.

## Fixed first arrivals

Let A rise linearly from zero to one over T months with rate v. First arrivals d=Dv. The subpopulation already reemployed is y. It supplies repeat searchers at rate R=r v y only while the rollout continues. Searchers f begin with ordinary skills. A spell changes their search weight at Poisson rate z, putting them in stock a. A new job restores the original skill state before any repeat entry. Employer screening alone could generate the same weight change. Distinguish a duration-dependent offer rate from documented loss of human capital.

    X = f+a
    S = b+w(f+k a)
    M = 2h S V/(S+V)
    m = M/S
    db/dt = hB−m b
    df/dt = d+R−(w m+z) f
    da/dt = z f−k w m a
    dy/dt = w m (f+k a)−R
    Vstar = B+beta(S−B)+rho X²/(B+X)+eta v/h
    tau dV/dt = Vstar−V

At tau=0 use V=Vstar at every instant. Start b=V=B, f=a=y=0. With no exposure these stocks are stationary. Require X+y equal integrated first arrivals. Vacancy services V are funded recruiting effort expressed as equivalent open slots, with rehiring and replenishment. They are distinct from a closing-day roster. The private margin beta represents the share of recruiting capacity that can track a zero-profit entry target. Demonstrate its firm incentive and its material limits. rho represents incremental creation of jobs around concentrated applicant pools. eta is additional recruiting induced by changing tasks, independent of congestion. Higher w gives the displaced group better access to matches. Test an alternative universal improvement too. The firm-side costs and worker search costs are not household welfare. Account for incremental recruiting and avoid adding vacancy expenditure to production.

A changing payoff raises or lowers the desired offer rate, which changes vacancies and feeds back into search. Anticipating aggregate growth, a collapse in the value of a new job, or applicants switching markets could undo these responses. Firms in the benchmark use contemporaneous effective applicants. Compare with a rival supply rule. Current opportunities depend on previous entry as well as the new flow. Selection on a realized job, duration or separation cannot identify an individual treatment response. Count other applicants, including those affected by competing access even if the displaced pool empties.

## Targets and expected mathematical checks

Let U=b+X−B. Measure lifetime W=integral U dt and the separate integrals of X and b−B. Resolve how first arrivals, repeat arrivals, effective weights, mismatch between capacity and search, and endogenous recruiting enter the integral. Report the residual. Separate incidence on incumbents, new entrants and continuing ordinary applicants where modeled. Report the stock remaining at 60 and 240 months, peak excess, peak X, timing, integral to date, persistence after the end and annual effective discount rates 0, 3 and 7 percent. Negative ordinary waiting relative to baseline is permissible. Test for persistent oscillation or divergence. A high ratio of current arrivals to hiring is not an instability criterion.

Verify analytical linear matching, instantaneous free entry, fixed openings and the local response to small displacements. Compare with both independent extensions of the pilot theorems. Closely examine cases with the same initial state and opposite signs. A transfer from this market to every labor market would require data on competition for the same vacancies, the movement of posting effort following unexpected inflows, transfers within firms, persistence of applicant weights and the actual subsequent occupation of matched workers.

## Named experiments

Use D=.10, B=.06, h=.25 per month, w=k=1, z=r=rho=eta=0, beta=.5 and tau=3 months. Set T to 6, 12, 24, 60, 120 or 240. Change only the indicated block relative to the reference.

| ID | Modification |
|---|---|
| reference | None |
| fixed | beta=0 and tau=0 |
| instant | beta=1 and tau=0 |
| lag | beta=1 and tau=6 |
| scale | rho=1 |
| thick | rho=4 |
| tasks | eta=.06 |
| duration | z=.12 and k=.5 |
| priority | w=1.6 |
| repeat | r=2 |
| combined | w=1.6, z=.12, k=.5, r=2, rho=1 and eta=.06 |

The reference fast-minus-slow comparison is 12 against 60 with a common midpoint. Keep common starts and common ends separate. For all lengths align in [0,240] and for the short comparison repeat in [0,60]. A date is measured from the start of the observation window. Use January 2027 as an illustrative calendar origin with checks at the end of 2030, 2035, 2040 and 2050 (48,108,168,288 months). No timetable or probability of AI development follows. A centered ramp equalizes integrated A in a common window. Shifts with full follow-up cannot affect a stationary, undiscounted model. Track the omitted tail and discounting separately.

Challenge assumptions using the following comparisons on 12 and 60. Vary B in {.03,.06,.12}, D in {.01,.1,.3}, h in {.125,.25,.375}. Vary matching curvature around the harmonic mean, including a hard minimum normalized to the same balanced flow. Compare a smoothly rising rho term with a delayed-onset gain proportional to max(X−B/2,0). Compare common access improvements with targeted search. Compare the firm adjustment law with upward-sloping vacancy costs and the booking rule that takes applicant headcounts in place of effective search. Remove each active mechanism from combined. Look for opposing signs across agents and changes under the rival laws. Map multiple crossings where they arise. A sign change by itself gives no uniqueness result.

Evaluate all corners for D in {.03,.2}, B in {.03,.12}, h in {.125,.375}, beta in {0,1}, tau in {0,6}, w in {1,1.6}, (k,z) in {(1,0),(.5,.12)}, r in {0,2}, rho in {0,2} and eta in {0,.06}. Record every failure. The corners deliberately span an identifying counterexample set. The frequency of a result in this set is no estimate of its probability. Examine paired effects of switching each block holding others fixed, and report limits of a factorial decomposition without a population distribution.

## From changes in tasks to applicants

Give the second experiment an explicit mapping. Technical potential A is the share of an eligible, fixed baseline basket. A proportion .40 of initial hours is eligible. Net hours needed per unit fall from one to Lunit=1−.30 A after checking and integration work. Paid compute and other resources cost .075 A at the initial hourly price. Pass 80% of the unit cost saving into prices. The relative price P=1−.18 A induces output P^(−epsilon) and staffing L=Lunit P^(−epsilon). This is a partial demand curve with no wages, transfers or induced demand from worker payments. Use epsilon=0,1,1.5 and as an expansion check 2.5. Derive the signs of dL/dA and the price and elasticity break-even.

For falling L consider the reduction J=−dL/dt. Natural exits to retirement use up to n=.003 people per reference worker per month. These exits would be replaced from a dedicated group outside ordinary search. Forgone starts min(n,J) and additional incumbent losses max(J−n,0) add to J. Original labor use is covered by the incumbent and replacement headcount. Count all additional losses as searchers. For forgone starts, let the share entering this search market be xi=0,.5 or 1. Keep the others visible as an unresolved outcome, with a delay or welfare cost left open. Repeat with n=0 and n=.006. Use reference, instant, duration, repeat and combined matching. Apply the same exposed search rules to both entrant types, tracking their contributions separately. Additional labor demand in the expansion check is supplied outside this queue. Show its amount and keep any resulting benefits to searchers open. Check the treatment of new roles to avoid crediting the same hires twice. There is no forced identity between an observed use rate and A. This is a transmission experiment only.

## Precision and decisions

Independent implementations will compare the eleven named cases, all six durations and undiscounted lifetime and peak statistics. Target 1e−7 per unit for lifetime in that comparison and decision changes above 1e−6. Use submonthly integration, exact alignment of all transitions and changes of regime, at least two refinements, a tail argument and flow and stock checks. Inspect a coarser monthly scheme explicitly. Refine or flag when a near-zero ranking changes. Treat a single dated value of a peak carefully if the stock is flat. Peak values must be checked between calendar observations. No random trials, standard errors or probabilities of modeled signs. Retain failed attempts and document any narrowing of the numerical claims. The separate static restrictions start with their own [design](observations/design.md) and [post-result extension](observations/extension.md).
