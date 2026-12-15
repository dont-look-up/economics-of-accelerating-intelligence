"""A history process with the same conditional one-month rows as WP03-C.

State order for the five-state chain:
    E, U after E, N after E, U after U/N, N after U/N.
No persistent type beyond that one bit of memory.
"""
from math import fsum
from pathlib import Path
import sys
import csv
from functools import lru_cache
from typing import NamedTuple
HERE = Path(__file__).resolve().parent
BASE = HERE.parent
sys.path.insert(0, str(BASE))
from flows import entries, months, normalize, move, pooled, FIRST, LAST, HORIZONS

GRID = tuple(t/4 for t in range(-4, 5))
REFERENCES = ('linked', 'equal', 'local')
ENTRY = ('arrival', 'anonymous')
LABELS = ('wait', 'peak', 'at60', 'through60')
DATES = tuple(months(FIRST, LAST))
ALL = entries()
COUNTS = tuple(ALL[d] for d in DATES)
P = tuple(pooled([c]) for c in COUNTS)
TOL = 1e-10


def tv(a, b):
    return fsum(abs(x-y) for x, y in zip(a, b))/2


def share(row):
    return normalize(tuple(map(sum, row)))


def step(prev, mat):
    z = move(prev, mat)
    r = tuple(prev[0]*mat[0][j]/z[j] for j in (1, 2))
    if min(r) <= 0 or max(r) >= 1:
        raise ArithmeticError('empty stratum')
    return z, r


class Bridge(NamedTuple):
    mass: tuple
    recent: tuple
    link_error: float
    stock_error: float


def generate_reference(method, counts, kernels):
    if method not in REFERENCES:
        raise ValueError(method)
    prev = (1/3,)*3 if method == 'equal' else share(counts[0])
    before = None
    for c, mat in zip(counts, kernels, strict=True):
        if method == 'local':
            prev = share(c)
        prev, r = step(prev, mat)
        end = normalize([sum(col) for col in zip(*c)])
        err = tv(end, prev)
        if method == 'local' and err > TOL:
            raise ArithmeticError('local conditioning')
        yield Bridge(prev, r, tv(before, share(c)) if before is not None else 0., err)
        before = end


@lru_cache(None)
def references(method):
    return tuple(generate_reference(method, COUNTS, P))


def hazards(r, p, theta):
    if not 0 < r < 1 or not 0 <= p <= 1 or abs(theta) > 1:
        raise ValueError('incomplete stratum or invalid probability')
    a0 = r*p
    edge = min(r, p) if theta >= 0 else max(0., r+p-1)
    a = edge if abs(theta) == 1 else a0+(edge-a0)*abs(theta)
    hi, lo = a/r, (p-a)/(1-r)
    if min(hi, lo) < -TOL or max(hi, lo) > 1+TOL:
        raise ArithmeticError((r, p, a, theta))
    return tuple(max(0., min(1., x)) for x in (hi, lo))


def replace(row, h):
    u, n = row[1:]
    return h, (1-h)*u/(u+n), (1-h)*n/(u+n)


def rows(r, next_p, theta):
    fresh, past = [], []
    for s, ref in zip(r, next_p[1:], strict=True):
        a, b = hazards(s, ref[0], theta)
        left, right = replace(ref, a), replace(ref, b)
        if max(abs(s*x+(1-s)*y-z) for x, y, z in zip(left, right, ref)) > TOL:
            raise ArithmeticError('monthly conditional restriction')
        fresh.append(left)
        past.append(right)
    return next_p[0], *fresh, *past


def full(row):
    return (row[0]+(0., 0.),)+tuple((p, 0., 0., u, n) for p, u, n in row[1:])


def five(method, theta):
    ref = references(method)
    return [full(rows(b.recent, p, theta)) for b, p in zip(ref[:-1], P[1:], strict=True)]


def check_distribution(method, theta):
    """Reconstruct each conditional row directly with five population masses."""
    ref = references(method)
    high = 0.
    last = None
    for t, mat in enumerate(five(method, theta)):
        e, u, n = ref[t].mass
        r, s = ref[t].recent
        current = e, u*r, n*s, u*(1-r), n*(1-s)
        if last is not None and method != 'local':
            high = max(high, max(abs(x-y) for x, y in zip(last, current)))
        for j, group in enumerate(((0,), (1, 3), (2, 4))):
            mass = sum(current[h] for h in group)
            v = [fsum(current[h]*mat[h][k] for h in group)/mass for k in range(5)]
            high = max(high, tv((v[0], v[1]+v[3], v[2]+v[4]), P[t+1][j]))
        last = tuple(fsum(a*b for a, b in zip(current, col)) for col in zip(*mat))
    if high > TOL:
        raise ArithmeticError('chain collapse')
    return high


def paths(method, theta, entry='arrival'):
    """First month in U, then no E sightings. Curves contain 60 observations."""
    if entry not in ENTRY:
        raise ValueError(entry)
    mats = five(method, theta)
    out = []
    for b in range(len(DATES)-59):
        u, n = 1., 0.
        wait = [1.]
        for t in range(b, b+59):
            if t == b and entry == 'anonymous':
                u, n = P[t+1][1][1:]
            else:
                left, right = mats[t][1 if t == b else 3], mats[t][4]
                u, n = u*left[3]+n*right[3], u*left[4]+n*right[4]
            if min(u, n) < 0 or u+n > wait[-1]+TOL:
                raise ArithmeticError('first spell')
            wait.append(u+n)
        out.append(wait)
    return out


def window(curves, horizon):
    # For each common calendar month, store cumulative stocks across entry
    # cohorts, padded with zero outside the age limit. Avoid subtracting two
    # nearly equal long cumulative times when computing mean wait.
    if len(curves) != 310 or horizon not in HORIZONS:
        raise ValueError('horizon')
    sums = [fsum(curve[:horizon]) for curve in curves]
    rows = []
    for t in range(len(DATES)):
        x = [0.]
        for i, row in enumerate(curves):
            x.append(x[-1]+(row[t-i] if 0 <= t-i < horizon else 0.))
        rows.append(x)

    def values(s, offset, d):
        low = s+offset
        high = low+d
        v = [(z[high]-z[low])/d for z in rows[s:s+119]]
        wait = fsum(sums[low:high])/d
        if abs(fsum(v)-wait) > TOL:
            raise ArithmeticError('cumulative waiting')
        return wait, max(v), v[59], fsum(v[:60])

    for s in range(251):
        slow = values(s, 0, 60)
        fast = values(s, 24, 12)
        yield slow, fast, tuple(a-b for a, b in zip(fast, slow))


def surveys():
    with (BASE/'historical'/'targets.csv').open() as f:
        for r in csv.DictReader(f):
            yield r['survey'], r['first'], normalize([float(r[s+'_pct']) for s in 'EUN'])
    with (BASE/'validation'/'targets.csv').open() as f:
        z = next(csv.DictReader(f))
    assert z['age'] == '20plus'
    yield '2024-01', '2021-01', normalize([float(z[s+'_pct']) for s in 'EUN'])


def conditional(survey, first, matrices):
    m = DATES.index(first)
    end = DATES.index(survey)
    for b in range(m, m+36):
        x = (0., 1., 0., 0., 0.)
        for k in range(b, end):
            x = tuple(fsum(i*j for i, j in zip(x, col)) for col in zip(*matrices[k]))
        yield (x[0], x[1]+x[3], x[2]+x[4])
