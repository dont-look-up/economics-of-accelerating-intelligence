# WP08-B · When can relief reach workers?

**Research draft 0.2 · 15 December 2026**

[Paper](paper.pdf) · [Source](paper.tex) · [Deutsche Zusammenfassung](summary_de.md) · [Claims](claims.csv) · [Institution matrix](original/matrix.csv) · [Sources and search](evidence/sources.md) · [Review and response](review/response.md)

A job can survive while the insurance fund runs a deficit. A hiring subsidy can buy experience without a durable employment gain. A foreign tax base can finance a transition over its full duration and still leave a shortfall when households must pay their bills. The paper compares these problems through historical evidence and a separate cash-flow model.

The institutional register covers 18 instruments across 14 policy families. The mathematical result concerns a transfer agreement between the jurisdiction collecting an economic rent and an affected service exporter. Spreading conversions over translations of the same shock weakly reduces the minimum opening reserve when capacity is constant. Suspending settlement on particular calendar dates reverses the comparison in some cases. None of the numerical examples estimates the scale or timing of AI displacement.

## Offline reproduction

Run from this directory using Python 3.10+ with the standard library and assertions enabled. A TeX installation with pdfLaTeX, PGFPlots and the series [preamble](../../../publications/v02/preamble.tex) builds the paper.

```sh
python3 -B replicate.py
sh build-paper.sh
```

The replay verifies the full distributed [manifest](SHA256SUMS), four design seals and predecessor files. It works in a temporary source-only copy, regenerates the three earlier outputs, runs the earlier ten tests, regenerates four chapter outputs, runs seven boundary tests and independently checks every settlement path and agreement. All seven regenerated files must match byte for byte. No network or proprietary data are required. The two-pass manuscript command writes `build/paper.pdf`. For an isolated build use `sh build-paper.sh PATH_TO_PUBLICATIONS_V02`. Tested with CPython 3.14.1 and TeX Live 2022, preamble SHA-256 `5ff499d2e227245a240f3bdf8cf625b71f6f8377a371f36d1ce57414e50350b3`. The chapter manifest excludes its own bytes, the shared preamble and local build products.

## Provenance

The original [design](original/design.md) and [amendment](original/amendment.md) predate this revision. The [archived study](original/README.md) documents the previous analysis, inputs and timing. Its narrative and appendix files remain byte-identical. The old PDF is omitted. [MANIFEST.original](original/MANIFEST.original) preserves the prior manifest including the old PDF digest. The [active archive manifest](original/SHA256SUMS) differs only by dropping that entry. Its integrity is checked by comparison with the previous manifest. Historic PDF links in the predecessor README therefore refer to an edition outside this source package. The present manuscript is the chapter-root `paper.tex`.

The [settlement design](extension.md) and [funding supplement](funding.md) were recorded after the original estimates and static comparison were known, before the new calculations. Their timestamps and hashes provide local provenance only. The public response distinguishes internal AI checks from human review.

## File map and units

| Files | Content |
| --- | --- |
| [Inputs](original/inputs.json), [supplement](original/followup.json), [checks](original/checks.json) | Published facts and artificial inputs. See the [original dictionary](original/README.md) for units, sample definitions and rounding. |
| [Matrix](original/matrix.csv), [original evidence](original/evidence.csv), [follow-up ledger](evidence/sources.md) | Eligibility, exclusions, funding, time to implement, administrative conditions, possible harm, empirical tests, external effects and source access. |
| [Monthly engine](settlement.py), [paths](results/paths.csv) | 1,296 contracts at full sharing. `months` is H. `collection` is a fraction of 20, `prior` a domestic commitment per unit of adoption, `delay` the transfer lag and `duration` the months of relief per cohort. `outage=1` suspends settlements in months 13–24. `cap` is net monthly delivery or `free`. `net` is A. `opening` is K(1), including `permanent`. `temporary` is the recoverable part. Dates start at month one, with zero allowed for the initial maximum. |
| [Comparisons](results/comparisons.csv) | 648 pairs of 12 and 60 months linked by case number. `fast_minus_slow` is the exact difference in minimum opening cash, preserving all other terms. |
| [Agreements](results/agreements.csv) | 5,184 tests. `stock` is opening local cash. `spend_share` and `revolving_share` are minimum fractions of uncommitted receipts for consuming or restoring it. A blank share means infeasibility. `dates` means a cut with zero resources already fails. `share` requires a share above one. `stock_only` allows a permanent draw only. `both` permits repayment. `cut` and `deadline` witness the spending restriction. Zeroes indicate no positive share is needed for spending. The repayment floor is L/A. |
| [Timing figure](figures/timing.csv), [static figure](original/frontier.tex) | Figure 1 follows cumulative obligations less receipts under selected capacities. Additional columns record a calendar interruption. A negative difference is accumulated surplus. Appendix C comes from the static full-sharing illustration. |
| [Separate arithmetic](review/verify.py), [tests](test_settlement.py) | The checker uses integer time and money units, a cumulative formula for the obligations and exhaustive deadline checks. Unit tests cover zero, delayed and interrupted receipts, expiry, repayment and invalid contracts. |

Rational numbers use numerator/denominator strings or integers. Figure paths use six decimals. Time-invariant cases repeat across start and midpoint alignment, by construction. The treatment of an owner country's levy and an exporter's opening stock belongs only to this model.

Other studies in the series consider [first-month coverage](../../wp06-fiscal/coverage/README.md), [allocation after receipt](../allocation/README.md) and [social outcomes](../social/README.md). Their estimates and normative weights do not parameterise the reserve calculations.
