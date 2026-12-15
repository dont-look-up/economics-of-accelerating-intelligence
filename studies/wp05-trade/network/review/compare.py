"""Second-pass archive comparison. No imports from the target analysis."""
from fractions import Fraction as F
from itertools import product
import csv

from independent import (get, get_path, data, partition, ALL, witness,
                         PATTERNS, vertices, quantity, qlimits, adoption, receipts)


def near(a, b):
    return a == b if isinstance(b, str) else abs(F(a)-b) < F(1, 10**8)


def check(base, name, columns, expected):
    """Match every field to one and only one reconstructed row, in any order."""
    filename = base / (name + '.csv')
    with filename.open(encoding='utf-8', newline='') as f:
        content = csv.reader(f)
        assert next(content) == columns.split(), name
        actual = list(content)
    pool = list(expected)
    assert len(pool) == len(actual) and len(pool) == len(set(pool)), name
    for i, row in enumerate(actual, 2):
        candidates = [t for t in pool if len(t) == len(row) and
                      all(near(a, b) for a, b in zip(row, t))]
        assert len(candidates) == 1, (name, i, row, candidates)
        pool.remove(candidates[0])
    assert not pool, name
    print(f'{name:24s} {len(actual):3d} rows, {len(columns.split()):2d} fields')
    return len(actual)


def extras(r):
    (u, k, w), (_, b, _), _ = partition(r)
    return {**{key: v for key, v in r.items() if isinstance(v, F)},
            'combined': u+k, 'rest': w, 'nonBPO': r['total']-b,
            'imputed_bpo': b-r['respondent_bpo'],
            'imputed_total': r['total']-r['respondent_total']}


buyers = {'US': (0,), 'UK': (1,), 'combined': (0, 1), 'rest': (2,)}
categories = {'offsite': (ALL, (0, 1)), 'mode1': (ALL, (0,)),
              'BPO': ((1,), ALL), 'computer+offsite': ((0,), (0, 1))}


