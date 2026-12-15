# WP07-D · Can a fixed energy budget slow research?

**Research draft 0.2 · 15 December 2026 · Theory and synthetic experiments**

[English paper](paper.pdf) · [Manuscript source](paper.tex) · [Deutsche Zusammenfassung](DE.md) · [Claims and checks](claims.tsv) · [Sources](sources.md) · [Criticism and responses](response.md)

This chapter of WP07 asks whether successive proportional gains in validated research can arrive sooner than a fixed review process can respond. The site has a verification energy allowance and separate delays for proposals and new equipment. A second version prices the renewal of equipment under a spending budget. The technologies and deadlines are explicit hypotheses. No laboratory, country or world economy is assigned to a regime.

- **Timing.** With superlinear proposal feedback, uncapped engineering quality $B=x^q$ at a lag and constant turnover, $q>1$ implies shrinking times to every fixed proportional gain but a finite stock at every finite date. Under fixed renewal expenditure and share cost proportional to $B^\beta$, the boundary becomes $q(1-\beta)=1$ for $q>1$ and $0\le\beta\le1$. Positive delivery lags, the expenditure rule and constant quality units matter.
- **Finite records.** In the hard model with all other primitives known, the smallest ceiling matching an uncapped terminal equipment record is $x_\infty(T-L)^q$. The output-only threshold can be lower. Close to that boundary, the loss in installed efficiency is quadratic in the shortfall. The stock loss can be cubic, quartic at a transverse contact, or initially zero.
- **Equal work.** Four reviews of fixed duration are compared at the same final stock in six illustrative projects. Even the same number of missed deadlines can precede eventual clearance in one project and indefinite backlog growth in another. These are conditional bookkeeping results under a specific rule.

The paper identifies no real-world exposure, parameter or policy effect. Sections 1–2 and the [evidence register](sources.md) distinguish the closest prior contributions and related laboratory observations. Section 11 explains the limits of the site interpretation, including ownership, budget authority and cross-border transfers. [The original WP07 protocol](../protocol.md) concerns earlier numerical experiments in the parent directory. All WP07-D inputs and changes are documented independently below.

## Replay

Use standard-library Python 3.10 or newer, in ordinary mode without optimization. The authoring environment used Python 3.14.1 on macOS. Run these commands from the directory containing this file. The calculations require no network, credentials, external datasets or random numbers.

```sh
python3 -B verify.py
```

The read-only command checks 20 prior file and design digests, invokes both original scripts, reruns the internal referee's code with the explicit study path, compares it to the preserved report, executes 14 additional test groups, and verifies the integrated CSVs, machine-readable dictionary and generated LaTeX table rows. It includes the six test groups in the original solver through the first subprocess. Any nonzero exit is a failure. The referee can also be run alone with `python3 -B review/cross.py .`. The explicit final dot matters because the original default refers to the prior working layout.

To regenerate only the integrated outputs, run `python3 -B verify.py --write`. It writes the extension CSVs, dictionary and table rows after all tests pass. The five original CSVs are intentionally preserved. To reproduce their bytes separately use `python3 -B vintage.py --write` followed by `python3 -B figure.py --write` in a disposable copy. The historical SHA-256 checks will flag any differences from the archived material. Machine-level math library variation can change insignificant trailing digits. The scripts compare ordinary simulation results with limited floating-point tolerance, preserve exact high-precision local outputs and compare all rendered table rows exactly.

### Build the PDF

Use pdfLaTeX with the [shared series preamble](../../../publications/v02/preamble.tex), TeX Live 2022 or newer with newpx, Source Sans Pro, PGFPlots and the packages listed there. The standard-library restriction applies to numerical replay. The manuscript depends on the generated `tables/*.tex` rows and figure CSVs. Run twice to resolve the outline.

```sh
mkdir -p build
pdflatex -halt-on-error -interaction=nonstopmode -output-directory=build paper.tex
pdflatex -halt-on-error -interaction=nonstopmode -output-directory=build paper.tex
```

The output is `build/paper.pdf`. The tracked [PDF](paper.pdf) is the chapter reading copy. For an isolated build outside the repository, place an identical copy of the shared preamble beside the manuscript. The repository-relative preamble takes precedence. The layout was checked on TeX Live 2022. Font and driver versions can change the resulting byte sequence.

