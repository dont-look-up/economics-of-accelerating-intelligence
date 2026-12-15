# WP05 / T4 · When migrant earnings fall, how much money stops arriving?

**Exploratory draft 0.2, 15 December 2026.** A host labor shock can affect recipient households even if trade contracts stay in place. This chapter studies cash sent by Filipino workers abroad, with Saudi Arabia and the United Arab Emirates as a joint case. The [manuscript](paper.tex) has eight pages, six tables and two figures. See the [German brief](SUMMARY.de.md), [claim map](claims.csv), [source register](sources.csv) and [internal review with proofs and responses](review.md).

## Findings and boundary

In April–September 2025, the pair accounted for 35.4% of covered workers. If one tenth of the pair stops remitting for the window and others maintain transfers, the rounded survey margins admit a loss from zero to PHP 83.826 billion, up to 40.52% of national sent cash. Under equal individual risk within the pair, expected loss is PHP 0.7298–11.6298 billion. These ranges answer different questions. Neither estimates the impact of AI or the chance of a disruption.

A PHP 250,000 ceiling on every worker's six-month contribution would bring the worst case down to 8.77%. The proof in section 3 of the review shows why no feasible universal ceiling alone can guarantee at most 5% loss here. Evidence on who loses paid hours and how much those workers sent would change this conclusion more directly.

The survey records a 3.46% decline in sent cash from the same months in 2024. A banking benchmark rises 1.92% in nominal pesos and 0.55% after matched price changes. The measures cover different populations and channels. A separate annual test shows that the sign of the two hosts' origin growth ceases to be guaranteed if routing errors as small as 0.342% of national bank dollars can move across the pair's boundary in opposite directions in successive years. This is a threshold on a hypothetical error, with no estimate of its prevalence.

## Record and inputs

- [Original protocol](protocol.md) and [decisions](decisions.md) retain the original chronology and later change in the survey's release status. The [review plan](review-plan.md), [ceiling extension](cap-amendment.md) and [routing extension](routing-amendment.md) are later documents. DESIGN.sha256 identifies all five. No external preregistration or human review.
- [Original search strings](searches.csv) and [screening](search_hits.csv) are preserved. [Additional searches](review-searches.csv) and their [returned URLs](review-hits.csv) were recorded separately. The register identifies source families, versions, passage locations and limitations. This is a targeted evidence review.
- [survey.csv](survey.csv) uses millions of people, PHP billion, mean PHP thousands and percent of workers. Cash, carried cash and goods describe the April–September window. Bank, money transfer operator and other modes partition cash sent. [checks.csv](checks.csv) supplies additional published comparisons with explicit units. Annual survey weights are treated as divisible.
- [bank_months.csv](bank_months.csv) contains monthly current USD millions, PHP per USD and national headline year-on-year inflation in percent. [bank_margins.csv](bank_margins.csv) contains annual USD thousands and cumulative USD millions. [review_bank.csv](review_bank.csv) adds rounded cumulative totals and 2026 monthly USD thousands. A p suffix denotes preliminary bank data. A blank is unavailable or outside the chosen window.
- [literature.csv](literature.csv) and [income.csv](income.csv) preserve selected published estimates, standard errors, amounts, sample counts and references. They do not calibrate the Philippine survey bounds.

## Reproduce offline

Use the standard Python library and pdfLaTeX from this directory. Tested with Python 3.14.1 and TeX Live 2022. There are no random draws. The build reads the common preamble at ../../../publications/v02/preamble.tex. In a standalone copy, set T4_PREAMBLE_DIR to the directory containing that same preamble.

    shasum -a 256 -c DESIGN.sha256
    python3 -B compute.py
    python3 -B certificate.py
    python3 -B certificate.py --verify-only
    python3 -B review_checks.py
    python3 -B -m unittest -v
    shasum -a 256 -c SHA256SUMS
    sh build-paper.sh

The first program regenerates the ten original tables in results/. The next program independently optimizes both endpoints of the main scenarios, compares them to those original tables and produces rational certificates and cap outputs in audit/. Verification-only mode checks the archived optima without solving again. The final program calculates separate rounding, count, selection and attribution diagnostics. Tests include infeasible cases, structural zeros, tampered certificates and display precision. The two-pass typesetting script writes build/paper.pdf. See [run record](RUN.md) for the tested artifact and [claims.csv](claims.csv) for the mapping to tables.

## Use of sources

Philippine Statistics Authority (PSA), 2024 and 2025 Survey on Overseas Filipinos, technical notes, public advisory and all-items prices, under [PSA terms](https://psa.gov.ph/terms-of-use) and [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) where applicable. The 2025 release became final unchanged on 29 October 2026. Its frame excludes households that have left the Philippines, permits proxy reporting, includes workers with partial spells and does not provide total salaries. The detailed statistical workbooks were not recovered. The bounds are conditional on the displayed brackets, populations and area margins.

Bank and exchange-rate data originate from Bangko Sentral ng Pilipinas (BSP) publications. They are freely available at the [BSP website](https://www.bsp.gov.ph/) without payment. See [BSP terms](https://www.bsp.gov.ph/Pages/AboutTheBank/Terms-of-Use.aspx). The authors transcribed, regrouped, rescaled and modified the original PSA and BSP figures for these calculations, including deflation, rounding tests and scenario bounds. Neither institution endorses the work. Third-party rights remain separate. Preserve source credits and free-access notices with reuse. This package contains numerical extractions and original calculations. No survey microdata, personal identifiers or original third-party documents are included.
