# WP01-A · Design, corrections and numerical verification

These are retrospective research calculations on accessible evidence. Dates identify research versions. A local hash checks content, without authenticating when it was written. Public results in the underlying articles, notebooks and charts were known. The separation described below is between new calculations within this project. There was no external preregistration or independent human review.

## Which decisions were made using which information?

All design records are dated 15 December 2026. The design files retain their original text, including conventions subsequently challenged. The [corresponding source record](sources/evidence.md) states the limitations of the search history.

| Record | Information before computing its outcome | Check |
|---|---|---|
| [Selection](selection.md) | Earlier measurement and horizon studies in the series, before the new candidate search | [SELECTION](SELECTION.sha256) |
| [Primary design](design.md) | Original published results, article support, headers, source joins, filter-list discrepancy and aggregate price comparators known. New trial comparisons and training decisions unknown | [DESIGN](DESIGN.sha256), [INPUTS](INPUTS.sha256) |
| [Training choices](training.csv) | Wording and timings from training texts under the primary design | [TRAIN_CODE](TRAIN_CODE.sha256), [TRAIN](TRAIN.sha256) |
| [Additional tests](validation.md) | Training choices known. New held-out outcomes unused. Volume, label, oracle, number and mixture extensions are exploratory | [VALIDATION](VALIDATION.sha256) |
| [Original reconstruction](first/FIRST.sha256) | All primary tables and extracts fixed before comparison to the second calculation | [Original reduced record](first/REDUCED.sha256) |
| [Revised reconstruction](CORRECTED.sha256) | Original comparison uncovered an incorrect clock filter. All affected records retained | [Current reduced record](REDUCED.sha256) |
| [QE4PE](validation/design.md) | Primary results and published QE4PE summaries known. Grouping, repeated-review bounds and severity tests fixed before calculating them | [Design](validation/DESIGN.sha256), [first calculation](validation/FIRST.sha256) |
| [Japanese cases](manuals/design.md) | Prior comparisons and vendor counts known. Allocation, timing and sensitivity calculations new | [Design](manuals/DESIGN.sha256), [first calculation](manuals/FIRST.sha256) |
| [GDPval](retry/design.md) and [shared means](retry/joint.md) | Earlier chapter results, original published ratios, repair critique and analytic formulas known. No numerical reconstruction or dependence comparisons yet | [Design](retry/DESIGN.sha256), [joint](retry/JOINT.sha256), [first calculation](retry/FIRST.sha256) |
| [One-step prices](prices/check.md) | Original service ceiling and additional published prices known, before testing the gaps from the chart | [Plan](prices/PLAN.sha256), [first calculation](prices/FIRST.sha256) |

Reading an archive for structure and verification is distinct from calculating outcomes. [train.py](train.py) chooses the primary threshold on training records. Later [extract.py](extract.py) can see the full archive for aggregate evaluation. The original training output must agree with refitting from those cells. Nothing here prevents familiarity with these public tasks outside this particular exercise.

## Discrepancies and remedies

1. **Which English items to keep.** The printed filter and notebook differ by item 132. Both remain in the calculations. The common time-based screen also yields the notebook list. This can select on treatment outcomes. The uncensored results and individually capped clocks stay in the paper.
2. **Alternative clock.** [First extraction](first/extract.py) applied the truth value of a nonempty timing dictionary to all rows. It retained all 430 sentences' editing-clock seconds while counting 413. [Corrected extraction](extract.py) applies the B indicator before summing this clock. HT milliseconds change from 363,570,886 to 337,813,651, PE1 from 249,017,595 to 211,312,142. The PE1 and PE2 savings on this clock become 37.4471% and 22.1285%. All differences in the 78 changed excerpt cells concern the three timer columns. Every changed table row is a timer sensitivity, namely 20 in baskets, 100 in budget, 60 in tariff and 12 in timing. The event-clock findings, independent training choice and all test-selection results are unchanged. [first/](first/) stores the original affected files. Unchanged paths in its two hashes resolve at chapter level.
3. **Reference language in the second implementation.** Its first calculation reused a reference for other target languages on the same English sentence. Correcting this affected 1,344 of 6,648 rows. [Revision](review/revision.md) describes the changed rows and the independent reference check. The original and corrected results remain in the archive. The two primary wording decisions do not use FLORES as an outcome. The aggregate comparison covers 63,222 overlapping positions in 4,665 principal rows after both corrections. It checks the entire threshold sweep and the specified overlapping risk, timing and budget quantities. Uncompared fields do not acquire additional validation.
4. **Secondary evidence.** The QE4PE reconstruction keeps the contradictions in the raw margins. The [second calculation](validation/review/README.md) initially stopped when the mark-total equality failed. The failed assertion and diagnostic version are both preserved. The [commercial check](manuals/review/README.md) conditions on the reported observations and the cross-page linkage. Separate checks of the paper and vendor pages cannot assess the underlying private assignments.
5. **Price and retry extensions.** The stronger price comparator and GDPval tests were added after the primary conclusions. Internal tests cover all 210 price rows, eight shared rounding witnesses and the one- and two-attempt identities. These late additions had no second blinded implementation. No time or price inputs from those benchmarks were substituted for the trial observations.

