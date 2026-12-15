"""Cross-check P2, P3, P4A and P4B target output without importing its code."""
from collections import defaultdict
import csv
from fractions import Fraction as F
from itertools import combinations, product
from math import log, expm1, prod

import timing
import cohort
import bridge
import variation
import common
from monthly import source, data, windows, MARKETS, OCC, mid
from trial import points
from water_pre import fill, setup

SPECS = dict(zip(('pre', 'main', 'half', 'year', 'two_years', 'oct_year'), cohort.PERIODS))
TYPES = {'Software Development': '50', 'Installation & Maintenance': '26'}
COUNTS = {}


def records(root, name, size):
    with (root/(name+'.csv')).open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == size and len({tuple(r.values()) for r in rows}) == size
    COUNTS[name] = len(rows)
    return rows


def close(a, b, tolerance=1e-8):
    assert abs(float(a)-float(b)) < tolerance, (a, b)


def percent(x, size=1, dev=0.0):
    return 100*expm1(log(x)/size+dev)


def overlap(a, b, c, d):
    assert a <= b and c <= d and max(a, c) <= min(b, d), (a, b, c, d)


def slots(spec, weighted, L):
    return (*SPECS[spec], int(weighted == 'days'), int(L))


def bracket(lo, hi, target_lo, target_hi):
    if lo is None:
        assert not target_lo and not target_hi
    else:
        pad = F(1, 10**9)
        assert F(target_lo)-pad <= lo <= hi <= F(target_hi)+pad, (lo, hi, target_lo, target_hi)


def kernel(series, row):
    weights = [tuple(map(F, row[k].split())) for k in ('soft', 'install')]
    assert all(sum(v) == 1 and min(v) >= 0 and len(v) == int(row['max_lag'])+1 for v in weights)
    tv = sum(abs(a-b) for a, b in zip(*weights))/2
    assert tv <= F(row['cap'])
    close(tv, row['tv'])
    a, b = windows(row['window'])
    def measure(k, kernel, months):
        return prod(sum(mass*series[k][t-d] for d, mass in enumerate(kernel)) for t in months)
    s, i = OCC
    x, y = weights
    return measure(s, x, b)*measure(i, y, a)/(measure(s, x, a)*measure(i, y, b))


def p2(root, X):
    entries = defaultdict(dict)
    for row in records(root, 'delays/certificates', 264):
        period, L, r = row['window'], int(row['max_lag']), F(row['cap'])
        m = row['market']
        side = 1 if row['direction'] == 'max' else -1
        a, b = F(row['attained']), F(row['enclosure'])
        assert kernel(X[m], row) == a
        c, d, *_ = timing.solve(X[m], period, L, r, side)
        overlap(a**side, b**side, c, d)
        assert b**side <= a**side*(1+F(1, 10**9))
        close(percent(a, 3), row['attained_pct'])
        close(percent(b, 3), row['enclosure_pct'])
        entries[period, L, r, side][m] = a, b
    def joint(period, L, r, side, pos, omit=''):
        vals = entries[period, L, r, side]
        assert set(vals) == set(MARKETS)
        return prod(v[pos] for m, v in vals.items() if m != omit)
    for row in records(root, 'delays/continuous', 88):
        p, L, r = row['window'], int(row['max_lag']), F(row['tv'])
        d = float(row['log_error'])
        a, b, c, e = [joint(p, L, r, s, j) for s in (-1, 1) for j in (0, 1)]
        for value, shock, k in ((a, -d, 'low_witness_pct'), (b, -d, 'low_bound_pct'),
                                (c, d, 'high_witness_pct'), (e, d, 'high_bound_pct')):
            close(row[k], percent(value, 18, shock))
        low, high = [max(0, log(t)/18, -log(v)/18) for t, v in [(b, e), (a, c)]]
        close(low, row['log_radius_lo'])
        close(high, row['log_radius_hi'])
        assert int(row['can_match']) == (d >= high) == (d >= low)
    for row in records(root, 'delays/omissions', 132):
        for k, sign in [('min_witness_pct', -1), ('max_witness_pct', 1)]:
            r = joint(row['window'], int(row['max_lag']), F(row['cap']), sign, 0, row['omit'])
            close(percent(r, 15), row[k])
    for row in records(root, 'delays/flexible', 8):
        low, high = 1, 1
        for m in MARKETS:
            p = points(X[m], row['window'], int(row['max_lag']), F(0))
            x, y = [tuple(map(f, zip(*p.values()))) for f in (min, max)]
            low *= F(prod(x[:6]), prod(y[6:]))
            high *= F(prod(y[:6]), prod(x[6:]))
        close(percent(low, 18), row['minimum_pct'])
        close(percent(high, 18), row['maximum_pct'])
    for row in records(root, 'delays/bisection', 25):
        a, b = F(row['attained']), F(row['outer'])
        c, d, _ = timing.joint(X, row['window'], 3, F(row['cap']), 1)
        overlap(a, b, c, d)
        assert (a >= 1) == (b >= 1) == (c >= 1) == (d >= 1) == int(row['yes'])
    for row in records(root, 'delays/thresholds', 2):
        interval = timing.threshold(X, row['window'], 3)
        assert int(row['allowable']) == (interval[0] is not None)
        bracket(*interval, row['lower'], row['upper'])