def observations(base, series):
    n = 0
    growth, bounds, two_by_two, currency = [], [], [], []
    for unit, pair in series.items():
        a, b = map(extras, pair)
        for key in a:
            x, y = a[key], b[key]
            growth.append((unit, key, x, y, y-x, 100*(y/x-1), 100*(y-x)/(b['total']-a['total'])))
        for g, j in product(buyers, categories):
            spec = (buyers[g],) + categories[j]
            old0, old1, new0, new1 = [
                witness(r, spec, lower)[0] for r in pair for lower in (True, False)]
            bounds.append((unit, g, j, old0, old1, new0, new1, new0-old1, new1-old0))
            if unit != 'INR_crore' or g != 'combined' or j == 'computer+offsite':
                continue
            for r, lower in product(pair, [True, False]):
                _, table = witness(r, spec, lower)
                sign = 'lower' if lower == (r == pair[1]) else 'upper'
                cells = [F(0)] * 4
                for (dest, act, delivery), value in table.items():
                    relevant = (act in spec[1] and delivery in spec[2])
                    cells[2*(dest not in spec[0])+(not relevant)] += value
                two_by_two.append((j, sign, r['period'], *cells))
    n += check(base, 'growth', 'unit item initial final change growth_pct share_total_change_pct', growth)
    n += check(base, 'bounds', 'unit buyer classification old_lo old_hi new_lo new_hi min_change max_change', bounds)
    n += check(base, 'witnesses', 'classification change period group_yes group_no rest_yes rest_no', two_by_two)
    rup, us = series['INR_crore'], series['USD_bn']
    coverage, affiliate, by_host = [], [], []
    for i, report in enumerate(get(base, 'supplement')):
        m, d = rup[i], us[i]
        yr = m['period']
        for group in ('selected', 'mode1', 'offsite'):
            keys = (['total', 'US', 'UK', group] if group != 'selected' else
                    [key for key, v in m.items() if isinstance(v, F)])
            # Intersect half-intervals, holding reported rupees exact here.
            lo, kl = max((m[k]/(100*d[k]+5), k) for k in keys)
            hi, kh = min((m[k]/(100*d[k]-5), k) for k in keys)
            currency.append((group, yr, lo, kl, hi, kh, int(lo <= hi)))
        coverage.append((yr, 100*report['respondents']/report['contacted'],
                         100*m['respondent_total']/m['total'], 100*m['respondent_bpo']/m['BPO'],
                         100*report['other_bpo']/m['BPO'],
                         m['respondent_total']+report['final_m3']-report['reported_with_m3'],
                         m['total']+report['final_m3']-report['final_with_m3']))
        rows = get(base, ('affiliate_prior', 'affiliate')[i])
        if i:
            for x in rows:
                by_host.append((x['host'], 100*x['local']/rows[-1]['local'],
                                100*x['reverse_to_India']/rows[-1]['reverse_to_India']))
        for flow, key in [('local', 'local'), ('to_India', 'reverse_to_India')]:
            x, y, t = [z[key] for z in rows]
            for host, v in zip(('US', 'UK', 'rest'), (x, y, t-x-y)):
                affiliate.append((yr, flow, host, v, 100*v/t))
    n += check(base, 'coverage', 'period firm_pct exports_pct bpo_pct other_bpo_pct '
               'reported_activity_less_modes final_activity_less_modes', coverage)
    n += check(base, 'affiliate_comparison', 'period flow host INR_crore share_pct', affiliate)
    n += check(base, 'affiliate_derived', 'host local_share_pct reverse_share_pct', by_host)
    n += check(base, 'currency_check', 'scope period lower_INR_per_USD lower_field '
               'upper_INR_per_USD upper_field feasible', currency)
    diagnostics = []
    for j in ('mode1', 'offsite'):
        amounts = []
        for pair, radius in [(rup, F(1, 2)), (us, F(1, 20))]:
            spec = (buyers['combined'],) + categories[j]
            endpoints, floors = [], []
            for i, obs in enumerate(pair):
                endpoints.append(witness(obs, spec, bool(i))[0])
                corners = []
                for flags in product([-radius, radius], repeat=4):
                    r = {**obs, **dict((key, obs[key]+f)
                                       for key, f in zip(('US', 'UK', j, 'total'), flags))}
                    corners.append(witness(r, spec, bool(i))[0])
                floors.append((min(corners), max(corners)))
            amounts.append((endpoints, floors[1][0]-floors[0][1], floors[1][1]-floors[0][0]))
        ((a, b), lo, hi), ((x, y), low, high) = amounts
        f0, f1 = [m['total']/d['total'] for m, d in zip(rup, us)]
        gap0, gap1 = [extras(m)['imputed_total'] for m in rup]
        diagnostics.append((j, b-a, y-x, lo, hi, low, high, 100*(b/a-1), 100*(f1/f0-1),
                            b/f1-a/f0, 100*(b-a)/gap1, 100*(b-a)/(gap0+gap1),
                            100*(b-a)/extras(rup[1])['combined']))
    n += check(base, 'diagnostics', 'item floor_INR_crore floor_USD_bn rounded_INR_lower '
               'rounded_INR_upper rounded_USD_lower rounded_USD_upper fx_break_pct '
               'implied_fx_change_pct at_total_rates_USD_bn reassign_current_gap_pct '
               'reassign_both_gaps_pct reassign_current_combined_pct', diagnostics)
    return n


labels = {'diffusion': 'expansion', 'dominance': 'diversion'}
fees = (8, 20)
margins = tuple(map(F, ('.30', '.60', '.90')))
caps = tuple(map(F, ('.30', '.40', '.60', '1')))
owners = (F('.50'), F(1))


def endpoints(r, cap, pattern):
    v = sorted(vertices(r, cap), key=lambda s: quantity(s, pattern))
    common = tuple(z/r['total'] for z in partition(r)[0])
    return {'lo': v[0], 'hi': v[-1], 'common': common}


def cash(s, pattern, fee, stage):
    old = stage == 'baseline'
    theta = 0 if old else int(stage)
    unit, wage, f = (100, 60, 0) if old else (95, 42, fee)
    demand = (1, 1, 1) if old else PATTERNS[pattern]
    qty = tuple(a*b for a, b in zip(s, demand))
    us, uk, other = [unit*x for x in qty]
    q = sum(qty)
    gross = us+uk+other
    legacy, staff, payments = 10*q, wage*q, f*q
    profit = gross-legacy-staff-payments
    upstream = F('.60')*payments
    abroad = (1-theta)*upstream
    india = gross-legacy-payments+theta*upstream
    net = abroad-us, -uk, legacy+(payments-upstream)-other
    assert india+sum(net) == 0
    assert india == (90 if old else 90+receipts(q, F(f, 100), 1, F('.60'), theta))
    return (*s, q, us, uk, other, gross, legacy, staff, profit, payments,
            payments-upstream, upstream, india, abroad, *net)


