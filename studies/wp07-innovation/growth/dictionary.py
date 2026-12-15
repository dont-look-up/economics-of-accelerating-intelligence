"""Machine-readable definitions for all columns of synthetic outputs."""
import csv
from io import StringIO

from outputs import BASE,tabulate

FIELDS={}


def define(names,unit,definition):
    for name in names.split():
        if name in FIELDS:
            raise ValueError(f'duplicate field {name}')
        FIELDS[name]=(unit,definition)


define('q','elasticity','Frontier exponent in validated stock')
define('F','efficiency index','Hard upper bound or smooth frontier asymptote. inf denotes no ceiling')
define('tau','years','Proposal lag')
define('L','years','Installation lag')
define('mu','per year','Constant renewal intensity')
define('t year','years','Elapsed date or forward crossing origin, counted from initialization')
define('x x25','stock index','Validated stock at t, or at year 25 for x25')
define('K K25','efficiency index','Installed power-weighted efficiency at t, or at year 25 for K25')
define('log_rate','per year','Average log change in x from zero to t')
define('diff12_24 diff24_48','log units','Absolute log stock difference between the two named grids per year')
define('statistic','label','slope = derivative of x, log_slope = trailing one-year log change, transformed_slope = derivative of x^((1-lam)/2)')
define('target observed abs_error','statistic units','Analytical limit, simulated endpoint statistic or absolute difference as named. observed contains only simulated values')
define('rel_error','ratio','Simulated statistic divided by target minus one')
define('alternate_F','efficiency index','Twice undelayed x(25)^q, based on uncapped path')
define('hard_gap25','stock units','Maximum absolute x discrepancy on the complete grid through 25 against uncapped hard model')
define('smooth_gap25 terminal_smooth','log units','Log of uncapped terminal stock divided by smooth-ceiling stock for F=2U')
define('twice_smooth','log units','Log of uncapped terminal stock divided by smooth-ceiling stock for F=2H')
define('smooth_floor smooth_min','0 or 1','1 applies the smooth efficiency frontier or smooth production function respectively')
define('fixed uncapped','stock index','Validated stock at F=8 and infinity respectively')
define('rate_fixed rate_uncapped','100 log units','Trailing one-year change in log stock multiplied by 100, at F=8 and infinity respectively')
define('H','efficiency index','Last uncapped delayed target x(25-L)^q')
define('U','efficiency index','Contemporaneous uncapped x(25)^q')
for k,condition in [('equal','H'),('twice','2H'),('terminal','2U')]:
    for v,unit in [('K','efficiency units'),('x','stock units')]:
        define(f'{k}_{v}',unit,f'Max absolute {v} discrepancy on grid against uncapped reference, F={condition}')
define('euler2048','stock index','Euler year-25 stock at 2048 steps per year')
define('abs_log_difference','log units','Absolute log discrepancy of Euler and 48-step Runge-Kutta terminal stocks')
define('case','label','Capacity, transverse endpoint contact or proposal scarcity, varied via h')
define('j','integer','Deficit index, deficit=0.1 times 2^(-j)')
define('threshold','efficiency index','Local example uncapped delayed frontier at T=3')
define('h','stock units per year','Base verification throughput at full use')
define('deficit','efficiency units','Threshold minus imposed ceiling')
define('window_K window_x','years','Duration of strictly positive equipment or output loss through year 3')
for v,unit in [('x','stock units'),('K','efficiency units')]:
    define('loss_'+v,unit,'Uncapped minus capped terminal '+v+' at year 3')
    define('leading_'+v,unit,'Leading asymptotic term of terminal loss as deficit tends to zero')
    define('ratio_'+v,'ratio','Loss divided by leading term. Empty when both zero')
    define('order_'+v,'power','Log base two of previous/current loss. Empty at first or zero loss')
    define('err_'+v,unit,'Absolute discrepancy in loss from analytic result at deficit 0.1')
    for kind in ('capacity','contact'):
        define(kind+'_'+v,unit,f'{kind} example. Uncapped minus capped {v} at year 3')
