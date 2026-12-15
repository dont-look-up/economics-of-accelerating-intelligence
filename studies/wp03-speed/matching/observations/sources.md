# Observations and rights

The new inputs are numerical estimates published by the US Bureau of Labor Statistics, Job Openings and Labor Turnover Survey. Access via Federal Reserve Bank of St. Louis FRED table pages on 15 December 2026 UTC. Both series cover December 2000 through October 2026, 311 months, seasonally adjusted, thousands, last update shown 1 December 2026 at 9:10 AM CST. The transformed [paired table](jolts.csv) contains the yyyy-mm key and the two integer columns without further alteration. The digest in [INPUTS](INPUTS.sha256) covers these bytes. It does not attest to a web page snapshot. An independent read can compare every printed date and count.

| Series | Unit and reference | Source location |
|---|---|---|
| JTSJOL | Total nonfarm open positions, last business day | [Table](https://fred.stlouisfed.org/data/JTSJOL) |
| JTSHIL | Total nonfarm additions to payroll over the month | [Table](https://fred.stlouisfed.org/data/JTSHIL) |

[BLS definitions, Job Openings and Hires](https://www.bls.gov/jlt/jltdef.htm). An opening requires an available position, potential start within 30 days and active external recruiting. The roster omits internal-only positions, recall-only slots and some already contracted starts. Hires include rehires and some transfers. The hires numerator can include a job that was never on the earlier closing roster.

For [BLS household transitions](https://www.bls.gov/cps/cps_flows.htm) use the [nine released series and exact vintage](../../calendar/data/manifest.csv). About three quarters of households overlap on adjacent months. These are seasonally adjusted estimates from the Current Population Survey. Nonfarm payroll starts differ from transitions of people into employment. The destination sum of the nine cells omits scope flows. The preceding destination sum and next origin sum can differ. An equal value would not establish individual linkage to a vacancy. A period key records the transition's ending month. The survey and establishment calendars differ.

[BLS copyright and attribution](https://www.bls.gov/opub/copyright-information.htm). US federal numerical data, public domain. These prepared tables and calculations are the project's work. No logos, provider designs, copyrighted illustrations or personally identifiable data. The data providers have not approved this analysis. Later vintages may revise the counts.
