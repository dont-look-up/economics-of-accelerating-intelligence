"""After seeing Capital's posting, a cross-manager test of sorting.
All values are exact ratios. Money in the movement tables is CLP thousand.
In placement problems asset marks are USD million.
"""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from math import lcm

from common import CORE, PCT, TYPES, panel, require
from placement import Network

BASE = '2025-09-30'
LATER = '2026-09-30'
CLAIMS = ('programmed', 'temporary', 'inheritance', 'premiums', 'funeral', 'surplus',
          'redistributed')
WRAPPERS = (*CORE, 'VTV', 'EWT', 'smallcap')


def load_data(out):
    managers = tuple(panel('../extra/managers', 'manager'))
    times = (BASE, LATER)
    monthly = panel('../extra/months', 'month', 'manager')
    all_types = (*TYPES, 'total')
    covered = (*managers, 'Uno')
    require(len(managers) == 6 and set(monthly) == set(product(times, (*covered, 'All'))),
            'Monthly data coverage')
    statements = {}
    keys = ('period_end', 'manager', 'fund')
    for filename in ('fundflows', 'fundassets', 'mutual'):
        data = panel('../extra/' + filename, *keys)
        require(set(data) == set(product(times, managers, TYPES)), 'Statements coverage')
        for key, row in data.items():
            nums = {k: int(v) for k, v in row.items() if k not in keys}
            dest = statements.setdefault(key, {})
            require(not (set(nums) & set(dest)) and min(nums.values()) >= 0,
                    'Duplication or negative item')
            dest.update(nums)
    for (d, m, t), row in statements.items():
        difference = sum(row[g] for g in CLAIMS) - row['benefits']
        bal = row['patrimony_flow']-row['patrimony']
        assets = row['total_assets'] - 1000*int(monthly[d,m][t])
        require(row['total_assets'] >= row['patrimony'] >= row['mandatory'], 'Account size')
        out.add('debit_checks', 'end manager type benefits_gap_k stock_gap_k asset_gap_k '
                'reconciles_at_half_million programmed_positive_width1',
                d, m, t, difference, bal, assets, abs(assets) <= F('500.5'),
                row['programmed'] > 1)
    for d in times:
        all_month = monthly[d, 'All']
        for t in all_types:
            both = int(all_month[t])
            managers_total = sum(int(monthly[d,m][t]) for m in covered)
            reported = sum(statements[d, m, a]['total_assets']
                           for m in managers for a in (TYPES if t == 'total' else t))
            out.add('debit_coverage', 'end type monthly_total_mn rows_gap_mn '
                    'assets_reported_k uno_monthly_mn gap_k pct_assets',
                    d, t, both, managers_total-both, reported, int(monthly[d,'Uno'][t]),
                    reported+1000*int(monthly[d,'Uno'][t])-1000*both,
                    F(reported, both*10))
        groups = (*TYPES, 'AB', 'CDE', 'ABCDE')
        for manager in (*managers, 'Combined'):
            pool = managers if manager == 'Combined' else (manager,)
            for group in (groups if manager == 'Combined' else groups[-3:]):
                rows = [statements[d, m, t] for m in pool for t in group]
                cols = ('benefits', *CLAIMS, 'patrimony', 'mandatory')
                sums = {q: sum(row[q] for row in rows) for q in cols}
                out.add('accruals', 'end manager types cells '+ ' '.join(cols)
                        + ' min_programmed positive positive_width1 pct_mandatory',
                        d, manager, group, len(rows), *sums.values(),
                        min(row['programmed'] for row in rows),
                        sum(row['programmed'] > 0 for row in rows),
                        sum(row['programmed'] > 1 for row in rows),
                        100*F(sums['mandatory'], sums['patrimony']))
            for channel in ('programmed', 'temporary', 'premiums'):
                a = [statements[d,m,t][channel] for m in pool for t in 'AB']
                b = [statements[d,m,t][channel] for m in pool for t in 'CDE']
                x, y = sum(a), sum(b)
                al = sum(max(0, q-1) for q in a)
                ah = sum(q+1 for q in a)
                bl = sum(max(0, q-1) for q in b)
                bh = sum(q+1 for q in b)
                out.add('ab', 'end manager channel amount_ab_k amount_cde_k share_pct '
                        'pct_lo_width1 pct_hi_width1', d, manager, channel, x,y,
                        100*F(x,x+y), 100*F(al,al+bh), 100*F(ah,ah+bl))
    return covered, monthly, statements


