"""Unrestricted common gap. Exact identification of how late losses must be."""
from fractions import Fraction as F
from math import lcm
from itertools import combinations
from pathlib import Path
import csv
import json

from verify import CELLS, D, BOX, dot, mix, walk, Z, unit, read, HERE


def solve(a, b):
    # Fraction-free elimination, after clearing denominators within each row.
    n = len(a)
    m = []
    for row, value in zip(a, b):
        v = (*row, value)
        f = lcm(*(z.denominator for z in v))
        m.append([z.numerator*(f//z.denominator) for z in v])
    prev = 1
    for k in range(n):
        if not m[k][k]:
            idx = next((i for i in range(k+1, n) if m[i][k]), None)
            if idx is None:
                return None
            m[k], m[idx] = m[idx], m[k]
        pivot = m[k][k]
        for i in range(k+1, n):
            for j in range(k+1, n+1):
                p = m[i][j]*pivot-m[i][k]*m[k][j]
                assert p % prev == 0
                m[i][j] = p//prev
            m[i][k] = 0
        prev = pivot
    x = [F(0)]*n
    for k in reversed(range(n)):
        x[k] = (F(m[k][-1])-dot(m[k][:-1], x))/m[k][k]
    return tuple(x)


def form(lag, kind, x):
    # x = (k, b, [c], [yE, yU]),   y = ((w PD + b eU) PJ + c eU).
    # b, c are shares entering U in December and January, respectively.
    k, b = x[:2]
    c = x[2] if lag else F(0)
    m = 34-lag
    y = BOX['point'][0] if kind == 'point' else (*x[-2:], 1-sum(x[-2:]))
    dec = solve(list(zip(*CELLS[D[36]])), (y[0], y[1]-c, y[2]))
    w = solve(list(zip(*CELLS[D[35]])), (dec[0], dec[1]-b, dec[2]))
    assert sum(w)+b+c == 1
    # Nonnegative affine functions. At most k of wU may arrive in November.
    g = [b, k-b, 1-k, *w, m*k-w[0]-w[2], (m+1)*k-sum(w)]
    if lag:
        g.extend((c, k-c))
    if kind == 'round':
        for p, r in zip(y, (661, 183, 157)):
            g += [p-F(2*r-1, 2000), F(2*r+1, 2000)-p]
    return w, y, tuple(g)


def equations(lag, kind):
    n = 2+lag+2*(kind == 'round')
    d = form(lag, kind, (F(0),)*n)[2]
    cols = [form(lag, kind, tuple(F(i == j) for i in range(n)))[2] for j in range(n)]
    A = [tuple(u-t for u in row) for row, t in zip(zip(*cols), d)]
    return n, A, d


def candidates(n, A, d):
    for subset in combinations(range(len(d)), n):
        a = [A[i] for i in subset]
        b = [-d[i] for i in subset]
        x = solve(a, b)
        if x is not None and all(dot(row, x)+c >= 0 for row, c in zip(A, d)):
            yield x, subset


def certificate(pts, A, d, index, sign):
    goal = tuple(F(sign*(i == index)) for i in range(len(A[0])))
    opt = min(dot(goal, x) for x, _ in pts)
    for x, subset in pts:
        if dot(goal, x) != opt:
            continue
        a = [A[i] for i in subset]
        lam = solve(list(zip(*a)), goal)
        if lam is not None and min(lam) >= 0:
            assert mix(lam, a) == goal
            assert -dot(lam, [d[i] for i in subset]) == opt
            return x, dict(zip(subset, lam))
    raise ArithmeticError('missing lower bound')


def witness(lag, kind, x):
    w, y, g = form(lag, kind, x)
    assert min(g) >= 0
    q, b = x[:2]
    c = x[2] if lag else F(0)
    a = min(q, w[1])
    z = (w[0], w[1]-a, w[2])
    m = 34-lag
    v = [sum(z)/m]*m + [a, b]+([c] if lag else [])
    assert len(v) == 36 and sum(v) == 1 and 0 <= min(v) <= max(v) <= q
    # Every November row sends the surviving pre-November stock to z/sum(z).
    p = tuple(t/sum(z) for t in z) if sum(z) else unit('U')
    boot = [Z]*lag+[(0, t, 0) for t in v]+[Z]*(1-lag)
    endpoint, _ = walk(boot, [CELLS['2025-09'], (p,)*3])
    assert endpoint == y
    return [v[0], a, b, c], p, y


def generate(folder=HERE):
    store = []
    rows = ['lag target objective bound_pct peak_pct each_early_pct novU_pct decU_pct janU_pct dec_loss_pct'.split()]
    for lag in (0, 1):
        for kind in ('point', 'round'):
            n, A, d = equations(lag, kind)
            pts = list(candidates(n, A, d))
            for goal, i, sign in [('min_peak', 0, 1), ('min_dec', 1+lag, 1), ('max_dec', 1+lag, -1)]:
                x, dual = certificate(pts, A, d, i, sign)
                w, p, y = witness(lag, kind, x)
                peak = max(w)
                if i == 0:
                    assert peak == x[i]
                rows.append([lag, kind, goal]+[f'{float(t*100):.7f}' for t in (x[i], peak, *w, w[2+lag])])
                store.append(dict(lag=lag, kind=kind, goal=goal, variable=i,
                                  sign=sign, x=x, multipliers=dual, loss_weights=w,
                                  November_rows=p, y=y))
    with (folder/'concentration.csv').open('w', newline='') as f:
        csv.writer(f, lineterminator='\n').writerows(rows)
    (folder/'concentration.json').write_text(json.dumps(store, default=str, indent=2)+'\n')


def benchmark():
    q = {r['month']: int(r['EU']) for r in read(HERE.parent/'data'/'flows.csv')
         if D[0] <= r['month'] <= D[35] and r['EU'] != '.'}
    assert len(q) == 34
    return sum(q.values()), q[D[35]], max((v, t) for t, v in q.items())


if __name__ == '__main__':
    generate()
    print('E to U, 34 observed months (thousands), December, maximum:', benchmark())
