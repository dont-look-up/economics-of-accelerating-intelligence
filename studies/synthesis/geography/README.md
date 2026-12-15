# SYN-G · Who disappears when studies are linked?

**Exploratory research draft 0.2 · 15 December 2026 UTC.** AI-assisted writing and calculations. Human review and external validation remain open.

[Paper in PDF](paper.pdf) · [LaTeX](paper.tex) · [Deutsch](DE.md) · [Local interactive comparison](scenarios.html) · [Methods](methods.md) · [Sources and rights](sources.md) · [Results and claims](claims.csv) · [Objections and responses](review.md)

A four-way geography of AI use, occupational exposure, production and unemployment-benefit records includes 47 places. Requiring recent records removes 20 of them. The change is consequential in a fixed-displacement experiment. At equal risk and the stated budget, routing support through formal work restores between 1.15 and 4.76 percentage points more lost income in the 47. In the 27, portable support restores between 2.19 and 12.00 points more. The sign comparison is conditional on additional overlapping aggregates. The original, weaker regional evidence allows both signs in each sample. Less than a point of coordinated aggregate-rate error suffices to erase one ranking when all informal totals can move.

The two receipt systems are hypothetical. A published unemployment ratio determines reporting eligibility only. The source labels do not identify newly displaced people, claim timing or an effect of AI. The chapter separately measures how a change in the geography of reporting alters a fixed international supply-chain result.

## Reproduction

Run from this directory with Python 3.9 or later, assertions enabled, standard library only. The first command checks hashes, recomputes the 47 result tables and manuscript exhibits, verifies every rational certificate, checks the offline reader, runs the analytical and failure tests and replays both internal reconstructions. No network, optimizer installation or TeX is needed.

```sh
python3 -B verify.py
python3 -B verify.py --studies ../.. --node --paper
```

The second command is an expanded check in the series repository. It also checks the ten frozen records in the other chapters, runs the optional JavaScript tests and writes [build/paper.pdf](build/paper.pdf). The PDF needs pdfLaTeX with the series packages, TeX Live 2022 or newer. The exact location of the shared preamble is [../../../publications/v02/preamble.tex](../../../publications/v02/preamble.tex). Set `SYN_G_PREAMBLE_DIR` to its containing directory if building outside the project. The Node tests use only the built-in test runner. Open `scenarios.html` locally with JavaScript enabled. The computation makes no network requests and all labels are readable without color.

For a full recomputation of the optimization paths, allow several minutes. Ordinary verification checks the mathematical answer directly, including strict impossibility at the preceding national-rate grid point. No optimizer needs to be trusted for that check.

```sh
python3 -B verify.py --solve
```

Optional raw reconstruction uses an external directory for pinned source files. The first command fetches publicly archived records if missing. The second can run entirely offline if those files already exist.

```sh
python3 -B fetch.py --folder build/source
python3 -B verify.py --raw build/source --studies ../..
```

Source availability may change. Mismatches stop the checks. [The source record](sources.md) explains the two remaining manual classification inputs, their upstream locators and an optional recheck from personal source copies. No credentials required. The local release omits copyrighted source matrices.

To recreate generated artifacts in a separate working copy with the certified inputs and certificates intact, first use the following commands. The last step compares with the original hashes. Avoid using regeneration as an integrity check on its own.

```sh
python3 -B replay.py --write
python3 -B catalog.py --write
python3 -B verify.py
```

## Evidence map

- [Prior information](prior.md), [design](design.md), [source correction](clarification.md) and [reconstruction instructions](replication.md) separate known results from the new intersections. Published hashes cover this research edition.
- The [extended design](extension.md), [membership follow-up](candidate-notes.md), [data requirement tests](pivots.md), [release test](vintage-note.md) and [aggregate tolerance test](slack-note.md) were developed after results. [Methods](methods.md) gives their exact interpretation.
- [Catalog](catalog.csv) records all 65 input and result tables with row keys, hashes and implementing scripts. [Dictionary](dictionary.csv) defines each field. [Indicators](indicators.csv) records the eleven auxiliary WDI series. [Raw](raw.json) and [earlier issue](vintage.json) pin public archive paths, byte sizes, Git blob IDs and SHA-256 digests.
- [Queries](queries.csv), [ranked hits](hits.csv), [alternative data routes](discovery.csv) and [sources](sources.md) record targeted searches. This is a focused source audit.
- [Scope limits](review/critique.md) and [certificate checks](review/dual.md) distinguish identification from calculation. See [objections and responses](review.md).

The [manifest](SHA256SUMS) covers sources, inputs, the manuscript, reader, tables, search records and proof files. The checked reference PDF is included. Temporary build files are excluded. Run `sh build-paper.sh` to typeset the manuscript in `build/paper.pdf`. The reference build with TeX Live 2022 has SHA-256 `6083b3b44fcbf76d8cf5e51350d8e769aa53f865634973ae92edffc56f68cd7c`. Underlying data have separate [terms and attribution](sources.md).
