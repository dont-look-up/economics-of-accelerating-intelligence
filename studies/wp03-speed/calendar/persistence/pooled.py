"""Search over a common history parameter. See pooled-design.md.

A practical global lower bound uses rectangular relaxation: for a score,
let each state in each month separately choose a parameter in the cell.
A common parameter is a special case. certify.py checks this cover.
"""
from functools import lru_cache
from math import fsum
from pathlib import Path
from itertools import combinations, product
from fractions import Fraction as F
import csv
import heapq
import json
import sys
import history_chain as h
from history_chain import HERE, BASE, P, DATES, references, rows
sys.path.insert(0, str(BASE/'validation'))
from validate import hull, turn

DEN = 2**32
LIMIT = 20000
GOAL = .00000085
I = ((1., 0., 0.), (0., 1., 0.), (0., 0., 1.))


def questions():
    items = {}
    with (BASE/'historical'/'targets.csv').open() as f:
        prior = list(csv.DictReader(f))
    with (BASE/'validation'/'targets.csv').open() as f:
        final = next(csv.DictReader(f))
        final.update(survey='2024-01', first='2021-01')
    for row in prior+[final]:
        y = tuple(F(row[s+'_pct'])/100 for s in 'EUN')
        point = tuple(v/sum(y) for v in y)
        guard = F(1, 2000)+max(abs(x-z) for x, z in zip(point, y))
        items[row['survey']] = (DATES.index(row['first']), DATES.index(row['survey']), point, guard)
    return items


WAVES = questions()
KEYS = list(WAVES)


@lru_cache(2)
def chords(side):
    r = references('linked')
    return [(rows(b.recent, p, 0), rows(b.recent, p, side))
            for b, p in zip(r[:-1], P[1:])]


def transition(wave, k):
    first, end = WAVES[wave][:2]
    slope = abs(k)/DEN
    return [tuple((a+(u-a)*slope, b+(v-b)*slope, c+(w-c)*slope)
                  for (a, b, c), (u, v, w) in zip(left, right))
            for left, right in chords(1 if k >= 0 else -1)[first:end]]


@lru_cache(8192)
def reachable(wave, k):
    # Backward products, five origins to three final statuses.
    x = I+I[1:]
    y = {}
    m = transition(wave, k)
    for i in reversed(range(len(m))):
        e, r, s, u, n = x
        def probe(p, a, b):
            return tuple(p[0]*q+p[1]*v+p[2]*w for q, v, w in zip(e, a, b))
        x = (probe(m[i][0], r, s),)+tuple(probe(p, u, n) for p in m[i][1:])
        if i < 36:
            y[i, 'U'] = x[1]
            y[i, 'E'] = x[0]
    return y


def dot(a, b):
    return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]


def tv(a, b):
    return max(abs(i-j) for i, j in zip(a, b))


def primal(p, y):
    pts = hull(p)
    for u, v, w in zip([pts[0]]*len(pts), pts[1:], pts[2:]):
        base = turn(u, v, w)
        a = tuple(turn(i, j, y)/base for i, j in ((v, w), (w, u), (u, v)))
        if min(a) >= 0 and abs(sum(a)-1) < 1e-10:
            return 0., list(zip((p[u], p[v], p[w]), a))
    loss, choice = 2., None
    for u, v in zip(pts, pts[1:]+pts[:1]):
        lines = [(s*(i-t), s*(j-i)) for s in (-1, 1) for i, j, t in zip(u, v, y)]
        for t in [0, 1]+[(b-a)/(x-z) for (a, x), (b, z) in combinations(lines, 2) if x != z]:
            if 0 <= t <= 1:
                err = max(a+x*t for a, x in lines)
                if err < loss:
                    loss, choice = err, [(p[u], 1-t), (p[v], t)]
    return loss, choice