The initial development of the extract and summaries included ordinary checks on field positions, filtering and complete-excerpt counts. The first numerical manifests refer to the completed comparisons. Their contents show the original timer error. Corrections do not revise the prior design.

## Replay map

Run [verify.py](verify.py) from this directory using `python3 -B verify.py`. Results are written under a temporary folder and compared with every saved result filename and row. Python's standard library suffices. Use a POSIX system with symlink support for optional raw review. The source URL list is a convenience derived from the pinned input manifest. Network availability and upstream permissions are separate requirements for downloading.

| Stage | Published units | Validation |
|---|---|---|
| Locator and identity | 11 files in [archives.csv](data/archives.csv), 10,498,253 bytes | Optional raw check of length, SHA-256, Git blob SHA-1, line, source and assignment consistency |
| Reduction | 14 numerical files, 8,461 rows | Optional raw regeneration of both the original and corrected filters, separate training check |
| Main results | 23 numerical files, 7,195 rows | Offline replay from the aggregates in [reduced/](reduced/) or from regenerated aggregates |
| Additional exercises | 1,565 QE4PE rows, 30 commercial rows, 16 GDPval rows, 210 one-step price comparisons | Direct reproduction of 11 CSVs from local tables, price identity with the main budgets, exact substitution into all published ratio intervals |
| Graphics | Five TikZ sources | [graphics.py](graphics.py) regenerates them from previously checked numerical fields |
| Internal reviews | 63,222 overlapping positions, 18,115 QE4PE fields, 24 Japanese joint ranges with 48 endpoint constructions | [Task](review/README.md), [QE4PE](validation/review/README.md), [manuals](manuals/review/README.md). The task raw option regenerates both versions of that review |
| Traceability | 15 claim rows, source-list relations and hashes | [Claim map](claims.tsv), [source notes](sources/evidence.md), [complete publication manifest](SHA256SUMS) |

All archived bytes must match their hashes. Regenerated principal CSVs are compared by byte first. With platform-dependent decimal differences, row count, column order, categories, integer counts and missing values must agree. Decimal entries allow absolute error 1e−8 or relative error 1e−10. The second implementations have their own reconciliation tests and scales. The [field guide](dictionary.md) explains these conventions. The master checker includes synthetic boundary cases on normalization, exact/trigram ties, numeral handling, fractional mass, empty bypass, feasible risk sets and the 59-order calculation. It also verifies which rows changed under the clock correction. These checks improve auditability. They cannot rule out shared misunderstandings, source mistakes or dependence beyond the reported margins.

A raw replay reconstructs the first main analysis by loading the original filter in a separate temporary directory. The common `measure.py` and `policy.py` match their first hashes. The second computation splits its original thresholds table into two files to preserve individual file-size limits and rejoins their bytes before checking the old hash. Use the chapter verifier to resolve both conventions. The independent review notes have been edited for publication. Scientific design, numerical and code locks are preserved.

## Release checks

A fresh series layout passed the aggregate replay on CPython 3.9.6, 3.11.14 and 3.14.1. The full 3.14.1 replay from the eleven pinned inputs regenerated all 14 corrected extracts, the 23 main CSVs, both implementations' preserved first calculations and the separate comparison tables. All five TeX illustrations and all 23 principal tables were byte-identical. A two-pass pdfLaTeX build with the shared preamble reproduced the 28-page PDF byte for byte. The local Markdown links resolved in that layout. Appending one character to a test copy of the tariff table caused verification to stop on a hash mismatch, as required. Public raw URL downloads were not part of that test. The immutable comparison starts from the eleven already acquired source files.
