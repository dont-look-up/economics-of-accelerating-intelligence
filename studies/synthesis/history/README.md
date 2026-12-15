# Synthesis · When adoption looks fast

**Four historical transitions and a test of what faster growth in equipment stocks tells us about workers.** Research draft 0.2, 15 December 2026 UTC. This is the historical evidence chapter of *The Economics of Accelerating Intelligence*. It has no separate working-paper number.

[English manuscript](paper.pdf) · [LaTeX](paper.tex) · [Deutsche Zusammenfassung](DE.md) · [Source record](evidence.md) · [Claim map](claims.tsv) · [Data credit](sources.md) · [Dictionary](dictionary.md) · [CSV inventory](dictionary.tsv) · [Internal review](review/README.md) · [Responses and changes](response.md)

## Findings

In every one of 100 economies with a common five-year interval, PCs grew faster than farm tractors over the first observed interval. That result cannot answer how long both devices took to spread from one to four units per thousand residents. Of 154 mapped economies, 17 have a completed PC passage and five have a completed tractor passage. **The intersection is empty.** Allowing missing earlier years also fails to establish the primary five-year advantage. The paper keeps the failed comparison visible.

- **Stocks and use.** Both devices can start in the same numerical band on the same dates in twelve economies. All twelve still show faster PC growth. In 44 of 55 economies with all three dates, the PC growth advantage narrows from 1991–96 to 1996–2001. Differences in likely users, service contracting, initial market size and equipment quality remain.
- **A repeated date must have one value.** At a hypothetical ±20% variation in every device count, at least 193 of 324 five-year PC advantages survive among 54 economies with continuous annual observations when both stocks use residents. Scaling instead by separate sector workforces gives 139. The lower counts respect common endpoints, including when separate tests give different answers. The 54 economies include all seven modern regions but none of the low-income economies.
- **Recovery by whom?** Mechanisation in agriculture, rural and industrial electrification, telephone switching, computerisation and service trade expose different mechanisms. In linked US worker records, new cohorts' employment opportunities can coexist with losses for incumbent operators. A test of a US service-offshoring coefficient sum omitted from the earlier supplement changes the interpretation of that calculation.
- **Who serves a destination?** A constructed set of Philippine accounts respects the selected published category and industry totals. Sales to the US rise, yet the associated labour assignment can fall by 9,383 or rise by 52,338 person-equivalents under different stable ratios within the five categories. These are conditional accounting results. Bangko Sentral ng Pilipinas (BSP) publishes the original survey free of charge. We selected, reformatted and transformed its data. See [the BSP source record](sources.md).
- **Use in the synthesis.** Page 25 connects device stocks to the common task-hour basket and shows the missing capacity and utilisation terms. A historical lead in equipment growth supplies no positive lower bound on the rate of autonomous work. The AI research programme would need to observe quality-adjusted tasks, changes in orders and fixed worker cohorts on both sides of a contract.

## Reproduce offline

Use Python 3.10 or newer with assertions enabled. No extra Python packages or network access are required. From this chapter's directory run

```sh
shasum -a 256 -c SHA256SUMS
python3 -B verify.py
```

Verification hashes all distributed files listed in [SHA256SUMS](SHA256SUMS), including the published PDF. It checks 14 sets of design, archival and input hashes, the search counts and dictionary, reproduces the old arithmetic, rebuilds all 52 new result CSVs and two generated TeX files in a temporary directory, compares the results, runs the test suite and then the separate reviewer reconstruction. No released files are overwritten. The numerical checks were exercised on Python 3.10.8 and 3.14.1. Published hashes refer to the original bytes, with a separate tolerance for platform-specific recomputation of decimal CSV fields of 5 × 10⁻⁸ absolute or 5 × 10⁻¹⁰ relative. TeX coordinates must match exactly.

To generate a disposable copy of the outputs or inspect one verification layer separately, use the following commands.

```sh
trial="$(mktemp -d)"
python3 -B replay.py data "$trial/tables"
python3 -B tests.py
python3 -B review/verify.py
python3 -B dictionary.py
```

The tests cover incomplete calendars, exhaustive interval selections, rational endpoint checks, reported F tails, optimisation grids and feasible Philippine allocation identities. The independent reviewer additionally reconstructs the original event comparisons, changes the algorithm for shared reporting errors and adds two alternative screens. See [review scope](review/scope.md) for the boundary between the initial blinded comparison and subsequent work.

