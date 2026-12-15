"""Document every input and result field. Test the keys, inventory and domains."""
import argparse
from common import BASE, INPUT, RESULTS, make, read, require, compare, sha

# Filename, script, key(s), row contents. All quantities annual unless explicitly identified.
FILES = """annual attributes year+code Labor model, 2004–26 including projections
areas extract code WP01-G frame including world denominators
bank attributes item+code+year WDI auxiliary series, see indicators.csv for units
benefits extract code+item+year ILO SDG 1.3.1 unemployment and injury
exposure extract code WP01-X occupation record year and quality
fdi attributes code UNCTAD WIR 2025 annex table 2 comparison
historical attributes code SYN-H eligible PC and tractor window counts
history extract code SYN-H first common PC and tractor comparison
informality extract code+year National SDG 8.3.1 informal share
live attributes code Labor model roster on ILO web page at retrieval
model extract code ILO model 2024 levels, November 2024
modern extract code ILO model 2024 employment, November 2026
mongolia vintage issue+year+indicator Sectoral and total informal rates in Mongolia
origins extract year+sigma+code WP05-I changes by producer across three sectors
previous vintage code+year+item Earlier SDG mirror of unemployment and informal rates
releases extract concept Pinned DDF concept metadata
roster extract area ILO subregion rosters inherited from WP01-G
world extract mass Published WP01-G world totals
agreement diagnostics version+grid_pp+point 22-row policy bounds imposing national rates
annual_trials overlap year+trial Three consistency checks within one historical release
attribution descriptive mass+gate Average loss over all gate orders
balances diagnostics area+field Reconciliation within 20 subregions
cases descriptive axis+level+side Largest known workforce by selection
certified certify method+slack_pp+sample+endpoint Exact overlapping bounds and failures
coded weights mask+item+category Missing, zero, interior or 100 percent
compatibility primary version+area Minimum national rate band in a disjoint row
complements overlap year World less BRICS 5 and their stated complement
complete descriptive axis+level+mask Profile completion within reporting sets
coverage primary mask Modern direct coverage and two employment ranges
dates pivotal method+sample+endpoint Alternative screens and recent set under other systems
dominance weights omission+mask+mass Fixed and rebased coverage
endpoints diagnostics mask+area Jointly attainable counts in 22 disjoint rows
frame descriptive code Named areas and missing layers
gaps weights mass Direct and published world levels
geography_checks diagnostics check+field Subtraction and additivity
groups descriptive axis+level+mask Coverage within each stratum and weight type
hypotheses overlap area Aggregate membership hypotheses
leaders descriptive mass+rank Four largest areas by denominator
mongolia_gap diagnostics reconstruction Inferred informal share versus national release
network incidence year+sigma+outcome Changes by producer set under the same order
network_drops incidence year+sigma+outcome+omit Removing origins from both reports
network_omissions incidence year+sigma+outcome+code Omitted origin and failing requirements
network_signs incidence year+sigma+outcome+mask Signs in all masks with measured outcomes
omitted_risk diagnostics mask+selected_endpoint+omission_risk 22-row risks with coupled complements
partitions primary scheme+mask+endpoint Regional experiments
profile descriptive code Main and alternative stratifiers
rates diagnostics area Aggregate rate test
reconciled weights mask+issue Regionally reconciled employment
rejections diagnostics version+grid_pp+area Failing disjoint restrictions
reporting primary mask+year+sigma Sum of available WP05-I outcomes
reversions overlap code Candidate model income assignments
revision vintage item+year Differences between SDG mirrors
risk diagnostics case+risk Incidence sensitivity at 84-row endpoints
robust diagnostics lower_group+other+gap_pp Uniform opposite-sign conditions
roster_trials overlap variant+area Alternative membership audits
signatures descriptive gates Exact disjoint membership patterns
signed short_proof sample Two sufficient arithmetic inequalities
signed_terms short_proof mask+label Terms of each arithmetic proof
single pivotal extra Core plus each extra margin alone
slack slack movable+sample+target_pp Minimum margin tolerance at policy boundary
small small_sets rows+sample Selected pairs and triples of extra rows
status primary mask+endpoint 22-row feasible formal composition and payment results
unmatched descriptive code+file Auxiliary records outside the roster
vintage_radius vintage issue+window National-rate feasibility under alternative vintages
vintage_support vintage item+sign+year Earlier and later sample composition"""

D = {}
def terms(unit,text,scope='*'):
    for line in text.strip().splitlines():
        field,note=line.strip().split(' ',1)
        require((scope,field) not in D,'duplicate definition '+line)
        D[scope,field]=unit,note

