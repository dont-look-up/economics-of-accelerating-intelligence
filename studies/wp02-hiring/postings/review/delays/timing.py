"""P2 exact product certificate by derivative elimination and polarization."""
import csv
from fractions import Fraction as F
from itertools import product
from math import prod, log
import sys

from monthly import source, data, MARKETS, OCC
from trial import points, inv, derivative
from bernstein import certificate, ratio, test


def solve(x, period, L, r, side):
    p = points(x, period, L, r)
    if side < 0:
        p = inv(p)
    keep = derivative(p)
    # At most one simplex factor remains nontrivial for these paths.
    assert sum(len(a) > 1 for a in keep) <= 1, keep
    simplex = [p[k] for k in product(*keep)]
    lower, upper, arg, splits = certificate([simplex])
    assert lower >= max(ratio(v) for v in p.values())
    return lower, upper, len(simplex), splits, keep


def joint(series, period, L, r, side):
    rows = [solve(series[m], period, L, r, side) for m in MARKETS]
    low, high = [prod(x[i] for x in rows) for i in [0, 1]]
    assert low <= high <= low*(1+F(1, 10**8))
    return low, high, rows


def threshold(series, period, L):
    assert joint(series, period, L, F(0), -1)[0] >= 1
    if joint(series, period, L, F(0), 1)[0] >= 1:
        return F(0), F(0)
    if joint(series, period, L, F(1), 1)[1] < 1:
        return None, None
    a, b = F(0), F(1)
    for j in range(23):
        r = (a+b)/2
        low, high, rows = joint(series, period, L, r, 1)
        if low >= 1:
            b = r
        elif high < 1:
            a = r
        else:
            raise ArithmeticError('Ambiguous sign')
    assert joint(series, period, L, a, 1)[1] < 1 <= joint(series, period, L, b, 1)[0]
    return a, b


def run(root):
    test()
    series = data(root)
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(['period', 'L', 'side', 'r', 'r_decimal', 'witness_log', 'outer_log',
                     'max_dimension', 'splits', 'directed_product_lo', 'directed_product_hi',
                     'retained_lags_country_order'])
    for period, L in product(('pre', 'main'), (1, 2, 3, 6)):
        levels = {F(0), F(1)}
        bracket = threshold(series, period, L) if L == 3 else (None, None)
        if L == 3:
            levels.update([F(j, 4) for j in (1, 2, 3)])
            levels.update(x for x in bracket if x is not None)
        for r, side in product(sorted(levels), (1, -1)):
            if r in bracket and r not in (0, 1) and side < 0:
                continue
            low, high, rows = joint(series, period, L, r, side)
            pretty = lambda y: f'{side*log(y)/18:.12f}'
            patterns = ['/'.join(''.join(map(str, s)) for s in x[4]) for x in rows]
            writer.writerow([period, L, side, str(r), f'{float(r):.12f}', pretty(low), pretty(high),
                             max(z[2] for z in rows)-1, sum(z[3] for z in rows),
                             str(low), str(high), ' '.join(patterns)])
    scaled = {k: {t: (5 if k == OCC[0] else 7)*v for t, v in s.items()}
              for k, s in series['DE'].items()}
    for side in (1, -1):
        baseline = solve(series['DE'], 'pre', 3, F('.5'), side)
        altered = solve(scaled, 'pre', 3, F('.5'), side)
        assert baseline[:2] == altered[:2]


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    run(source())
