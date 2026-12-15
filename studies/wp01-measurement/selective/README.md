# WP01-S · Can forecasts guide AI access?

**Research draft 0.2 · 15 December 2026**

[Study, 21 pages](paper.pdf) · [German overview](DE.md) · [Design](design.md) · [Claim map](claims.csv) · [Internal review](review/review.md) · [Response](review.md)

When permission to use AI increases average implementation time, can a team do better by granting access only on tasks forecast to benefit? This study independently reproduces a randomized trial, bounds the incidence of substantial gains and evaluates a fixed access rule. It measures self-reported developer effort on 246 released completed issues across 16 contributors in early 2025. Source F03 in the [field evidence review](../field/) is the same experiment. Count it once in any synthesis.

The original fitted measure increases 18.84%. The fixed forecast rule trades an estimated 9.35 extra minutes against denial for 11.54 minutes saved against blanket permission under the source review convention and a four-hour budget. Conditional simultaneous inference does not establish superiority over both. In an exploratory calibration, short within-developer empirical distributions create a positive apparent lower bound on the share of winners even when all true effects are zero.

## What can be reproduced

| Route | Needs | What it checks |
|---|---|---|
| Public aggregate audit | Python 3.10+ | Archived protocol and table hashes, small exhaustive assignment and matching examples, identities, aggregate witnesses, path counts and interval nesting |
| Full empirical replication | Same plus one external 8,819-byte CSV | Original estimator, 17 tables in temporary storage, comparison with the frozen release, no modification of archived tables |
| Independent reconstruction | Python 3.10+ tested here, 3.11+ per the reviewer | Separate implementation, exact small cases, pre-comparison outputs and post-disclosure supplements |
| Paper build | Python 3.10+, TeX Live 2022 or later and the shared series preamble | Recreates generated tabular rows and vector charts from checked aggregates, typesets the paper twice and checks for overflows |

No Python packages beyond the standard library are needed. Keep assertions enabled. From this chapter directory, the following two commands require no source connection.

~~~sh
python3 -B replicate.py --audit
python3 -B review/verify.py --without-source
~~~

Both commands were tested on Python 3.10.8 as well as a newer interpreter. The separate review describes its original environment as 3.11 or newer. Neither of these offline checks produces a new microdata estimate.

### Full replication

For the first run with network access use

~~~sh
python3 -B replicate.py --fetch
python3 -B review/verify.py
~~~

The first command fetches only the data CSV, using the pinned public [METR release](https://github.com/METR/Measuring-Early-2025-AI-on-Exp-OSS-Devs/tree/7ff2d7670235f531dff77eff58355bd77392f396) and validating both SHA-256 and Git blob identity before saving. A pre-existing file is verified in place. A missing or changed input is a hard failure for the empirical run. The authors' software is never executed by our pipeline.

For a manual download, keep the original bytes of [data_complete.csv](https://raw.githubusercontent.com/METR/Measuring-Early-2025-AI-on-Exp-OSS-Devs/7ff2d7670235f531dff77eff58355bd77392f396/data_complete.csv) at `build/source/data_complete.csv`. Check that the SHA-256 is `1493fc46dc379b15d2c39273fa7a7ee98767ff0d90dea113f300d7338f165746`. No editing or spreadsheet round-trip. From that point a cached rerun is offline.

~~~sh
python3 -B verify_source.py
python3 -B replicate.py
python3 -B review/verify.py
~~~

The file was retrieved here via the GitHub connection. Direct host resolution for shell downloads was unavailable in the research environment. The cached empirical reruns and digest checks used the original GitHub bytes. A fresh HTTPS transfer depends on network and provider availability. An optional `python3 -B verify_history.py` checks the pinned README, script and four data revisions in memory through HTTPS. Its comparison logic was checked here with provider bytes supplied by the connection.

The origin invites replication. No separate redistribution license was located on the inspected revision. Use the source under its own terms. Keep the external file private to your local working copy. Do not add it, derivatives at issue level or author scripts to this archive. This chapter contains original code and aggregate results only.

### Rebuild the paper

~~~sh
sh build-paper.sh
~~~

The build reads `../../../publications/v02/preamble.tex`. When building outside the series tree, set `SELECTIVE_PREAMBLE_DIR` to the directory containing that same preamble. PDF size and font rendering depend on the TeX distribution. This command verifies the table digest list before generating typeset exhibits. It does not require the input CSV. To check the unmodified distribution on macOS or a system with Perl Digest::SHA, run `shasum -a 256 -c SHA256SUMS` from this directory before rebuilding. GNU `sha256sum -c SHA256SUMS` is equivalent.

## Provenance and interpretation

- The [initial design](design.md), [selection record](selection.md), [input manifest](source.csv) and [their hashes](DESIGN.sha256) were [posted publicly before the first outcome run](https://github.com/dont-look-up/economics-of-accelerating-intelligence/commit/bc79fd872fadcbc25dd891e44b57060bac2e5122). The headline of the source trial was already known.
- [BASELINE.sha256](BASELINE.sha256) preserves the first eleven tables. The [additional plan](supplement-plan.md) was locally locked after viewing those results and before the two exploratory computations. [SUPPLEMENT.sha256](SUPPLEMENT.sha256) includes the local timestamp and baseline hash list. There was no external timestamping of that addition.
- The [review refinement](refinement.md) uses the known number of zeros at every threshold and a common allocation of the 25 unidentified assignments. Original and tighter projections remain available. The [independent first pass](review/FIRST.sha256) and [review](review/review.md) document what was known at each stage.
- [Sources and screening](sources.md), [query log](searches.csv), [normalized search returns](hits.csv), [historical revisions](history.csv), [data dictionary](dictionary.csv) and [claims](claims.csv) trace the evidence. A URL search hit is not necessarily a study or a verified source.
- [TABLES.sha256](TABLES.sha256) covers all 17 aggregate tables including two arithmetic certificates. Output precision is ten decimal places. Counts and rank decisions are exact. Cross-platform numerical discrepancies above absolute `1e-8` halt replication. The display tolerance for reproducing the original authors' rounded results is `0.0005`.

## Code map

| Entry point | Role |
|---|---|
| [verify_source.py](verify_source.py), [verify_history.py](verify_history.py) | Input integrity, controlled retrieval, optional historical comparison |
| [trial.py](trial.py), [analysis.py](analysis.py) | Issue checks, independent orthogonalized regression and predeclared outputs |
| [pairing.py](pairing.py), [bridge.py](bridge.py) | Exact fractional matching and finite-population confidence projections |
| [supplement.py](supplement.py) | One-sided rank inversion and within-cell zero-effect calibration |
| [refinement.py](refinement.py), [witnesses.py](witnesses.py) | After-review information and algebraic checks of the primary bounds |
| [test_selective.py](test_selective.py), [replicate.py](replicate.py) | 36 tests and non-destructive rerun into a temporary directory |
| [exhibits.py](exhibits.py), [paper.tex](paper.tex) | Tables, charts and manuscript source |

Use the orchestrating commands above for routine replication. Direct development entry points such as `analysis.py` regenerate aggregate CSV files in place and are unnecessary for verification. The [separate verifier](review/verify.py) shares no analytical imports with the main implementation. Its comparison is an internal AI-assisted check. Human review remains pending.
