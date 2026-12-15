"""Generate a data dictionary and test each primary key. All field order and counts are read."""
from pathlib import Path
import csv
import io

# Unique keys, producers and meanings. All assumptions remain in the text or protocols.
SCHEMA = """
coverage|WP01-G|code|2024 national and world counts in persons, employees and self-employed combined, and GDP in current US dollars
data/br_enterprises|B1-B3 locators|year size|TIC Empresas percentages. H9 for all in frame, HR, workflow and movement among users, IT area responses and specialists without an IT area
data/ca_labour|A16 locators|naics july|First July tables, seasonally adjusted payroll and vacancy counts in thousands with their published growth and vacancy rates
data/ca_plans|A6|level id year|Q3 CSBC percentage intending to use AI for production over the coming year. For size read Table 4 per errata
data/ca_responses|A1 A2 A4 A5|year quarter|Employment, magnitude of task reductions and changes in business practices per 100 users in Q2 or planners in Q3
data/ca_training_2026|A3|size|Q2 2026 staff and executive training, hiring and consultants per 100 users
data/ca_use|A8 A1-A3|level id year|Q2 CSBC percentage using AI for production over the preceding year with tracker grades
data/ca_waves|A1-A6|year quarter|Collection dates, sampled and responding units, overall use or plan percentages
data/china|C1 C2 locators|scope field|HR deployment, response counts and turnover, separate staffing and tertiary enterprise statistics, units per row
data/locators.tsv|transcription|id|Observation locations, units, identifiers for retrieved items or indexed hits
data/us_attribution|U1 U2|wave weight period|Employment change attributed to AI per 100 users or their employment, reported standard errors in points when present
data/us_controls|U2|outcome|Published regression coefficients in points, use indicator SE in proportion units, reported mean percent
data/us_outcomes|U2|status|Firm-weighted share of each recent status and conditional outcome percentages
india/counts|I1-I3|variable|Unweighted cases by variable and code from the public data dictionary. Never population estimates
india/locators.tsv|I1-I3|variable|World Bank public variable pages and corresponding retrieval identifiers
monthly/locators.tsv|A16|month table|Initial release date, table, URL, retrieval and discovery keys
monthly/sector|A16|naics month|Seasonally adjusted monthly fields in thousands or percent. Same-release prior-year comparator for SEPH only
sources/access.tsv|search record|id|Source lookups with observed retrieval and analytic disposition
sources/br_fields|B5-B8|year|Completed interviews, response percentage and Internet coverage in the Brazilian frame
sources/checks|A1-A5|series id year|Official use and plan values in percent for checking and earlier-vintage estimation. U_alt identifies a conflicting assignment
sources/errata.tsv|reading log|record field|Publication or input discrepancy, retained interpretation and effect
sources/references.tsv|source register|id|Linked work with scope and access depth, institutional note and retrieval key
sources/screen.tsv|search record|hit|Rank within returned batch, exact URL, earlier occurrence and disposition
sources/search.tsv|search record|batch|Batches of query strings and counts of hits in the retrieval window
forward/labour_issue|issue|group series weight omit naics|2027 Q3 outcome forecasts in points by industry under six fixed methods. Includes scoring weights and mean 2026 vacancy rate
forward/labour_models|issue|group series weight omit model|Coefficients fitted using the 2026 cross-section. Plan coefficient is per ten plan points
forward/labour_template|issue|naics month|Blank 2027 first-release reporting form, counts in thousands and rates in percent
forward/use_issue|issue|level id|Q2 2027 forecasts of AI use in percent, constrained to the unit interval on the proportion scale
forward/use_template|issue|level id|Blank Q2 2027 first-release form, values in percent
tables/br_change|applications|size kind|2024 to 2025 reach changes and contributions in points, with rounding limits
tables/br_fieldwork|fieldwork|year fraction|Conditional and eligible rates in percent under alternative specialist reach and Internet coverage
tables/br_precision|fieldwork|series|Hypothetical simple-sampling SE and half-width in points and common sample-size multiplier to equal the absolute gain
tables/br_reach|applications|year size kind|Reported use, conditional item use and implied reach over all in frame, percent including rounding limits
tables/br_route|applications|year size|Published percentage, eligibility under two IT-screen conventions, inferred rates among eligible and rounding limits
tables/br_route_change|applications|size|2024 to 2025 total change and midpoint allocation in points, threshold outside the 2024 gate in percent
tables/br_support|fieldwork|fraction0 fraction1|2024 to 2025 change among eligible in points at displayed centres, extrema over Internet overlap
tables/ca_blends|transfer|group screen weight series baseline omit|After-the-fact convex mixtures. Forecast cross-products, derivative, mixture weights and gains over nested baseline
tables/ca_countercase|countercase|group screen weight series omit|Contemporaneous intercept correction, then separate adverse constraints under vacancy display rounding
tables/ca_csls|comparisons|order origin|Reproduced rank and gain correlations and range in points, corresponding CSLS estimates and alternative correlations
tables/ca_cycle|cycle|group screen weight exposure controls|Industry slopes for the change in Q3 vacancy rates ending 2026, single-deletion limits and held-out losses in points
tables/ca_cycle_folds|cycle|group screen weight exposure controls omitted|Predicted and observed changes in points for the omitted sector with exposure coefficient from the other sectors
tables/ca_direct|incidence|year quarter item|Published or derived conditional percentages or balances, products and sensitivity redistributing unsure responses
tables/ca_direct_change|incidence|quarter item|2024 to 2025 conditional and frame changes in points, last two terms split the latter
tables/ca_direct_stress|incidence|year|Unknown-base percentage erasing balance and minimum overlap between moderate or large task reduction and unchanged or nondeclining employment
tables/ca_expectations|comparisons|year|Q3 plan prevalence, total-employment expectations and intended practices per 100 planners, including a secondary 2026 estimate
tables/ca_forecast_cells|timing|order level id origin forecast|Prior use, plan, later use and prediction percentages, error in points. Letter follows the destination cell even in reversed sensitivity
tables/ca_forecast_pairs|timing|order group weight origin comparison|Plan MAE advantage over the named comparison in points, extremes after paired single deletions
tables/ca_forecasts|timing|order group weight origin forecast|Use prediction scores and sign counts. Above denotes observed greater than predicted
tables/ca_growth|timing|naics origin|Fixed payroll weight and revision in thousands, arithmetic and published growth in percent, log points and vacancy rate change in points
tables/ca_plan_match|incidence|origin item base|Intended and reported practice or employment values in percent or balance points. Error advantage over persistence in points
tables/ca_projection|cycle|group screen weight exposure|Raw slope split by the earlier cycle, explained exposure variance fraction, partial slope and zero-covariance radius
tables/ca_slopes|timing|order group weight series origin predictor window|July slopes, omission extrema and associated industries, minimum level perturbations in predictor points
tables/ca_training|incidence|size item|2026 use and staff practices, conditional and implied frame rates in percent
tables/ca_transfer|transfer|group screen weight series model|Estimated coefficients and Q3 2026 forecast losses for complete fits, invalid rate predictions counted
tables/ca_transfer_cases|transfer|group screen weight series model naics|Industry forecast under full training, target, residual and implied rate percent if relevant
tables/ca_transfer_pairs|transfer|group screen weight series baseline omit|MAE and RMSE advantage of adding the plan, refitting and rescoring after each deletion
tables/ca_windows|incidence|origin|Possible time-window overlap in days, differences in points and required conversion among undecided as a percentage
tables/cn_count_stress|panels|n_active0 n_active1 paired_active0 paired_active1|Contributions among all 81 one-count departures, expressed as percentages of the full rise
tables/cn_counts|panels|sample wave|Feasible integer active counts and implied percentages under equal weight and one-decimal reporting
tables/cn_decomposition|panels|basis allocation|Full gain and its three terms in points, share from matched changes in percent and matched weight needed for half the gain
tables/cn_groups|panels|sample|Initial and final counts and rates, sample weights in percent, changes and contributions in points. Nested groups overlap
tables/cn_paths|panels|temporary returners|Three-wave balanced histories by path 010 and 101 counts, attainable middle range and number of distinct count vectors
tables/cn_switches|panels|sample entry exit|Endpoint disagreements and conditional two-sided fair-direction probability
tables/coverage|geography|set|Shares of available 2024 world totals in percent by country grouping
tables/in_cases|routing|variable|Counts in binary items, all coded answers versus known yes and no
tables/in_route|routing|pair deviations|Union and overlap counts and percentage missed by first item under alternative restrictions
tables/in_union|routing|pair union_n|All feasible union counts, cells of the two-by-two table, route discrepancy, share missed by first item
tables/in_weights|routing|contrast assumption|Smallest weight ratio allowing equal affirmative counts and the cases supporting the threshold
tables/mo_grid|months|group weight series screen window plan_year end_year|Average monthly slopes in matched calendar windows and contributions using common sector support
tables/mo_history|months|group weight series screen plan_year end|Annual changes by end month at fixed plans, slopes and vacancy ratio decomposition with omitted codes
tables/mo_quarters|months|group weight series screen plan_year quarter|Monthly count, minimum sector support, sign frequencies and mean slopes in each quarter
tables/mo_split|months|group weight series screen window|Slope change split between calendar and planning profile, holding support constant within each window
tables/us_incidence|incidence|wave weight period|Any reported staffing change, signed balance and required ratio of mean loss to mean gain for a tie
tables/us_precision|incidence|weight|Adding-up covariance in squared points and correlation, SE sensitivities and normal-reference endpoints in points
tables/us_profiles|incidence|outcome|Reported means, mixture reconstruction and limits in percent, raw and adjusted gaps and indicator standard error in points
"""


