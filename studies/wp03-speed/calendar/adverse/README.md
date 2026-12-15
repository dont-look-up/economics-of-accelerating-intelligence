# How far would job-finding rates have to move to reverse the peak?

**WP03-C4f · Technical supplement · 15 December 2026 · Conditional identification exercise**

Every unemployment-to-employment rate and every other monthly conditional row in the US illustration can be held fixed while changing **who** among the nonemployed gets the job. Does the twelve-month release still leave more people waiting at its worst date than the five-year release does at its own worst date? A constant redistribution rule preserves that result. Calendar changes can overturn it. This appendix closes the gap between the earlier [sufficient tests](../persistence/README.md) within two specified families.

[Plan](design.md) · [Meaningful scale](margin.md) · [Exclusion after seeing the dates](calendar-note.md) · [Proof](proof.md) · [Independent computation](review/review.md) · [Sources and definitions](../persistence/sources.md)

## What the parameter measures

For each current nonemployment status in each month, let the population table determine the share employed one month ago and the share employed one month later. These two margins leave the overlap unknown. Start at conditional independence and move a fraction of the way to the largest or smallest feasible overlap. The signed fraction is the control. The budget $b$ is a bound on the absolute control in every month. A budget of 0.6 permits a move of 60 percent of the way to the chosen endpoint. It does **not** measure 60 percent of people, a change of 60 percentage points in a hiring rate, or the speed of AI adoption.

Compare 251 starts using the same control calendar for the background population and the two hypothetical schedules. Require that some start has a fast-minus-slow peak gap strictly below zero, or below minus one percentage point of the displaced cohort. The object is the infimum of budgets permitting this. It is a worst case over those starts, not a typical threshold. Reported intervals below round outwards.

|Calendar controls|Gap required|Critical budget|Start of witness|Fast peak|Slow peak|
|---|---:|---:|---|---|---|
|Separate for unemployment and nonparticipation|< 0|0.6129774–0.6129776|May 2015|April 2018|April 2020|
|Same for both|< 0|0.7831813–0.7831815|January 2005|December 2007|December 2009|
|Separate|< −1 point|0.6291517–0.6291518|May 2015|April 2018|April 2020|
|Same for both|< −1 point|0.8022742–0.8022743|January 2005|December 2007|December 2009|

The [unit-scale intervals](threshold.csv) are one part in $2^{24}$ wide. At every lower endpoint the bound is strict over all admissible calendars and starts. At the next grid point an explicit schedule crosses the required margin. This is precision about a given model. Sampling, measurement and choice of the model can move the entire result. In particular the single-control strict witness has a gap near $-9.75\times10^{-10}$ of a cohort, which would be a tie in the earlier coarse grid convention. Use the one-point rows for an economically larger perturbation. Even one point is a reporting scale, not an established welfare threshold.

## What the calendars do

In the separate case the strict witness favors workers recently employed for eleven U-origin transitions beginning with the first fast arrival. Outside that interval the U-origin rule favors people with no job on the previous observation. The N-origin decision follows a different pattern. This lets earlier slow entrants accumulate and lets many of the fast arrivals find work quickly. In the common case the benefit in U must come with a corresponding change in N. Several further switches after the last compressed arrival affect the slow peak. These are deliberately advantageous choices for a reversal. No evidence of such coordination is assumed.

The [hazard table](hazards.csv) brings this back to job-finding rates. In the separate one-point witness the monthly percentage of recent workers in U who find work next month ranges from 6.74 to 73.86. For all U together the corresponding observed range is 18.17 to 31.05. Across the 59 decisions the median reallocated mass is 46.69% of the background U/N-to-E flow. Under the common one-point witness it is 9.61%, with a maximum of 72.18%. Those shares compare employment probabilities shifted between history groups with the total monthly job-finding flow. A smaller maximum permitted parameter need not minimize the volume shifted. The construction supplies no evidence that such extreme histories are plausible.

How general is the counterexample? At each just-sufficient budget, applying that calendar on its original dates with zero deviation elsewhere crosses the requested margin in **one start out of 251**. Moving the relative decisions with each release makes 32 separate-control gaps negative at the one-point budget, and 15 common-control gaps. Only one in each set crosses the full point. [Counts](counts.csv) · [All paired peaks](transport.csv). Different applications of the same profile in event time are different calendars.

The dates of the two slow peaks suggested a [post-result exclusion](calendar-note.md). Across the 158 starts whose release period avoids all of 2008, 2009 and 2020, the one-point threshold rises to 0.6345037–0.6345039 with separate controls and 0.8212011–0.8212013 with a common control. The new starts are December 2014 and January 2010. In the latter example the slow maximum comes in November 2014, one observation before the last slow arrival. This example cautions against replacing peak stocks by terminal stocks. See [restricted results](exclusion-result.csv) and [cover](exclusion.csv).

## Reproduce

Run at this location with Python 3.11+ and assertions enabled. The reference environment used 3.14.1. The adjoining calendar data, persistence code and folders must have their original paths.

    python3 -B replicate.py

This rebuilds the seven result files from the proposed dyadic brackets, tests each bracket across its entire start set, constructs the upper examples, checks eight tests and compares all generated files. No prior CSV output here is used to generate another. The two optional searches are `python3 -B search.py` and `python3 -B calendar_check.py`. They reproduce the choice of brackets starting from trial patterns described in the [proof](proof.md). The verification does not require the search or a monotone outcome along any chosen path. No online source, random number, fee, licensed microdata or nonstandard package is needed.

The [internal reconstruction](review/review.md) uses a separate numerical representation. Both calculations condition on the same aggregate counts and the same designs. They share the assumptions about recording, memory and population composition. A joint test against observed individual histories could rule out a counterexample that is consistent with the aggregate rows. Indeed [published history comparisons](../persistence/README.md) reject some simpler transport assumptions. No human review or empirical hazard bound is claimed.
