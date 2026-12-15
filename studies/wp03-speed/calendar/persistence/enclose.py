"""Certify sign changes of compressed wait by integer Bernstein bounds.

Every row endpoint starts with fractions reconstructed from the integer
counts. All arithmetic affecting sign enclosures uses Python integers.
Bounds grow outwards under products, additions and de Casteljau steps.
"""
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import csv
import json
import itertools
import history_chain as h
from history_chain import HERE, DATES, COUNTS

PREC = 10**24
DEN = 60*PREC
DEPTH = 35
FULL = 2**DEPTH
TINY = DEN//10**9


def fraction(p, up):
    return (p.numerator*PREC+(p.denominator-1 if up else 0))//p.denominator


def unmixed(x, c):
    den = list(map(sum, c))
    z = tuple(sum(x[i]*F(c[i][j], den[i]) for i in range(3)) for j in range(3))
    r = tuple((x[0]*F(c[0][j], den[0]))/z[j] for j in (1, 2))
    assert all(0 < q < 1 for q in r)
    return z, r


@lru_cache(None)
def exact_rows():
    z = tuple(F(i, sum(map(sum, COUNTS[0]))) for i in map(sum, COUNTS[0]))
    out = []
    for now, future in zip(COUNTS, COUNTS[1:]):
        z, recent = unmixed(z, now)
        active = {}
        for j, r in enumerate(recent, 1):
            a, b, c = future[j]
            p = F(a, a+b+c)
            for side, v in enumerate((r*p, min(r, p), max(0, r+p-1))):
                for fresh in (False, True):
                    pr = 1-(v/r if fresh else (p-v)/(1-r))
                    pair = (pr*F(b, b+c), pr*F(c, b+c))
                    assert min(pair) >= 0 and sum(pair) <= 1
                    for up in (False, True):
                        active[(j, (0, 1, -1)[side], fresh, up)] = tuple(fraction(i, up) for i in pair)
        out.append(active)
    return out