def p3(root, X):
    models = {}
    def setup_row(row):
        index = slots(row['window'], row['weight'], row['max_lag'])
        if index not in models:
            models[index] = cohort.combination(X, *index)[:2]
        return models[index]
    def check(v, text, sign=1, size=1):
        if v is None:
            assert text == '+inf' if sign > 0 else float(text) == -100
        else:
            close(percent(v**sign, size), text)
    for row in records(root, 'cohorts/assignment', 300):
        pos, neg = setup_row(row)
        q = F(row['q'])
        a, b = cohort.values(pos, q), cohort.values(neg, q)
        check(cohort.objective(a), row['maximum'], 1, 6)
        check(cohort.objective(b), row['minimum'], -1, 6)
        assert int(row['can_equal']) == (cohort.positive(a) and cohort.positive(b))
    for row in records(root, 'cohorts/country', 1800):
        idx = MARKETS.index(row['country'])
        pos, neg = setup_row(row)
        q = F(row['q'])
        a, b = pos[idx], neg[idx]
        check(cohort.values([a], q)[0][0], row['maximum'])
        check(cohort.values([b], q)[0][0], row['minimum'], -1)
        for col, problem, sign, lag in zip(('s_min', 's_max', 'i_min', 'i_max'),
                                           (b[1], a[0], a[1], b[0]), (-1, 1, -1, 1),
                                           map(int, row['stationary_lags'].split())):
            ratio = cohort.max_growth(problem, q)[0]
            check(ratio, row[col], sign)
            (x, y), (n, d) = problem[0][lag], problem[1]
            if ratio is not None:
                assert (1-q)*x+q*n == ratio*((1-q)*y+q*d)
    for row in records(root, 'cohorts/cutoffs', 420):
        pos, neg = setup_row(row)
        subset = lambda u: [v for m, v in zip(MARKETS, u) if m != row['omit']]
        assert cohort.positive(cohort.values(subset(neg), F(0)))
        interval = cohort.crossing(subset(pos))
        assert int(row['possible']) == (interval[0] is not None)
        bracket(*interval, row['lo'], row['hi'])


