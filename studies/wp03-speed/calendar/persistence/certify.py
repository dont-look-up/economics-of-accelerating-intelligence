"""Outward full-cover verification, independent of the adaptive search.

A lower cut uses one wave per closed cell and an upper support propagated
with a separate endpoint choice at every date and origin. An upper bound
uses one shared rational parameter and a feasible mixture per wave. The
calculation checks the full partition and every mixture with integers.
"""
from fractions import Fraction as F
from itertools import product, combinations
from functools import lru_cache
import json
import csv
from pathlib import Path
from enclose import exact_rows, PREC
from history_chain import HERE, DATES, BASE, COUNTS

Q = 2**32
S = PREC


def read(folder, name):
    with (folder/name).open() as f:
        return list(csv.DictReader(f))


def data():
    inp = read(BASE/'historical', 'targets.csv')
    row = read(BASE/'validation', 'targets.csv')[0]
    inp.append(dict(row, survey='2024-01', first='2021-01'))
    waves = {}
    for row in inp:
        vals = tuple(F(row[s+'_pct'])/100 for s in 'EUN')
        pt = tuple(p/sum(vals) for p in vals)
        box = []
        for i, j in combinations(range(3), 2):
            k = 3-i-j
            for a, b in product((F(1, 2000), F(-1, 2000)), repeat=2):
                y = [None]*3
                y[i], y[j] = vals[i]+a, vals[j]+b
                y[k] = 1-y[i]-y[j]
                if abs(y[k]-vals[k]) <= F(1, 2000):
                    box.append(tuple(y))
        assert box
        survey = row['survey']
        waves[survey] = (DATES.index(row['first']), DATES.index(survey), pt, set(box))
    assert len(waves) == 13
    return waves


WAVES = data()


@lru_cache(None)
def matrix(t, k):
    """Floor transitions, each row at most 4/S TV away from the exact row."""
    q = exact_rows()[t]
    def live(j, recent):
        a = q[j, 0, recent, False]
        b = q[j, 1 if k >= 0 else -1, recent, False]
        return tuple(((Q-abs(k))*x+abs(k)*y)//Q for x, y in zip(a, b))
    row = COUNTS[t+1][0]
    e = tuple(a*S//sum(row) for a in row[1:])
    out = (e, live(1, True), live(2, True), live(1, False), live(2, False))
    assert all(0 <= min(pair) and sum(pair) <= S for pair in out)
    return out


def dot(p, v):
    return sum(x*y for x, y in zip(p, v))


def mul(tr, x, i):
    b = 1 if i == 0 else 3
    a, c = tr
    return x[0]+(a*(x[b]-x[0])+c*(x[b+1]-x[0]))//S


@lru_cache(None)
def lower_bound(l, r, w, score, mode):
    start, end, y, box = WAVES[w]
    assert -Q <= l < r <= Q and l*r >= 0
    # The rounded score itself is the separating direction.
    a = tuple(round(v*S) for v in score)
    assert min(a) >= 0 and max(a) <= S
    x = a+a[1:]
    best = 0
    for t in range(end-1, start-1, -1):
        lo, hi = matrix(t, l), matrix(t, r)
        x = tuple(max(mul(lo[i], x, i), mul(hi[i], x, i)) for i in range(5))
        if t-start < 36:
            best = max(best, x[1], x[0] if 'E' in mode else 0)
    # Four units for transitions, one for the score product. Maximization
    # and taking expectations do not amplify the previous sup error.
    cap = best+5*(end-start)
    return (max(0, F(dot(y, a)-cap, S)),
            max(0, F(min(dot(v, a) for v in box)-cap, S)))


@lru_cache(None)
def vertex(w, k, idx, s):
    first, end, _, _ = WAVES[w]
    assert 0 <= idx < 36 and s in ('U', 'E')
    init = first+idx
    components = []
    for j in range(3):
        a = tuple(S*(i == j) for i in (0, 1, 2, 1, 2))
        for t in range(end-1, init-1, -1):
            a = tuple(mul(row, a, b) for b, row in enumerate(matrix(t, k)))
        components.append(F(a[0 if s == 'E' else 1], S))
    return tuple(components), F(5*(end-init), S)


def orient(a, b, c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])


def upper_bound(w, k, mix, mode):
    y = WAVES[w][2]
    x, weight, errors = [], [], []
    for (idx, s), q in mix:
        assert s in mode and q >= 0
        pt, err = vertex(w, k, idx, s)
        x.append(pt)
        weight.append(q)
        errors.append(err)
    assert sum(weight) > 0
    weight = [F(t)/sum(weight) for t in weight]
    center = tuple(dot(weight, v) for v in zip(*x))
    residual = max(abs(a-b) for a, b in zip(y, center))+dot(weight, errors)
    # When y lies strictly inside an approximating triangle, sign-test all
    # orientations with a conservative determinant error bound. Coordinates
    # lie in [0,1]. Products of differences each move by at most 4 max(err).
    if len(x) == 3:
        a, b, c = x
        signs = [orient(a, b, y), orient(b, c, y), orient(c, a, y)]
        delta = 8*max(errors)
        if min(signs) > delta or max(signs) < -delta:
            return F(0)
    return residual


def show(a, upper=False):
    num = a.numerator*10**11
    val = (num+(a.denominator-1 if upper else 0))//a.denominator
    return f'{val//10**9}.{val%10**9:09}'


def check(folder=HERE, output=True):
    source = json.loads((folder/'fits.json').read_text(), parse_float=F)
    cells = source['cells']
    profiles = source['profiles']
    full = {(m, o) for m in ('U', 'EU') for o in (None, *WAVES)}
    use = set()
    out = ['initial omit candidate_theta cells lower_pp upper_pp rounded_lower_pp largest_wave gap_pp'.split()]
    detail = ['initial survey witness_upper_pp date_mix'.split()]
    for spec in profiles:
        mode, omit = spec['mode'], spec['omit']
        full.remove((mode, omit))
        k = spec['at']
        assert spec['den'] == Q and -Q <= k <= Q
        need = set(WAVES)-{omit}
        assert set(spec['mix']) == need
        last = -Q
        cover = []
        for idx in spec['tiles']:
            use.add(idx)
            l, r, w, a = cells[idx]
            assert w in need and l == last
            cover.append(lower_bound(l, r, w, tuple(a), mode))
            last = r
        assert last == Q
        lo = min(q[0] for q in cover)
        rounded_lo = min(q[1] for q in cover)
        upper = []
        for w, mix in spec['mix'].items():
            hi = upper_bound(w, k, mix, mode)
            upper.append((hi, w))
            if omit is None:
                parts = '|'.join(f'{DATES[WAVES[w][0]+idx]}/{s}/{float(t):.10f}'
                                 for (idx, s), t in mix if t)
                detail.append([mode, w, show(hi, True), parts])
        high, which = max(upper)
        assert lo <= high
        if spec['stop'] != 'limit':
            assert high-lo <= F(1, 10**6)
        out.append([mode, omit or 'none', f'{k/Q:.12f}', len(cover), show(lo),
                    show(high, True), show(rounded_lo), which, show(high-lo, True)])
    assert not full and use == set(range(len(cells)))
    if output:
        for n, rows in [('pooled.csv', out), ('mixtures.csv', detail)]:
            with (folder/n).open('w', newline='') as f:
                csv.writer(f, lineterminator='\n').writerows(rows)
    return out


if __name__ == '__main__':
    for r in check():
        print(*r)
