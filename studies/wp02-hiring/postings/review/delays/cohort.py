"""P3 reviewer. Exact integer transfers at ordinary and calendar weights."""
import csv
from fractions import Fraction as F
from itertools import product
from math import lcm, prod, log
import sys

from monthly import OCC, MARKETS, data, source, windows, days

D = lcm(28, 29, 30, 31)
MASS = ((3, 9), (6, 9), (12, 9), (24, 9), (12, 10))
PERIODS = [('pre', 3, 9)] + [('main', n, end) for n, end in MASS]
SUPPORTS = (0, 1, 2, 3, 6)
FRACTIONS = tuple(map(F, ('0', '.10', '.25', '.50', '1')))


def integer_input(x, weighted):
    # Common scale cancels. Raw weekday sums are proportional to daily mass.
    mass = {t: level*(days(t) if weighted else D) for t, level in x.items()}
    assert all(v > 0 and v.denominator == 1 for v in mass.values())
    return {t: int(v) for t, v in mass.items()}


def broad(w, L):
    return range(w.start-L, w.stop)


def rank(t, lag, a, b):
    # Moving a unit to the numerator helps, to the denominator hurts.
    return int(t+lag in b)-int(t+lag in a)


def transfers(y, a, b, L):
    assert set(a).isdisjoint(b)
    active = sorted(set(broad(a, L)) | set(broad(b, L)))
    delays = range(L+1)
    groups = ([x for x in active if x+j in a] for j in delays)
    den = tuple(sum(y[t] for t in g) for g in groups)
    num = tuple(sum(y[t] for t in active if t+j in b) for j in delays)
    # A flexible unit can contribute one of (-1, 0, 1) to numerator minus
    # denominator. The highest rank maximizes numerator and minimizes denominator.
    route = {t: max(delays, key=lambda j: rank(t, j, a, b)) for t in active}
    flex_num = sum(y[t] for t, j in route.items() if t+j in b)
    flex_den = sum(y[t] for t, j in route.items() if t+j in a)
    assert flex_num == sum(y[t] for t in broad(b, L))
    assert flex_den == sum(y[t] for t in a if t+L < a.stop)
    assert flex_den <= min(den) and flex_num >= max(num)
    assert len(route) == len(active) and max(route.values()) <= L
    totals = tuple(sum(y[t] for t, j in route.items() if rank(t, j, a, b) == r)
                   for r in (-1, 0, 1))
    assert sum(totals) == sum(y[t] for t in active)
    # Reuse the stationary route whenever it attains the same optimal rank.
    moved = tuple(sum(y[t] for t in active if rank(t, j, a, b) != rank(t, route[t], a, b))
                  for j in delays)
    return tuple(zip(num, den)), (flex_num, flex_den), moved, sum(totals)


def max_growth(transfer, q):
    stationary, (n, d), moved, mass = transfer
    if q == 1 and d == 0:
        assert n > 0
        return None, None, None
    # A ratio of positive mixtures is a denominator-weighted average of
    # individual ratios. A stationary mixture therefore cannot improve this maximum.
    u, v = q.numerator, q.denominator-q.numerator
    scores = [F(u*n+v*x, u*d+v*y) for x, y in stationary]
    value = max(scores)
    j = min((k for k, r in enumerate(scores) if r == value), key=lambda k: moved[k])
    return value, j, q*moved[j]/mass


def relative_pair(series, a, b, L, positive):
    # For the reciprocal objective, exchange the occupation roles.
    sw, im = [series[x] for x in OCC]
    x, y = (sw, im) if positive else (im, sw)
    return transfers(x, a, b, L), transfers(y, b, a, L)


def values(problems, q):
    rows = []
    for pair in problems:
        (r, j, x), (s, k, y) = [max_growth(z, q) for z in pair]
        rows.append((None if r is None or s is None else r*s, j, k, x, y))
    return rows


def objective(rows):
    return None if any(r[0] is None for r in rows) else prod(r[0] for r in rows)


def positive(rows):
    val = objective(rows)
    return val is None or val >= 1


def crossing(problems, digits=21):
    if positive(values(problems, F(0))):
        return F(0), F(0)
    if not positive(values(problems, F(1))):
        return None, None
    a, b = F(0), F(1)
    for _ in range(digits):
        h = (a+b)/2
        if positive(values(problems, h)):
            b = h
        else:
            a = h
    assert not positive(values(problems, a)) and positive(values(problems, b))
    return a, b


def common_upper(series, a, b, L):
    # Unrestricted *common* flexible assignment plus distinct stationary parts.
    # Any stationary law produces a convex combination of lag sums in each window.
    sw, im = [series[x] for x in OCC]
    def upper(x, y, w):
        A = max(sum(x[t-d] for t in w) for d in range(L+1))
        B = min(sum(y[t-d] for t in w) for d in range(L+1))
        return max(F(A, B), max(F(x[t], y[t]) for t in broad(w, L)))
    return upper(sw, im, b)*upper(im, sw, a)


def combination(series, period, n, end, weighted, L):
    a, b = windows(period, n, end)
    inputs = [{key: integer_input(series[market][key], weighted) for key in OCC}
              for market in MARKETS]
    pos = [relative_pair(m, a, b, L, True) for m in inputs]
    neg = [relative_pair(m, a, b, L, False) for m in inputs]
    shared = prod(common_upper(x, a, b, L) for x in inputs)
    return pos, neg, shared


def ff(x):
    return 'none' if x is None else f'{float(x):.10f}'


def score(x, side=1):
    return ('inf' if side > 0 else '-inf') if x is None else ff(side*log(x)/len(MARKETS))


def run(root):
    series = data(root)
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(['period', 'months', 'end_month', 'day_weight', 'L', 'zero_lo', 'zero_hi',
                     'omitting_min', 'omitting_max', 'shared_upper_log']+
                    [str(q)+'_'+kind for q in FRACTIONS for kind in ('low', 'high')])
    for (period, n, end), weighted, L in product(PERIODS, (0, 1), SUPPORTS):
        pos, neg, shared = combination(series, period, n, end, weighted, L)
        # The upper envelope of the reciprocal must allow nonpositive original changes.
        assert positive(values(neg, F(0)))
        lo, hi = crossing(pos)
        leave = [crossing(pos[:i]+pos[i+1:]) for i in range(len(pos))]
        lows = [a for a, b in leave if a is not None]
        highs = [b for a, b in leave if b is not None]
        logged = []
        previous = (F(0), F(0))
        for q in FRACTIONS:
            pair = (objective(values(neg, q)), objective(values(pos, q)))
            assert all(v is None or v >= old for v, old in zip(pair, previous))
            assert (None in pair) == (L >= n and q == 1)
            logged += [score(pair[0], -1), score(pair[1])]
            previous = pair
        writer.writerow([period, n, end, weighted, L, ff(lo), ff(hi), ff(min(lows, default=None)),
                         ff(max(highs, default=None)) if len(highs) == 6 else 'none', score(shared),
                         *logged])


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    run(source())
