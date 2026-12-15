# Source checks for the internal review

All checks were performed on 15 December 2026 UTC using public, indexed material. [search.csv](search.csv) records 51 targeted searches. Counts refer to result entries in the returned text, with zero retained for unsuccessful searches. Direct opens and checks against author-supplied URLs are separate. These searches verified selected material. They do not establish completeness of the literature.

[The main source key](../data/locators.tsv) records the input URLs and field locations. The review used those sources again, with the exceptions and qualifications below. The small tables under [primary](primary/) contain selected numerical fields. The chapter's source terms apply. No survey respondent records or complete publisher documents are included.

## China

Peking University Guanghua pages could be read in indexed Chinese extracts. Direct requests for the full pages did not provide reliable access. Searches 8, 17, 39, 42 and 43 returned the pooled records, repeated respondents, two-wave match and prevalence, field dates, three-wave transitions and staffing figures in [the institutional summary](https://www.gsm.pku.edu.cn/info/1022/31807.htm), [its companion](https://www.gsm.pku.edu.cn/info/1740/31806.htm) and [the alumni version](https://www.gsm.pku.edu.cn/alumni/info/1172/10020.htm). These are overlapping reports of one survey. The first survey is dated October–December 2024 in the detailed line. The 48 and 35 refer to events across two intervals. The wording leaves the identities of movers unobserved.

The [National Bureau of Statistics](https://www.stats.gov.cn/sj/zxfbhjd/202606/t20260604_1963887.html) gives an AI indicator for tertiary enterprises above the relevant threshold. This different population and broader use measure cannot validate the HR-specific survey level. The institutional extracts do not verify equal weighting, item-specific responding counts or random selection of the repeated sample.

## Brazil

The public TIC Empresas indicators H9, H9A and H10 were read at TOTAL and PORTE for 2021, 2023, 2024 and 2025, alongside A1A and, where relevant, F1A. See the BR links in the [source key](../data/locators.tsv). English mirrors provided some A1A or F1A rows. [primary/br.csv](primary/br.csv) records six selected columns. The extra P03 answer categories used for rounding come from the common chapter inputs.

The questionnaire gates are visible in the instruments for [2021, PDF p. 13](https://cetic.br/media/microdados/951/tic_empresas_2021_questionario_v1.0.pdf#page=13), [2023, p. 15](https://cetic.br/media/microdados/767/tic_empresas_2023_questionario_v1.0.pdf#page=15), [2024, F8 and H9](https://cetic.br/media/microdados/872/tic_empresas_2024_questionario_v1.0.pdf) and [2025, pp. 10 and 15](https://cetic.br/media/microdados/1040/tic_empresas_2025_questionario_v1.0.pdf). P03 code 1 opens H9 in 2021 and 2023. In 2024 and 2025, codes 2, 8 and 9 lead to F8, and a positive F8 can also open H9. Published H9A reports technology types. The corresponding question is H9, while instrument H9A can concern acquisition. Questionnaire flow alone does not document the denominator actually used to tabulate F1A after editing.

## United States

The [2024 Census paper](https://www2.census.gov/library/working-papers/2024/adrm/ces/CES-WP-24-16.pdf) Table 6 and [2026 Census paper](https://www2.census.gov/library/working-papers/2026/adrm/ces/CES-WP-26-25.pdf) Tables 4, 8, 9 and 12 provide the two attribution waves and the later raw and adjusted outcomes. See [primary/us_direction.csv](primary/us_direction.csv) and [primary/us_status.csv](primary/us_status.csv). The latter stores the Table 9 coefficient and standard error in percentage points.

For employment decreases the 2026 Table 9 columns show 0.018 for current and 0.017 for expected. The adjacent narrative reverses the order. Table 12 confirms the table order at higher precision, 1.79 and 1.68 points. I used the labelled columns. The conditional model's positive-use indicator and the raw recent-status groups need not coincide.

## Canada

The six CSBC instruments in the source key place retrospective screens in version 17 Q22, version 21 Q28 and version 25 Q33. For the first two the task and staffing items are Q23–24 and Q30–31. Practices move from after to before those items. The 2026 retrospective module asks about practices following the screen. It lacks a comparable total staffing item. Plans and expected staffing are in versions 18 Q27–28, 22 Q32–33 and 26 Q34–35. Questionnaires include unknown answers. See also the [survey metadata](https://www23.statcan.gc.ca/imdb/p2SV.pl?Function=getSurvey&Id=1566926) for population, weighting and precision.

[Statistics Canada, 2026 Q3](https://www150.statcan.gc.ca/n1/pub/11-621-m/11-621-m2026013-eng.htm) provides the three plan waves. For the frozen CA26P locator, use Tables 1, 2 and 4 for the frame, industry and size bands. Table 3 concerns applications. The [2025 Q2 article](https://www150.statcan.gc.ca/n1/pub/11-621-m/11-621-m2025008-eng.htm) explicitly assigns 30.6 to finance and 31.7 to professional services. The parenthetical in [2026 Q2](https://www150.statcan.gc.ca/n1/pub/11-621-m/11-621-m2026010-eng.htm) reverses them. The 2025 Q3 chart and collection dates support Q3 for expected contractions even though [the surrounding text](https://www150.statcan.gc.ca/n1/pub/11-621-m/11-621-m2025011-eng.htm) refers to Q2.

The official three use cubes could not be independently read in full. The [ITL transcription](https://www.itl-inc.ca/en/research/canada-ai-adoption) provided the complete grid and grades for [primary/ca_use_plan.csv](primary/ca_use_plan.csv). Official articles permit only partial comparison. Agreement with the same transcription cannot detect common errors. Grades in that file attach to use.

[calendar_sources.csv](calendar_sources.csv) contains the links and row digests for each of 39 monthly Labour releases. The independent extraction used the indexed English PDF text of Tables 2 and 3 for 36 releases. For February and May 2024 and June 2026 it used the corresponding official English HTML tables. All 585 rows matched the shared input, including flags and suppressed values. The July rows were checked before the primary freeze. The full calendar extraction was checked after the monthly freeze.

Each digest hashes fifteen lines of displayed fields in [the sector file's](../monthly/sector.csv) column order, comma separated with no thousands separator, an empty field for a suppressed number, separate E or F markers and a final LF on every row. Sort single NAICS codes before ranges, then each group lexicographically. These digests cover the extracted cells, not the publisher documents.

## India

[World Bank Microdata Library catalog 8552](https://microdata.worldbank.org/catalog/8552) describes a telephone follow-up and adjusted weights for the registered-establishment frame. I reopened all 23 [variable pages](../india/locators.tsv), independently extracted category totals, valid and invalid counts and compared them with [counts.csv](../india/counts.csv). All matched. V17 and V18 display a range of zero to one without a frequency split. V75–78 include explicit unknown and inapplicable categories. System missings are separate. The [document links](https://microdata.worldbank.org/catalog/8552/related-materials) for the questionnaire and report did not provide readable files through this access route. Searches 48–51 did not establish their routing instructions. No restricted data were accessed.