def level(duo, transitions, d, s, side, up):
    # Degree d-1 continuation on both live statuses, degree 1 rows.
    fresh = d == 59
    u, n = duo
    a, b = transitions[(s, 0, fresh, up)]
    c, e = transitions[(s, side, fresh, up)]
    scale = d*PREC
    rnd = scale-1 if up else 0
    out = []
    for k in range(d+1):
        left = (d-k)*(a*u[k]+b*n[k]) if k < d else 0
        right = k*(c*u[k-1]+e*n[k-1]) if k else 0
        out.append(PREC+(left+right+rnd)//scale)
    return out


def coefficients(side, up):
    rows = exact_rows()
    future = [([PREC], [PREC]) for _ in DATES]
    for d in range(1, 60):
        layer = []
        for r, next_pair in zip(rows, future[1:]):
            x = level(next_pair, r, d, 1, side, up)
            n = level(next_pair, r, d, 2, side, up) if d < 59 else None
            layer.append((x, n))
        future = layer
    assert len(future) == 310
    return [x for x, _ in future]


def contrasts(side):
    lo = coefficients(side, False)
    hi = coefficients(side, True)
    def prefix(rows):
        answer = [[0]*60]
        for v in rows:
            answer.append([a+b for a, b in zip(answer[-1], v)])
        return answer
    low, high = prefix(lo), prefix(hi)
    def contrast(a, b, t):
        return [4*(v-u) - (y-x) - (w-z)
                for u, v, x, y, z, w in zip(a[t+24], a[t+36], b[t], b[t+24], b[t+36], b[t+60])]
    for t in range(251):
        a = contrast(low, high, t)
        b = contrast(high, low, t)
        assert all(0 <= y-x <= DEN//10**16 for x, y in zip(a, b))
        yield a, b


def bisect(vec, up):
    l, r = [vec[0]], [vec[-1]]
    while len(vec) > 1:
        vec = [(a+b+int(up))//2 for a, b in zip(vec, vec[1:])]
        l.append(vec[0])
        r.append(vec[-1])
    return l, r[::-1]


def sign(a, b):
    return int(a > 0)-int(b < 0)


def count(a, b, l=0, r=FULL):
    """Prove sign by the convex hull or isolate a root between dyadic rationals."""
    if min(a) > 0 or max(b) < 0:
        return []
    if all(x == 0 for x in a+b):
        return [('zero', l, r)]
    if r == FULL and a[-1] == b[-1] == 0:
        k = len(a)-1
        while k >= 0 and a[k] == b[k] == 0:
            k -= 1
        if min(a[:k+1]) > 0 or max(b[:k+1]) < 0:
            return [('end', FULL, FULL)]
    if r-l == 1:
        opposite = sign(a[0], b[0])*sign(a[-1], b[-1]) == -1
        # Positive first differences certify monotonicity (negative likewise).
        monotone = (all(x > y for x, y in zip(a[1:], b))
                    or all(x < y for x, y in zip(b[1:], a)))
        return [('cross' if monotone and opposite else 'unknown', l, r)]
    m = (l+r)//2
    a0, a1 = bisect(a, False)
    b0, b1 = bisect(b, True)
    return count(a0, b0, l, m)+count(a1, b1, m, r)


def midpoint(a, b):
    while len(a) > 1:
        a = [(x+y)//2 for x, y in zip(a, a[1:])]
        b = [(x+y+1)//2 for x, y in zip(b, b[1:])]
    return a[0], b[0]


def on_grid(a, b):
    pairs = [(a[0], b[0])]
    a0, a1 = bisect(a, False)
    b0, b1 = bisect(b, True)
    pairs += [midpoint(a0, b0), (a0[-1], b0[-1]), midpoint(a1, b1), (a[-1], b[-1])]
    return pairs


def value(a, b, p, q):
    """Integer enclosure at p / q."""
    while len(a) > 1:
        a = [(x*(q-p)+y*p)//q for x, y in zip(a, a[1:])]
        b = [(x*(q-p)+y*p+q-1)//q for x, y in zip(b, b[1:])]
    return a[0], b[0]


def scan(orig, limit):
    """Find starts with a sign reversal strictly beyond a specified margin."""
    direct, side = orig
    events, any_at, ties, unknown, examples = [], set(), set(), [], []
    for t, (a, b) in enumerate(direct):
        s = sign(a[0], b[0])
        assert s
        low, high = (a, b) if s == 1 else ([-x for x in b], [-x for x in a])
        left = [x+limit for x in low]
        right = [x+limit for x in high]
        results = count(left, right)
        for k, lo, hi in results:
            if k == 'cross':
                any_at.add(t)
                events.append((lo, hi, t))
            elif k == 'end':
                ties.add(t)
            else:
                unknown.append((k, lo, hi, t))
    # Nonoverlapping events are ordered. Within each connected group, the
    # largest possible count is bounded by allowing all entries first.
    if unknown:
        raise ArithmeticError(('unresolved roots', unknown[:4]))
    reversed_now = set()
    last, ceiling, clusters = 0, 0, []
    for lo, hi, t in sorted(events):
        if not clusters or lo > clusters[-1][1]:
            clusters.append([lo, hi, [t]])
        else:
            clusters[-1][1] = max(clusters[-1][1], hi)
            clusters[-1][2].append(t)
    coincident = []
    for lo, hi, ids in clusters:
        assert len(set(ids)) == len(ids)
        if len(ids) > 1:
            coincident.append((lo, hi, [DATES[t] for t in ids]))
        if lo > last:
            examples.append((len(reversed_now), last, lo))
        ceiling = max(ceiling, len(reversed_now | set(ids)))
        reversed_now.symmetric_difference_update(ids)
        last = hi
    if last < FULL:
        examples.append((len(reversed_now), last, FULL))
    high = max(x[0] for x in examples)
    if high != ceiling:
        raise ArithmeticError(('unordered crossings matter', high, ceiling, coincident))
    select = max((z for z in examples if z[0] == high), key=lambda z: z[2]-z[1])
    _, l, r = select
    # Directly certify an attaining point even for the finite precision margin.
    n = 0
    for a, b in direct:
        low, top = value(a, b, l+r, 2*FULL)
        s = sign(a[0], b[0])
        i, j = (low, top) if s == 1 else (-top, -low)
        assert j < -limit or i > -limit
        n += j < -limit
    assert n == high
    detail = [(t, 'cross', lo, hi) for lo, hi, t in events]+[(t, 'end', FULL, FULL) for t in ties]
    assert len(reversed_now-ties) == sum(sign(a[0], b[0]) *
             (a[-1]+b[-1]) < -2*limit for a, b in direct)
    return any_at, detail, dict(side=side, interior_roots=len(events),
                                 endpoint_contacts=len(ties), ever=len(any_at), clusters=coincident,
                                 simultaneous=high, witness=side*(l+r)/(2*FULL),
                                 interval=sorted([side*l/FULL, side*r/FULL]))


def run(folder=HERE):
    out, info = [], {}
    both = {-1: list(contrasts(-1)), 1: list(contrasts(1))}
    width = 0
    for side, arr in both.items():
        for t, (a, b) in enumerate(arr):
            width = max(width, max(y-x for x, y in zip(a, b)))
            if side == 1:
                a0, b0 = both[-1][t]
                assert (a0[0], b0[0]) == (a[0], b[0])
    info['degree'] = 59
    info['depth'] = DEPTH
    info['coefficient_scale'] = DEN
    info['max_scaled_width'] = width
    for limit, key in ((0, 'strict'), (TINY, 'tolerance'), (DEN//10, 'material')):
        row = []
        union = set()
        for side, arr in both.items():
            cases, detail, result = scan((arr, side), limit)
            union.update(cases)
            row.append(result)
            for t, label, lo, hi in sorted(detail):
                out.append([key, side, DATES[t], label, lo, hi, FULL])
        info[key] = dict(sides=row, union=len(union),
                         simultaneous=max(o['simultaneous'] for o in row))
    with (folder/'roots.csv').open('w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['margin', 'side', 'start', 'type', 'left_abs', 'right_abs', 'denominator'])
        w.writerows(out)
    (folder/'continuous.json').write_text(json.dumps(info, indent=2)+'\n')
    return info


if __name__ == '__main__':
    print(json.dumps(run(), indent=2))
