"""Uniform-in-q outer certificate for an occupation-independent flexible law."""
from fractions import Fraction as F
from itertools import product
from math import prod
import csv
import sys

from monthly import OCC, MARKETS, data, source, windows
from cohort import broad, integer_input, PERIODS, SUPPORTS, ff, score


def flexible(x, y, w, L):
    """Maximum common-flow ratio in one window, including compulsory months."""
    core = [t for t in w if t+L < w.stop]
    optional = set(broad(w, L)).difference(core)
    A, B = sum(x[t] for t in core), sum(y[t] for t in core)
    candidates = [F(A, B)] if B else []
    for t in sorted(optional, key=lambda t: F(x[t], y[t]), reverse=True):
        A += x[t]
        B += y[t]
        candidates.append(F(A, B))
    best = max(candidates)
    # Exact support certificate. Fill each optional month only if its
    # contribution to the numerator minus best times denominator is positive.
    gap = sum(x[t]-best*y[t] for t in core)
    gap += sum(max(0, x[t]-best*y[t]) for t in optional)
    assert gap == 0 and best > 0
    return best


def bound(series, a, b, L, reversed_order=False):
    x, y = [series[k] for k in OCC]
    if reversed_order:
        x, y = y, x
    def one(s, i, w):
        U = max(sum(s[t-d] for t in w) for d in range(L+1))
        V = min(sum(i[t-d] for t in w) for d in range(L+1))
        return max(F(U, V), flexible(s, i, w, L))
    return one(x, y, b)*one(y, x, a)


def examples():
    # Exhaust optional binary assignments, independently of the cutoff theorem.
    for n, L in product((1, 2, 3, 4), (0, 1, 2, 3)):
        w = range(0, n)
        for j in range(5):
            x = {t: 1+(2*t+j)**2 % 11 for t in broad(w, L)}
            y = {t: 2+(5*t-j)**2 % 13 for t in broad(w, L)}
            choices = [[1] if t in w and t+L in w else [0, 1] for t in broad(w, L)]
            subset = lambda u, c: sum(v*flag for v, flag in zip(u.values(), c))
            exact = max(F(subset(x, c), subset(y, c)) for c in product(*choices) if any(c))
            assert flexible(x, y, w, L) == exact


def run(root):
    series = data(root)
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(['period', 'months', 'end_month', 'day_weight', 'L', 'lower_log',
                     'upper_log', 'max_upper_log_omit', 'omit', 'exact_upper_product'])
    for (period, n, end), weighted, L in product(PERIODS, (0, 1), SUPPORTS):
        a, b = windows(period, n, end)
        markets = [{key: integer_input(series[m][key], weighted) for key in OCC} for m in MARKETS]
        reciprocal = [bound(m, a, b, L, True) for m in markets]
        upper = [bound(m, a, b, L) for m in markets]
        assert prod(upper)*prod(reciprocal) >= 1
        high, om = max((prod(upper)/u, market) for market, u in zip(MARKETS, upper))
        from math import log
        writer.writerow([period, n, end, weighted, L, score(prod(reciprocal), -1), score(prod(upper)),
                         ff(log(high)/5), om, str(prod(upper))])


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    examples()
    run(source())
