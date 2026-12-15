# Time to submission, accepted output and paid hours

Exploratory WP01 supplement · 14 December 2026. See [the integrated paper](../paper.pdf), [German synthesis](../DE.md) and [15 December source updates](../sources.md). This note retains the earlier search and H identifiers. The added H02a and H14–H16 sources are listed in the update.

Run from this directory using Python 3 and the standard library. No simulations, network access or microdata required.

    shasum -a 256 -c DESIGN.sha256
    python3 -m unittest -v test_bridge
    python3 bridge.py | diff -u checks.json -

The design file was written after inspecting the tables and before calculation. The digest identifies its contents and is no independent timestamp. Printed inputs in inputs.json follow H01 Table 7 correctness and Table 8 seconds, column 1 only. Each array lists seconds saved, SE in seconds, correctness loss as a fraction and its SE. H02 arrays contain participants, reads, recalls and detections. H04 is Table 1, high-intensity masonry, sequential 30-minute bins. H05 uses two US quarter labels from the vintage shown. Derived output uses percentage units when marked pct, otherwise fractions, seconds, minutes, counts or ratios as labeled. The outer95 fields use a normal approximation and maximal standard error at a fixed scenario. A point estimate of break-even time is not a confidence limit. Rounding checks vary only the displayed digits for that ratio. Synthetic scenario choices are defined in design.md.

### Search and disclosure audit

The 32 dated English-language web queries in searches.csv used literal search strings and a retrieval budget of 3,200 tokens per request. Counts refer to returned result blocks including duplicates. This targeted scan prioritized trials with observable timing, review or downstream outcomes and counterexamples to universal gains. It omits unindexed studies and does not constitute a systematic review. The evidence ledger records the selected editions. Direct source follow-ups used the queries correctness, time spent, random and exclud in H01, quality in H06 and H09, selection in H07, time in H08 and Table, participants and funding in H04. The direct H11 PDF and direct Nature page for H13 failed. Indexed text and abstracts were used where specified. H05 earlier question wording is in https://fraser.stlouisfed.org/files/docs/publications/frbsl_wp/2024-027.pdf#page=23. H01 full text inspected at:
https://www.hbs.edu/ris/Publication%20Files/dell-acqua-et-al-2026-navigating-the-jagged-technological-frontier_5c589c8c-fbb5-458f-b285-c944746cd717.pdf

H01 uses the organization science article uploaded by Harvard, not the earlier working paper. H02 and H03 concern the same trial. H07 includes returning participants and H08 recruits from the developer study. H09 replaces earlier estimates in the same paper family. No independent correction audit or universal conflict check. H13 has supplier interests and lacks control-arm timing. H10 includes supplier employees. No numerical pooling. Do not equate physical assistance in H04 with generative AI.

No external review. Written, programmed and checked by a Codex agent. Re-examine joint uncertainty with microdata, workflow rework and population weights before any labor projection.