@lru_cache(20000)
def dual(wave, k, mode):
    y = tuple(map(float, WAVES[wave][2]))
    vertices = hull([x for (_, s), x in reachable(wave, k).items() if s in mode])
    best = (0., (0., 0., 0.))
    for a in I+tuple(tuple(1-x for x in v) for v in I):
        best = max(best, (dot(a, y)-max(dot(a, v) for v in vertices), a))
    # CCW polygon in E,U: the right normal supports its edge.
    for u, v in zip(vertices, vertices[1:]+vertices[:1]):
        n = (v[1]-u[1], u[0]-v[0], 0.)
        z = max(n)-min(n)
        if z > 1e-11:
            a = tuple((x-min(n))/z for x in n)
            gap = dot(a, y)-dot(a, u)
            if gap > best[0]:
                best = max(best, (dot(a, y)-max(dot(a, x) for x in vertices), a))
    return best


def support(wave, lo, hi, mode, score):
    v = score+score[1:]
    cap = 0.
    L, R = transition(wave, lo), transition(wave, hi)
    for i in reversed(range(len(L))):
        tail = (v[0], v[3], v[4])
        v = tuple(max(dot(a, v[:3] if s == 0 else tail), dot(b, v[:3] if s == 0 else tail))
                  for s, (a, b) in enumerate(zip(L[i], R[i])))
        if i < 36:
            cap = max(cap, v[1], v[0] if 'E' in mode else 0.)
    return dot(score, tuple(map(float, WAVES[wave][2])))-cap


@lru_cache(None)
def cell(lo, hi, mode, omit):
    k = (lo+hi)//2
    candidates = sorted([(dual(w, k, mode), w) for w in KEYS if w != omit], reverse=True)
    upper = candidates[0][0][0]
    bound = (0., candidates[0][1], (0., 0., 0.))
    for (err, score), wave in candidates:
        if err <= bound[0]:
            break
        lower = support(wave, lo, hi, mode, score)
        bound = max(bound, (lower, wave, score))
    return (*bound, upper, k)


def minimize(mode, omit):
    Q = []
    best = (2., None)
    def put(l, r):
        nonlocal best
        d, wave, score, upper, k = cell(l, r, mode, omit)
        best = min(best, (upper, k))
        heapq.heappush(Q, (d, l, r, wave, score))
    put(-DEN, 0)
    put(0, DEN)
    stop = 'tolerance'
    while best[0]-Q[0][0] > GOAL:
        if 2*len(Q) >= LIMIT or Q[0][2]-Q[0][1] <= 1:
            stop = 'limit'
            break
        _, l, r, _, _ = heapq.heappop(Q)
        put(l, (l+r)//2)
        put((l+r)//2, r)
    mix = {}
    for w in KEYS:
        if w == omit:
            continue
        y = tuple(map(float, WAVES[w][2]))
        value, choice = primal({p: d for d, p in reachable(w, best[1]).items() if d[1] in mode}, y)
        assert abs(dual(w, best[1], mode)[0]-value) < 1e-9
        mix[w] = choice
    return {'mode': mode, 'omit': omit, 'stop': stop, 'den': DEN, 'at': best[1], 'mix': mix,
            'tiles': sorted((a, b, w, s) for d, a, b, w, s in Q)}


def run(folder=HERE):
    pool = []
    for mode in ('U', 'EU'):
        for omit in [None]+KEYS:
            z = minimize(mode, omit)
            pool.append(z)
    # Multiple profiles use the same (cell, score) certificates.
    cells = sorted(set(t for z in pool for t in z['tiles']))
    idx = {t: i for i, t in enumerate(cells)}
    for z in pool:
        z['tiles'] = [idx[t] for t in z['tiles']]
    with (folder/'fits.json').open('w') as f:
        json.dump(dict(profiles=pool, cells=cells), f, separators=(',', ':'), allow_nan=False)
        f.write('\n')
    print('Profiles', len(pool), 'unique cells', len(cells),
          'maximum profile size', max(len(z['tiles']) for z in pool))


if __name__ == '__main__':
    run()