terms('label',"""code Canonical reporting code, aggregate also allowed in source tables
raw Unmodified source code
name Published area or group name
wdi WDI economy name
region Published area grouping
label Alternate source label if present
wdi_income_group World Bank FY27 classification in the contemporary frame
mass Denominator type
item Indicator or profile dimension
quality WP01-X reliability category
category Partition based on record contents
income Source income band
indicator Activity classification within informal employment
concept DDF series code
concept_label Concept title and recorded issue
last_update Timestamp from the archived concept file
collection ILO collection
area Aggregate code or disjoint row after separating China and India
members Space-separated area codes
version Latest 2019–24 rate or 2024 only (strict)
trial Membership alternative
gate One condition among A X T U
field Labor quantity tested
suppressed_or_absent Missing areas, empty if none
axis Context or reporting dimension
level Stratum or contextual screen
side In or out for cases, low or high endpoint otherwise
method Margin system or survey variant in methods.md
status Sharp solution or infeasible problem
sample Selected reporting group
mask Reporting requirements together or a specific relaxation
endpoint Minimum or maximum formal share
point Lower or upper end
omission Removed reporting set
omit Removed origin(s)
selected Codes selected within the region
unknown Codes with missing labor levels
group Unique reporting group
model_group ILO detail area
measured Direct levels available, P population E employment G GDP
gates A X T U H present, concatenated in that order
X_quality Occupational reliability
T Outcome present, missing coefficients or outside the chain
H Paired window or historical exclusion
largest_in Largest retained workforce by later employment
largest_out Largest omitted workforce by later employment
without_level Labels without this weight
check Additivity or subtraction check
description Published group label
hypothesis First of the nested 84, 86, 87 sets containing the proposed row
reconstruction Candidate income hypothesis
outcome emp persons or pay employee compensation
remove_any Fewest origins to drop to reverse full sign, or impossible
remove_outside Fewest non-AXTU origins to drop to reverse full sign, or impossible
restore Fewest omissions to restore the wider sign
required Omitted origins necessary individually to recover wider sign
sufficient Omitted origins sufficient individually to recover wider sign
robust Omitted origins sufficient even with arbitrary other restorations
failing Absent requirements among A X T U
selected_endpoint Included composition with complementary remainder fixed
scheme World total, 20 regions or 22 split groups
stock_raw Direction of FDI stock imbalance, tie or incomplete
issue Issue or named country-exclusion scenario
live Retrieved ILO income group
modern Contemporary frame plus Taiwan and Western Sahara assumptions
FY25 Reverse subsequent World Bank reclassifications
FY25V FY25 with ILO website value for Venezuela
case Selected set and 84-row endpoint
lower_group Sample required to achieve the positive gap
other Sample required to achieve the opposite gap
variant Candidate roster, larger expands G20 and BRICS tests
formal_side Direction of bound on the formal share
term Count or difference in the hand proof
extra Extra aggregate pair
movable Informal entries allowed to vary beyond rounding
binding Movable bounds tight at this witness, + upper and − lower
used Movable constraints with positive dual weight
rows Extra rows joined to the core
file Source classification
reason Exclusion from named frame
window Latest 2019–24 or strictly 2024
lost Selected labels only in earlier issue
added Selected labels only in later issue
inward_flags b asset/liability c estimate d directional conversion, blank unmarked
outward_flags Same definitions on outward stock""")
terms('flag',"""A Microsoft Q2 2026 entry
shared_earlier Shared value in earlier use series
prior_model Country observed in older labor file
strict Recent AXTU
earlier_pool Earlier shared value flag
matched All three membership checks pass
in_main AXTU member
flip Opposite unambiguous signs
US_in US outcome retained
opposite Opposite sign to reference
risk_possible Uniform risk interval nonempty
budget_possible Uniform budget interval nonempty
core_positive Gap in 47 strictly positive at lower endpoint
strict_negative Gap in 27 strictly negative at upper endpoint
core_gain_or_strict_loss Sign in the tested direction""")
terms('flag','main In AXTU','frame')
terms('year',"""year Reference year or first admissible year
first PC year in paired historical comparison
X_year Year of occupational observation
U_year Latest unemployment ratio in window
informal_year Latest national informal rate in window
outage_year Latest outage survey in window
injury_year Latest injury rate in window
insurance_year Latest ASPIRE measure in window""")
terms('count',"""n Units in this sample, group or check
labels Members of the reporting set
sheet WIR annex table 2 sheet number
pc_starts Eligible PC starts
old_starts Eligible tractor starts
joint_starts Common PC and tractor starts
orders Orders of restrictions
n_rules Inequalities excluding variable nonnegativity
n_dual Nonzero dual multipliers
old_n Selected countries with older measured employment
missing Named areas lacking the weight
rank Rank by direct level, descending
n_all Origins with the outcome
n_main AXTU origins with the outcome
n_emp Retained employment origins
n_pay Retained compensation origins
old Records in earlier issue
new Records in later issue
shared Records in both
old_only Records unique to earlier
new_only Records unique to later
changed Pairs with distinct values
areas Movable informal margins
earlier Selected in earlier mirror
later Selected in later mirror""")
terms('count','named Named national constraints','vintage_radius')
terms('label','missing Missing requirements for the illustrative case','cases')
for stem in ('groups','complete'):
    terms('count','selected Units satisfying requirement within this subtotal',stem)
