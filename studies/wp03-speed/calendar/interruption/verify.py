"""Independent-algorithm certificates. Does not import the polygon solver.

Each finite threshold is checked from below by an exact dynamic program at
one separating score and from above by exact feasible occupation measures.
All decimal inputs here are read as rational numbers. This file never uses
a tolerance for setting a feasibility sign. Numerical witnesses are also
replayed separately, with tolerance for displayed precision.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product, permutations
from pathlib import Path
import csv
import json
import math

HERE = Path(__file__).resolve().parent
S = 'EUN'
D = tuple(f'{2023+t//12}-{t%12+1:02}' for t in range(37))
G = (33, 34)
Z = (F(0),)*3


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def mix(w, rows):
    return tuple(dot(w, col) for col in zip(*rows))


def tv(a, b):
    return sum(abs(x-y) for x, y in zip(a, b))/2


def unit(s):
    return tuple(F(k == s) for k in S)


def add(x, y):
    return tuple(u+v for u, v in zip(x, y))


def transitions():
    inp = {r['month']: r for r in read(HERE.parent/'data'/'flows.csv')}
    assert all(inp[D[t]][c+d] == '.' for c in S for d in S for t in G)
    def build(dates):
        out = []
        for s in S:
            sums = [sum(int(inp[d][s+h]) for d in dates) for h in S]
            out.append(tuple(F(n, sum(sums)) for n in sums))
        return tuple(out)
    table = {d: build([d]) for t, d in enumerate(D) if t not in G}
    return table, {'pool': build([D[32], D[35]]), 'Sep': table[D[32]], 'Dec': table[D[35]]}


CELLS, REF = transitions()
# The three displayed percentages sum to 100.1. The rounded target is the
# simplex formed by subtracting one half tenth from exactly two entries.
BOX = {'point': [(F(661, 1001), F(183, 1001), F(157, 1001))],
       'round': sorted(tuple(F(2*z-(i != k), 2000) for i, z in enumerate((661, 183, 157)))
                       for k in range(3))}


def endpoint_row(b, r, order):
    i, j, k = order
    w = [None]*3
    w[i] = min(F(1), b[i]+r)
    w[k] = max(F(0), b[k]-r)
    w[j] = 1-w[i]-w[k]
    assert min(w) >= 0 and tv(w, b) <= r
    return tuple(w)


@lru_cache(512)
def vertices(b, r):
    """Enumerate all pairwise box-face intersections, no sort rule."""
    points = set()
    for i, j, k in permutations(range(3)):
        for a, c in product((1, -1), repeat=2):
            p = [None]*3
            p[i] = min(1, max(0, b[i]+a*r))
            p[j] = min(1, max(0, b[j]+c*r))
            p[k] = 1-p[i]-p[j]
            if p[k] >= 0 and abs(p[k]-b[k]) <= r:
                points.add(tuple(p))
    assert len(points) > 0
    return points


def support(z):
    a = z['cut']
    assert min(a) >= 0 and max(a) <= 1
    b = REF[z['ref']]
    bound = min(dot(y, a) for y in BOX[z['target']])
    reachable = []
    for i in range(36, -1, -1):
        loss = i-z['lag']
        if 0 <= loss < 36:
            reachable.append(max(a[S.index(s)] for s in z['initial']))
        if i in G:
            a = tuple(max(dot(w, a) for w in vertices(row, z['radius'])) for row in b)
        elif i:
            a = tuple(dot(w, a) for w in CELLS[D[i]])
    assert len(reachable) == 36
    return bound-(sum(reachable)/36 if z['dates'] == 'flat' else max(reachable))


def entry(z, label):
    arrivals = [Z]*37
    if z['dates'] == 'free':
        d, s = label.split('/')
        assert d in D[:-1] and s in z['initial']
        arrivals[D.index(d)+z['lag']] = unit(s)
    else:
        assert z['initial'] == 'U' and label == '*'
        arrivals[z['lag']:36+z['lag']] = [(F(0), F(1, 36), F(0))]*36
    return arrivals


def walk(arrivals, rows):
    x = Z
    visits = []
    for t in range(37):
        if t in G:
            visits.append(x)
            x = mix(x, rows[t-33])
        elif t:
            x = mix(x, CELLS[D[t]])
        x = add(x, arrivals[t])
    return x, visits


def det(x, y):
    return x[0]*y[1]-y[0]*x[1]


def exact(z):
    """Rebuild the indicated support, solve for masses, combine by state."""
    ref, r = REF[z['ref']], z['radius']
    columns = []
    for label, oct_code, nov_code, target in z['exact_basis']:
        born = entry(z, label)
        y = BOX[z['target']][target]
        q = []
        for code in (oct_code, nov_code):
            if code == 'ref':
                q.append(ref)
            else:
                assert sorted(code) == sorted(S)
                order = tuple(S.index(c) for c in code)
                q.append(tuple(endpoint_row(b, r, order) for b in ref))
        x, visits = walk(born, q)
        columns.append((tuple(i-j for i, j in zip(x, y)), born, q, visits, y))
    diffs, ins, matrices, exposures, goals = zip(*columns)
    if len(diffs) == 3:
        a, b, c = diffs
        h = (det(b, c), det(c, a), det(a, b))
        w = tuple(t/sum(h) for t in h)
    elif len(diffs) == 2:
        a, b = diffs
        w0 = next(v/(v-u) for u, v in zip(a, b) if v != u)
        w = (w0, 1-w0)
    else:
        assert len(diffs) == 1
        w = (F(1),)
    assert min(w) >= 0 and sum(w) == 1 and mix(w, diffs) == Z
    qstar = []
    for t in (0, 1):
        shared = []
        for s, base in enumerate(ref):
            mass = [k*v[t][s] for k, v in zip(w, exposures)]
            common = mix([m/sum(mass) for m in mass], [mat[t][s] for mat in matrices]) if sum(mass) else base
            assert sum(common) == 1 and min(common) >= 0 and tv(common, base) <= r
            shared.append(common)
        qstar.append(shared)
    combined = [mix(w, entries) for entries in zip(*ins)]
    assert sum(sum(v) for v in combined) == 1
    out, _ = walk(combined, qstar)
    assert out == mix(w, goals)
    return w, combined, qstar, out


def replay(z):
    err = F(1, 10**9)
    rows, y = z['rows'], z['y']
    for mat in rows:
        for q, b in zip(mat, REF[z['ref']]):
            assert tv(q, b) <= z['radius']+err and abs(sum(q)-1) <= err and min(q) >= 0
    if z['target'] == 'point':
        assert tv(y, BOX['point'][0]) <= err
    else:
        assert abs(sum(y)-1) <= err
        assert all(abs(v-F(q, 1000)) <= F(1, 2000)+err for v, q in zip(y, (661, 183, 157)))
    a = [Z]*37
    assert abs(sum(z['weights'].values())-1) <= err
    for label, mass in z['weights'].items():
        d, state = label.split('/')
        assert d in D[:-1] and state in z['initial'] and mass >= 0
        k = D.index(d)+z['lag']
        a[k] = add(a[k], tuple(mass*v for v in unit(state)))
    if z['dates'] == 'flat':
        assert all(tv(v, ref) < err for v, ref in zip(a, entry(z, '*')))
    x, _ = walk(a, rows)
    assert abs(tv(x, y)-z['tv']) < err


def check(here=HERE):
    keys = ('reference', 'lag', 'initial', 'dates', 'target')
    results = {tuple(rec[k] for k in keys): rec for rec in read(here/'results.csv')}
    need = {}
    assert len(results) == 48
    for key, rec in results.items():
        need[key+('lo',)] = F(rec['lower_pp'])/100
        if rec['result'] != 'excluded':
            need[key+('hi',)] = F(rec['upper_pp'])/100
            assert 0 <= F(rec['upper_pp'])-F(rec['lower_pp']) <= F(5, 10**6)
        else:
            assert rec['lower_pp'] == '100.0' and rec['upper_pp'] == '.'
    lines = (here/'proof.jsonl').read_text().splitlines()
    good = fail = 0
    for line in lines:
        z = json.loads(line, parse_float=F)
        key = (z['ref'], str(z['lag']), z['initial'], z['dates'], z['target'])
        assert need.pop(key+(z['side'],)) == z['radius']
        replay(z)
        if z['side'] == 'lo' and results[key]['result'] != 'zero':
            d = support(z)
            assert d > 0 and abs(z['tv']-d) < F(1, 10**9)
            fail += 1
        else:
            exact(z)
            good += 1
    assert not need
    print(f'{len(results)} cases. {fail} strictly positive rational lower cuts, '
          f'{good} exact reconstructions including zero-radius duplicate sides.')


if __name__ == '__main__':
    check()
