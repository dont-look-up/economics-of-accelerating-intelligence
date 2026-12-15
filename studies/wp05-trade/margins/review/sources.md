# T2 · Additional source checks, 15 December 2026 UTC

Read with the [14 December register](../sources.md) and its [field manifest](../extract_manifest.csv). The integrated paper retains the same four OECD industries, supplier and buyer exercises, plus a separately scoped Indian comparison. The observations are public aggregate figures. They contain no contract observations or linked firms. This is a targeted check following a critique. The selected countries, earlier results and T3 were visible before the integration.

## OECD figures and vintage

OECD (2026), *Trade in Value Added*, OECD Publishing, Paris, country notes for [India](https://www.oecd.org/content/dam/oecd/en/publications/reports/2026/06/trade-in-value-added-country-notes_b71e7fb9/india_af59602f/d9085309-en.pdf), [Israel](https://www.oecd.org/content/dam/oecd/en/publications/reports/2026/06/trade-in-value-added-country-notes_b71e7fb9/israel_19b2d8e1/e4291e28-en.pdf) and [Costa Rica](https://www.oecd.org/content/dam/oecd/en/publications/reports/2026/06/trade-in-value-added-country-notes_b71e7fb9/costa-rica_12bc4b43/a52f5a90-en.pdf), accessed again 15 December 2026. Direct text of all three **November 2026** PDFs was retrievable. The [Indian publication record](https://www.oecd.org/en/publications/trade-in-value-added-country-notes_f5cbfae2-en/india_d9085309-en.html) gives 19 November. The indicator definitions use the [September 2025 guide](https://stats.oecd.org/wbos/fileview2.aspx?IDFile=2143f34e-6feb-41a9-abaf-cb52132608c4), §§5.3 and 5.10. We retain the printed labels, avoiding a claim that the full classification stayed fixed.

|Country|Figure 3c adjoining text, p. 2. Domestic and foreign points|Gross US destination share, Figure 6, p. 4|Annex Table 1, p. 5. Economy-wide foreign content, current USD millions, 2022 and 2024|
|---|---|---:|---:|
|India|Computer and information 18.7 and 1.2|21.2|189,999.7 and 178,468.8|
|Israel|Computer and information 21 and 1.9, professional and scientific 12.8 and 1.4|23.3|28,420.2 and 24,117.6|
|Costa Rica|Professional and scientific 13.7 and 1.2|35.9|5,627.5 and 6,168.9|

The comparisons match [current.csv](../current.csv) and [margins.csv](../margins.csv). The 21 in the Israeli note is preserved as an integer for the display exercise. In the guide, industry contributions use the whole country's gross exports as denominator. Dividing the foreign contribution by the sum of the two contributions changes that denominator to the industry total. Both contribute to national gross exports including intermediate uses. Domestic value added in foreign final demand is another series.

The February 2026/2022 pairs and three national figures appear in indexed excerpts for the same URLs, queried again with the earlier values in hand (ttq7–ttq12). A matching snippet corroborates visible digits only. No February file or hash is available. A date, a reference year and a database edition all matter here. The within-year 2022 difference in national foreign value added does not identify an industry revision.

The [TiVA product page](https://www.oecd.org/en/topics/sub-issues/trade-in-value-added.html) and [ICIO release descriptions](https://www.oecd.org/en/data/datasets/inter-country-input-output-tables.html) have distinct coverage conventions. The [July 2026 projection annex](https://www.oecd.org/en/publications/trends-in-global-value-chains_8217c2ff-en/full-report/component-10.html) and [PYP/AMNE product notes](https://www.oecd.org/en/data/datasets/global-value-chain-data-across-trade-multinationals-and-services.html) describe estimates through 2024 for related products based on an earlier ICIO release. Their projection procedure cannot be assigned automatically to the November country notes. We treat 2024 as provisional and use no estimated standard error for it.

### What an actual bilateral check would require

The [OECD Data Explorer listing](https://data-explorer.oecd.org/vis?df%5Bag%5D=OECD.STI.PIE&df%5Bid%5D=DSD_TIVA_MAINLV%40DF_MAINLV&df%5Bvs%5D=1.2), version 1.2, appeared in indexed results (ttq4). Gross exports and their domestic and foreign components appear in the list. I could neither obtain validated 2024 industry × buyer values from it nor validate dimension order and available keys via SDMX. The [attempt record](unverified_requests.csv) includes tentative examples. These failed diagnostic requests establish nothing about the existence of a cell. The mathematical bounds refer only to the stated country-note margins.

A stronger replication would acquire a dated release, check the classifications and same-year units against these margins, reconcile residual partners and extract industry gross exports by destination. A matched split of foreign content by destination could then test the uniformity restriction. That split would still leave the supplier's country, prices, substitution feasibility and who owns the income unresolved. To test actual substitution one would also need paid contract lines, supplier chains, foreign content of the old and new obligations, quantities, quality and cancellation rights.

## RBI software margins

**R26.** Reserve Bank of India, [Survey on Computer Software and Information Technology Enabled Services Exports, 2025–26](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=63625), 18 September 2026, release 2026-2027/1147. Direct HTML tables, retrieved 15 December 2026. [Survey instructions](https://rbi.org.in/Scripts/FAQDisplay.aspx?Id=142), questions 4, 11 and 21–22, cover April–March and billing involving subsidiaries and associates. Footnote 3 explains estimated exports for smaller nonrespondents. Both years in [rbi_scope.csv](../rbi_scope.csv) use the estimates in the same release.

|Columns|R26 location|Restriction|
|---|---|---|
|total, computer|Table 2, all software services and computer services|Excludes sales through foreign commercial presence. Table 1 respondent counts and values do not supply the denominator.|
|US, UK|Table 5, country of destination|All software services in this population. Invoices need not identify the final consumer.|
|offsite|Table 7|Delivery location. Distinct from cross-border Mode 1.|
|mode1, mode2, mode3, mode4, total_with_affiliates|Table 8|Subtract Mode 3 from the full total before using the other modes with Table 5. The annual sums match in both displayed currencies.|

One crore is ten million rupees. Preserve rupee and dollar values separately. Currency conversion, rounding and price change prevent treating the dollar column as a quantity measure. The survey estimates and displayed totals are held fixed for the intersection bounds. Separate estimates of sampling, imputation or reporting uncertainty are unavailable in the input. Endpoints are sharp for nonnegative tables under these margins, with the two years uncoupled when bounding changes.

[T3 files at comparison](t3.csv) records the hashes of the five sibling tables used by [compare_t3.py](../compare_t3.py). Their agreement checks transcription and algebra. Using a common source means that agreement gives no additional independent observation.

## Payroll and context

The [Israel Innovation Authority and Chief Economist Division (2024) report](https://innovationisrael.org.il/en/wp-content/uploads/sites/3/2024/08/Report-High-Tech-contribution-to-state-revenues-1.pdf#page=28), pp. 28–30, covers high-tech **companies**. I checked Diagrams 15–19 and notes 26–27 in the PDF. The job counts are read as 187 and 68 thousand in monthly calculations, consistent after rounding with the reported annual amounts. The reconstructed monthly means, annual amounts and interpretation of Diagram 19 are recorded separately. The narrative gives roughly 6,400 and 527 firms, while the graphic includes 7,592 and 552. No company counts or controlling-owner shares enter the calculation. No correction to the source is claimed.

For historical mechanisms I checked the indexed publisher abstract of [Goldberg et al.](https://doi.org/10.1162/qjec.2010.125.4.1727), the abstract and introduction of the [Amiti and Konings author manuscript](https://www.newyorkfed.org/medialibrary/media/research/economists/amiti/amiti_konings_aer_2007.pdf), and [WTO Figure B.7](https://www.wto.org/english/res_e/booksp_e/wtr25_ch2_e.pdf#page=16) with the surrounding text. Evidence on product variety or productivity after trade reforms and general-equilibrium AI scenarios addresses different questions. No coefficient from them calibrates the exercise.

## Search and reuse

The [21 follow-up queries](searches.csv) list the query strings, token budget and number of URL-bearing headings returned. [125 result records](results.csv) retain rank in each displayed return, removing URL fragments. Repeated URLs can recur. These are retrieval records, without a claim of exhaustive coverage. Direct opens and searches within a document are separate checks. The 27 earlier revision queries remain in [the initial log](../searches.csv). Neither ledger recovers undocumented early exploratory searches.

- © OECD 2026. The direct reports specify [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), with third-party exceptions. Figures and calculations here are original. When passing on the numerical observations preserve the country citations, URLs and access date above and require the same acknowledgement from subsequent sublicensees, including that continuing requirement, under [OECD data terms §3](https://www.oecd.org/en/about/terms-conditions.html). The February PDFs' particular notices remain unverified.
- [RBI copyright policy](https://www.rbi.org.in/Scripts/Disclaimer.aspx) requires accurate reproduction and source acknowledgement, excluding third-party material. RBI is the source of the transcribed amounts. All intersections and changes are our calculations. No endorsement is implied.
- [Israel Innovation Authority terms](https://innovationisrael.org.il/termsofuse-2/) and the [earlier register](../sources.md) apply to the source. Only a few numerical facts support separate checks. We reproduce no report text, artwork or individual records. No open licence or blanket right to reissue the source is inferred.

No source PDF or upstream binary hash is distributed. The local checks verify the stored extracts, computations and documents. They cannot authenticate a mutable upstream document, confer rights or replace human source review.
