# Evidence ledger · 14 December 2026

The local pre-extraction protocol is design.md, SHA-256 55ce1fceb2b63e7dde49b4ff9836e8b3ac595dfac0cc3c982560b99f6f8e70fb. This records sequence of work without external registration. The 2024 result was known at design time. The later rounding-vertex check supplements the protocol.

## Included inputs

* U.S. Bureau of Labor Statistics, CPS Worker Displacement releases. Each row of targets.csv gives the original Table 1 URL, release or revision date, observation month, inclusive loss months and PDF page counted from 1 where applicable. HTML is unpaginated. Use the first all-sex total for ages 20 and older, footnote 1, three or more years of tenure on a job lost or left due to closure or move, insufficient work, or abolition of position or shift. Weighted total in thousands is a transcription check, not a sample size or a fitting weight. E, U and N are percent of this total. U is not the unemployment rate conditional on labor force participation. Only the aggregate facts needed for replication were extracted. [BLS reuse guidance](https://www.bls.gov/opub/copyright-information.htm).
* The 2000 and 2002 revised files (page 1 each, released 30 July 2004) replace 1990 Census controls with 2000 controls. February 2000 Table 1 explicitly ends in December 1999. No January 2000 loss is admitted. January 2020 predates the US pandemic disruption. January 2022 covers losses in 2019–21. Technical notes for 2016, 2020 (PDF p. 5) and 2022 describe annually updated Census 2010 controls. We use published vintages and do not claim invariant weighting or reconstruct harmonized microdata.
* The 2016 HTML technical note reproduces a question with 2011–13 dates, conflicting with its own Table 1 footnote and release narrative. The [Census January 2016 supplement documentation](https://www2.census.gov/programs-surveys/cps/techdocs/cpsjan16.pdf#page=113), Attachment 7, PESD1, positions 951–952 confirms 2013–15 and ages 20+. This resolves the inclusion decision.
* US BLS CPS seasonally adjusted monthly gross flows, thousands of persons via FRED, accessed 14 December 2026. See adjacent ../data/manifest.csv for each URL, series and timestamp, LNS17000000, 17100000, 17200000, 17400000, 17500000, 17600000, 17800000, 17900000, 18000000 (common LNS prefix). Full input hash enforced in history.py. Required rows complete through January 2022. Missing 2025 observations are outside every comparison. The flow vintage is retrospective.

## Exclusion and search trace

1998 remains unverified. [FRASER, USDL 98-347, 19 August 1998](https://fraser.stlouisfed.org/title/worker-displacement-9663/1995-1997-707542) confirms the release but the table was not accessible. Neither the [BLS inventory](https://www.bls.gov/bls/news-release/home.htm) nor queries for archived text recovered the target. No inferred percentages or imputed month were used. Two-year loss windows in secondary analyses were ineligible. Search via public web index, follow-up reads of Table 1 including notes, revised releases and technical documentation. The repeated query for survey year Y was `site:bls.gov/news.release/archives/ "Worker Displacement" "20 years and over" "Y-3" "Y-1" Y` with numerical years substituted. Additional queries follow.

- `site:bls.gov archives worker displacement previous releases displacement 1998 2000 2002`
- `site:bls.gov "Worker Displacement" "1995-97" displaced workers 1998 February 3 years 20 years and over reemployment BLS release`
- `site:bls.gov "worker displacement" "late 1990s" February 2000 displaced 3 years reemployed 20 years and over`
- `site:bls.gov "Displacement" "1999-2001" displaced workers 2002 January revised data news release disp revised labor`
- `site:bls.gov/opub/mlr "displaced workers" 1998 2000 "2002" reemployed  percent unemployed labor force January 2002 plant`
- `site:bls.gov "displaced workers" "February 1998" "February 2000" 1995 20 years and over not in labor force Table reemployment`
- `site:bls.gov "January 2002" "displaced" "1999" 3 years reemployed displaced workers revised pdf`
- `BLS displaced workers "1995-97" "1998" February 1998 reemployment displaced worker 20 over table displaced workers 1995-1997 bls.gov archive 1998 site:bls.gov OR site:fraser.stlouisfed.org`
- `site:fraser.stlouisfed.org/files/docs/releases/disp/disp_1998 "displaced workers" 1995 January 1998`
- `site:census.gov January 2016 tenure displaced worker CPS data dictionary January 2013 through December 2015 displaced`