terms('label','label Row or country whose quantity enters the proof','signed_terms')
terms('label','sign All entries or positive entries only','vintage_support')
terms('sign','sign Minus one, zero or one with 1e-8 dead zone in outcome units','network_signs')
terms('persons','mass Sum of disjoint labor margins in this issue','reconciled')
terms('indicator unit','value WDI quantity as in indicators.csv','bank')
terms('persons','value Count before applying sign','signed_terms')
terms('integer','coefficient Sign of the term','signed_terms')

terms('persons',"""E Employed aged 15+
I Informal employment
F Employment less informal employment
youthE Employed aged 15–24
Unemployed Unemployed aged 15+
employment 2024 employment from later model
population 2024 residents
persons Employment in named unit or group
aggregate Modeled labor total
named Sum of printed member levels
residual Aggregate less individual sum
radius Half-person rounding envelope
old_direct Older employment with printed national levels
old_lo Lower supported employment in earlier model
old_hi Upper supported employment in earlier model
modern_lo Lower supported employment in later model
modern_hi Upper supported employment in later model
E_lo Minimum selected employment
E_hi Maximum selected employment
F_min Smallest selected formal count
F_max Largest selected formal count
I_min Smallest selected informal count
I_max Largest selected informal count
gap Signed closure residual
I_center Center of inferred Mongolian informal level
E_center Printed Mongolian employment
E_ceil Maximum from national and group bounds
emp Change per initial USD million of investment
lower Smallest selected employment
upper Largest selected employment
excess_F Forced formal count exceeding row capacity
excess_I Forced informal count exceeding row capacity
workers Sum of printed selected employment
radius_E Rounding allowance on employment
informal_bound Informal bound before rounding
radius_I Rounding allowance on informal bound""")
terms('current USD','gdp GDP in 2024 at current exchange rates')
terms('USD million','pay Change in employee compensation per initial USD million')
for key in ('E','Unemployed','youthE'):
    for suffix,phrase in [('gap','aggregate less implied count'),('tol','allowed rounding radius'),
                          ('tolerance','allowed rounding radius'),('residual','world minus BRICS and its reported complement'),
                          ('CAF_gap','same residual less Central African Republic')]:
        terms('persons',key+'_'+suffix+' '+key+' '+phrase)
for key,unit in [('population','persons'),('employment','persons'),('gdp','current USD')]:
    for suffix,u,comment in [('n','count','with weight'),('s','count','selected with weight'),
            ('total',unit,'total within group'),('keep',unit,'retained within group'),
            ('pct','percent','retained of measured group'),('world','percent','covered versus published world'),
            ('named','percent','covered versus measured named total')]:
        terms(u,key+'_'+suffix+' '+key+' '+comment)