## Reconstruct from original inputs

The optional source check uses the five precise files in [the first manifest](inputs.csv) and [the labour manifest](employment-input.csv). Preserve their filenames and original line endings. `frame.csv` in this input directory is the full pinned WP01-G source file. The identically named file under `data/` is the reduced historical-comparison frame. The command reads sources, reconstructs eleven input tables and compares them byte for byte. The same invocation passes the original materials to the reviewer's separate source check.

```sh
python3 -B verify.py --source /path/to/inputs
```

In a full series checkout an alternative command retrieves the four public Git objects into a temporary directory, copies the full project frame from WP01-G and performs the same source check. It requires HTTPS access and executes no downloaded code.

```sh
python3 -B verify.py --fetch
```

The original research accessed the public GitHub objects and verified the bytes and Git blob IDs. The local source-check path was tested. The standalone HTTP download path was not exercised. External retrieval can fail if a host changes or disappears. Preserve the original digests. The chapter does not include raw external archives or microdata. The five short numerical transcriptions under `data/` remain manual extractions with independent source locators. They are hashed but cannot be recovered automatically from the original article PDFs.

## Manuscript

The PDF uses the [series preamble](../../../publications/v02/preamble.tex), [generated graph coordinates](tables/drawing.tex), [geography rows](tables/geo.tex) and pdfLaTeX. TeX Live 2022 was used. To add a two-pass temporary build checking the expected 29 pages, missing references and layout warnings, use

```sh
python3 -B verify.py --paper
```

For standalone staging set `HISTORY_PREAMBLE_DIR` to a directory containing the exact series `preamble.tex`. Its SHA-256 is `5ff499d2e227245a240f3bdf8cf625b71f6f8377a371f36d1ce57414e50350b3`. With the expected repository layout, a direct build is also possible.

```sh
mkdir -p build
pdflatex -no-shell-escape -halt-on-error -interaction=nonstopmode -output-directory=build paper.tex
pdflatex -no-shell-escape -halt-on-error -interaction=nonstopmode -output-directory=build paper.tex
```

## Research trail

| Stage | Record and implementation | Timing and interpretation |
|---|---|---|
| Prior version | [Archived 14 December supplement](archive/history.pdf), [source](archive/body.tex), [old checks](archive/checks.json) and [fingerprints](archive.sha256) | Preserved as supplied. For the IMF table use Section 18 of the new chapter |
| Main comparison | [Design](design.md), [country mapping](geography.py), [amendment](amendment.md), [extraction](extract.py) | Comparison rules written before computing durations. The rough US claim was known. The amendment followed field and date checks |
| First passage and endpoint comparisons | [Durations](durations.py), [windows](windows.py) | Includes all four thresholds, empty cells, calendar thinning, fixed-population and alternative weights |
| Incomplete starts and user groups | [Follow-up](followup.md), [implementation](sensitivity.py), [coverage](coverage_report.py) | Exploratory after the initial results. Tests common and country-specific capacity restrictions |
| Repeated observations | [Shared-date design](joint.md), [bounds](bounds.py), [threshold note](thresholds.md), [critical values](thresholds.py) | The sharp count respects each shared report. The later critical-value analysis followed the first error grid |
| Published-number diagnostics | [Article checks](publications.md), [service protocol](services.md), [revisions](revision.md), [arithmetic](arithmetic.py), [foreign sales](services.py) | Conditional on the inspected editions, printed precision and explicit rounding rules |
| Exact adding-up | [Reconciliation design](accounting.md), [example ledger](accounting.py) | Post-result challenge. Supplies a feasible witness and an interval for a sign change |
| Independent internal check | [Reviewer report](review/README.md), [initial digest](review/BLIND.sha256), [response](response.md) | Separate calculations under common inputs and model family. Human review remains outstanding |
| Search | [Queries](search.tsv), [all result blocks](screen.tsv), [follow-ups](access.tsv) | Targeted, English-language historical review with explicit source-access limits |

Internal hashes record contents without an independent timestamp or external preregistration. No causal worker-level estimates are fitted here. The chapter uses historical observations, published research and conditional scenarios. It offers no nowcast or forecast for global employment.
