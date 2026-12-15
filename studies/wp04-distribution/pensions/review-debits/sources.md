# Independent source checks, 15 December 2026 UTC

This record concerns the extension of WP04-P to manager filings. The numerical experiments use the chapter’s hashed inputs. I separately consulted the public sources below after the first seal. Local replay tests transcriptions and formulas. It cannot guarantee an unchanged live publication or reauthenticate a filing.

## Six comparative statements and the monthly margins

The [Superintendencia de Pensiones index for September 2026](https://www.spensiones.cl/apps/loadEstadisticas/loadFecuFondo.php?ext=.php&menu=sci&menuN1=estfinfp&menuN2=NOID&orden=30&periodo=202609) lists seven pension managers. The extracts displayed active fund reports for six. The update dates were 2 November for Capital, 27 October for Habitat and 30 October for Cuprum, Modelo, PlanVital and Provida. All those dates were in 2026. Uno's block showed an update on 2 November and text labels without usable report links in this view. These are retrieval observations. They cannot establish either the nonexistence of the filings or the absence of activity.

Some direct document requests failed. Following the active index links opened the six PDF reports and the HTML balance and fund-equity movement tables. The direct URLs and flow page numbers are in [managers.csv](../extra/managers.csv). For each provider use the fund statements, `Balance General` and the movement **in pesos**, with fund columns A through E and paired 2026 and 2025 comparative entries. Amounts in the comparative financial statements are CLP thousand. Record debits as positive magnitudes.

| Table | Identifiers | Comparison |
|---|---|---|
| Balance | 010.000.00, 010.250.30, 010.290.50, 010.280.00, 010.290.80 | Total assets and four candidate capacity lines |
| Balance | 020.400.00, 020.410.00 | Fund equity and mandatory accounts |
| Movement | 030.540.00, .10 through .70 and 030.800.00 | Benefits, seven components including programmed retirement, and closing equity |
| Monthly reports | Table 1, A–E and total | All managers and the combined figure in CLP million |

I compared the programmed-retirement line with the six PDFs, page 9 in Capital, Cuprum and Habitat and page 7 in Modelo, PlanVital and Provida. I separately opened Table 1 on page 2 in the SP [September 2025 report](https://www.spensiones.cl/portal/institucional/594/articles-16723_recurso_1.pdf) and [September 2026 report](https://www.spensiones.cl/portal/institucional/594/articles-17168_recurso_1.pdf). The chapter URLs include a timestamp parameter that can be omitted on retrieval.

The 960 statement figures and 96 monthly amounts yielded the independent normalized SHA-256 `19c1d98b3140101fce867ed2adc68365b608a39951b67ca6e83a554a56ed8e32`. The construction in `note.authority` sorts the fields `manager|date|fund|field|unsigned integer` using the input column labels. For monthly records use `monthly` in the fund slot and each fund or total as the field. Join in UTF-8 with LF after every record, removing thousands separators. This hashes facts reconstructed from the tables, independently of layout or HTTP metadata.

A later check also extracted the 30 September 2025 comparative values of 010.250.20 in [foreign20.csv](foreign20.csv). A concrete ambiguity is Capital p. 4. The PDF describes that line as foreign mutual-fund units and .30 as other foreign equity instruments. The HTML .20 caption refers to foreign debt securities. The portal and report thus give different signals about the same code. Enlarging the envelope is useful as a stress. Numerical feasibility alone cannot resolve classification.

## Dated cash items

I searched the six published PDFs for `US9229083632`, `US9229087369`, `US9229087443`, `US4642872000` and `VANGUARD`, and inspected nearby dates, headings and columns.

- **Habitat p. 31.** The dated comparative note follows the depositable-items subtotal on p. 30. Its detail of foreign dividend promises lists ETFA identifiers, CLP/USD 961.24, US dollar values, CLP thousand amounts and 1 October 2025. [habitat.csv](habitat.csv) contains the 15 matched records.
- **Cuprum p. 29 and Modelo p. 29.** The 2025 comparative entries name securities by ISIN. In the text extraction the date headers can appear after the records. Modelo's IVV line in the preceding 2026 section cannot support a 2025 placement.
- **PlanVital p. 20.** The 2025 dividend rows identify funds by name. This classification requires a stronger mapping assumption than the explicit ISIN rows. Names of providers without identified instruments add no lower position.

Reordering the additional 45 CLP entries as `manager|fund|ticker|CLP_thousand` with the same sort and newline convention gave `2387b59e55f6c7a4de364ad568579d4ab6f62deab93af5922797ef5d88ee5188`. `compare.records` checks this and all 15 Habitat entries against [entitlements.csv](../extra/entitlements.csv). A lack of a matched note is treated as lack of an informative lower bound.

## Class, date and valuation

I searched each ticker with `"10/01/2025" "09/29/2025" income site:vanguard.com`, and separately searched for the distributions and split. The sponsor's indexed distribution tables for [VOO](https://advisors.vanguard.com/investments/products/voo/vanguard-sp-500-etf), [VUG](https://advisors.vanguard.com/investments/products/vug/vanguard-morningstar-growth-etf) and [VTV](https://advisors.vanguard.com/investments/products/vtv/vanguard-value-etf?showAdvisorDetail=true) displayed USD 1.740000, 0.506800 and 0.943300, respectively. The ex and record dates are 29 September 2025, with payment on 1 October. Some dynamic pages did not expose the historic table on direct text search. I relied on the indexed issuer rows for these rates, excluding adjusted secondary histories. The [issuer split announcement](https://externalcrewnet.vanguard.com/content/corporatesite/us/en/corp/who-we-are/pressroom/press-release-vanguard-announces-share-splits-for-five-equity-index-etfs-032426.html) specifies a six-for-one VUG split effective 21 April 2026. Pair pre-split 2025 dollars per unit with pre-split quantities. This audit uses the chapter's mapping between ISINs and issuer share classes.

I searched separately for same-date holdings in investor filings. I checked the eight selected quantity/value pairs in [class_marks.csv](../extra/class_marks.csv) using the SEC schedules for [Goldman Sachs](https://www.sec.gov/Archives/edgar/data/1046292/000141036825027899/NPORT_58EV_81407988_0925.htm), [TFA](https://www.sec.gov/Archives/edgar/data/1843263/000200032425004470/tfa-nportex_093025.htm) and [FundX](https://www.sec.gov/Archives/edgar/data/1602508/000113322825013154/fit-efp18633_ncsr.htm). Find `Vanguard` and, for FundX, `3,123,700`. Use the dates on the individual schedules. These are selected checks of a mark, with no claim of a complete SEC sample.

For each class intersect the intervals [(d−½)/q,(d+½)/q] for published whole-dollar value d and reported shares q. The unique prices on the cent grid are 612.38, 479.61 and 186.49 in VOO, VUG and VTV order. They corroborate an investor marking convention under nearest-dollar publication. They do not establish the issuer's exact NAV or the Chilean funds' trading, tax or valuation policy. Generic distribution calendars and quarterly 13F searches were less informative for the paired quantities, precision or entitlement date.

The review preserves limited numerical extracts, arithmetic and source locators. It distributes no statements, issuer histories or full archival filings. Source terms continue to apply.
