"""Finite ranking statistics and exact simultaneous weak-order certificates."""
from __future__ import annotations

from itertools import combinations
from math import fsum, sqrt
from statistics import fmean

from inputs import check


def ratio(n, d):
    return n/d if d else None


def ranks(x):
    """One-based ascending midranks."""
    ids = sorted(x, key=x.get)
    d, i = {}, 0
    while i < len(ids):
        j = i + 1
        while j < len(ids) and x[ids[j]] == x[ids[i]]:
            j += 1
        for k in ids[i:j]:
            d[k] = (i + 1 + j) / 2
        i = j
    return d


def residual(x, z):
    vals, zs = [x[k] for k in sorted(x)], [z[k] for k in sorted(x)]
    a, b = fmean(vals), fmean(zs)
    slope = ratio(fsum((v-a)*(w-b) for v,w in zip(vals,zs)), fsum((w-b)**2 for w in zs))
    if slope is None:
        return None
    return {k:x[k]-a-slope*(z[k]-b) for k in x}


def corr(x, y, control=None):
    """Spearman correlation, optionally residualizing both ranks on one rank."""
    check(x.keys() == y.keys(), "correlation requires common cases")
    if len(x) < 2:
        return None
    a, b = ranks(x), ranks(y)
    if control is not None:
        check(control.keys() == x.keys(), "incomplete control")
        z = ranks(control)
        a, b = residual(a, z), residual(b, z)
        if a is None or b is None:
            return None
    am, bm = fmean(a.values()), fmean(b.values())
    av, bv = [a[i]-am for i in sorted(x)], [b[i]-bm for i in sorted(x)]
    return ratio(fsum(v*w for v,w in zip(av,bv)),
                 sqrt(fsum(v*v for v in av)*fsum(w*w for w in bv)))


def pair_counts(x, y, weights=None, keep=lambda i,j:True):
    """Denominators exclude any tie for strict reversals. Ties are exclusive counts."""
    check(x.keys() == y.keys(), "pairs require common cases")
    if weights is not None:
        check(weights.keys() == x.keys() and all(v > 0 for v in weights.values()),
              "weights must be aligned and positive")
    buckets = {s:[] for s in ("concordant","discordant","x_only_tie","y_only_tie","both_tie")}
    for i,j in combinations(sorted(x), 2):
        if not keep(i,j):
            continue
        dx, dy = x[i]-x[j], y[i]-y[j]
        if dx == 0:
            name = "both_tie" if dy == 0 else "x_only_tie"
        elif dy == 0:
            name = "y_only_tie"
        else:
            name = "concordant" if (dx > 0) == (dy > 0) else "discordant"
        buckets[name].append(1 if weights is None else weights[i]*weights[j])
    n = {s:(len(a) if weights is None else fsum(a)) for s,a in buckets.items()}
    c, d = n["concordant"], n["discordant"]
    den = c + d
    return dict(pairs=sum(n.values()), **n, strict=den, reversal=ratio(d,den),
                tau=ratio(c-d, sqrt((den+n["x_only_tie"])*(den+n["y_only_tie"]))))


def top(x):
    return sorted(x, key=lambda c:(-x[c], c))[:len(x)//4]


def stats(x, y):
    tx, ty = top(x), top(y)
    return dict(n=len(x), **pair_counts(x,y), rho=corr(x,y), top_n=len(tx),
                top_common=len(set(tx) & set(ty)), top_x=" ".join(tx), top_y=" ".join(ty))


# Exact integer endpoint arithmetic. The two coordinates may be in different units.
def boxes(x, y, r=0, s=0, free=(), xmax=1000000, ymax=1000):
    check(x.keys() == y.keys() and r >= 0 and s >= 0, "interval arguments")
    check(set(free) <= x.keys(), "unknown free label")
    out = {}
    for k in sorted(x):
        check(0 <= x[k] <= xmax and 0 <= y[k] <= ymax, f"invalid center {k}")
        a, b = max(0,x[k]-r), min(xmax,x[k]+r)
        c, d = (0,ymax) if k in free else (max(0,y[k]-s),min(ymax,y[k]+s))
        out[k] = (a,b,c,d)
    return out


def precedes(a,b):
    """Forced reversal: a strictly left of, and strictly above, b."""
    return a[1] < b[0] and a[2] > b[3]


def realize(b, retained):
    """Construct simultaneous nondecreasing values on an antichain of boxes."""
    pool, out = set(retained), {}
    rx = ry = None
    while pool:
        u, v = min(b[i][1] for i in pool), min(b[i][3] for i in pool)
        candidates = [i for i in pool if b[i][0] <= u and b[i][2] <= v]
        check(candidates, "incompatible intervals")
        k = min(candidates)
        l, h, m, n = b[k]
        rx, ry = l if rx is None else max(rx,l), m if ry is None else max(ry,m)
        check(rx <= h and ry <= n, "infeasible realization")
        out[k] = (len(out) + 1, rx, ry)
        pool.remove(k)
    return out


def certify(b):
    """Maximum matching, then a maximum antichain via alternating reachability.

    A directed edge i -> j is used from i's left copy to j's right copy. Each
    matched path forms a chain of incompatible boxes. The retained set and its
    realization witness attainability without reliance on a solver or tolerances.
    """
    for a,h,c,d in b.values():
        check(a <= h and c <= d, "empty interval")
    ids = sorted(b)
    edges = {i:[j for j in ids if precedes(b[i],b[j])] for i in ids}
    owner = {}

    def augment(i, seen):
        for j in edges[i]:
            if j not in seen:
                seen.add(j)
                if j not in owner or augment(owner[j], seen):
                    owner[j] = i
                    return True
        return False

    for i in ids:
        augment(i,set())
    successor = {i:j for j,i in owner.items()}
    left, right = set(ids) - successor.keys(), set()
    queue = sorted(left)
    while queue:
        i = queue.pop()
        for j in edges[i]:
            if successor.get(i) == j or j in right:
                continue
            right.add(j)
            check(j in owner, "augmenting path left over")
            if owner[j] not in left:
                left.add(owner[j])
                queue.append(owner[j])
    kept = left - right
    check(len(kept) == len(ids)-len(successor), "primal and dual counts differ")
    witness = realize(b,kept)
    verify_certificate(b, successor, witness)
    return successor, witness, sum(len(a) for a in edges.values())


def verify_certificate(b, successor, witness):
    """Direct check. No search is needed given a matched chain cover and witness."""
    check(set(successor) <= b.keys() and set(successor.values()) <= b.keys(),
          "certificate names")
    check(len(set(successor.values())) == len(successor), "two incoming edges")
    for i,j in successor.items():
        check(precedes(b[i],b[j]), "uncertified chain edge")
    check(set(witness) <= b.keys() and len(witness)+len(successor) == len(b),
          "upper and lower counts must meet")
    a = c = None
    for rank, (i,(order,x,y)) in enumerate(sorted(witness.items(), key=lambda r:r[1][0]),1):
        l,h,m,n = b[i]
        check(rank == order and l <= x <= h and m <= y <= n, "bad coordinates")
        check(a is None or (a <= x and c <= y), "crossing witness")
        a,c = x,y


def worst(b, y, free=()):
    """Largest adverse gap among X-separated centers, omitting free Y labels."""
    ids = sorted(b.keys() - set(free))
    return max(((y[i]-y[j], i, j) for i in ids for j in ids
                if b[i][1] < b[j][0] and y[i] > y[j]), default=(0,"",""))
