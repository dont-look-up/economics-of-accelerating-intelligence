# Independent audit · WP02-P

The design and original tables were the only study inputs. Run `python3 audit.py /path/to/upstream`. For each available pair I separately averaged the log of each monthly arithmetic daily index mean, differenced the windows, then subtracted the comparator change. Country log contrasts enter with equal weight. Assertions appended after reconstruction guard the two estimates.

## Results

|Window|AU|CA|DE|FR|GB|US|Mean log contrast|Percent change in relative index|Leave-one-out (%)|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|2022 Q3 to 2026 Q3|−.35375|−.35439|−.42608|−.26901|−.23458|−.35626|−.3323445|−28.276|−29.665 to −26.919|
|2022 Q1 to Q3|−.23582|−.24235|−.14564|−.09957|−.09407|−.19950|−.1694917|−15.591|−16.854 to −14.352|

All six relative movements are negative in both rows. In France pre-launch software actually increased (+.02745 log units) but installation grew more (+.12702). All six installation indices dropped over the main horizon. The comparator itself moves substantially. Software versus installation stock contrasts are −44.40% and −11.33%. The corresponding new-posting contrasts against construction are −18.62% and −12.96%, against production −16.70% and −15.90%. Both alternatives preserve negative leave-one-out means for both series. GB's main new-posting contrast turns positive against both. Driving covers only GB and US and pre-event signs differ. Never claim uniform robustness across every country and comparator.

## Qualifications

- All country and sector date pairs are complete over the protocol interval with initial indices 100. There are 27 common sector names including software. The English labels are identical. The occupation examples in jobs.csv support the proposed labels but cannot verify stable task composition. The 147 nonpositive daily values concern only other 2020 new-posting series in AU, FR and GB. Preserve those flags and check monthly support before logging. The sector header alone does not establish seasonal adjustment or the seven-day construction. Verify against original metadata.
- October–November includes 30 November. The Q1–Q3 contrast avoids that ambiguity. October alone relative to Q3 yields −11.787% across the six markets. September–October yields −8.452% but shares September with Q3. The four years from Q3 2022 include pre-launch months. Do not compare magnitudes as rates for equivalent intervals. A retrospectively seasonally adjusted pre-period may reflect later information.
- Daily overlapping windows, shared platform rules and synchronized hiring cycles invalidate independent-day inference. The aggregate contains the focal category and total postings can include new ones. These checks are correlated. AI shares run only through October 2026 for these countries and cannot measure sectoral adoption.
- The robust finding is a relative recruitment correction already visible before public release in this vintage. This challenges an exclusively post-release onset for that advertising ratio. Independent recruitment archives, stable employer-weighted histories and direct hires could overturn its interpretation as a broader labor-demand signal. Historical-vintage revisions or a classification break could undermine the timing comparison itself. An incremental AI effect requires separate evidence on differential adoption and counterfactual hiring.
