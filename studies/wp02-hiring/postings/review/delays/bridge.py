"""P4A certificate via derivative elimination and polynomial ratios on each edge."""
import csv
from fractions import Fraction as F
from itertools import product
from math import prod, log
import sys

from monthly import MARKETS, OCC, windows, source, data
from bernstein import certificate, test
from water_pre import setup, fill, derivative


def route(z, demand):
    """Check an exact allocation of the six inflow cohorts into three dates."""
    assert sum(z) == sum(demand)
    placed = [[0]*3 for _ in z]
    placed[0][0], placed[5][2] = z[0], z[5]
    placed[1][0] = min(z[1], demand[0]-z[0])
    placed[1][1] = z[1]-placed[1][0]
    placed[4][2] = min(z[4], demand[2]-z[5])
    placed[4][1] = z[4]-placed[4][2]
    for c in (2, 3):
        left = z[c]
        for j in range(3):
            remaining = demand[j]-sum(row[j] for row in placed)
            amount = min(left, remaining)
            placed[c][j] = amount
            left -= amount
        assert left == 0
    for c, row in enumerate(placed):
        assert min(row) >= 0 and sum(row) == z[c]
        assert all(amount == 0 or 0 <= 3+j-c <= 3 for j, amount in enumerate(row))
    assert [sum(s) for s in zip(*placed)] == list(demand)


def outcome(x, z, low, high):
    n = fill(x, z, low, high)
    route(z, tuple(a-b for a, b in zip(n, x)))
    return n+x[3:]


def edge(left, right, z, low, high):
    """Enumerate all clipped equalization regimes. Each is a closed interval."""
    def mix(t):
        x = tuple((1-t)*a+t*b for a, b in zip(left, right))
        return outcome(x, z, low, high)
    # Each slot is clipped low, interior, or clipped high.
    def inequalities(x, states):
        a = tuple(v+w for v, w in zip(x, low))
        b = tuple(v+w for v, w in zip(x, high))
        needed = sum(x[:3])+sum(z)
        fixed = sum(a[j] if v < 0 else b[j] for j, v in enumerate(states) if v)
        level = F(needed-fixed, states.count(0))
        for i, v in enumerate(states):
            if v < 0:
                yield a[i]-level
            elif v > 0:
                yield level-b[i]
            else:
                yield level-a[i]
                yield b[i]-level
    regions = set()
    for states in product((-1, 0, 1), repeat=3):
        if 0 not in states:
            continue
        l, h = F(0), F(1)
        for a, b in zip(inequalities(left, states), inequalities(right, states)):
            if min(a, b) >= 0:
                continue
            if max(a, b) < 0:
                h = -1
                break
            if a < 0:
                l = max(l, F(-a, b-a))
            else:
                h = min(h, F(a, a-b))
        if h > l:
            regions.add((l, h))
    pieces = []
    stop = 0
    for a, b in sorted(regions):
        assert a <= stop
        stop = max(b, stop)
        lo, hi = mix(a), mix(b)
        assert mix((a+b)/2) == tuple(F(u+v, 2) for u, v in zip(lo, hi))
        pieces.append([lo, hi])
    assert stop == 1
    return pieces


def solve(x, target, origin, q):
    model = setup(x, target, origin, q)
    fixed, z, lo, hi = model
    kept = derivative(model)
    # Fixed data only. Fail if an edge is insufficient.
    assert len(kept) <= 2
    if len(kept) == 1:
        pieces = [[outcome(fixed[kept[0]], z, lo, hi)]]
    else:
        pieces = edge(*(fixed[j] for j in kept), z, lo, hi)
    l, h, arg, cuts = certificate(pieces)
    return l, h, kept, cuts


def group(series, period, side, q):
    a, b = windows(period)
    rows = []
    for m, k in product(MARKETS, OCC):
        target, origin = (b, a) if (k == OCC[0]) == (side > 0) else (a, b)
        rows.append(solve(series[m][k], target, origin, q))
    l = prod(x[0] for x in rows)
    h = prod(x[1] for x in rows)
    assert l <= h <= l*(1+F(1, 10**8))
    return l, h, sum(len(x[2]) == 2 for x in rows), sum(x[3] for x in rows)


def threshold(series, period):
    assert group(series, period, -1, F(0))[0] > 1
    if group(series, period, 1, F(0))[0] >= 1:
        return F(0), F(0)
    l, h = F(0), F('.5')
    assert group(series, period, 1, l)[1] < 1 < group(series, period, 1, h)[0]
    for step in range(22):
        q = (l+h)/2
        a, b, _, _ = group(series, period, 1, q)
        if a >= 1:
            h = q
        elif b < 1:
            l = q
        else:
            raise ArithmeticError('Refine exact root bound')
    assert group(series, period, 1, l)[1] < 1 <= group(series, period, 1, h)[0]
    return l, h


def run(root):
    test()
    x = data(root)
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow(['period', 'side', 'q', 'q_decimal', 'witness_log', 'outer_log',
                  'edges', 'splits', 'directed_product_lower', 'directed_product_upper'])
    for period in ('pre', 'main'):
        bracket = threshold(x, period)
        for q in sorted(set(map(F, ('0', '.10', '.25', '.50'))) | set(bracket)):
            for side in (1, -1):
                if q in bracket and q != 0 and side == -1:
                    continue
                l, h, edges, cuts = group(x, period, side, q)
                convert = lambda val: f'{side*log(val)/18:.12f}'
                out.writerow([period, side, str(q), f'{float(q):.12f}', convert(l), convert(h),
                              edges, cuts, str(l), str(h)])


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    run(source())