def p4a(root, X):
    scores = defaultdict(list)
    for row in records(root, 'bridge/quarter', 192):
        p, m, k = row['window'], row['market'], TYPES[row['sector']]
        side = 1 if row['direction'] == 'max' else -1
        q = F(row['q'])
        a, b = windows(p)
        good, avoid = (b, a) if (k == OCC[0]) == (side > 0) else (a, b)
        assert int(row['gain_first']) == good.start-mid(2020, 2)
        model = setup(X[m][k], good, avoid, q)
        pi = tuple(map(F, row['pi'].split()))
        assert sum(pi) == 1 and len(pi) == 4 and min(pi) >= 0
        x = tuple(sum(w*v for w, v in zip(pi, col)) for col in zip(*model[0].values()))
        n = fill(x, *model[1:])
        assert tuple(map(F, row['monthly_scaled'].split())) == n
        bridge.route(model[1], [u-v for u, v in zip(n, x)])
        l, h = F(row['optimum']), F(row['outer'])
        assert l == prod(n)/prod(x[3:])
        a, b, *_ = bridge.solve(X[m][k], good, avoid, q)
        overlap(l, h, a, b)
        assert h <= l*(1+F(1, 10**8))
        scores[p, q, side].append((l, h))
    for row in records(root, 'bridge/monthly', 8):
        for i, k in [(-1, 'low'), (1, 'high')]:
            pairs = scores[row['window'], F(row['q']), i]
            assert len(pairs) == 12
            for j, name in enumerate((k, 'outer_'+k)):
                close(percent(prod(t[j] for t in pairs)**i, 18), row[name])
    for row in records(root, 'bridge/zero', 2):
        bracket(*bridge.threshold(X, row['window']), row['lo'], row['hi'])


def quadratic(Y, Z, top, bottom):
    # For y in [0,1] prove upper*denominator(y) - numerator(y) >= 0
    # by checking both endpoints and any interior minimum.
    a, b, c, d = Y
    e, f, g, h = Z
    C = top*c*d-bottom*a*b
    end = top*g*h-bottom*e*f
    cross = top*(c*h+g*d)-bottom*(a*f+e*b)
    A, B = C+end-cross, cross-2*C
    assert min(C, end) >= 0
    if A > 0 and -2*A < B < 0:
        assert 4*A*C >= B*B


def one_window(plan, q):
    sx, sy, (mx, my), prefixes = plan
    v, w = q.numerator, q.denominator-q.numerator
    for j, (x, y) in enumerate(prefixes):
        if not (v*(my+y)+w*sy[0]):
            continue
        yield j, tuple(w*t+v*(mx+x) for t in sx), tuple(w*t+v*(my+y) for t in sy)
        if q == 0:
            break


def check_fixed(problem, row):
    q = F(row['q'])
    given = F(row['free_product'])
    assert variation.best(problem, q, 0*F(1))[0] == given
    g, h, j, k = map(int, row['free_policy'].split())
    G, H = map(int, row['tied_cut'].split())
    pi = list(map(F, row['tied_stationary'].split()))
    u, v = F(row['tied_product']), F(row['upper'])
    assert 0 < u <= v <= given and v <= u*(1+F(1, 10**8))
    assert sum(pi) == 1 and min(pi) >= 0 and len(pi) == len(problem[0][0])
    found = [False, False]
    for (m, a, c), (n, b, d) in product(*(one_window(t, q) for t in problem)):
        if (m, n) == (g, h):
            assert F(a[j]*b[k], c[k]*d[j]) == given
            found[0] = True
        if (m, n) == (G, H):
            D = lambda w: sum(j*k for j, k in zip(w, pi))
            assert D(a)*D(b)/(D(c)*D(d)) == u
            found[1] = True
        # Every optimum with tied stationary laws has an equivalent
        # two-lag solution by fixing one ratio and optimizing the other.
        vertices = list(zip(a, b, c, d))
        for x, y in combinations(vertices, 2):
            quadratic(x, y, v.numerator, v.denominator)
    assert all(found)
    return given, u, v


