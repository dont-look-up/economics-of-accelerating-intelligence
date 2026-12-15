"""Separation for distinct monthly controls in U and N.

The independently directed D and F envelope is strict enough for most
starts. Otherwise enumerate the shared decisions until a lower bound
separates the peaks. See proof.md. Counts use S units per active month.
"""
from control import DATES, UNIT, Q, S, ZERO, vertices, apply, choices
from functools import lru_cache
from fractions import Fraction
from enclose import unmixed, COUNTS

AB = choices(False)
COUNTER = AB.index((1, -1))
PLUS = AB.index((1, 1))


@lru_cache(None)
def odds():
    z = tuple(Fraction(sum(row), sum(map(sum, COUNTS[0]))) for row in COUNTS[0])
    out = []
    for c in COUNTS[:-1]:
        z, r = unmixed(z, c)
        out.append(int(S*(1/r[0]-1)))
    return out


def direct(r, x, up):
    # Control over U affects the old and fresh together. All failures in U
    # split in the same ratio. In a rounded table take the coordinate extrema.
    offset = 1 if up else 0
    a, b = apply(r[offset], x, up)
    c, d = apply(r[2+offset], x, up)
    e, f = apply(r[4+offset], x, up)
    op = max if up else min
    return (op(a, c, e), op(b, d, f)), 2*op(range(3), key=(a+b,c+d,e+f).__getitem__)+offset


def tail(rows, pt):
    # Upper stock and an approximate path to verify.
    best = S+sum(pt)
    path = []
    for r in rows:
        pt, j = direct(r, pt, True)
        path.append(j)
        best = max(best, S+sum(pt))
    return best, tuple(path)


def simulate(low, high, seq):
    """A feasible witness gives an upper bound on the minimum."""
    assert len(seq) == 59
    d = f = ZERO
    sm = fm = S
    for pos, j in enumerate(seq):
        d = apply(low[pos][j], d, False)
        sm = max(sm, sum(d)+S)
        if 24 <= pos < 35:
            f = apply(high[pos][j], f, True)
            fm = max(fm, sum(f)+S)
    return 5*fm-sm


def bound(k, s, margin=0, stop=200000):
    H = vertices(k, False, True)[s:s+59]
    L = vertices(k, False, False)[s:s+59]
    ratios = odds()[s:s+59]
    d = f = ZERO
    em = S
    first = []
    for t in range(24):
        d, j = direct(H[t], d, True)
        first.append(j)
        em = max(em, S+sum(d))
    x = d
    for t in range(24,35):
        if t < 34:
            x = direct(H[t],x,True)[0]
            em = max(em,S+sum(x))
        f = direct(L[t],f,False)[0]
    early = 5*(S+sum(f))-em
    stats = dict(nodes=0, leaves=0, certified=0, blocked=0, reduced=0, other=0)
    example = [UNIT, ()]

    def visit(pos, older, shared, fh, mid):
        stats['nodes'] += 1
        u, v = older, shared
        relaxed = []
        for t in range(pos,35):
            u = apply(H[t][PLUS], u, True, False)
            v, j = direct(L[t], v, False)
            relaxed.append(j)
        # Interpret the lower F value as the argument of the increasing
        # function 5*(1+sum(F)) - future_slow(D+F), irrespective of joint
        # feasibility. Evaluate the future_slow term outward from above.
        peak, last = tail(H[35:],(u[0]+v[0], u[1]+v[1]))
        diff = 5*(S+sum(v))-peak
        if pos == 24 or (diff <= -margin and pos == 35):
            witness = tuple(first)+mid+tuple(relaxed)+last
            trial = simulate(L,H,witness)
            assert pos != 24 or min(early,diff) <= trial
            if trial < example[0]:
                example[:] = trial, witness

        if pos == 35:
            stats['leaves'] += 1
            return diff
        if diff > -margin:
            stats['certified'] += 1
            return diff
        if stats['nodes'] >= stop:
            stats['blocked'] += 1
            return diff

        # In this branch smaller U controls cannot raise D. If the ratio
        # test holds, they cannot lower F. Future common choices preserve
        # both orders, so this is sufficient when comparing with fast at 35.
        if fh[0] <= ratios[pos]:
            options = (PLUS, COUNTER)
            stats['reduced'] += 1
        else:
            options = range(len(AB))
            stats['other'] += 1
        best = 2*UNIT
        for j in options:
            a = apply(H[pos][j],older,True,False)
            b = apply(L[pos][j],shared,False)
            c = apply(H[pos][j],fh,True)
            best = min(best,visit(pos+1,a,b,c,mid+(j,)))
        return best
    late = visit(24, d, ZERO, ZERO, ())
    value, witness = example
    assert min(late,early) <= value
    return min(late,early), value, early, late, stats, witness


if __name__ == '__main__':
    for j in (38,39,40):
        k=Q//64*j
        for s in (244,120,250):
            a,b,e,y,z,w = bound(k,s)
            print(j, DATES[s], [round(v/UNIT,9) for v in [a,b,e,y]], z, w[24:35],flush=True)
