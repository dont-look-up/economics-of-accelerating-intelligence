# WP01-F · Where do the saved hours go?

**Quality, rework and paid time in workplaces using AI**
Research draft 0.2 · 15 December 2026 UTC · A chapter of WP01, *Measuring the Pace of Automation*.

[Read the 18-page paper](paper.pdf) · [Deutsche Zusammenfassung](DE.md) · [Claim index](claims.csv) · [Sources and updates](sources.md) · [Internal critique and response](review.md)

What would have to hold for a shorter task to reduce the work needed to deliver it at an agreed quality? Even if less work is needed, how could a researcher tell whether employers cut paid hours, expanded output or moved staff to other tasks?

Three comparisons make the distinction operational.

* **A case that must be delivered.** In a randomized consulting exercise the initial saving of 6.79 minutes comes with 13.9 percentage points more wrong recommendations in one arm. With an extra five minutes of checking per submission, one repair taking more than 12.87 minutes would exhaust the expected saving if all errors are found and there is a common cost per repair. At zero added checking time the threshold is 48.84 minutes. The experiment supplies neither cost.
* **The destination of reported savings.** About 64% of Danish workers in eleven surveyed occupations who had used a chatbot for work both reported a saving and expected more time for other tasks. At the paper's time codes the respondents in that group can account for 32.38–99.91% of coded savings under seven published margins, or 36.03–99.91% using all ten. The amount actually spent on other tasks remains unobserved. These are identification regions for published margins with rounding. Interpreting them as confidence intervals would be an error.
* **Employment can adjust through hiring.** A linked Danish worker and workplace study finds small short-run differences in recorded hours. A separate central bank study finds slower employment growth in firms reporting new AI use. The calendar, treatment, organizational unit, trend model and employment outcome all differ. The paper specifies a common sample comparison that could distinguish several explanations.

The other cases cover support services including the Philippines and China, software engineering, office applications, Japanese workplace interviews, businesses in Kenya, US survey measures and European screening programs. These cases illuminate different mechanisms. Their coverage and designs preclude a pooled global effect. Companion work in WP01 studies exposure, use and physical deployment. No population weights or empirical estimates are imported from those chapters.

## Reading and auditing

| Question | Start here |
| --- | --- |
| What changed after reading the source papers? | [Review and responses](review.md) and [source register updates](sources.md) |
| How are the estimands related? | [Methods, timing, units and inference](methods.md), [variable definitions](dictionary.csv) |
| Which claim uses which inputs? | [Claim index](claims.csv), [data manifest](manifest.csv), [survey register](survey/evidence.csv), [hours register](acceptance/evidence.csv) |
| Can the Danish extrema really be attained? | [Endpoint populations](results/witness.csv), [rational certificates](results/certificates.csv), [added checks](results/extra-proofs.csv) and paper pp. 8, 17 |
| How were cases located? | Logs from [14 December, field](survey/searches.csv), [14 December, hours](acceptance/searches.csv) and [15 December, integration](searches.csv) |
| What predates these calculations? | [Original hours design](acceptance/design.md), [integrated design](design.md), [first amendment](amendment.md), [reading study](reading-design.md), [occupation check](row-check.md), [detection diagnostic](detection.md), [recall check](recall.md) |

The two 14 December contributions survive here as distinct computational modules. Their original inputs, result files, scripts, designs where present, source registers, search logs and tests are retained. Their explanatory notes are under [survey](survey/legacy.md) and [acceptance](acceptance/legacy.md). The integrated manuscript, German synthesis and dated source updates govern interpretation.

## Reproduce from this directory

Run in a writable copy. Python uses the standard library only. No microdata, network access, stochastic draws or proprietary solver are required. The tested environment used Python 3.14.1 and pdfTeX 1.40.24 from TeX Live 2022. Computational code targets Python 3.10 or later.

~~~sh
shasum -a 256 -c SHA256SUMS
python3 -B replicate.py --verify
python3 -B replicate.py
sh build-paper.sh
~~~

The first Python command checks stored solutions against rebuilt constraints, including all 74 joint endpoints. The second repeats the entire optimization and all checks. Both run the 11 inherited tests, compare both inherited JSON results to absolute tolerance 1e-10, verify the seven dated design files, regenerate 22 outputs in a temporary directory, require byte agreement and run 17 further tests. The two commands are alternatives when time is limited. Byte agreement on floating-point displays can depend on the platform. Investigate any deviation before citing a changed number.

The typesetting script runs pdfLaTeX twice on [paper.tex](paper.tex), using [the series preamble](../../../publications/v02/preamble.tex), [figures.tex](figures.tex) and the four generated plot inputs. It replaces paper.pdf. A copy outside the repository can instead supply the same preamble on TEXINPUTS. Fonts and the TeX distribution can change PDF bytes. Verify distributed hashes **before** rebuilding. The manuscript text and typeset numerical tables are maintained manually. Numerical tests apply to the underlying calculations.

## Status and scope

The chapter combines re-arithmetic of published summaries, conditional mathematical results and exploratory sensitivity exercises. It contains no re-estimation on individual records and no empirical estimate of the worldwide share of paid hours displaced. The designs are internal content locks created after seeing the sources. They have no independent timestamp. AI-assisted writing, extraction, coding and internal checking have taken place. Human review, original microdata verification and independent external replication remain open.
