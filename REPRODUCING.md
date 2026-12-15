# Reproduction guide · Draft 0.2

Use a fresh copy of the study version cited in the [chapter index](series/v02/chapters.md). The main branch also contains work in progress. A chapter, its adjacent data and its stated upstream inputs belong together. The public Git history is authoritative.

## Choose a question

Run from the repository root. The aggregate replay uses an isolated working copy with no build cache. It keeps the original research files in place, including for chapter scripts originally written to regenerate tables in their own directory.

| Task | Command |
|---|---|
| List record IDs | `make chapters` |
| Verify the index and first edition | `make prepare` |
| Run a small reference comparison | `make reference` |
| Replay the earlier series tests and current index | `make series` |
| Recompute one family | `make analysis STUDY=WP02` |
| Recompile one paper and compare its bytes | `make manuscripts STUDY=WP03-R` |
| Replay all catalogued chapters and compare manuscripts | `make reproduce` |
| Capture a detailed run in a new directory | `python3 -B series/v02/run.py --logs build/verification` |
| Check multiple specific records | `python3 -B series/v02/run.py WP01-X WP03-C-H1 WP08-B` |
| Restore the 109-file edition 0.1 | `python3 -B series/v02/legacy.py --export build/edition-0.1` |

Only IDs listed by `make chapters` are included in this release's chapter replay. The light `series` target does not run every new solver. The short reference trial recomputes a fixed historical forecast evaluation. The archived root demonstration keeps the original `test`, `smoke` and `verify` targets. The historical `paper` target builds the earlier 46-page volume. [Edition 0.1](archive/0.1/README.md) has its own manifest.

## Environment and diagnostics

* Reference machine software includes CPython 3.14.1, Node 25.2.1 for the interactive examples and SYN-G tests, Apple clang 17 with C++17, Make, a POSIX shell, shasum, diff, and TeX Live 2022 with pdfLaTeX, PGFPlots and the packages in [preamble.tex](publications/v02/preamble.tex). The Python numerical code uses the standard library. Assertions must be enabled. The central runner uses POSIX process and resource accounting.
* For analysis without manuscript compilation use `--phase analysis`. For manuscript compilation only use `--phase paper`. The default runs both. On a different TeX installation, first run the strict comparison. A subsequent `--allow-pdf-drift` records a changed PDF as a warning. It never certifies visual equivalence. A substantive test failure remains a failure. Different runtimes may also change last digits of floating outputs. Consult each protocol's numerical tolerances before interpreting drift.
* The command log reports child process times, cumulative child high-water memory as returned by the operating system and wall time per record. Peak memory is a process diagnostic. It is not additive across commands. Use a fresh path for each run. Keep machine-specific logs local. Errors stop the affected record and the runner continues with the others, returning failure at the end if any failed. A run is complete only if all selected records have a terminal status.
* A study distributed as LaTeX with a reference checksum can be rebuilt with `sh build-paper.sh` in its directory. Verify the output with `shasum -a 256 -c paper.sha256`. The aggregate command also rebuilds these records and compares the exact output digest. Run `python3 -B verify.py --solve` inside SYN-G for the additional full optimization replay. The standard replay independently checks the mathematical certificates and the generated reader.

* The catalog stores the exact study snapshot, initial design file digest and PDF checksum. Stable study paths include result tables, unit definitions, formulas, review records and corrections. Start with a chapter's README and claim map, then follow its evidence links to the specific data vintage. The design hash identifies the named file only. Subsequent dated amendments and local historical records are part of the identification argument. Source exposure before a design is disclosed in the corresponding record.

## From original releases to prepared inputs

There is no pooled world microdata file. Preparation corresponds to a source-specific operation, such as normalizing a flow by its origin sum, reconciling rounded table margins, reconstructing a historical index or scoring a model on stored sufficient statistics. The offline commands use the prepared files when original records cannot be redistributed. An online update would test a different vintage unless the checksums still match.

| Boundary | Record and additional material |
|---|---|
| Country use, weights and imputation | [Source manifest and terms](shared/data/README.md). The [country study](studies/wp01-measurement/global/README.md) documents optional extraction, separate live weights and reconciliation. |
| Time on assigned work | [Developer experiment](studies/wp01-measurement/selective/README.md). Offline commands check aggregates and witnesses. Re-estimation of the 17 tables requires the external 8,819-byte issue file. |
| Recruitment, delayed starts and worker composition | [Posting data and transformation](studies/wp02-hiring/postings/README.md). The offline replay uses stored aggregates. Platform extracts and actual starts are distinct inputs. [Canadian definitions](studies/wp02-hiring/entry/sources.md). |
| Flows, interrupted observation and selection | [Monthly manifest](studies/wp03-speed/calendar/data/manifest.csv), [survey ledger](studies/wp03-speed/calendar/historical/ledger.md) and [earlier survey](studies/wp03-speed/calendar/earlier/README.md). Do not fill missing months in the main experiment. |
| Historical growth and survey frequency | [Historical verification](studies/synthesis/history/README.md) builds from eleven prepared tables. Five original files allow an extra extraction check. Manual transcriptions have their own source locations. The [quarterly comparison](studies/wp03-speed/quarterly/README.md) checks the monthly US flow, manifest and primary result hashes. |
| Capability and robot inputs | The [horizon chapter](studies/wp07-innovation/horizon/README.md) gives the additional original-record command. [Robot input checks](studies/wp01-measurement/robots/README.md) distinguish the published tables from archive-dependent tests. |
| Business plan evidence | [WP01-B](studies/wp01-measurement/business/README.md) includes a frozen geographic input and replay from published tables. The 2027 test is prospective. |
| Entry and review | [WP02-A](studies/wp02-hiring/asia/README.md) checks official tables, revisions and independent comparisons. [WP01-A](studies/wp01-measurement/autonomy/README.md) specifies the translation inputs and separate source checks. |
| International production | [WP05-I](studies/wp05-trade/input-output/README.md) regenerates the trade model from reduced inputs. Original OECD files require the separate source check. |
| German reading edition | From [the report directory](publications/v02/einblicke/README.md) run `sh build.sh`. This recomputes featured comparisons from 18 checked tables. |
| National accounts and social data | Follow each chapter's dated financial statements, program rules, table coordinates and survey denominators. Recalculating a table does not refit source regressions or verify measurement on individual records. |

No private records or login material belong in a replication release. Rights in source data and quotations remain with the respective owners. Numerical agreement within this project does not constitute external peer review.
