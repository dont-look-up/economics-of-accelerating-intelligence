# Verification record · 15 December 2026 UTC

This record describes checks actually run. The earlier [reconstruction](independent-record.md) records findings before the inherited calculations were inspected. This is an AI-assisted replication within the same research project. We did not obtain confidential meters, trace the administrative record system back to raw billing data, correspond with investigators, or obtain independent human review.

## Publication and extraction checks

- Opened the Key Findings for six Irish centre editions, plus the companion national release, notes and the non-residential chart chapter. Cross-checked initial years, edition labels, level units and annual totals. A separate extraction using publication rows keyed by year matched the selected annual and quarterly values, with the annual centre total compared against both tables. The optional reader in [compare_sources.py](compare_sources.py) matched 564 numeric displays. Of these, 408 are 51 years times eight display comparisons for centre releases, 50 are total consumption, 10 are the broad tariff group and 96 are the narrow profile. Duplicated annual amounts in the two centre tables count twice. The tariff and profile additions come directly from the published row and chart transcription.
- The 2024 and 2025 centre pages include additional graph rows of the same length as the annual table. An early version of the optional reader stopped on ambiguous row length. It now uses the final percentage field of Table 1 to distinguish these rows and rejects residual ambiguity. The comparison is run on local pipe-separated page extracts. They are not part of the package.
- National annual totals match the centre release's total in all ten common years. Each annual-plus-quarter restriction admits at least one compatible allocation. The 2025 annual and quarterly centre displays and direct sector sum differ by a GWh each in opposite directions. This discrepancy was retained.
- Checked the Singapore 2024 year, quantity and precision against the ministerial speech, and confirmed the power boundaries in paragraph 28 independently of the year in paragraph 29. The 2024 leap day adds 24 hours. The public profile of Irish large customers is a different population. No hourly centre data were substituted.
- Date checks compared 88 calendar quarters in two zones with separately evaluated UTC differences between successive local midnights, using Python's zoneinfo. Day-count and physical-time conventions agree annually and differ by an hour in Irish Q1 and Q4. Source-specific interval assignment is unresolved.

## Reproduction results

The standalone checker runs without a network. Numeric decisions use exact rational arithmetic. The display code uses decimal arithmetic and a separate four-place float match solely against the archived text. File checksums cover frozen inputs. The first combined checker had the file counts of the two earlier manifests reversed, which it correctly rejected. The expected counts were fixed to eight and seven respectively. Neither original manifest was edited.

| Control | Result | Meaning |
|---|---:|---|
| Legacy text | 10 lines matched | Original 16,848 schedule cases and 40,500 paired cases rerun in the archived program. The three rows were also separately recomputed to four decimal places. |
| Invalid cases | 28 rejected | Dates, zone and clock, units, nonpositive durations, incompatible intervals, impossible energy and invalid mobility inputs. |
| Continuous constructions | 1,872 | Boundary, duration and limit witnesses, with additional degenerate cases in code. |
| One-hour schedules | 34,636 | 288,700 schedule-by-threshold comparisons in 2,520 grouped energy and threshold cases. Integer loads in one to five slots. Integer caps include zero and one above maximum. A half-unit cap checks indivisibility. |
| Linked rounding constraints | 631 boxes | 3,155 comparisons. Direct capped-interval feasibility checks the continuous threshold. Integer vertices test largest required means and minimum excess at integer caps. |
| Paired source and host cases | 48,654 | 3,600 grouped energy pairs and immediate and common-window direct service allocation. Includes 1,134 representable lower-end tests, 972 constant-host and 1,044 variable-host upper-end tests. |
| Two-block host allocation | 7,800 | Enumerated half-unit host budgets with block lengths one and two. A separate allocation check of the conditional minimum. |
| Same-path gains | 71,344 | Integer schedules with cap increments. Compare energy actually served before and after. Require equality for representable extremisers. |
| Forward queue | 3,511 cases | Separate slot-by-slot arrival and service recursion. 1,350 additional two-block windows compare against explicit extreme profiles compatible with integer energy intervals. |

These counts include repeated parameter settings. They are tests of arithmetic and branch logic. Continuum sharpness follows from the proofs. In particular the most adverse fractional-hour schedules cannot generally be represented on a finite time grid. The tests only require equality there when the analytic witnesses are representable.

## Outcome and layout checks

`python3 -B replicate.py --write` generated 21 result tables and 15 typesetting inputs. A separate invocation without the flag matched all 36 byte for byte, including checks, plot coordinates and every typeset row. The 576 mobility cells include repeated annual cases under two equivalent clocks. The [result counts](results/checks.csv) are part of the normal replay. Eligibility, support and units are checked before a transfer calculation.

The chapter was staged at `studies/wp07-innovation/power/` with the series preamble in `publications/v02/`. Running `sh build-paper.sh` verified the derived files and compiled two passes of pdfLaTeX. The result has 29 pages. Final diagnostics were free of overfull boxes, missing characters, unresolved references and package warnings. Representative page renders were inspected, including the diagrams, interval table, queue proof, comparison tables and source appendices. Earlier production runs exposed an unsupported copyright glyph in a heading font and two very small overfull captions. Wording was adjusted. No numerical calculation changed.

Environment used Python 3.14.1, the installed time-zone database and TeX Live 2022 with the shared preamble. No sampled paths, random seeds or network lookups enter the primary replay. A different TeX distribution can change PDF bytes. The manuscript sources, table payloads, input records and tests are the durable replication target.
