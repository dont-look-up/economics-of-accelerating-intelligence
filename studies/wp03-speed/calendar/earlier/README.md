# C5 · The next job and the job at interview

Retrospective supplementary check, 15 December 2026 UTC. [Design](design.md) · [Inputs](target.csv) · [Rounding and nesting](rounding.csv) · [Results and supporting scores](answers.csv) · [All dated profiles](profiles.csv).

## Why a separate survey can do more

We did not recover the original 1998 three-year target for the [historical series](../historical/ledger.md). An official analysis of the February 1998 survey restricts job losses to **January 1995–December 1996**. Even the last included loss is fourteen months from the interview. This makes recent-loss explanations less powerful. It also exposes a distinction between finding work and being employed at the interview.

Steven Hipple, [Worker displacement in the mid-1990s](https://www.bls.gov/opub/mlr/1999/07/art2full.pdf), *Monthly Labor Review*, July 1999, especially Tables 5 (p. 20), 9 (p. 25) and the discussion of weeks without work. US Bureau of Labor Statistics, official research article. Ages 20+, prior tenure of at least three years, qualifying economic reasons. Inspected relevant article sections, definitions and table notes. The two capitalization variants of the agency URL agree on the extracted cells. This is a common source. Search log in [screen.csv](screen.csv) with repeated links grouped and some snippet headers replaced by host labels. Another query was “site:fraser.stlouisfed.org "707542" pdf worker displacement 1995-1997 "Table 1"”. [FRASER](https://fraser.stlouisfed.org/title/worker-displacement-9663/1995-1997-707542) verified the earlier release metadata only. Access on 15 December. No separate funding or competing interest statement located in the material used. [BLS guidance](https://www.bls.gov/opub/copyright-information.htm). No endorsement. Only numerical extracts, no individual observations.

## Count before interpreting

Table 9 puts 82.5% of 2,238 thousand in E. At nearest-tenth percentages and nearest-thousand counts the implied current E population is 1,844.819–1,847.882 thousand. Table 5 lists 1,804 thousand employed among those in the new-job table. This leaves a gap of at least **40.3 thousand**, even allowing rounding. We cannot tell how much is due to the reporting of weeks, the exact time cutoff, differences between employment and finding a new job or other coverage. Inferring that everyone missing from Table 5 never worked again would contradict the joint interpretation.

In the new-job table, 1,923 thousand found work, including 51 thousand now in U and 69 thousand now in N. There is a one-thousand add-up discrepancy with the 1,804 thousand in E. Intersecting the separate rounding boxes for U+N and total minus E leaves 119–120 thousand. Among the 854 thousand who report fewer than five weeks, the same procedure gives 33–34 thousand in U or N. The first interval is about 6.19–6.24% of the new-job table, the short group accounts for 44.37–44.45% of its total. All are survey margins. Missing recall and sampling uncertainty remain.

Suppose that Table 5's U and N rows are subsets of Table 9's corresponding rows in the same weighted universe, and that a return means any subsequent employment up to and including the interview. If the full population out of work is B, its members ever reemployed R and the currently employed C, then R is at least 119 thousand and B is at most 17.55% of 2,238.5 thousand. Thus **R/B is at least 30.29%**. Conversely C is at most 82.55% of 2,238.5 thousand, so R/(C+R) is at least 6.05%. At least 87.766% of all eligible people experienced employment under this definition. These conservative bounds use the nesting assumption. They are not survey confidence limits. If the tables' definitions or weighting frames prevent nesting, retain the within-table statements only.

## A harder test of calendar transport

Start in U on the date of displacement and use the monthly E/U/N conditional rows. Track employment, unemployment with and without an earlier observed job, and nonparticipation with and without one. A lag of one month changes the first assigned state and hence the number of observed transitions. A gap shorter than five weeks need not correspond to any particular number of monthly observations. Consequently we do not fit the short-spell percentage by mapping it to a single step.

| Allowed initial status | Lag | Minimum TV to Table 9, pp | Ever observed employed, % | No job now among those ever observed employed, % |
|---|---:|---:|---:|---:|
| U | 0 | 20.71 | 79.12–94.88 | 22.44–32.74 |
| E or U | 0 | 11.83 | 79.12–100 | 22.44–34.97 |
| E, U or N | 0 | 11.83 | 57.51–100 | 17.47–34.97 |
| E, U or N | 1 | 10.93 | 54.77–100 | 16.50–34.88 |

Even every initial state at lag zero admits at most 75.770% in E or U at interview. The observed share is 87.6%. The separating score (1,1,0) is attained by assigning the whole group to E in December 1996. This proves the gap without assuming independence of the 24 dates. Even the one-month convention leaves over ten points. Over longer intervals the chain loses information about the starting status. Giving workers a chance to avoid the initial U spell can make some January three-year surveys fit because of nearby dates. It need not fit earlier cohorts. The two-year selection, survey timing and labor market conditions also change. No comparison here isolates a causal effect of age or timing.

The monthly ever-employed share counts a job only at an observed date. Table 5 refers to reported employment spells. Selection into long tenure, recall, calendar sampling, seasonal adjustment, weighting and displacement definitions make a comparison of the two conditional return fractions especially hazardous. The joint status discrepancy requires only Table 9. Its calculated size is a discrepancy at published estimates under specified restrictions.

## Reproduce

Use the same dated [flows](../data/flows.csv) and [metadata](../data/manifest.csv). Python 3.11+, standard library and assertions enabled. Run both commands in this directory.

    python3 -B return_jobs.py
    python3 -B -m unittest

The tests check all 144 path records against an absorbing calculation plus unrestricted chains, repeat the support and mixture checks, and regenerate all three outputs in a temporary directory. Times and states in the witness column are separated by slashes. Percentages and percentage-point distances in answers.csv use the indicated units. Scores, their support and profiles use probabilities. Minimum and maximum ratios are valid over mixtures since strictly positive denominators induce convex weights. Bounds in rounding.csv have separate denominators given above. They need not all be attained together.
