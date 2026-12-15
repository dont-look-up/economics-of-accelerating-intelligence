"""Missing-month compatibility for the January 2026 DWS. Standard library only.

Probabilities in all internal routines. Times 0..35 are 2023-01..2025-12.
A role for the unobserved rows is assumed only on this page of the design.
"""
import csv
import json
import sys
from functools import lru_cache
from itertools import permutations, product, combinations
from math import fsum
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from flows import entries, months, pooled, move, STATES

DATES = months('2023-01', '2026-01')
COUNT = entries()
K = {d: pooled([v]) for d, v in COUNT.items()}
GAP = (33, 34)
assert [DATES[i] for i in GAP] == ['2025-10', '2025-11']
I = ((1., 0., 0.), (0., 1., 0.), (0., 0., 1.))
ORDER = tuple(permutations(range(3)))
ZERO = (0., 0., 0.)
MARKS = (0., .01, .02, .05, .10, .20, 1.)
REFS = ('pool', 'Sep', 'Dec')
TOL = 1e-9


def targets(kind):
    with (HERE/'target.csv').open() as f:
        raw, = list(csv.DictReader(f))
    z = tuple(int(raw[k]) for k in STATES)
    if kind == 'point':
        return [tuple(q/sum(z) for q in z)]
    if kind != 'round':
        raise ValueError(kind)
    # Doubled integer counts on a half-tenth-of-a-point grid.
    v = set()
    for i, j, k in ORDER:
        for a, b in product((-1, 1), repeat=2):
            x = [0, 0, 0]
            x[i], x[j] = 2*z[i]+a, 2*z[j]+b
            x[k] = 2000-x[i]-x[j]
            if abs(x[k]-2*z[k]) <= 1:
                v.add(tuple(u/2000 for u in x))
    if not v:
        raise ValueError('empty rounding simplex')
    return sorted(v)


def anchor(year, name):
    rows = [COUNT[f'{year}-{m:02}'] for m in (9, 12)]
    return pooled({'pool': rows, 'Sep': rows[:1], 'Dec': rows[1:]}[name])


def tv(x, y):
    return .5*fsum(abs(a-b) for a, b in zip(x, y))


def dot(x, y):
    return fsum(a*b for a, b in zip(x, y))


def combo(w, rows):
    return tuple(dot(w, col) for col in zip(*rows))


def det(a, b, c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])


def hull(d):
    """Retain one object per boundary vertex in the constant-sum plane."""
    seq = sorted(d)
    if len(seq) <= 2:
        return d

    def lower(v):
        h = []
        for p in v:
            while len(h) > 1 and det(h[-2], h[-1], p) <= 0:
                h.pop()
            h.append(p)
        return h[:-1]
    return {v: d[v] for v in lower(seq)+lower(reversed(seq))}


def optimal(row, radius, order):
    """Maximize any score in decreasing order under an L-infinity box."""
    new = [max(0., x-radius) for x in row]
    left = 1-sum(new)
    for j in order:
        d = min(left, min(1., row[j]+radius)-new[j])
        new[j] += d
        left -= d
    if abs(left) > 1e-13 or tv(new, row) > radius+1e-13:
        raise ArithmeticError('box')
    return tuple(max(0., x) for x in new)


def propagate(x, t, last):
    for s in range(t+1, last+1):
        x = move(x, K[DATES[s]])
    return x


class Path(NamedTuple):
    arrivals: tuple
    policy: tuple


@lru_cache(None)
def before(lag, initial, flat):
    pts = {}
    n = 33-lag
    for t in range(n):
        for state in initial:
            z = propagate(I[STATES.index(state)], t+lag, 32)
            pts[z] = Path(((t, state, 1.),), ())
    if not flat:
        return hull(pts)
    assert initial == 'U' and len(pts) == n
    z = combo((1/n,)*n, list(pts))
    return {z: Path(tuple((t, 'U', 1/n) for t in range(n)), ())}


def feasible(ref, lag, initial, flat, r):
    base = anchor(2025, ref)
    choices = [tuple(optimal(row, r, o) for row in base)
               for o in (ORDER if r else ORDER[:1])]
    rows = before(lag, initial, flat)
    for t in range(33, 37):
        pp = choices if t in GAP else [K[DATES[t]]]
        new = {}
        b = t-lag
        for x, trace in rows.items():
            for p in pp:
                z = move(x, p)
                policy = trace.policy+(p,) if t in GAP else trace.policy
                cells = trace.arrivals
                if flat and b < 36:
                    z = combo((b/(b+1), 1/(b+1)), (z, I[1]))
                    cells = tuple((k, 'U', 1/(b+1)) for k in range(b+1))
                new[z] = Path(cells, policy)
        if not flat and b < 36:
            for state in initial:
                new[I[STATES.index(state)]] = Path(((b, state, 1.),), (base,)*min(2, t-32))
        rows = hull(new)
    return rows


