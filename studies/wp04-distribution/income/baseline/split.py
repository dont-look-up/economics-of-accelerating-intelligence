"""Sharp bounds for a common, possibly fractional, wage-portfolio matching.

All cell values are integer millionths before the positive date-one scale p**(-e-b).
Only the six (markup, payout) combinations determine the rank problem.
"""
from fractions import Fraction
from functools import lru_cache
from itertools import permutations
from statistics import median

SLOTS = (8, 13, 19, 25, 35)
PAIRS = tuple(zip((0, 0, 3, 7, 90), (0, 5, 15, 30, 50)))
ORDERS = tuple(permutations(range(5)))


def names(order):
    return ''.join(str(j + 1) for j in order)


def arrays(markup, payout):
    if payout not in (0, .4, 1) or markup not in (1.25, 1.5):
        raise ValueError("Only the design grid is encoded in integer units")
    factor = 55 if markup == 1.25 else 110
    claims = [10*d + round(10*payout)*p for d, p in PAIRS]
    x = tuple(tuple(8000*l + 80*h for l in SLOTS) for h in claims)
    y = tuple(tuple(4200*l + factor*h for l in SLOTS) for h in claims)
    return x, y


def at_order(table, order):
    return tuple(table[j][i] for i, j in enumerate(order))


def lower_median(rows, weights):
    n = len(rows[0])
    if sum(weights) != 1 or min(weights) < 0:
        raise ValueError("Expected a probability vector")
    mass = 0
    for z, w in sorted((v,w) for row,w in zip(rows,weights) for v in row):
        mass += w
        if 2*mass >= n:
            return z
    raise ArithmeticError("Invalid rows")


def support(a, b):
    """Find weights with mean a >= 5/2 and mean b > 5/2, or return None.

    Keep the largest b at each a. The maximum of b on the truncated convex
    hull occurs either at a pure point or on a segment at a=5/2.
    """
    best = {}
    for i, (x, y) in enumerate(zip(a, b)):
        if x >= 3 and y >= 3:
            return (i, i, Fraction(1))
        if x not in best or y > best[x][0]:
            best[x] = (y, i)
    for x, (y, i) in best.items():
        if x >= 3:
            continue
        for z, (w, j) in best.items():
            if z >= 3 and (2*z-5)*y + (5-2*x)*w > 5*(z-x):
                return (i, j, Fraction(2*z-5, 2*(z-x)))
    return None


def upper(before, after):
    """Maximise lower-median(after) / lower-median(before) over all matchings."""
    x = [at_order(before, order) for order in ORDERS]
    y = [at_order(after, order) for order in ORDERS]
    ax = {z: [sum(v <= z for v in row) for row in x] for z in sorted(set(sum(before, ())))}
    by = {z: [sum(v >= z for v in row) for row in y] for z in sorted(set(sum(after, ())))}
    ratios = sorted(((Fraction(v, u), u, v) for u in ax for v in by), reverse=True)
    for r, u, v in ratios:
        witness = support(ax[u], by[v])
        if witness is not None:
            i, j, w = witness
            xq = lower_median((x[i], x[j]), (w, 1-w))
            yq = lower_median((y[i], y[j]), (w, 1-w))
            if (xq, yq) != (u, v):
                raise ArithmeticError("Non-attaining matching")
            return r, names(ORDERS[i]), names(ORDERS[j]), w
    raise ArithmeticError("Finite nonempty assignment set")


@lru_cache(None)
def exact(markup, payout):
    x, y = arrays(markup, payout)
    pure = [Fraction(median(at_order(y,o)), median(at_order(x,o))) for o in ORDERS]
    lo, *wl = upper(y, x)
    hi, *wh = upper(x, y)
    if 1 / lo > min(pure) or hi < max(pure):
        raise ArithmeticError("Relaxation cannot shrink the feasible set")
    return min(pure), max(pure), 1/lo, hi, wl, wh


if __name__ == "__main__":
    for m in (1.25, 1.5):
        for l in (0, .4, 1):
            print(m, l, exact(m, l))