def check_uniform(problem, row):
    future, past = problem
    g, h, s, i = (int(row[x]) for x in ('end_cut', 'base_cut', 'lag_s', 'lag_i'))
    top, bot = F(row['upper']), F(row['lower'])
    q = F(row['q'])
    def terms(block):
        _, _, (a, b), groups = block
        return [(a+x, b+y) for x, y in groups]
    end, start = terms(future), terms(past)
    assert bot <= top <= bot*(1+F(1, 10**8))
    for j, k in product(range(len(future[0])), repeat=2):
        A, B, C, D = future[0][j], past[0][k], future[1][k], past[1][j]
        for m, (a, c) in enumerate(end):
            for n, (b, d) in enumerate(start):
                quadratic((A, B, C, D), (a, b, c, d), top.numerator, top.denominator)
                if (j, k, m, n) == (s, i, g, h):
                    mix = lambda w, z: (1-q)*w+q*z
                    f = mix(A, a)/mix(C, c) if c else F(A, C)
                    e = mix(B, b)/mix(D, d) if d else F(B, D)
                    assert f*e == bot
                    assert int(row['limit_only_for_this_policy']) == (q == 1 and (not c or not d))
    for block, lag1, lag2, prefix in [(future, s, i, g), (past, i, s, h)]:
        assert 0 <= lag1 < len(block[0]) and 0 <= lag2 < len(block[1])
        assert 0 <= prefix < len(block[3])


def p4b(root, X):
    catalog, values = {}, defaultdict(dict)
    for weight in ('equal', 'days'):
        for row in records(root, 'bridge/'+weight+'_choices', 660):
            key = slots(row['window'], weight, row['max_lag'])
            if key not in catalog:
                catalog[key] = variation.methods(X, *key)
            m, direct = row['country'], row['direction']
            prob = catalog[key][MARKETS.index(m)]
            if direct == 'min':
                # Swap windows, then swap the numerator occupations of both.
                p, n, end, wt, L = key
                a, b = windows(p, n, end)
                s, i = [cohort.integer_input(X[m][k], wt) for k in OCC]
                prob = variation.schedule(s, i, a, L), variation.schedule(i, s, b, L)
            values[key, F(row['q']), direct][m] = check_fixed(prob, row)
    def stats(row, q, orientation, omit=''):
        key = slots(row['window'], row['weight'], row['max_lag'])
        group = values[key, q, orientation]
        assert set(group) == set(MARKETS)
        sign = 1 if orientation == 'max' else -1
        return [prod(x[j] for m, x in group.items() if m != omit)**sign for j in range(3)]
    for row in records(root, 'bridge/common', 110):
        for direct in ('min', 'max'):
            a, b, c = stats(row, F(row['q']), direct)
            for field, x in [('free_', a), ('tied_', b), ('tied_outer_', c)]:
                close(percent(x, 6), row[field+direct])
        low, high = [stats(row, F(row['q']), d) for d in ('min', 'max')]
        assert int(row['free_zero']) == (low[0] <= 1 <= high[0])
        assert int(row['tied_zero']) == (low[1] <= 1 <= high[1])
    for row in records(root, 'bridge/omit', 264):
        a, _, _ = stats(row, F(1), row['direction'], row['omit'])
        close(percent(a, 5), row['pct'])
    for row in records(root, 'bridge/any_share', 132):
        key = slots(row['window'], row['weight'], row['max_lag'])
        check_uniform(catalog[key][MARKETS.index(row['market'])], row)
        p, n, end, wt, L = key
        a, b = windows(p, n, end)
        m = row['market']
        y = {k: cohort.integer_input(X[m][k], wt) for k in OCC}
        assert F(row['lower']) <= common.bound(y, a, b, L)


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    root = source()
    X = data(root)
    for label, method in [('P2', p2), ('P3', p3), ('P4A', p4a), ('P4B', p4b)]:
        before = sum(COUNTS.values())
        method(root, X)
        print(label, sum(COUNTS.values())-before, 'target rows checked')
    print('Total', sum(COUNTS.values()), 'rows in', len(COUNTS), 'files')
