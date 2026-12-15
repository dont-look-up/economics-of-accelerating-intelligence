# WP03-Q · Does faster displacement mean a longer wait for work?

**Quarterly evidence from South Africa, Europe and the Americas**

Research draft 0.2 · 15 December 2026 · Companion to [WP03-C](../calendar/)

[English paper, 38 pages](paper.pdf) · [Deutsche Forschungsergebnisse](DE.md) · [Claim ledger](claims.tsv) · [Criticism and response](response.md) · [Methods, variables and output guide](dictionary.md) · [Checks](checks.md) · [Sources](sources.md)

Suppose a programme receives the same total caseload in one year or five. Which entrants wait longer for their first recorded return to employment? A monthly US benchmark lets us change entry dates and observation frequency separately. Dated aggregate transitions in South Africa and the EU let us move the calendar experiment to other settings. Additional records in France and the City of Buenos Aires test whether current status carries enough information to predict a return.

- Five of 84 balanced US comparisons change sign across the primary frequency bridge. Moving entry dates accounts for all five. In a shorter design overlooking intermediate employment can itself change the sign.
- No uninterrupted South African or EU run in these extracts supports all 38 transitions of the full comparison. Yet for a 2016Q1 start, missing South African transitions affect only late arrivals that receive less weight under compression. Even with those dates unrestricted, one disputed row free and displayed percentages rounded, the common-law model gives a positive gap of at least 0.021 quarter counts per entrant. The aligned US endpoint result is −0.036. The US endpoint comparison here extends beyond the 84 balanced starts.
- That sign need not survive different transition laws across arrival groups, changes in compression dates or different treatments of duration. An actual three-wave city panel reveals intermediate employment and dependence on earlier status. Nonparticipation after unemployment also has a different composition from the overall nonparticipating population.

Positive means a longer wait under compression. These are **conditional calendar calculations**. The inputs describe labour force status in particular populations and survey designs. No data here identify who lost work because of artificial intelligence, whether hours fell within employment, how vacancies respond to additional entrants, or what happened between interviews. Overlapping windows do not supply independent observations. No result ranks countries.

## Reproduce

Work in `studies/wp03-speed/quarterly/` in the series checkout. Use Python 3.9 or newer with the standard library. The three sibling files [monthly data](../calendar/data/flows.csv), [manifest](../calendar/data/manifest.csv) and [benchmark](../calendar/results/primary.csv) are checked against hashes in [surveys.py](surveys.py). No live query, licensed microdata, download or random seed is required.

```sh
shasum -a 256 -c SHA256SUMS
python3 -B tests.py
python3 -B replicate.py
sh build-paper.sh
```

The standalone tests exercise small cases. The full replay reruns them, validates sources and protocols, and compares **11,022 rows in 48 CSV files** and **30 generated LaTeX inputs** byte for byte. Use `python3 -B replicate.py --write` only to replace calculated outputs deliberately. The source extracts remain unchanged. The final command also needs pdfLaTeX, the packages in the [series preamble](../../../publications/v02/preamble.tex) and write access to `build/`. It reruns replication and compiles [paper.tex](paper.tex) twice. Compare the resulting `build/paper.pdf` with the archived reading copy. Different TeX versions can change the PDF bytes. The checksums cover the distributed chapter excluding temporary build files and the checksum file itself.

## Study record

[Initial design](protocol.md) · [Sparse panels](panel-design.md) · [Quarterly annex](annex-design.md) · [Duration](duration-design.md) · [Prospective design](future-design.md) · [Additional checks after first results](audit-extension.md)

The five internal design records predate the main calculations. Source discovery had already exposed some values. The retrospective comparisons are labelled accordingly. None of these records is an externally timestamped registration. The separate [2025 scoring script](score2025.py) accepts only a subsequently checked Statistics South Africa extract in the documented schema. No 2025 result from that report is claimed here.

[Inputs](data/) · [Results](results/) · [Typesetting inputs](tables/) · [EU release register](eu-releases.tsv) · [Discovery queries](search.tsv) · [Returned references](screens.tsv)

The [reuse notes](sources.md) give source links and scope. Basic data come from the US Bureau of Labor Statistics via the series snapshot, Eurostat (© European Union, 2021–26), Insee (Source : Insee, enquête Emploi), Statistics South Africa and José Luis Díaz, *Población de Buenos Aires* 30, Cuadro 2, Dirección General de Estadística y Censos, Ciudad de Buenos Aires. These selections, reconstructions, calculations and interpretations are ours. Eurostat bears no responsibility for changes or analysis. Agency publications and source data retain their respective terms.