def closest(paths, box, detail):
    """Separate the polygon of y-x from zero, also find a matching mixture."""
    diffs = {tuple(a-b for a, b in zip(y, x)): (path, y)
             for x, path in paths.items() for y in box}
    p = list(hull(diffs))
    edges = list(zip(p, p[1:]+p[:1]))
    scores = list(I)+[tuple(1-x for x in row) for row in I]
    for a, b in edges:
        n = (b[1]-a[1], a[0]-b[0], 0.)
        span = max(n)-min(n)
        if span:
            # Both signs cover the special case of a line segment.
            scores.extend([tuple((t-min(n))/span for t in n),
                           tuple((max(n)-t)/span for t in n)])
    gap, score = max([(0., ZERO)]+[(min(dot(pt, s) for pt in p), s) for s in scores])
    if not detail:
        return gap
    best = (2., None, None)
    for a, b in edges:
        # Infinity norm on the zero-sum plane equals TV.
        lines = [(s*u, s*(v-u)) for s in (1, -1) for u, v in zip(a, b)]
        for t in [0., 1.]+[(h-u)/(v-j) for (u, v), (h, j) in combinations(lines, 2) if v != j]:
            if 0 <= t <= 1:
                z = max(u+v*t for u, v in lines)
                if z < best[0]:
                    best = z, (a, b), (1-t, t)
    for a, b, c in zip([p[0]]*len(p), p[1:], p[2:]):
        d = det(a, b, c)
        if d:
            w = tuple(det(i, j, ZERO)/d for i, j in ((b, c), (c, a), (a, b)))
            if min(w) >= 0 and abs(sum(w)-1) < 1e-11:
                best = 0., (a, b, c), w
                break
    upper, pts, w = best
    if abs(upper-gap) > TOL:
        raise ArithmeticError((upper, gap, score))
    return gap, score, [(q, *diffs[pt]) for q, pt in zip(w, pts) if q]


def trace_paths(mix, lag, anchor_matrix):
    """Collapse a convex mixture to one common policy per month by origin."""
    weights = {}
    flows = [[[0.]*3 for _ in STATES] for _ in GAP]
    for c, path, y in mix:
        for arrival, state, w in path.arrivals:
            key = DATES[arrival]+'/'+state
            weights[key] = weights.get(key, 0.)+c*w
            x = tuple(c*w*h for h in I[STATES.index(state)])
            for t in range(arrival+lag+1, 35):
                k = path.policy[t-33] if t in GAP else K[DATES[t]]
                if t in GAP:
                    for i, u in enumerate(x):
                        for j, v in enumerate(k[i]):
                            flows[t-33][i][j] += u*v
                x = move(x, k)
    rows = [tuple(tuple(v/sum(f) for v in f) if sum(f) > 0 else anchor_matrix[i]
                  for i, f in enumerate(mat)) for mat in flows]
    y = combo([v[0] for v in mix], [v[2] for v in mix])
    return weights, rows, y


def solution(case, kind, r, detail=False):
    ref, lag, s, flat = case
    paths = feasible(ref, lag, s, flat, r)
    if not detail:
        return closest(paths, targets(kind), False)
    gap, a, mix = closest(paths, targets(kind), True)
    w, p, y = trace_paths(mix, lag, anchor(2025, ref))
    parts = []
    if gap < 1e-11:
        base = anchor(2025, ref)
        for q, trace, aim in mix:
            def code(k):
                if k == base:
                    return 'ref'
                return next(''.join(STATES[i] for i in o) for o in ORDER
                            if k == tuple(optimal(v, r, o) for v in base))
            born = '*' if flat else DATES[trace.arrivals[0][0]]+'/'+trace.arrivals[0][1]
            parts.append([born, *map(code, trace.policy), targets(kind).index(aim)])
    return dict(ref=ref, lag=lag, initial=s, dates='flat' if flat else 'free',
                exact_basis=parts,
                target=kind, radius=r, tv=gap, cut=a, weights=w, rows=p, y=y)


def threshold(case, kind):
    if solution(case, kind, 0.) < 1e-13:
        return 'zero', 0., 0.
    if solution(case, kind, 1.) >= 1e-13:
        return 'excluded', 1., None
    lo, hi = 0., 1.
    for _ in range(33):
        mid = (lo+hi)/2
        if solution(case, kind, mid) < 1e-13:
            hi = mid
        else:
            lo = mid
    # Numerical guards. Both sides receive independent dual and primal checks.
    return 'bracket', round(max(0., lo-2e-8), 11), round(min(1., hi+2e-8), 11)


def write(folder, name, rows):
    with (folder/name).open('w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerows(rows)


def run(folder=HERE):
    est = ['reference lag initial dates target result lower_pp upper_pp min_tv0_pp min_tv1_pp min_tv2_pp min_tv5_pp min_tv10_pp min_tv20_pp min_tv100_pp'.split()]
    hide = ['reference year TV_pp month state'.split()]
    records = []
    for ref in REFS:
        for year in range(1995, 2025):
            base = anchor(year, ref)
            err, m, state = max((tv(a, b), m, STATES[i]) for m in (10, 11)
                                for i, (a, b) in enumerate(zip(K[f'{year}-{m}'], base)))
            hide.append([ref, year, round(100*err, 9), m, state])
        for lag, mode, kind in product((0, 1), ('U', 'UN', 'EU', 'flat'), ('point', 'round')):
            s, flat = ('U', True) if mode == 'flat' else (mode, False)
            case = (ref, lag, s, flat)
            state, lo, hi = threshold(case, kind)
            for side, r in (('lo', lo), ('hi', hi)):
                if r is not None:
                    records.append(dict(side=side, **solution(case, kind, r, True)))
            errors = [solution(case, kind, r, True)['tv'] for r in MARKS]
            est.append([ref, lag, s, 'flat' if flat else 'free', kind, state]+[
                round(100*v, 9) if v is not None else '.' for v in (lo, hi, *errors)])
    write(folder, 'results.csv', est)
    write(folder, 'scale.csv', hide)
    (folder/'proof.jsonl').write_text(''.join(json.dumps(r, sort_keys=True,
        separators=(',', ':'), allow_nan=False)+'\n' for r in records))


if __name__ == '__main__':
    run()
