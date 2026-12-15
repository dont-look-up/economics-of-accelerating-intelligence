# Evidence register and reproducibility

Internal research note, accessed 14 December 2026. Each item below is an official statistical release, regulator or operator statement, legislative review or company report. PDF numbers refer to file pages where indicated. Sources were checked through the public web index, including indexed page extracts of PDFs. No raw publications, screenshots, full tables or proprietary datasets are redistributed. Only selected facts, citations and original calculations are retained. The source documents and trademarks remain subject to their own terms. No implied right to copy a report or redistribute a database. There were no paid services or correspondence.

## Observations

- I. [CSO Ireland, Data Centres Metered Electricity Consumption 2025, Key Findings](https://www.cso.ie/en/releasesandpublications/ep/p-dcmec/datacentresmeteredelectricityconsumption2025/keyfindings/), Table 2, year 2025, total and Oct–Dec. The header displays 07 July 2025 but the body explicitly states 07 July 2026. Use the edition ending in 2025 and identify it by table and endpoint. This discrepancy precludes relying on the header for real-time vintage analysis.
- B. [CSO Background Notes, same edition](https://www-cloud.cso.ie/en/releasesandpublications/ep/p-dcmec/datacentresmeteredelectricityconsumption2025/backgroundnotes/), Introduction, Coverage, Data Centres Definition, Revisions and Rounding. ESB meter coverage, identification and revision issues. Large energy users have 15-minute monitoring. No verification here of quarter allocation for all meters. Half a unit is a rounding scenario. The last quarter and entire year are directly reported, not summed from rounded components.
- S. [Singapore Ministry of Digital Development and Information, Tan Kiat How, closing speech, Digital Infrastructure Bill, 7 October 2026](https://www.mddi.gov.sg/newsroom/closing-speech-by-sms-tan-kiat-how-for-the-second-reading-of-the-digital-infrastructure-bill/), paragraphs 9–10 on regional placement, 28 on overlapping 1.6 GW IT and 700 MW facility proposals and 200 MW allocation, 29 on approximately 6.5 TWh of use in 2024. The year of the energy observation differs from the later capacity disclosures. Use 6,500 GWh as an approximate scale only. No raw meter audit available here.

## Context and scope controls

- D. [EirGrid, All-Island Ten-Year Transmission Forecast Statement, 2024 file](https://cms.eirgrid.ie/sites/default/files/publications/All-Island-Ten-Year-Transmission-Forecast-Statement-2024_1.pdf#page=131), printed p. 129 §8.7. Dublin connection constraint under CRU21124 and 20 to over 250 MW enquiry range. No extrapolation to present hosting capacity.
- P. [EirGrid, Powering Up Dublin, Inchicore to Poolbeg 4B, 2025 file](https://cms.eirgrid.ie/sites/default/files/publications/PUD-Inchicore-to-Poolbeg-4B-Report-2025.pdf#page=5), executive summary p. iv and fig. 0-1. Programme scale, planned first phase cables and substation. A multi-purpose proposal, not observed AI capital expenditure.
- R. [Commission for Regulation of Utilities, decision announcement, 12 December 2025](https://www.cru.ie/en-ie/about-us/news/the-cru-publishes-its-decision-on-new-electricity-connection-policy-for-data-centres/), key points, generation, renewable energy and location. Policy summary only. The forecast tied to contracted demand is excluded from historical meter calculations because the coverage and timing need reconciliation.
- V. [Virginia JLARC, Data Centers in Virginia, report 598, 2024](https://jlarc.virginia.gov/pdfs/reports/Rpt598.pdf#page=23), ch. 1, PDF p. 23, discussion preceding fig. 1-2. Approximate Loudoun concentration and August 2023 utility forecast for 2024. Excluded from actual energy calculations.
- T. [TSMC 2025 Annual Report, shareholder letter](https://investor.tsmc.com/sites/ir/annual-report/2025/2025%20TSMC%20Annual%20Report.E.pdf#page=6), PDF p. 6, Arizona and Taiwan paragraphs. Manufacturer's report separates first Arizona fab volume production from planned expansion.
- U. [TSMC 2025 Annual Report, technical discussion](https://investor.tsmc.com/sites/ir/annual-report/2025/2025%20Annual%20Report_E.pdf#page=54), PDF p. 54, CoWoS subsection. Production and qualification refer to different configurations. Use as evidence of distinct engineering stages only. T and U concern one company and reporting year.

## Design changes and reproduction

After the initial design added a sharp variable-host bound to avoid assuming away time coincidence. Introduced synthetic 200 MW margin, portable share 0.2, foreign electricity factor 1.2 and 100 MW spare (0–200 when variable) before calculating those scenarios. The hour convention remains conditional. Chose Dublin grid project, Virginia and TSMC for context. Rejected comparing Indian or Singaporean capacity announcements with actual Irish meter totals. No inference of AI exposure or estimates of policy impact.

From the directory run `python3 check.py` and compare stdout with `results.txt`. Standard library, no network. Input dates are start inclusive, end exclusive. GWh are reported or approximate values. All stress and assumed maximum MW are scenarios. Output energies are MWh. Divide by 1,000 for the paper. Variables postMin and postMax use a constant host. variableMax uses equal mean but unknown coincidence. The annual Irish row ignores quarterly information by design. Enumeration compares direct dispatch to the analytical bounds, including equality whenever the endpoint profiles are representable on the small grid. For the PDF run `pdflatex -halt-on-error paper.tex` twice with Latin Modern, geometry, amsmath, amssymb, booktabs, hyperref and microtype installed.

## Public search log

Targeted discovery, without systematic-review coverage. Followed source pages and exact PDF locations listed above. Scope covered meter observations, planning, concentration, packaging and capacity definitions. Search strings included the following.

- site:cso.ie Data Centres Metered Electricity Consumption 2025 Ireland GWh quarterly 2025 2024 table
- site:imda.gov.sg Singapore green data centres roadmap energy consumption TWh percentage 2024 300MW installed 2025
- site:jlarc.virginia.gov data centers Virginia total electricity usage MWh 2023 peak power use 2024 report
- site:lbl.gov report data center energy US 2024 annual 176 TWh 2023 AI chips inference share servers 2026
- India data centres electricity consumption TWh MW actual 2025 data centres electricity government report official site:gov.in
- site:ema.gov.sg Singapore electricity consumption data centres 2025 GWh 2024 share Singapore actual data centres electricity response
- site:mddi.gov.sg data centres electricity consumption 2024 Singapore Singapore MW utilisation rate consumption GWh parliamentary
- site:eirgrid.ie data centres Ireland contracted demand MIC 2025 2024 large energy users table Dublin MW data centres growth Dublin 2024 transmission annual
- site:tsmc.com annual report 2025 CoWoS capacity packaging expansion advanced packaging supply chain AI 2025 annual report
- site:dominionenergy.com actual data center load MW connected data centers metered coincident peak 2025 energy consumption Virginia MW 2025
- site:imda.gov.sg 200 MW data centre second allocation 1.25 PUE Singapore 2025 capacity
- site:cru.ie data centre connection 2025 generation Dublin constrained capacity location 2025
- site:cso.ie Data Centres Metered Electricity Consumption 2025 Background Notes quarterly 15 minute allocation estimated
- site:mddi.gov.sg closing speech Digital Infrastructure Bill Tan Kiat How 2026 September 2026
- site:jtc.gov.sg Jurong Island data centre park investment 700 MW 2025 hectares land
- site:jlarc.virginia.gov data center concentration Northern Virginia percent 2024 facilities transmission investment lines costs
- site:eirgrid.ie Dublin data centres load constraints substation Dublin transmission investment substations 2025 electricity project
- site:investor.tsmc.com 2025 annual report advanced packaging facilities Taiwan Arizona investment 2025 CoWoS
- site:eirgrid.ie Powering Up Dublin 220kV kilometres underground electricity cables five 2025 investment Dublin