terms('outcome unit',"""all_change Sum for all measured origins
US US component alone
selected_change AXTU components summed
excluded_sum Omitted origins taken together
add_CHN AXTU with only China restored
least_with_CHN Minimum superset sum containing AXTU and China
most_with_CHN Maximum superset sum containing AXTU and China
no_CHN All measured except China
no_MAR All measured except Morocco
broader Remaining measured origins after common deletion
main Remaining AXTU origins after common deletion
change Individual origin contribution""")
terms('weight unit',"""world Published benchmark
min_removed Smallest marginal deletion
avg_removed Mean marginal deletion
max_removed Largest marginal deletion
old_weight Weight of omitted set
known Sum of named records
published Published world level
difference World less known sum
amount Measured country level""")
terms('percentage points',"""grid_pp Tested common slack in national rates
reach_pp Formal minus portable reach
relief_pp Formal minus portable relief
slack_pp National rate allowance, minimum in compatibility.csv
minimum_pp Smallest feasible common error
outside_tolerance_pp Lower bound for Mongolia less national rate
first_feasible_pp First feasible national slack
world_reach_pp World gap in reach
world_relief_pp World gap in relief
rate_minus_level_pct Published rate minus ratio of printed levels times 100
largest_pp Largest absolute revision among common entries
gap_pp Required advantage in each direction
core_relief_pp Minimum funded difference in AXTU
strict_relief_pp Maximum funded difference under the recent screen
target_pp Size of the favored advantage at the boundary
exact_pp Exact rational error threshold in points""")
terms('percent',"""pct Published rate
formal Selected formal share
avg_pct_named Mean marginal loss relative to known total
avg_pct_world Mean marginal loss relative to published world
formal_share Formal share of selected employment
pct_n Fraction of labels retained
old_world Direct earlier employment versus published world
fixed Coverage versus original world
rest_world Coverage versus world less deleted set
rest_named Coverage versus named total less deleted set
U_pct Most recent unemployment benefit ratio
informal_pct Most recent national informal rate
pct_missing World gap versus world total
world_pct Named weight divided by world total
lower_rate Outer lower bound on Mongolian informal share
upper_rate Outer upper bound on Mongolian informal share
national_pct Later Mongolian national rate
included_pct Displacement risk inside selected set
omitted_pct Displacement risk outside
world_F Total formal share among the displaced
young_pct Persons under 15 among residents
older_pct Persons aged 65+ among residents
services_pct Service exports among exports of goods and services
ict_pct ICT service exports among services exports
access_pct Electricity access among residents
outage_pct Responding firms experiencing outages
injury_pct Injury protection ratio
insurance_pct Social insurance coverage in ASPIRE
youth_emp_pct Youth among employed persons in earlier model
lower_pct Minimum selected share of reconciled employment
upper_pct Maximum selected share of reconciled employment
formal_pct Formal share at this endpoint, among displaced persons under risk changes
core_lower Minimum formal share in AXTU
strict_upper Maximum formal share under recent screen
formal_retained Share of world formal count included
informal_retained Share of world informal count included""")
terms('fraction','exact Exact formal share as integer ratio')
terms('elasticity','sigma Substitution across final order origins')
terms('relative risk',"""omission_risk Risk outside versus inside
risk Formal versus informal risk
pay_cross Formal relative risk at reach equality
relief_cross Formal relative risk at funded equality
risk_lo Lower boundary for uniform opposite rankings
risk_hi Upper boundary for uniform opposite rankings
reach_risk Formal to informal risk at reach equality
relief_risk Formal to informal risk at relief equality""")
terms('per unit shortfall',"""budget_lo Lower common budget boundary
budget_hi Upper common budget boundary""")
terms('stratum',"""income FY27 income group or unknown
informal Informal employment at least half
age Under-15 share at least 25% and age 65+ at least 15% as joint flags
services Service exports at least one quarter of goods and services exports
ip IP charges paid greater than received
stocks Inward or outward position larger by more than USD million
power Electricity access at least 99%
benefits Unemployment ratio at least 10%
ict ICT exports at least 10% of services
flow Positive net direct investment inflow relative to GDP
outages At least half the surveyed firms report outages
injury Injury protection ratio at least half
insurance ASPIRE social insurance at least a quarter
youthE Youth employment share at least the model world benchmark""",'profile')


def output():
    cols,files,paths=[],[],set()
    for spec in FILES.splitlines():
        stem,script,key,description=spec.split(' ',3)
        f=INPUT/(stem+'.csv')
        if not f.is_file():
            f=RESULTS/f.name
        require(f not in paths,'duplicate file')
        paths.add(f)
        label=f.relative_to(BASE).as_posix()
        r=read(f)
        require(len({tuple(x[k] for k in key.split('+')) for x in r})==len(r),'row collision '+label)
        files.append(dict(file=label,rows=len(r),key=key,script=script+'.py',
                          meaning=description,sha256=sha(f)))
        for field in r[0]:
            ident=(stem,field) if (stem,field) in D else ('*',field)
            unit,note=D[ident]
            vals=[x[field] for x in r if x[field]!='']
            if unit=='flag':
                require(set(vals)<={'0','1'}, 'flag outside support')
            if unit=='percent':
                require(all(0<=float(v)<=100.000001 for v in vals),'pct range '+field)
            cols.append(dict(file=label,field=field,unit=unit,definition=note,nonempty=len(vals)))
    require(paths==set(INPUT.glob('*.csv'))|set(RESULTS.glob('*.csv')),'unlisted table')
    require({r['item'] for r in read(INPUT/'bank.csv')}=={r['item'] for r in read(BASE/'indicators.csv')},
            'missing WDI definition')
    print(len(files),'tables,',len(cols),'field definitions checked')
    return dict(catalog=make(files),dictionary=make(cols))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    a=p.parse_args()
    for key,raw in output().items():
        compare(BASE/(key+'.csv'),raw,a.write)
