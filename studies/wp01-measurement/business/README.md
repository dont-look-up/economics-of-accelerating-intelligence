# WP01-B · AI use and staffing decisions

**Do business plans predict payroll growth and vacancies?** Research draft 0.2, 15 December 2026. This empirical chapter of *The Economics of Accelerating Intelligence* separates reported AI use, specific business applications, staffing attributed to AI, and industry labour-market outcomes.

[English manuscript, 42 pages](paper.pdf) · [LaTeX](paper.tex) · [Deutsche Zusammenfassung](DE.md) · [Claim map](claims.tsv) · [Evidence and data credit](evidence.md) · [Field guide](dictionary.md) · [Data inventory](dictionary.tsv) · [Design history and criticism](response.md) · [Test for 2027](forward/README.md) · [Run record](execution.md)

## Findings

In Canada, reported AI use in producing goods or services rose from 6.1% in spring 2024 to 19.2% in 2026. Sector plans beat carrying forward the previous use rate twice. For 2026, adding the previous national increase to every industry's last use rate performed better than the plans in the full sample and every single-industry omission. Plans also failed to improve the forecast of later vacancies from earlier industry conditions.

| Canada, twelve comparable industries | Earlier comparison | Later comparison |
|---|---:|---:|
| July payroll growth per ten points more planned use, log points | −0.532 | −0.178 |
| Same slope after subtracting prior payroll growth | −0.642 | +0.387 |
| July vacancy-rate change per ten plan points, percentage points | +0.265 | −0.228 |

Q3 2024 and Q3 2025 plans are paired with annual July changes ending in 2025 and 2026 respectively. The industries have equal weight. Each payroll growth slope can reverse after omitting one sector. Both vacancy signs survive every single omission. The reversal also appears in the separate August–September comparison. Earlier vacancy conditions absorb most of the later negative association.

**A retrospective test.** With information restricted to releases available by 27 November 2025, adding planned AI use to two prior vacancy rates raises the mean absolute error for the change by Q3 2026 from 0.420 to 0.613 percentage points across twelve industries. Weighting by fixed payrolls raises the corresponding error from 0.485 to 0.752. In both cases a zero-change forecast performs better still. No convex mixture of these two history forecasts helps on vacancy errors in 110 related comparisons over the same year. Allowing a perfect correction of the common shift afterwards gives one small exception. The evidence for payrolls is weaker. The researchers knew the outcomes before specifying the temporal test.