## Traceability

| Stage | Files and decisions |
|---|---|
| Initial work, December 14 | [Design](design.md), [initial manuscript](archive/paper.tex), [initial German summary](archive/DE.md), [initial notes](archive/README.md.txt), [first evidence register](evidence.md), [first search](search.tsv), [original hashes](archive/SHA256SUMS). The original table and model files retain their names and bytes here. |
| Internal referee | [Prediction](review/prior.md), [report](review/review.md), [independent solver](review/cross.py) and [saved results](review/checks.txt). The additional archive hashes include this material and the original notes. |
| Mathematical integration, December 15 | [Extension plan](extension.md), [fixed spending rival](finance-design.md) and [milestone comparison](timing-design.md) with local digests. Each states the sequence relative to previous outputs. These internal records have no independent timestamp. |
| Integrated response | [Response](response.md), [current evidence and search record](sources.md), [stable claim IDs](claims.tsv), [column definitions](dictionary.tsv). The integrated experiments are exploratory extensions after earlier results. All calculations use elapsed years without calendar assignments. |

One reversible transport edit protects an explicit TeX space at the end of line 80 of the archived source. A percent sign was appended after that space. The verifier removes precisely this marker in memory and checks the original byte digest. To reconstruct the original exactly, run `python3 -B -c 'import audit,sys; sys.stdout.buffer.write(audit.historical_source())' > build/original.tex` after creating the build directory. For a retrospective build of the first draft, copy `archive/paper.tex` into a separate directory with `synthetic_figure.csv` and compile that original source there. The archive contains the original typesetting input. Its December 14 PDF was a generated file outside the original checksum list. This chapter supplies the updated PDF only. `archive/README.md.txt` retains historical commands and relative paths as written for the old layout. The active commands are those on this page. The digests in `archive/SHA256SUMS` relative to this directory use `archive/` only for the old `paper.tex` and `DE.md`. The verification command resolves those two locations.

## Inputs, rows and figures

The [dictionary](dictionary.tsv) gives one row per file and field. All CSVs beginning with `synthetic_` contain model inputs, synthetic results or diagnostics. `inf` denotes an absent ceiling or a divergent limiting horizon, depending on the column. An empty field denotes an undefined ratio, unavailable order, non-discriminating measurement or censored first passage as described in the dictionary. No scheduled crossing was censored in the supplied scenarios.

| Generator | Output groups | What to check |
|---|---|---|
| [vintage.py](vintage.py), [figure.py](figure.py) | `paths`, `asymptotes`, `equivalence`, `sensitivity`, `figure` | 24 base cases at six elapsed horizons, 16 remote-limit checks, twelve original high ceilings, eight smoothing variants and monthly samples in Figure 2. Average log stock per elapsed year and trailing one-year log change have separate definitions. |
| [outputs.py](outputs.py) | `thresholds`, `euler`, `local_rk`, `timing`, `logplot` and [generated rows](tables/) | Delayed endpoint convention and both historical high caps, first-order cross-checks, local solver discrepancies and Figures 1 and 3. The additional rolling origins are for illustration. |
| [near.py](near.py) | `local`, `detection` | 39 analytical cases at 68-digit decimal precision, piecewise quadrature checks and 18 hypothetical error comparisons. |
| [mixture.py](mixture.py) | `mixture`, `critical` | 24 fixed-mean delivery distributions and four critical growth rates with normalized levels. |
| [finance.py](finance.py) and [audit.py](audit.py) | `finance`, `finance_checks`, `finance_bounds`, `duration` | Eight spending and failure scenarios, nine limit diagnostics, endpoint and passage enclosures and twelve extra fixed-turnover rows. |
| [milestones.py](milestones.py) | `milestones` | Six paths with three common service durations and two extra exact boundary comparisons. Dates are first passages to matched stocks. |
| [dictionary.py](dictionary.py), [verify.py](verify.py) | `dictionary.tsv` and console verification | Dictionary coverage, inherited checks, timing and trajectory invariants, source-count reconciliation, and tests for invalid domains. |

The [criticism log](response.md) records the material specification corrections, counterexamples and unresolved assumptions. AI-assisted checks are internal. Human review and credible empirical identification remain open.
