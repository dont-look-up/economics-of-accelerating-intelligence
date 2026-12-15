# WP08 · Comparative institutions

**Internal research draft, 14 December 2026.** [Paper](paper.pdf) · [LaTeX](paper.tex) · [Deutsche Zusammenfassung](DE.md) · [Decision table](matrix.csv) · [Criticism and responses](review.md)

This chapter compares retention, transition, income, ownership, tax, competition, infrastructure and international policies. A job saved, a worker-month gained, a formal earnings increase and a net fiscal benefit are different outcomes. The chapter examines the conditions under which each can support a decision. The source checks concern published results. No original regressions are estimated. No coefficients are fitted to AI exposure.

## Trace a claim

Start at [claims.csv](claims.csv). I.1–I.18 refer to the printed sections of the 22-page paper. Its last column gives a challenge to each interpretation. The `check_keys` values are top-level keys of [checks.json](checks.json). A value of `none` means there is no new calculation for that claim. [matrix.csv](matrix.csv) gives eligibility, exclusions, finance, lead-time assumptions, administrative requirements, evidence, risk, a discriminating test and external effects. The 14 brief families follow the commissioning order. Four are split into subtypes.

|Family|Rows|Comparison|
|---|---|---|
|01|H1 H2|Temporary retention and durable standard-hours changes|
|02–04|T W1 W2 J|Training, employer credit, worker wage insurance and guaranteed employment|
|05–07|U N S|Universal cash, negative income tax and basic services|
|08–10|F O R K|Public fund, household ownership, economic rents and ordinary capital returns|
|11–13|C I X|Competition, public compute and cooperation|
|14|D A|Deployment limits and frontier development pauses|

[evidence.csv](evidence.csv) contains 32 source records and 30 dependency labels. Labels identify overlapping designs or documents and do not count independent estimates. [screens.csv](screens.csv) links the individual source locations to [searches.csv](searches.csv). Use the DOI or institutional identifier in the evidence register if a version URL moves. [Design](design.md) and [post-result amendment](amendment.md) are separate. The initial design was written after source inspection. Both are internal records.

## Reproduce offline

Use Python 3.10 or newer with the standard library. The tested environment used CPython 3.14.1 and pdfTeX 1.40.24, TeX Live 2022. Commands run from the directory containing this file. Verification needs no credentials, network, stochastic seed, original study files or data access.

    python3 -B audit.py --hashes
    python3 -B -m unittest -v
    python3 -B appendix.py
    python3 -B frontier.py

To regenerate data outputs and the manuscript, leave the archived PDF intact and compile into a separate build directory. The two TeX fragments are included, so a manuscript-only build can skip Python. The TeX installation needs Latin Modern, the standard packages listed in the preamble and TikZ.

    python3 -B audit.py --write
    python3 -B appendix.py --write
    python3 -B frontier.py --write
    mkdir -p build
    pdflatex -halt-on-error -interaction=nonstopmode -output-directory=build paper.tex
    pdflatex -halt-on-error -interaction=nonstopmode -output-directory=build paper.tex

The audit recomputes the arithmetic and checks matrix coverage, IDs, claim links, result ranks and screens. Generated values are rounded to nine decimals only for serialization. Ten tests include point estimates, exact rational checks, budget counterparts, edge cases, source discrepancies and deliberate perturbations. The generated appendices and chart are compared bytewise to their input-derived text. The main narrative and summary tables are manually typeset. Verify any changed numbers against the JSON before editing the manuscript. The PDF checksum pins the archived binary. Rebuilding may change PDF metadata and fonts. The package is a deterministic secondary analysis. No production simulation, protected records, code from the original studies or causal replication is included.

## Data notes and units

[inputs.json](inputs.json) carries the original transcription with added definitions and comparison fields. [followup.json](followup.json) records the supplemental checks. Two paired SHA-256 lists pin these files to the design notes. SHA256SUMS identifies this local package. These hashes cover the transcribed inputs, not publisher-hosted documents. No raw third-party PDFs or survey microdata are redistributed. The register records selected funding disclosures, interests, access depth and rights treatment. A blank determination of interests is not evidence of independence.

