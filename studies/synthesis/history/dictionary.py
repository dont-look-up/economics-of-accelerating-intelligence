"""One entry per public input table and arithmetic/graphic output. No private files."""
import csv
from pathlib import Path
import io

SCHEMA = """
data/countries,geography,historical name,Link decision and selected territorial cautions
data/coverage,extract,economy measure,All 259 years by population and numerator availability
data/employment_test,A8,column,One or two period differences in labour demand. Printed coefficients marginal errors and Wald test of their sum
data/frame,geography,economy,Selected WP01-G fields with World Bank labels and modern weights
data/india,A11,outcome,Round two treatment estimate standard error and control mean as proportions
data/labour,extract,economy year,Exact workforce ratios and stock densities per thousand sector workers
data/line,extract,economy year,Main lines per thousand people
data/net,extract,economy year,US internet users per thousand people
data/occupations,A5,survey year,Service occupation hours as percent of US sample hours
data/parishes,A1 A2,edition,Seasonal means as proportions and sample sizes
data/pc,extract,economy year,Personal computers per thousand people
data/philippines,B9,year category,Nominal sales in million US dollars and persons employed
data/power,extract,economy year,Annual gross electricity production in kWh per person
data/reconciliation,extract,economy,Annual employment accounting flags and maximum discrepancy in people
data/source_counts,extract,source field,Nonmissing raw observations before code or population screens
data/tractor,extract,economy year,Farm tractors per thousand people
tables/all_dates,sensitivity,economy start,All five-year PC versus tractor windows by denominator and unusual dates
tables/bsp_allocation,services,basis K,US-assigned labour in persons by year and changes by ratio stability
tables/bsp_bracket,accounting,ledger,Bounds and one rational upper witness on the sign reversal radius
tables/bsp_ledger,accounting,r year category,Exactly reconciled example including exact assigned persons by category and at national r
tables/bsp_witness,accounting,r,Assignment changes and induced national ratios in the example
tables/bsp_check,services,year field,Industry total versus sum of categories at printed precision
tables/bsp_detail,services,category K,Category extremes of levels and change with stable or varying ratio
tables/bsp_graph,graphics,group K,Figure 4 change in thousands under stable ratios
tables/bsp_shares,services,year,Shares in percent and persons at uniform attribution across total sales
tables/bsp_thresholds,services,basis measure rule,First K permitting a nonpositive assigned change under each restriction
tables/by_economy,sensitivity,unit screen economy,Within-economy test of a fixed ratio of capacities
tables/calendar_change,sensitivity,economy,Change in the log growth difference between two adjacent windows
tables/censored,sensitivity,economy model floor,Conditional durations and years saved for two upper reaches
tables/censored_counts,sensitivity,model floor criterion,Membership and conditional count limits
tables/chain_members,bounds,panel unit lag,Members with at least one edge
tables/chains,bounds,panel unit lag rate economy,Observed leads and lower bounds on compulsory leads for each economy
tables/common_four,sensitivity,economy comparator,First five-year endpoints present in all four series
tables/covariance,arithmetic,source,Unrestricted covariance diagnostics including last-digit sensitivities
tables/coverage_by_group,coverage_report,level label stage,Modern population employment and current-dollar output coverage
tables/differences,durations,threshold comparator economy,Difference in years among jointly completed passages
tables/drop_largest,durations,threshold comparator deletion weight model criterion,Leave-largest-out comparison and ties
tables/episodes,durations,threshold measure economy,Annual support and feasible passage durations by missingness rule
tables/fixed,durations,threshold comparator economy,Change when population held at first recorded lower reach
tables/fixed_counts,durations,threshold comparator,Retention and classification changes at fixed population
tables/flows,arithmetic,restriction endpoint,Constructive potential-outcome assignment per thousand women
tables/frontier,thresholds,unit lag critical ratio,Each jump in the equal-economy lower bound
tables/geography,coverage_report,economy,Country probe status and central results for all matched codes
tables/group_check,arithmetic,source,Feasibility of a conditional interpretation of published group levels
tables/implied,arithmetic,column,Sum Wald standard error implied correlation t interval and F-tail rounding
tables/joint,bounds,panel unit lag rate,Cross-economy totals using identical reports at shared dates
tables/occupation_rates,arithmetic,interval,US service share change in percentage points per survey year
tables/phase_counts,durations,phase risk,Calendar thinning summary
tables/phases,durations,phase economy,Joint passage status at each observation phase
tables/probe_radius,thresholds,unit lag probe,Single-economy threshold and lower share at 20 percent
tables/probes,durations,economy,Primary event status confirmation dates and feasible durations
tables/reach,durations,threshold comparator sample,Country membership by eligibility or omission
tables/reporting,sensitivity,sample unit error,Guaranteed individual leads and critical relative errors
tables/saturation,sensitivity,unit screen,Common-capacity-ratio feasibility and binding observations
tables/screen_dates,sensitivity,screen window,Direction after excluding windows containing unusual values
tables/seasonal,arithmetic,edition,Paired and unmatched parish diagnostics
tables/shares,durations,threshold comparator sample weight model criterion,Sharp share limits and support rule
tables/states,sensitivity,PC state tractor state,All combinations including empty cells
tables/support,durations,threshold measure,Status counts and observation years
tables/thresholds,thresholds,unit lag weight deletion,First error at which at most half the weighted changes must be positive
tables/unusual,sensitivity,economy measure year flag,Unusual adjacent observations with numerator ratios
tables/website,durations,measure,US reproduction of informal telephone and internet duration claims
tables/window_coverage,windows,economy comparator,Number of possible starts without outcome matching
tables/window_members,windows,comparator sample,Names of matched codes
tables/window_stats,windows,comparator sample,Direction counts and empirical quantiles of log differences
tables/window_weights,windows,comparator sample scheme weight,Rematched or restricted sample with weighted share of leads
tables/windows,windows,comparator sample economy,Five-year comparisons and conditional calendar and band tests
tables/workforce_counts,sensitivity,sample,Within-calendar denominator comparison counts and medians
"""

def generate(root):
    rows=[]
    for line in SCHEMA.strip().splitlines():
        label,origin,key,meaning=line.split(',')
        path=root/(label+'.csv')
        with path.open(newline='',encoding='utf8') as f:
            table=csv.reader(f)
            columns=next(table)
            assert len(set(columns))==len(columns)
            size=0
            for entry in table:
                assert len(entry)==len(columns),path
                size+=1
        rows.append([label+'.csv',origin,key,size,meaning,' '.join(columns)])
    present={p.relative_to(root).as_posix() for sub in ('data','tables') for p in (root/sub).glob('*.csv')}
    assert len(rows)==len(present) and {r[0] for r in rows}==present
    out=io.StringIO()
    writer=csv.writer(out,delimiter='\t',lineterminator='\n')
    writer.writerow(['file','origin','row_unit','records','description','ordered_fields'])
    writer.writerows(rows)
    return out.getvalue()

if __name__=='__main__':
    print(generate(Path(__file__).resolve().parent),end='')