def generate(root):
    found=[]
    for row in SCHEMA.strip().splitlines():
        short,origin,key,note=row.split('|')
        rel=short if short.endswith('.tsv') else short+'.csv'
        with (root/rel).open(newline='',encoding='utf8') as f:
            it=csv.reader(f,delimiter='\t' if short.endswith('.tsv') else ',')
            names=next(it)
            assert len(set(names))==len(names) and all(names)
            positions=[names.index(k) for k in key.split()]
            seen=set()
            for values in it:
                assert len(values)==len(names),rel
                idx=tuple(values[k] for k in positions)
                assert idx not in seen and all(idx),(rel,idx)
                seen.add(idx)
        found.append([rel,origin,key,len(seen),note,' '.join(names)])
    files={str(p.relative_to(root)) for d in ('data','monthly','india','sources','forward','tables')
           for p in (root/d).iterdir() if p.suffix in ('.csv','.tsv')}
    files.add('coverage.csv')
    assert files=={r[0] for r in found} and len(found)==len(files)
    stream=io.StringIO()
    writer=csv.writer(stream,delimiter='\t',lineterminator='\n')
    writer.writerow(['file','origin','unique_key','rows','interpretation','ordered_fields'])
    writer.writerows(found)
    return stream.getvalue()


if __name__=='__main__':
    print(generate(Path(__file__).resolve().parent),end='')