|Key|Input order, units and interpretation|
|---|---|
|P01|Savings and costs are nominal Swiss francs for the case or millions for the aggregate. The four rows follow Table 9 from left to right. Computed-minus-print lists case savings, case net, total savings and total net in that order. Net is savings less cost. Days saved are positive magnitudes. Employment effects use percentage points of starting employment.|
|P04|Jordanian dinars as reported. Histogram from months one through six. One user has missing duration. Effects and standard errors are percentage points. Experience is months per assigned graduate. The example cost excludes administration.|
|P05|Evaluation sample first, overlapping broader cohort second. Monthly formal earnings are in 2013 Colombian pesos. Effect over control is the treatment coefficient divided by the control mean. No conversion to all-work income.|
|P07|Annual household hours in wage, nonfarm self-employment and agricultural self-employment according to the column headings. Total SE comes from the joint outcome regression.|
|P08|Monthly program dollars per assigned participant. Survey, UI and pooled counts may overlap. Employment effects and SEs in points. Survey hours per week include zero hours.|
|P10|APFC FY20–FY25 values in ascending years, USD millions from nominal reported dollar levels divided by one million. FY27 uses the last five listed values. Hypothetical post-shock values are normalized.|
|P11|Synthetic-control differences and permutation intervals in proportion units converted to percentage points. Results store estimate, lower bound and upper bound. These are from a dated author version.|
|Synthetic|Tax, usable share, credit growth, collection and displacement are fractions. Project monetary units are per investment and one year apart. International transfer units refer to one period. The delay comparison is in months. No forecast probabilities or cross-country purchasing power comparison.|

No seasonal adjustment, imputation of individual records, inflation conversion or purchasing-power normalization has been performed. All normal intervals apply 1.96 times a displayed SE to one contrast at a time. They exclude specification uncertainty, joint multiplicity, sampling of administrative inputs and non-normal finite-sample corrections. The published permutation and pooled intervals retain their source methods.

## Search and access boundaries

The continuation performed 71 targeted English-language queries through a general web index on 14 December 2026. Site restrictions and quoted terms appear verbatim in the query column. Five result slots were requested per query. Three queries returned fewer than five, including one with no results. Direct article opens, within-document text searches and page inspections refine those hits. They are not extra queries in this count. The index is dynamic. No independent searches of subscription databases, systematic multilingual coverage, exhaustive correction audit or formal risk-of-bias review were completed.

The log contains 345 returned positions. Of these, 40 directly inform an entry, 10 provide an alternative version, 118 are closely related records or versions passed over in favor of a more direct source, 167 were excluded at title or snippet level as outside the retained mechanism or source priority, 9 routes failed to open and one program page was inspected for context. An inaccessible route can coexist with a usable alternate route. A repeated cleaned location occurs in 71 positions. This overlap is independent of the use decision. When URLs were normalized, fragments, guest information and common tracking parameters were removed. Rejected records preserve the host and rank rather than unrelated personal or tracking information. The `first_equal_url` field names the earlier matching result in register order. Related records can include distinct versions.

Search IDs and source IDs are separate namespaces. A hit such as `P22.2` indexes query `P22` at rank two and maps to the trial source `P08`. The registers list specific articles, official announcements and one advocacy document. Funding and conflict information is explicitly partial. Searches P44–P46, P50, P57 and P60 sought corrections or reassessments. Their returned positions established no correction resolving the Jordan calendar or the Kenyan labeling issue. The US 2024 draft and 2026 article differ. The Alaska author file labeled 2020 has a December 2019 title page. Alternative copies, setup pages, older drafts and repeated uses elsewhere in the series add no independent experiments. The official OECD 2026 projection is distinct from a realized payment.

## Integration and limits

Companion WP08 work addresses coverage reach, cash verification, care provision, participation, status and trust. The Indian payments reform and the American guaranteed-income assignment may recur across chapters. Aggregate evidence by the underlying design before synthesis. Keep the illustrative transfer envelope separate from any calibrated ownership or fiscal exercise. No global coverage, empirical policy ranking, legal advice or human sign-off is implied. A future release should record its own repository commit, execution environment, tests and external review status.
