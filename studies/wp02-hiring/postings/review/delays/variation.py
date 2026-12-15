"""Sharp q-specific departure from common flexible routing (separate stationary laws).

delta limits TV distance between two conditional *flexible* lag laws of the
same origin cohort. The free stationary fraction remains occupation-specific.
Positive comparison-window masses are required. No empirical δ is inferred.
"""
import csv
from fractions import Fraction as F
from itertools import product
from math import prod, log
import sys

from monthly import OCC, MARKETS, data, source, windows
from cohort import integer_input, broad, PERIODS, FRACTIONS


def schedule(x, y, w, L):
    core = [t for t in w if t+L < w.stop]
    optional = sorted(set(broad(w, L))-set(core), key=lambda t: F(x[t], y[t]), reverse=True)
    sx, sy = [tuple(sum(z[t-lag] for t in w) for lag in range(L+1)) for z in (x, y)]
    mandatory = tuple(sum(z[t] for t in core) for z in (x, y))
    prefix = [(0, 0)]
    for t in optional:
        a, b = prefix[-1]
        prefix.append((a+x[t], b+y[t]))
    return sx, sy, mandatory, prefix


def methods(series, period, n, end, weighted, L):
    a, b = windows(period, n, end)
    assert set(broad(a, L)).isdisjoint(broad(b, L))
    result = []
    for m in MARKETS:
        s, i = [integer_input(series[m][key], weighted) for key in OCC]
        result.append((schedule(s, i, b, L), schedule(i, s, a, L)))
    return result


def lines(plan, q, delta):
    sx, sy, (mx, my), prefixes = plan
    u, v = q.numerator, q.denominator-q.numerator
    h, f = delta.numerator, delta.denominator
    C = u*(f-h)
    # Prefix zero with empty mandatory core and q=1 has no denominator.
    # At positive delta this makes the supremum infinite (handled by best).
    optional_x = prefixes[-1][0]
    extra_x = u*(f*mx+h*optional_x)
    extra_y = u*f*my
    rows = [[None]*len(sy) for _ in sx]
    for j, fixed in enumerate(sx):
        for k, denom in enumerate(sy):
            x0, y0 = v*f*fixed+extra_x, v*f*denom+extra_y
            top, bottom, cut = 0, 1, -1
            for l, (a, b) in enumerate(prefixes):
                num, den = x0+C*a, y0+C*b
                if not den:
                    assert num == 0 and q == 1 and delta == 0 and not mx
                    continue
                if num*bottom > top*den:
                    top, bottom, cut = num, den, l
            assert cut >= 0
            rows[j][k] = top, bottom, cut
    return rows


def best(problem, q, delta):
    future, baseline = problem
    if q == 1 and delta > 0 and not future[2][0]:
        assert not baseline[2][0]
        return None, None
    A, B = lines(future, q, delta), lines(baseline, q, delta)
    num, den, path = 0, 1, None
    for j, row in enumerate(A):
        for k, (a, b, g) in enumerate(row):
            c, d, h = B[k][j]
            if a*c*den > b*d*num:
                num, den, path = a*c, b*d, (j, k, g, h)
    return F(num, den), path


def upper(problems, q, delta):
    vals = [best(p, q, delta)[0] for p in problems]
    return None if None in vals else prod(vals)


def threshold(problems, q):
    left, right = F(0), F(1)
    a = upper(problems, q, left)
    b = upper(problems, q, right)
    assert b is None or b >= a
    if a >= 1:
        return 'already', left, left, a, b
    if b is None:
        return 'infimum_only', left, left, a, b
    if b < 1:
        return 'impossible', None, None, a, b
    for _ in range(22):
        d = (left+right)/2
        if upper(problems, q, d) >= 1:
            right = d
        else:
            left = d
    assert upper(problems, q, left) < 1 <= upper(problems, q, right)
    return 'bracket', left, right, a, b


def exact_example(series):
    """At q=1 and L=3, make flexible laws arbitrarily close by hiding most mass."""
    a, b = windows('main')
    L = 3
    assert set(broad(a, L)).isdisjoint(broad(b, L))
    ratios = []
    for eps in (F(1, 100), F(1, 10**9)):
        changes = []
        for reverse in (False, True):
            joint = F(1)
            for m in MARKETS:
                totals = [[F(0), F(0)], [F(0), F(0)]]
                for w_idx, w in enumerate((a, b)):
                    for t in broad(w, L):
                        inside = min(h for h in range(L+1) if t+h in w)
                        outside = min(h for h in range(L+1) if t+h not in a and t+h not in b)
                        laws = []
                        for i, key in enumerate(OCC):
                            favored = (w_idx != i) != reverse
                            mass = eps if favored else eps/2
                            law = {inside: mass, outside: 1-mass}
                            assert sum(law.values()) == 1 and min(law.values()) >= 0
                            laws.append(law)
                            totals[i][w_idx] += series[m][key][t]*sum(
                                p for lag, p in law.items() if t+lag in w)
                        assert sum(abs(laws[0][k]-laws[1][k]) for k in laws[0])/2 == eps/2
                (s0, s1), (i0, i1) = totals
                assert min(s0, s1, i0, i1) > 0
                joint *= s1*i0/(s0*i1)
            changes.append(joint)
        assert changes[0] > 1 > changes[1] and changes[0]/changes[1] == 16**6
        ratios.append(changes)
    assert ratios[0] == ratios[1]
    return ratios[0]


def exhaustive():
    # Directly enumerate all feasible corner pairs of optional admission fractions.
    x = {-1: 3, 0: 2, 1: 7}
    y = {-1: 2, 0: 8, 1: 4}
    p = schedule(x, y, range(0, 2), 1)
    for q, d in product((F(0), F('.3'), F(1)), (F(0), F('.2'), F(1))):
        z = lines(p, q, d)
        candidates = [(0, 0), (1, 1), (d, 0), (0, d), (1-d, 1), (1, 1-d)]
        for i, j in product(range(2), repeat=2):
            a, b, _ = z[i][j]
            direct = []
            for l, h in product(candidates, repeat=2):
                n = (1-q)*p[0][i]+q*(x[0]+x[-1]*l[0]+x[1]*h[0])
                v = (1-q)*p[1][j]+q*(y[0]+y[-1]*l[1]+y[1]*h[1])
                direct.append(n/v)
            assert max(direct) == F(a, b)


def run(root):
    exhaustive()
    x = data(root)
    examples = exact_example(x)
    assert min(examples) < 1 < max(examples)
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow(['period', 'months', 'end_month', 'day_weight', 'L', 'q', 'status', 'delta_lo',
                  'delta_hi', 'log_upper_common', 'log_upper_separate'])
    decimal = lambda v: '' if v is None else f'{float(v):.12f}'
    for (period, n, end), weighted, L in product(PERIODS, (0, 1), (3, 6)):
        if period == 'pre' and L == 6:
            continue
        systems = methods(x, period, n, end, weighted, L)
        # With no delay both occupations can choose the same policy at every q.
        assert prod(F(z[0][0][0]*z[1][0][0], z[0][1][0]*z[1][1][0]) for z in systems) < 1
        for q in FRACTIONS:
            status, l, h, a, b = threshold(systems, q)
            if period == 'main':
                assert a < 1
            out.writerow([period, n, end, weighted, L, str(q), status, decimal(l), decimal(h),
                          decimal(log(a)/6), 'inf' if b is None else decimal(log(b)/6)])


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    run(source())
