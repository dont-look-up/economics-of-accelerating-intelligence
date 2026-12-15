"""Independent checks of optimal policies, cardinality, discontinuity and calibration."""
from fractions import Fraction as F
from itertools import product
from math import log, prod, expm1

from monthly import data, source, windows, MARKETS, OCC
from cohort import (PERIODS, FRACTIONS, combination, objective, values, transfers,
                    broad, max_growth, integer_input)
from common import bound
from variation import methods, upper, threshold, best, exact_example


def small():
    tests = 0
    for n, gap, L in product((1, 2), (0, 1), (1, 2)):
        a, b = range(0, n), range(n+gap, 2*n+gap)
        for direction in (False, True):
            old, new = (a, b) if direction else (b, a)
            ts = sorted(set(broad(a, L)) | set(broad(b, L)))
            y = {t: 2+(t**2+3*t+1) % 7 for t in ts}
            fixed = transfers(y, old, new, L)
            destinations = set()
            for placement in product(range(L+1), repeat=len(ts)):
                pair = tuple(sum(y[t] for t, j in zip(ts, placement) if t+j in w)
                             for w in (new, old))
                destinations.add(pair)
            assert fixed[1] in destinations
            assert all(fixed[1][0] >= x and fixed[1][1] <= z for x, z in destinations)
            for q in (F(0), F(1, 7), F(1, 2), F(9, 10)):
                direct = max(((1-q)*h+q*v)/((1-q)*l+q*w)
                             for v, w in destinations for h, l in fixed[0])
                assert max_growth(fixed, q)[0] == direct
                tests += 1
    print('Exhaustive assignment cases', tests)


def realize(series, w, L, lags, q, delta, cut):
    """Explicit lag laws on every cohort. Return realized x/y inside one window."""
    x, y = series
    optional = {t for t in broad(w, L) if not (t in w and t+L in w)}
    order = sorted(optional, key=lambda t: F(x[t], y[t]), reverse=True)
    selected = set(order[:cut])
    total = [F(0), F(0)]
    for t in broad(w, L):
        inside = min(d for d in range(L+1) if t+d in w)
        outside = next((d for d in range(L+1) if t+d not in w), None)
        if outside is None:
            px = py = F(1)
        else:
            px, py = ((F(1), 1-delta) if t in selected else (delta, F(0)))
        profiles = []
        for h, p in enumerate((px, py)):
            z = [F(0)]*(L+1)
            z[inside] = p
            if outside is not None:
                z[outside] = 1-p
            assert min(z) >= 0 and sum(z) == 1
            profiles.append(z)
            movement = [(1-q)*int(lags[h] == j) + q*alpha for j, alpha in enumerate(z)]
            assert min(movement) >= 0 and sum(movement) == 1
            total[h] += series[h][t]*sum(m for j, m in enumerate(movement) if t+j in w)
        gap = sum(abs(a-b) for a, b in zip(*profiles))/2
        assert gap <= delta
    assert min(total) > 0
    return total[0]/total[1]


def verify_witness(X, probs, design, q, delta):
    period, n, end, wt, L = design
    a, b = windows(period, n, end)
    attained = F(1)
    for country, model in zip(MARKETS, probs):
        r, choices = best(model, q, delta)
        s, i = [integer_input(X[country][k], wt) for k in OCC]
        j, k, g, h = choices
        high = realize((s, i), b, L, (j, k), q, delta, g)
        inverse = realize((i, s), a, L, (k, j), q, delta, h)
        assert high*inverse == r
        attained *= r
    return attained


def run(X):
    small()
    print('Discontinuity example. Relative growth factors with TV equal to 0.005 or 0.0000000005.')
    print(' '.join(f'{float(v)**(1/6):.10f}' for v in exact_example(X)))
    count = 0
    maxima, deletions = [], []
    for (p, n, end), wt, L in product(PERIODS, (0, 1), (3, 6)):
        if p == 'pre' and L == 6:
            continue
        design = (p, n, end, wt, L)
        probs = methods(X, *design)
        positive = combination(X, *design)[0]
        windows_for_bound = windows(p, n, end)
        envelopes = [bound({k: integer_input(X[m][k], wt) for k in OCC}, *windows_for_bound, L)
                     for m in MARKETS]
        if p == 'main':
            assert prod(envelopes) < 1
            maxima.append((prod(envelopes), design))
            for m, y in zip(MARKETS, envelopes):
                assert prod(envelopes)/y < 1
                deletions.append((prod(envelopes)/y, design, m))
        qs = list(FRACTIONS)
        if design == ('main', 3, 9, 0, 3):
            qs += [F('.077254')]
        for q in qs:
            status, lo, hi, common, free = threshold(probs, q)
            assert free == objective(values(positive, q))
            assert common <= prod(envelopes)
            if status == 'bracket':
                assert upper(probs, q, lo) < 1
                assert verify_witness(X, probs, design, q, hi) >= 1
                count += len(MARKETS)
                if q == F('.077254'):
                    print('q=.077254 critical delta', f'{float(lo):.12f}', f'{float(hi):.12f}')
            if status == 'infimum_only':
                assert L >= n and q == 1 and upper(probs, q, F(1, 10**9)) is None
    print('Explicit market-level threshold witnesses', count)
    top, design = max(maxima)
    omit, which, name = max(deletions)
    for h, num, label in [(top, 6, design), (omit, 5, (*which, name))]:
        print('All-q conservative bound', *label, f'{log(h)/num:.12f}',
              f'{100*expm1(log(h)/num):.8f}%')


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    run(data(source()))