**A future test.** The [2027 issue](forward/README.md) includes use, payroll and vacancy forecasts, first-release templates, a fixed scorer and explicit rules for suppression, revision and retirement. The [issue commit](https://github.com/dont-look-up/economics-of-accelerating-intelligence/commit/6e5051e052b2dde57a1818ae2b23ab0248787f5a) preserves the prediction record separately. All three outcomes are pending.

**Other economies.** The US supplements give different answers under firm and employment weights. A Chinese HR cohort demonstrates within-firm changes but leaves the majority attribution sensitive to how sample composition is handled. In Brazil the implied share using AI in HR rises by 0.44 point even as the conditional rate among users falls. In public Indian case counts, asking only about layoffs would miss at least 52% of affirmative cases involving layoffs or hiring slowdowns and freezes. The Indian counts are unweighted. Each source has its own population, measure and precision. The industry tests concern one country with 0.57% of world employment in 2024. No cross-country employment effect, causal job loss or autonomous task share is identified.

## Reproduce the study

Use Python 3.11 or newer with assertions enabled. The default verification uses the standard library, reads the published numerical extracts and writes regenerated results in temporary storage. It requires neither a network connection nor credentials. From this directory run

```sh
shasum -a 256 -c SHA256SUMS
python3 -B verify.py
```

The [verifier](verify.py) checks the manifest, seventeen design and input records, the prospective issue and both internal reviews. It validates unique keys and the search and claim records. It rebuilds 7,190 rows across 46 analytical tables, two TeX input files and the five 2027 CSV files. It reports byte identity. In a regenerated numeric CSV it allows platform differences of 1e−8 absolute or 1e−10 relative for decimal fields. The published files and prospective scorer are checked by exact hashes. Missing or extra rows fail. [Local tests](tests.py) include exhaustive toy histories, measurement identities, an alternative projection check for common shifts, decimal normal equations for 464 future fits, and synthetic release cases covering all scoring decisions. No simulated data enter the research estimates.

Separate commands split the main work if desired. Use a fresh destination for generated files.

```sh
python3 -B tests.py
python3 -B replay.py scratch/analysis
python3 -B issue.py scratch/predictions
python3 -B review/verify.py
python3 -B review-transfer/verify.py
python3 -B forward/score.py
```

The [first internal review](review/README.md) replays 33 independently calculated tables and compares 4,842 rows and 26,594 entries in 35 chapter tables. The [second review](review-transfer/README.md) rebuilds 96 scores, 440 paired MAE comparisons and 440 mixture rows. Both were conducted by another AI agent in this research project. [The responses](response.md) distinguish source verification, independent implementations, shared data, exploratory additions and work still requiring human review.

### Optional source and manuscript checks

In the series checkout, run

```sh
python3 -B verify.py --frame ../global/data/frame.csv --paper
```

The first option verifies the pinned 2024 [WP01-G frame](../global/data/frame.csv) and its six-row extract. The second compiles the [manuscript](paper.tex) twice in temporary storage and checks for 42 pages, unresolved references and layout warnings. It uses pdfLaTeX, the [series preamble](../../../publications/v02/preamble.tex), [generated coordinates](tables/drawing.tex) and [bibliography links](tables/links.tex). For standalone use, the environment variable `BUSINESS_PREAMBLE_DIR` can point to a directory containing the same preamble, SHA-256 `5ff499d2e227245a240f3bdf8cf625b71f6f8377a371f36d1ce57414e50350b3`. The local reference environment used Python 3.14.1 and TeX Live 2022 on Darwin arm64. All calculations are deterministic. Compiled PDFs can differ by build metadata. The distributed PDF has its own digest in [SHA256SUMS](SHA256SUMS).

Most numerical inputs are selected transcriptions of public HTML tables, PDF tables or metadata. The verifier cannot reconstruct publisher survey weights, authenticate every printed value or retrieve missing archives. Use the precise source, access and version records below to inspect those inputs. The [errata](sources/errata.tsv) correct the Canadian 2026 size-plan location to Table 4 without changing the historical lock. Forty of 63 historical use cells rely on a secondary transcription without an official cell-by-cell check.

## Evidence and calculations

| Subject | Design, inputs and method |
|---|---|
| Provenance | [Selection](selection.md), [main design](design.md), [search](sources/search.tsv), [screening](sources/screen.tsv), [lookups](sources/access.tsv), [44 references](sources/references.tsv), [observation key](data/locators.tsv) |
| Direct responses | [Canada and US](incidence.py), [precision specification](stress.md), [CSLS checks](comparisons.md), [comparison calculations](comparisons.py) |
| Canadian industries | [Annual timing](timing.py), [calendar extension](months.md), [39 releases, 78 tables](monthly/locators.tsv), [monthly arithmetic](months.py), [cycle challenge](cycle.md), [cycle estimates](cycle.py) |
| Forecasts | [Historical design](transfer.md), [implementation](transfer.py), [mixtures](shrinkage.md), [objections](countercase.md), [tests of those objections](countercase.py), [future issue](forward/README.md) |
| Other economies | [Chinese panel](panels.py), [Brazilian routing](routing.md), [application reach](applications.py), [fieldwork design](brazil.md), [wave checks](fieldwork.py), [Indian case counts](india.md), [variable pages](india/locators.tsv), [routing bounds](routing.py), [world shares](geography.py) |

Adapted from Statistics Canada, Canadian Survey on Business Conditions, second and third quarters of 2024–2026, Survey of Employment, Payrolls and Hours and Job Vacancy and Wage Survey, July 2023–September 2026. This does not constitute an endorsement by Statistics Canada of this product. Additional attribution to NIC.br, CGI.br, the World Bank Group, ILOSTAT, Peking University researchers, US Census researchers and other providers travels with the [evidence and rights record](evidence.md).
