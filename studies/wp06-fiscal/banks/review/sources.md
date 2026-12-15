# Separate inspection of the US source tables

15 December 2026 UTC, after `FIRST.sha256` was sealed. The internal reviewer retrieved the original Board of Governors of the Federal Reserve System pages and the 2026 publication independently of the chapter's data extraction. The four US files were already visible for the computational review. The new extraction was therefore a second check of source fidelity, without blinding to the inputs. There was no substantive search for instruments, outcomes or additional firms.

## Direct inputs

The numbers identify the text renderings used for this check.

0. [Aggregate stress tables 2024](https://www.federalreserve.gov/publications/2024-june-dodd-frank-act-stress-test-results.htm)
1. [Stress appendix 2024](https://www.federalreserve.gov/publications/2024-june-dodd-frank-act-stress-test-appendix-a.htm)
2. [Aggregate stress tables 2025](https://www.federalreserve.gov/publications/2025-june-dodd-frank-act-stress-test-results.htm)
3. [Stress appendix 2025](https://www.federalreserve.gov/publications/2025-june-dodd-frank-act-stress-test-appendix-a.htm)
4. [Stress results and appendix 2026](https://www.federalreserve.gov/publications/files/2026-dfast-results-20260624.pdf)
5. [Charge-offs, unadjusted](https://www.federalreserve.gov/releases/chargeoff/chgallnsa.htm)
6. [Delinquencies, unadjusted](https://www.federalreserve.gov/releases/ChargeOff/delallnsa.htm)
7. [Charge-offs, seasonally adjusted](https://www.federalreserve.gov/Releases/chargeoff/chgallsa.htm)
8. [Delinquencies, seasonally adjusted](https://www.federalreserve.gov/Releases/ChargeOff/delallsa.htm)

Each of the first three years has three distinct inputs within these publications. The bank tables are A.1 through A.31 in 2024, A.1 through A.22 in 2025, and A.1 through A.32 in 2026. The next table, respectively A.32, A.23 and A.33, repeats eight dollar losses for each institution and adds a total. Tables 4, 7 and 9 supply aggregate ratios, assets, revenues, losses and changes in capital components. For 2026 the report puts these aggregate tables on printed pages 11, 16 and 20 and the last appendix table on page 59.

I split text at numbered appendix headings, skipped revision annotations, stripped superscript reference marks and parsed sequences of signed one-decimal cells after each field label. The 34 positions are three CET1 ratios, two amounts of risk-weighted assets, eight pairs of loan loss and loss rate, then thirteen operating, earnings and comprehensive-income fields. The 2026 presentation omits a separate other-revenue line. I left its 33 positions empty, counting the aggregate. I parsed the last eight numbers per row in the loan summary independently. The inspected text for 2026 joins the preceding heading to the name of Ally in the first summary row, consistent with the recorded correction. The check follows displayed order and table number. It does not certify legal-entity continuity, precision within rounding cells, bank-name spelling or the sign of displayed negative zero.

The 2024 HTML records revisions on 28 August 2024 and 27 June 2025. The 2025 pages record changes on 30 September 2025. Use the versions read here when comparing the figures. A literal real-time 2024 prediction exercise would require then-available vintages. Stress projections are nine-quarter adverse-scenario calculations. They can be revised, with shifting participants, balance sheets and stress paths. The checked figures are not subsequent realized defaults or CET1 balances.

The four quarterly pages showed updates of 1 December 2026. In each case I took 2026Q3 back to 1990Q4 inclusive, 144 rows, reading the second, sixth and seventh numerical columns after the date. These are domestic-office residential real estate, credit cards and other consumer loans. Each display uses the same broad classes here. The first residential charge-off and three delinquency cells are unavailable in each adjustment. This produces eight further empty positions. The [Board's explanatory note](https://www.federalreserve.gov/releases/chargeoff/about.htm) discusses quarterly net charge-offs, recoveries, average balances and earlier reporting adjustments including the 2001 change. The current series flag the 2008Q1 fair-value issue and an estimate affecting residential delinquencies in 1999Q3. Two-period comparisons of ratios combine different denominators, loan cohorts and recovery timing. Seasonal adjustment and later data revisions further limit real-time forecast interpretations.

## What the check preserves

| Group | Positions | Empty |
|---|---:|---:|
| 85 bank tables × 34 fields | 2,890 | 32 |
| Three aggregate tables × 34 fields | 102 | 1 |
| 88 repeated-loss rows × eight fields | 704 | 0 |
| Four quarterly tables × three fields × 144 dates | 1,728 | 8 |
| All groups | 5,424 | 41 |

All normalized positions agreed, including the blanks. The aggregate arithmetic, scenario assumptions and statistical interpretation require separate tests. Summarizing these cells does not count 5,424 independent pieces of evidence. The repeated-loss rows are deliberately redundant.

`web-matches.csv` records 13 source digests computed after comparing every parsed position with the corresponding chapter input. The canonical row is table number within year, summary row number, literal `aggregate` or quarter (for example `2025Q2`), followed by the CSV field name and then a signed integer in hundredths of the printed unit or `NA`. Sort triples lexicographically as strings, join fields with a vertical bar, append LF to each, encode UTF-8 and hash with SHA-256. `verify_sources.py` rechecks the four inputs against those recorded values offline.

For an exact audit of the extraction method, the same script includes a Python transcription of the initial separate web-reader calculation. I tested it on the same reader text, obtaining all 13 fingerprints. Optional `--indexed PATH` reads `0.txt` through `8.txt` with one line per indexed text segment, prefixed by `L<number>:` or `L<number>@P<page>:`. It merges overlapping results by retaining the longest text for a given segment. This is an audit trail for the original rendering, with line anchors specific to that rendering. The public URLs are the durable locators. A different web reader, PDF extraction program, later correction or revised quarterly vintage requires remapping by the named tables and dates. No web reader, archived page or network connection is needed for the default checks. No source HTML or full reports are included.

Data attribution is to the Board of Governors. The [Board's copyright and trademark notice](https://www.federalreserve.gov/disclaimer.htm) provides general public-domain status for site information subject to exceptions and requests source attribution. No seals, third-party graphics or page images are included. This review does not imply Board endorsement.