def place(x, a, c, gross, size, cap, coeff, sense):
    """Assign named amounts over manager × type cells. The remaining ETFA
    balance fills fungible residual capacity, checked explicitly by type.
    A negative cost is legitimate, including on only a subset of cells.
    """
    if any(sum(w for (_, v), w in size.items() if v == t) < c[t] for t in c):
        return None
    prices = {(i,j): coeff.get(i, F())*a.get(j, F()) for i in size for j in x}
    uppers = {(i,j): min(x[j], gross[i]*cap) if cap else x[j] for i in size for j in x}
    scale = lcm(*(w.denominator for w in [*uppers.values(), *c.values(), *size.values(),
                                           *x.values()]))
    money = lcm(*(w.denominator for w in prices.values()))
    g, edges = Network(), {}
    sign = 1 if sense == 'min' else -1
    for j in x:
        g.arc('in', j, int(scale*x[j]))
    for i in size:
        for j in x:
            edges[i,j] = g.arc(j, i, int(scale*uppers[i,j]),
                               sign*int(money*prices[i,j]))
        g.arc(i, i[1], int(scale*size[i]))
    for t in c:
        g.arc(t, 'out', int(c[t]*scale))
    optimum = g.solve('in','out',int(scale*sum(x.values())))
    if optimum is None:
        return None
    z = {k:F(g.flow(e), scale) for k,e in edges.items()}
    residual = dict(c)
    for j in x:
        require(sum(z[i,j] for i in size) == x[j], 'ETF amount')
    for k in z:
        require(0 <= z[k] <= uppers[k], 'ETF constraint')
        residual[k[0][1]] -= z[k]
    require(min(residual.values()) >= 0, 'Type capacity')
    # A constructive completion removes any ambiguity about unused row totals.
    rest = {}
    for i in size:
        gap = size[i]-sum(z[i,j] for j in x)
        require(gap >= 0, 'Manager capacity')
        rest[i] = min(gap, residual[i[1]])
        residual[i[1]] -= rest[i]
    require(not any(residual.values()), 'Failed to place all ETFs')
    obj = sum(prices[k]*z[k] for k in z)
    require(obj == F(sign*optimum, scale*money), 'Manager objective')
    return obj, z, rest


def mix_weights(statements, denom, d, label):
    obs = {(m,t):F(row[label]) for (dt,m,t),row in statements.items() if dt == d}
    total = sum(obs.values())
    return {i:w/(total*denom[i]) for i,w in obs.items()}