define('measurement','label','One terminal observation of K or x')
define('bound','measurement units','Hypothetical absolute error radius applied to both candidates')
define('deficit_at_overlap','efficiency units','Frontier where loss equals twice the error bound. Empty if always overlapping')
define('feasible_max_deficit','efficiency units','Largest deficit allowed by F>=1')
define('can_distinguish_some','0 or 1','1 if some feasible deficit gives disjoint bounded-error intervals')
define('w','fraction','Mass on each of lags 1 and 3. Remaining mass on lag 2')
define('mean first','years','Mean lag or minimum lag of positive weight')
define('log_refinement','log units','Absolute change in log x25 for 128 vs 256 steps per year, or 48 vs 96 in duration')
define('end','years','Last fine-grid date. Stop at first gridpoint covering year 25 and the last crossing, or at 55')
for origin in (0,5,10,20):
    define(f'lower_H{origin} upper_H{origin}','years',f'Monotone endpoint bounds on H{origin} at 4096 steps per year')
    define(f'H{origin}','years',f'Elapsed time to double beginning at year {origin}. Empty if censored at year 55')
    define(f'diff{origin}','years',f'Absolute grid difference for H{origin}. Empty if censored')
define('H_limit','years','Limit of elapsed doubling time as origin increases. inf denotes divergence')
define('double_log_rate','per year','Asymptotic log(log x) divided by elapsed time')
define('r rate150 error','per year','Positive characteristic root, simulated log slope in last year through 150, or absolute discrepancy')
define('C x150_normalized K150_normalized','normalized index','Predicted common limit, x exp(-rt), or (hK/r) exp(-rt), simulated at year 150')
define('max_relative','ratio','Maximum absolute relative deviation of the two normalized indices from C')
define('beta','elasticity','Spending cost exponent with respect to B')
define('rho','per year','Failure intensity with baseline restoration funded separately')
define('lam','elasticity','Input exponent q(1-beta) for equipment under spending cap')
define('lower_x upper_x','stock units','Spending model monotone endpoint bounds for x(25) at 4096 steps per year')
define('lower_K upper_K','efficiency units','Spending model monotone endpoint bounds for K(25) at 4096 steps per year')
define('width_log','log units','Log ratio of upper and lower year-25 stock bounds')
define('duration','years','Reciprocal renewal intensity')
define('annual100','100 log units','Trailing one-year log change times 100 at year 25')
define('diff_frozen','stock units','Difference x25 minus frozen-equipment benchmark of six')
define('subcritical','years','Forward time to double for the beta=.4 spending case')
define('cap8 base threshold_spending proportional','years','Forward elapsed time to double for F=8, F=infinity, or uncapped spending variants beta=0.2 and beta=1 respectively')


define('project','label','Uncapped or ceiling F=8 at q=1.25, linear_input q=1 uncapped, or cost_02, cost_04, cost_10 for beta=.2,.4,1')
define('D','years','Fixed service time for each of four milestone reviews')
define('critical','0 or 1','1 if D equals the analytical limiting doubling interval')
define('missed','count','Number of reviews unfinished at their next milestone')
define('sum_wait','years','Total pre-service waiting W0+W1+W2+W3. W0=0')
define('max_refinement','years','Maximum absolute change from 128 to 256 steps per year across dates, workloads and total wait')
define('changed_deadline','0 or 1','1 when at least one deadline classification changes on grid refinement')
for j in range(1,5):
    define(f't{j}','years',f'Date when x first reaches {2**j}')
    define(f'W{j}','years',f'Unfinished work at t{j} immediately before any new review')


def dictionary(new):
    files={f.name:f.read_text() for f in BASE.glob('synthetic_*.csv') if f.name not in new}
    files.update({k:v for k,v in new.items() if k.endswith('.csv')})
    rows=[]
    for file,text in sorted(files.items()):
        for field in next(csv.reader(StringIO(text))):
            unit,definition=FIELDS[field]
            rows.append(dict(file=file,field=field,unit=unit,definition=definition))
    if {r['field'] for r in rows}!=set(FIELDS):
        raise ValueError('unused dictionary entries')
    return tabulate(rows,delimiter='\t')
