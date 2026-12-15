# Independent WP03-L design · preliminary record

15 December 2026 UTC. Internal reconstruction before receipt of another implementation, draft or results. Initial chapter access is confined to `observations/jolts.csv`, its `INPUTS.sha256`, and the two `calendar/data/` files in that list. The input list has SHA-256 `49fb7bc9c247ae0261588c89edc7ec3d97d47f025678c3fe0c9a13c083f33eed`. I inspected headings, example records, file ranges, the gap around October 2025, cell definitions and input digests when setting the protocol. The study lead specified all primary laws, dates and variable definitions. I will separately check the two new JOLTS series at the original public FRED data pages, documenting the vintage, coverage and relevant measurement differences. No desired sign or threshold was given.

## Assignment

Use seasonally adjusted monthly data. For target t use p_t = UE_t/(UE_t+UU_t+UN_t) and x_t = JTSJOL_(t−1)/(EU_(t−1)+UU_(t−1)+NU_(t−1)). The job-openings and population measures are in thousands. JTSHIL is a second source check only. Preserve month adjacency. Exclude uncomputable pairs, never impute data or use a previous non-missing month. The December 2025 current row is observed but requires an unavailable November destination total.

Use the full paired sample and the following target-month windows inclusive. Earlier records are allowed only to construct the first lag. Fit each experiment independently.

- 2001-01 through 2007-12
- 2008-01 through 2019-12
- 2020-01 through 2021-12
- 2022-01 through 2025-09
- 2025-12 through 2026-11

For each interval minimize the maximum absolute difference in p, measured as a probability, over stable static functions from nonnegative tightness to [0,1].

1. Any nondecreasing function.
2. Nondecreasing f with nonincreasing f(x)/x at positive x.
3. Nondecreasing concave f with f(0)=0.
4. f(x)=min(a,bx), 0≤a≤1 and b≥0.

## Planned method

Use exact rational arithmetic. Derive the least function respecting all lower response bounds for a proposed error. Intersect that envelope with each upper response bound. Consider one-point order inequalities, two-direction ratio inequalities, convex mixtures with a possible residual weight on the origin, and separate minimal cap and slope. Use the upper concave hull of the raw points before the common vertical shift to obtain the two-record unanchored bound. Retain the zero anchor separately. Return a primal fit, exact radius and binding support certificate, including the distinct cap and slope witnesses where needed. Verify by rebuilding a feasible function, bounding all observed residuals, checking primal shape, opposing the hull against brute-force small examples with ties, zeros and reordering, and reporting whether a zero-error fit exists. Do not choose an empirical tolerance after inspecting any computed fit. If classes coincide, keep each result.

## Internal challenges selected before computation

1. Compute a deterministic two-sided enclosure under hypothetical ±0.5 thousand display deviations in each printed JOLTS and flow cell. Use unfavorable and favorable corners for x and p separately, keeping UE in its own denominator. Query the same lower-envelope solver with different support and test corners. The two sides are bounds on possible radii. They do not claim joint sharpness when cells repeat or accounting identities bind.
2. Refit each law after removing one at a time each distinct month in its chosen binding certificate. Record the minimum over these single deletions, with the caveat that equivalent certificates can exist. Any month outside the certificate leaves that lower bound unchanged.
3. Compare the previous-month unemployment destination total with the current unemployment origin total. Report discrepancies and, on the primary sample only, re-run the static fits with x based on the latter denominator. This is a timing sensitivity, without substituting an extra observation in December 2025.
4. Distinguish exact shape rejection, approximate fit, smooth alternatives, stock versus flow timing, survey populations and identification. The statistical exercise has no intervention, causal estimator or probability model for sampling/revision error.

Any further analysis after the first output digest must be identified separately. This local design and its checksums are an internal sequencing record.
