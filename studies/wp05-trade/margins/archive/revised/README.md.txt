# WP05 / T2 · When does an imported AI service displace another import?

**Exploratory draft 0.2, 14 December 2026.** This component extends the synthetic WP05 T1 account to four selected service-export exposures. The [English study](note.tex) contains the mathematical supplement, a figure generated directly from the threshold data and seven tables. See the [German brief](SUMMARY.de.md), [original design](design.md), [amendment](amendment.md), [source and rights register](sources.md), [extraction manifest](extract_manifest.csv), [queries](searches.csv) and [review response](response.md). No human peer review or external preregistration.

At an assumed 10% export price cut, demand elasticity 1.5 and new wholly foreign charge equal to 5% of old unit revenue, the four break-even replacement fractions run from 25.26% to 36.46%. The denominator is the new foreign charge. A 20% collapse in orders everywhere defeats even full replacement. A contraction confined to the United States permits both signs. Jointly, the Israeli service cells cannot both direct all their output to the United States. At full replacement the feasible change for the two industries combined is −3.016 to +1.442 per 100 national gross exports under a common input mix within each sector. Allowing buyer-specific content lowers the first endpoint to −3.197. These are conditional calculations with deliberately selected shocks.

## Evidence boundary

- The live OECD PDFs show November 2026 estimates for 2024. The estimates are treated as provisional. The documented 2023–24 projection exercise concerns a different release family. No exact correspondence could be verified.
- The URLs originally cited for February 2026 now point to replacement files. Original 2022 values remain as search-index sensitivities only. Neither a within-industry revision nor a time trend can be identified. A separate same-2022 national diagnostic is possible from Annex Table 1.
- All input values are transcribed or indexed numerical facts. The exercise does not estimate AI uptake, service demand, transfer pricing, individual exposure or an income effect. The independent Israeli payroll universe is neither an ownership crosswalk nor a measure of AI effects. The Reserve Bank of India software survey uses different industries, reporting years, modes and transaction boundaries. No proportions from those tables are multiplied here.

## Reproduce offline

From this directory use Python 3.11 or later with the standard library (tested with Python 3.14.1). The manuscript uses pdfLaTeX, TeX Live 2022 and the shared series preamble in publications/v02. All calculations are deterministic and run without a seed. No original PDFs or network access are needed for arithmetic.

    python3 -B reproduce.py
    python3 -B test_model.py
    python3 -B audit.py
    shasum -a 256 -c SHA256SUMS
    sh build-paper.sh

The first command checks the eight derived tables byte for byte. To regenerate them explicitly run the following command and repeat the checks.

    python3 -B reproduce.py --write

The build script runs two passes, rejects overfull boxes and unresolved references, and creates build/note.pdf. If using a separate copy of this folder, put the series preamble.tex beside note.tex or set T2_PREAMBLE_DIR to its directory. Keep thresholds.csv in the working directory. When integrating this folder at a different depth, the same environment variable supplies the shared preamble.

The original design, inputs.csv, jobs.csv, scenario.csv and incidence.csv are byte-identical to T2. The 13 unit tests include file locks, analytical roots, edge cases, direction reversals, feasibility constraints, T1 normalization and payroll reconciliation. A second implementation in audit.py uses 48-digit Decimal arithmetic, direct growth accounting and independent vertex enumeration. Its 691 comparisons include all 40 country-scenario rows, root ranges, joint order bounds, relaxation witnesses and payroll checks. Absolute tolerance is 1e−10 within the model and 5.01e−10 for selected nine-place CSV values. The Decimal audit was written by the revising agent after viewing the results. It does not represent a blind independent replication.

## File and unit map

|Data|Interpretation|
|---|---|
|current.csv, inputs.csv|Current 2024 and search-only 2022 D and F, respectively. Each is per 100 national gross exports. Sector codes abbreviate computer and information or professional and scientific.|
|margins.csv|US gross destination share per 100 exports in 2024 and three national foreign-content levels in nominal USD millions. The suffix feb_cached denotes search-index data. Only us_exgr_2024_pct enters the destination exercise.|
|jobs.csv, salary_checks.csv|Jobs in thousands, monthly pay and employee income tax in current NIS, annual tax and pay in NIS billions. Raw Diagram 19 labels are stored without assigned units. The ownership field is employer class.|
|current_scenarios.csv, scenario.csv|24 November-based and 16 original February-based rows. k is autonomous demand, u the displaced share of the new foreign charge. Quantity is a multiplier. Domestic, old foreign and new foreign amounts are in initial national export units. embedded_foreign_pct is a sector percentage. break_k, break_u and break_r are raw equality roots, with b0 and b20 denoting 0% and 20% foreign claims. min_delta and max_delta are display sensitivities.|
|thresholds.csv|Release-labelled primary and sensitivity roots at k=1. Fractions g, u and r are on a unit scale. cap fields use u=0 and b=r_A=0.20 with no legacy receipts. legacy fields use b=0.8, r=0.5 and r_A=0. loss_best uses k=0.8, u=r_A=1 and b=0.2 with no legacy claims.|
|sector_orders.csv|US-only 20% shock with u=1. h fields are fractions of industry exports. us_break and national_us use national export units. proportional_delta assumes the national US share within each sector.|
|buyer_bounds.csv|Joint bounds by country for the selected activities. min_delta_unconstrained ignores the shared US margin. first_us and second_us are assignments in descending post-change domestic contribution per initial dollar. The blank means no second industry. Corner diagnostics re-solve the problem and do not assert full nonlinear sensitivity bounds.|
|vintages.csv|USD million changes in national foreign content. The fields ending in pct use the earlier comparison amount as denominator.|
|incidence.csv, reconciliation.csv|Job loss in thousands. Loss shares and group shares are fractions. Net pay excludes only employee income tax. Re-employment replaces 80% of lost gross pay. Reconciliation fields are NIS millions or billions as marked, including a conditional reading of Diagram 19.|

Reproducing the arithmetic supports no claim about the precision of the underlying surveys, projections or ownership data. See the rights register before reusing observations.
