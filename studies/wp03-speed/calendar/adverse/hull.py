"""Convex envelopes for the slow start, the common section and the tail."""
from control import EXTREME, DATES, Q, S, ZERO, UNIT, vertices, choices, step, apply


def frontier(v, up):
    """Northeast or southwest supported points. Carry control sequences."""
    line = []
    for begin in sorted(set(v), reverse=up):
        (x, y), seq = begin
        if line and y == line[-1][0][1]:
            continue
        if line and (y < line[-1][0][1]) == up:
            continue
        while len(line) >= 2:
            (u,v), (a,b) = line[-2][0], line[-1][0]
            z = (a-u)*(y-b)-(b-v)*(x-a)
            if z > 0:
                break
            line.pop()
        line.append(begin)
    assert line
    return line


def advance(line, rows, up):
    vs = [(apply(r,p,up), path+(j,)) for p,path in line for j,r in enumerate(rows)]
    return frontier(vs, up)


def grow(line, table, up):
    opt = max if up else min
    trace = []
    sizes = []
    for i in range(len(table)+1):
        q, seq = opt(line, key=lambda t: sum(t[0]))
        trace.append((sum(q)+S, seq))
        sizes.append(len(line))
        if i < len(table):
            line = advance(line, table[i], up)
    return trace, line, sizes


def partial(k, coupled, s):
    L = vertices(k, coupled, False)[s:s+59]
    H = vertices(k, coupled, True)[s:s+59]
    start = [(ZERO, ())]
    left, D, nd = grow(start, H[:24], True)
    before, _, _ = grow(D, H[24:34], True)
    F, frontier_f, nf = grow(start, L[24:35], False)
    f = max(F)[0]
    early = 5*f-max(max(left), max(before))[0]
    # For arrivals before offset 24 every subsequent survivor is older.
    # From 24 to offset 35, +b in both coordinates maximizes those stocks.
    for rows in H[24:35]:
        D = frontier([(apply(rows[-1],p,True,False),seq) for p,seq in D], True)
    after = UNIT
    cand, chosen = UNIT, ()
    n = 0
    for d, past in D:
        for w, mid in frontier_f:
            q = d[0]+w[0], d[1]+w[1]
            tail, _, sizes = grow([(q, ())], H[35:], True)
            mx = max(tail)
            after = min(after, 5*(S+sum(w))-mx[0])
            trial = past+mid+mx[1]
            v = assess(L, H, trial)
            if v < cand:
                cand = v
                chosen = trial+(0,)*(59-len(trial))
            n = max(n,max(sizes))
    return min(early, after), cand, early, after, max(nd), max(nf), n, len(D), len(frontier_f), chosen


def assess(L, H, seq):
    seq = seq+(0,)*(59-len(seq))
    x, y = ZERO, ZERO
    sm = fm = S
    for t, j in enumerate(seq):
        x = apply(L[t][j], x, False)
        sm = max(sm, sum(x)+S)
        if 24 <= t < 35:
            y = apply(H[t][j], y, True)
            fm = max(fm, sum(y)+S)
    return 5*fm-sm


if __name__ == '__main__':
    for coupled, j in [(False, 36), (False, 38), (False, 40), (True, 46),
                       (True, 49), (True, 51)]:
        k = Q//64*j
        vs = [partial(k,coupled,s) for s in range(251)]
        print(coupled, j, [sum(x[0]<0 for x in vs), sum(x[1]<0 for x in vs)],
              [min((round(x[i]/UNIT, 7),DATES[s]) for s,x in enumerate(vs)) for i in range(4)],
              [max(x[i] for x in vs) for i in range(4,9)], flush=True)