def accounts(base, r):
    tests, participation, books, limits = [], [], [], []
    for label, pattern in labels.items():
        for cap in caps:
            for sort, s in endpoints(r, cap, pattern).items():
                q = quantity(s, pattern)
                for f in fees:
                    fee = F(f, 100)
                    for mu, alpha in product(margins, owners):
                        y0, y1 = [receipts(q, fee, alpha, mu, theta) for theta in [0, 1]]
                        tests.append((label, f, cap, mu, alpha, sort, q, 42*q-60,
                                      95*q-100, y0, y1, -y0/(y1-y0)))
                    if cap == 1:
                        profit = (43-f)*q
                        participation.append((label, sort, f, q, profit, profit-30, profit/30,
                                              int(adoption(q, fee))))
                        for stage in ('baseline', '0', '1'):
                            books.append((label, f, cap, F('.60'), 1, sort, stage,
                                          *cash(s, pattern, f, stage)))
                if sort == 'common' and cap == 1:
                    for alpha, mu, theta in product(owners, margins, [0, 1]):
                        a, b = [receipts(q, F(f, 100), alpha, mu, theta) for f in fees]
                        slope = (b-a)/(fees[1]-fees[0])
                        limits.append((label, alpha, mu, theta, q, slope,
                                       fees[0]-a/slope, 'above' if slope > 0 else 'below'))
    n = check(base, 'sensitivity', 'demand fee cap margin owner sort order_factor delta_wages '
              'delta_gross resident_theta0 resident_theta1 break_even_theta', tests)
    n += check(base, 'adoption', 'demand sort fee order_factor export_profit change_vs_old '
               'break_even_manual_volume adopt_at_old_profit', participation)
    n += check(base, 'ledger', 'demand fee cap margin owner sort stage_or_theta US_BPO UK_BPO '
               'other_BPO order_factor paid_US paid_UK paid_rest gross_sales legacy india_wages '
               'india_firm_profit fee_flow upstream_labor upstream_profit india_resident '
               'us_equity net_US net_UK net_rest', books)
    n += check(base, 'fee_limits', 'demand owner margin theta order_factor delta_per_fee '
               'critical_fee strict_gain_if', limits)
    return n


def roots(knots, f):
    """Include all exact zero crossings of continuous piecewise affine f."""
    pts = sorted(set(knots))
    result = set(pts)
    for a, b in zip(pts, pts[1:]):
        left, right = f(a), f(b)
        assert tuple((x+y)/2 for x, y in zip(left, right)) == f((a+b)/2)
        for x, y in zip(left, right):
            if x*y < 0:
                result.add(a+(b-a)*x/(x-y))
    return sorted(result)


def frontiers(base, r):
    u, k, w = partition(r)[0]
    b = r['BPO']
    def cap_outcomes(c):
        return tuple(77*q-90 for pat in labels.values() for q in qlimits(r, c, pat))
    # The optimum fills destinations in coefficient order (or reverse).
    # Derive all prefix cuts from that order, including the common mix.
    cuts = {F(1)}
    for v in PATTERNS.values():
        for reverse in (False, True):
            capacity = 0
            for _, total in sorted(zip(v, (u, k, w)), reverse=reverse):
                capacity += total
                if capacity >= b:
                    cuts.add(b/capacity)
    cap_pts = roots(cuts, cap_outcomes)
    assert len(cap_pts) == 8
    def conditional(x):
        max_uk = min(k/b, 1-x)
        q = [quantity((x, y, 1-x-y), 'diversion') for y in (0, max_uk)]
        return 100*max_uk, 77*min(q)-90, 77*max(q)-90
    us_pts = roots([F(0), 1-k/b, u/(u+k+w), F(1)], conditional)
    assert len(us_pts) == 6
    n = check(base, 'frontier', 'cap_pct A_low A_high B_low B_high',
              [(100*c, *cap_outcomes(c)) for c in cap_pts])
    n += check(base, 'us_share', 'us_share_pct uk_max_pct delta_low delta_high',
               [(100*x, *conditional(x)) for x in us_pts])
    return n


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    path = get_path()
    inputs = data(path)
    current = inputs['INR_crore'][1]
    total = observations(path, inputs) + accounts(path, current) + frontiers(path, current)
    print(f'{total} computed rows matched. 128 marginal endpoint constructions verified.')
