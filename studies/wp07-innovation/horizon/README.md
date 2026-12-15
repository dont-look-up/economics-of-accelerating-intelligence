# WP07-H · Is AI speeding up its own research?

Empirical supplement to *The Economics of Accelerating Intelligence*. Research draft 0.2, 15 December 2026 UTC. This is a component of WP07. The suffix H identifies the supporting record. It is not a new publication number.

[English paper](paper.pdf) · [Manuscript source](paper.tex) · [Deutsche Zusammenfassung](DE.md) · [Evidence and search](evidence.md) · [Claim map](claims.tsv) · [Review](review/review.md) · [Responses](response.md) · [Data definitions](dictionary.md) · [Machine-readable dictionary](dictionary.tsv)

## Findings

AI-assisted work has changed a production training process. There is also evidence of a sequence of improvements to the software around a research agent. The strongest available internal assessment regards AI as an important contributor to faster progress on well-specified work. No study in the reviewed set identifies the persistent change in independently validated discoveries per unit of global research input caused by reusing those advances.

The empirical exercise asks what one public measure of capability can support. It reimplements a published estimator and tests an extrapolation on releases that did not exist at the training cutoff. A horizon is the human reference duration at which a fitted success curve reaches a specified probability. It is measured in minutes of human work. AI elapsed time, independent review, economic surplus and rates of innovation are separate quantities.

- The independent fit recovers both March 2025 doubling times to within one day. The later paper changes the population. Reinstating its twelfth system recovers the 50% estimate only under the earlier penalty. The 80% estimate remains outside tolerance.
- At 80% the historical trend misses six later releases by 1.099 doublings on average. A residual of 0.953 was already observable at the last training point. Applying the published rate from that point reduces mean absolute error to 0.265. When all 15 later releases receive equal weight, that error is 0.625. Equal weight per developer reverses the comparison with persistence.
- In a separate, exploratory comparison, five additional recorded successes with no task losing successes raise one system's 80% horizon by 15.0% and lower its 50% horizon by 3.9%. This happens with identical task weights. Figure 2 shows the crossing. The changed entries refer to replaced observations. Their provenance is unresolved.
- A two-system conversion from a public index changes materially with the evaluation protocol. No inferred conversion is applied to an internal firm index, a research elasticity or a deadline.

## Reproduce locally

Work from this directory with Python 3.10 or later, standard library only, with assertions enabled. The numerical work was tested on Python 3.14.1. No benchmark software, model or upstream analysis code is run. The default check is offline. It regenerates the second-stage outputs in a temporary directory, compares the committed files and independently reconstructs the main estimates. A separate reviewer reconstruction, checks of data definitions, document links and search counts are included. The offline test leaves the distributed files intact.

```sh
shasum -a 256 -c SHA256SUMS
python3 -B verify.py
```

The checksum list covers the released contents of this directory other than the list itself. It includes the released PDF. Temporary builds do not overwrite it. For a full reimplementation, supply the eleven exact input files in [inputs.csv](inputs.csv), using its short names. An optional downloader requests only missing files at the pinned GitHub revisions, verifies bytes before saving and never executes downloaded content. Use a private directory outside the repository.

```sh
input_dir="$(mktemp -d)"
python3 -B verify.py --inputs "$input_dir" --fetch
python3 -B verify.py --inputs "$input_dir"
```

With an existing complete cache only the last command is needed. It also verifies the independent checks of 100 archive coefficient pairs and the January record changes. The reviewer can be run separately via `python3 -B review/verify.py`, optionally adding `--inputs "$input_dir"` for the four exact JSONL files. The research run used public GitHub file access with byte reconstruction and independently verified Git blob IDs and SHA-256 hashes. The optional raw URL download route was not needed for that run. If the host is unavailable, obtain the same exact blobs via a Git client or the upstream repository. Directory names in `inputs.csv` are relative to [METR/eval-analysis-public](https://github.com/METR/eval-analysis-public). Preserve the line endings. The eleven files total 72,319,953 bytes. Do not commit these inputs. No blanket upstream redistribution licence is assumed.

For a separate working copy only, add `--write` to deliberately regenerate the aggregate CSVs in place. The frozen reviewer input fingerprints and checksums are never overwritten by that command. A change to the exact bytes may require restoring the release for that comparison. Without `--inputs` this updates only the second stage. Normal numerical comparisons allow absolute discrepancies up to 5e-9 or relative discrepancies up to 5e-10, whichever is larger. Generated chart coordinates must match byte for byte. Output CSVs use twelve significant digits. The SHA-256 manifest checks the distributed bytes independently of numerical tolerance.

To typeset the paper from a series checkout, use pdfLaTeX with TeX Live 2022 or newer, the [series preamble](../../../publications/v02/preamble.tex) and the generated `tables/drawing.tex`. The command `python3 -B verify.py --paper` adds two pdfLaTeX passes in a temporary directory and checks for overflow, unresolved references and the expected 20-page layout. In standalone staging set `WP07H_PREAMBLE_DIR` to a directory containing the same `preamble.tex`. The reference preamble SHA-256 is `5ff499d2e227245a240f3bdf8cf625b71f6f8377a371f36d1ce57414e50350b3`. For a separate PDF build in a series checkout, typeset twice for internal references.

```sh
mkdir -p build
pdflatex -halt-on-error -interaction=nonstopmode -output-directory=build paper.tex
pdflatex -halt-on-error -interaction=nonstopmode -output-directory=build paper.tex
```

## Audit route

| Stage | Record | Status |
|---|---|---|
| Main question and comparison rules | [Design](design.md) and [amendment](amendment.md) | Frozen before fitting. Earlier summaries and some release metadata known |
| Follow-up checks | [Exploration](exploration.md), [sensitivity](sensitivity.md), [later paper](revision.md), [earlier archive](vintage.md), [crossing](crossing.md) | Post-analysis. The last two include additional public provenance checks |
| Inputs and extraction | [Manifest](inputs.csv), [extract.py](extract.py), [shared.py](shared.py), [explore.py](explore.py) | First-stage likelihoods, support matching, common slopes, held-out probability losses and data revisions |
| Offline analysis | [replay.py](replay.py), [explore.py](explore.py), [shared.py](shared.py), [graphics.py](graphics.py) | Aggregate inputs in [data](data/), derived tables and chart coordinates in [tables](tables/) |
| Tests | [verify.py](verify.py), [publication checks](record.py) and [independent test](review/verify.py) | Byte checks, negative fixtures, profile likelihood checks, decimal date arithmetic and comparisons |
| Source trail | [Queries](search.tsv), [screen](screen.tsv), [source guide](evidence.md) | Targeted international search, full-text checks and explicitly limited access |

See the [original WP07 protocol](../protocol.md) for the earlier exercises in the parent study. The evidence chapter has its own separate design. The seven individual hashes document internal specification content. They do not constitute a trusted timestamp or external preregistration. Forecast scoring uses an earlier training vintage and later releases. Release selection uses a retrospective evaluator list. The analysis was conducted with AI assistance. Independent human review, an identifiable counterfactual for research activity, source-level resolution of the changed records and fresh validation of the exploratory proposals remain outstanding.