def run(snapshots, out):
    managers, month, data = load_data(out)
    p = snapshots[BASE]
    a, x, c = p['a'], p['x'], p['c']
    require(set(x)==set(WRAPPERS), 'Unexpected named ETF subset')
    benchmark = p['gross']/p['total']
    scale = 1000*F(month[BASE, 'All']['total'])/p['total']  # CLP thousand per USD million
    gross, equity, envelope, generous, net = {}, {}, {}, {}, {}
    for m,t in product(managers,TYPES):
        i = (m,t)
        if m == 'Uno':
            gross[i]=equity[i]=envelope[i]=generous[i]=1000*F(month[BASE,m][t])/scale
        else:
            r = data[BASE,m,t]
            gross[i] = F(r['total_assets'])/scale
            net[i] = F(r['patrimony'])/scale
            equity[i] = F(r['foreign_equity'])/scale
            wide = sum(r[j] for j in ('foreign_excess','loan','loan_excess'))/scale
            envelope[i] = min(gross[i], equity[i]+wide)
            generous[i] = min(gross[i], envelope[i]+r['line_10250_20']/scale)
            require(equity[i] <= envelope[i] <= generous[i] <= gross[i], 'Nested sizes')
        out.add('debit_support','manager type fx_clp_per_usd gross_mn net_mn '
                'equity_mn envelope_mn wide_mn',m,t,scale/1000,gross[i],net.get(i),
                equity[i],envelope[i],generous[i])
    obj = {'programmed':mix_weights(data,gross,BASE,'programmed'),
           'net':mix_weights(data,net,BASE,'programmed'),
           'later':mix_weights(data,gross,LATER,'programmed'),
           'premiums':mix_weights(data,gross,BASE,'premiums')}
    obj['contrast'] = {i:w-obj['premiums'][i] for i,w in obj['programmed'].items()}
    by_type = {(None,t):sum(g for (_,v),g in gross.items() if v==t) for t in TYPES}
    stats = {}
    for scenario, size in [('gross',gross), ('wide',generous),
                           ('foreign',envelope), ('equity',equity), ('pooled',by_type)]:
        pooled = scenario == 'pooled'
        for t in TYPES:
            room = sum(v for (_,u),v in size.items() if u==t)
            out.add('debit_rooms','model type etf_mn room_mn slack_mn fits',scenario,
                    t,c[t],room,room-c[t],room>=c[t])
        for cap in (F(0), 5*PCT):
            for measure, weights in obj.items():
                # Within each type apply the same amount per dollar of gross assets.
                coeff = ({k:sum(g*weights.get(i,F()) for i,g in gross.items()
                               if i[1]==k[1])/by_type[k] for k in by_type}
                         if pooled else weights)
                solutions = [place(x, a, c, by_type if pooled else gross,
                                   size, cap, coeff, s) for s in ('min','max')]
                feasible = solutions[0] is not None
                require(feasible == (solutions[1] is not None), 'Feasibility by direction')
                spread = [None]*7
                if feasible:
                    lo, hi = [entry[0] for entry in solutions]
                    require(lo <= hi, 'Order')
                    stats[scenario,cap,measure] = (lo,hi)
                    reference = benchmark if measure!='contrast' else F()
                    spread = [10000*lo, 10000*hi, 1000*lo, 1000*hi, lo<=0<=hi,
                              10000*reference, lo<=reference<=hi]
                    if measure=='programmed' and scenario in ('gross','foreign'):
                        for kind, (value,z,other) in zip(('min','max'),solutions):
                            for i in size:
                                s = sum(a[j]*z[i,j] for j in a)
                                out.add('debit_witness','model cap bound manager type '
                                        + ' '.join(WRAPPERS) + ' other local_mn cost_bp',
                                        scenario,cap,kind,*i,*(str(z[i,j]) for j in WRAPPERS),
                                        str(other[i]),s,10000*s*coeff.get(i,F()))
                out.add('debit_overlap','model cap measure feasible low_bp high_bp '
                        'up10_low_bp up10_high_bp admits_zero reference_bp admits_reference',
                        scenario, cap, measure, feasible, *spread)
    # Nested supports and sharp joint difference compared with loose subtraction.
    for (model,cap,label), (lo,hi) in stats.items():
        for mod,k in (('gross',cap),(model,F(0)),('gross',F(0))):
            l,h = stats[mod,k,label]
            require(l <= lo <= hi <= h,'Restriction widened feasible interval')
        if model in ('equity','foreign'):
            l,h = stats['wide',cap,label]
            require(l <= lo <= hi <= h, 'Equity restriction')
        if label=='contrast':
            l,h = stats[model,cap,'programmed']
            y,z = stats[model,cap,'premiums']
            require(l-z <= lo <= hi <= h-y,'Separate vs common portfolios')


def self_test():
    """Check signed objectives on a small integral market by brute force."""
    x = {'x':F(2), 'y':F(1)}
    a = {'x':F(1,2), 'y':F(1,3)}
    c = {'A':F(2), 'B':F(2)}
    sizes = {('m','A'):F(1), ('n','A'):F(1), ('n','B'):F(3)}
    h = {i:F(2) for i in sizes}
    coeff = {i:F(w) for i,w in zip(sizes,(-1,1,2))}
    cells = list(product(sizes,x))
    for cap in (F(0), F(1,2)):
        best = []
        for values in product(range(2 if cap else 3),repeat=len(cells)):
            z = dict(zip(cells,values))
            if any(sum(z[i,j] for i in sizes)!=x[j] for j in x):
                continue
            if any(sum(z[i,j] for j in x)>sizes[i] for i in sizes):
                continue
            if any(sum(z[i,j] for i,j in z if i[1]==t)>c[t] for t in c):
                continue
            best.append(sum(z[i,j]*coeff[i]*a[j] for i,j in z))
        for sense, fn in (('min',min), ('max',max)):
            require(place(x,a,c,h,sizes,cap,coeff,sense)[0]==fn(best),'Small market')
    # Named amounts fit but unpriced ETFA completion does not.
    require(place(x,a,dict(A=3,B=2),h,sizes,0,coeff,'min') is None, 'Residual check')
