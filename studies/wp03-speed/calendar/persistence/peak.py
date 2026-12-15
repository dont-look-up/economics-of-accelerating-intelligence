"""Peak comparison for a common scalar and time-varying history rules.

All mass calculations use outward integer arithmetic. The bound for a
parameter interval allows different exposure on entry and during the spell.
"""
from functools import lru_cache
from pathlib import Path
import csv
import heapq
import math
from enclose import PREC, exact_rows
from history_chain import DATES

S = PREC
SCALE = 60*S
Q = 2**24
TARGET = SCALE//10000
TINY = SCALE//10**9


@lru_cache(48)
def rates(k, up):
    if not -Q <= k <= Q:
        raise ValueError('invalid parameter')
    rows = []
    side, share = (1 if k >= 0 else -1), abs(k)
    for mat in exact_rows():
        terms = []
        for j, recent in ((1, True), (1, False), (2, False)):
            a = mat[j, 0, recent, up]
            b = mat[j, side, recent, up]
            vals = [((Q-share)*x+share*y+up*(Q-1))//Q for x,y in zip(a,b)]
            terms.extend(vals)
        rows.append(tuple(terms))
    return rows


def curves(first, later, up, start=0, stop=310):
    rnd = (S-1)*up
    out = []
    for k in range(start, stop):
        u, n = first[k][:2]
        v = [S, u+n]
        for (_, _, a, b, c, d) in later[k+1:k+59]:
            u, n = (a*u+c*n+rnd)//S, (b*u+d*n+rnd)//S
            v.append(u+n)
        assert len(v) == 60
        out.append(v)
    return out


def peak(v):
    return max((n,-i) for i,n in enumerate(v))


def single(w, start=0):
    path = [0]*119
    fast = [0]*119
    for i in range(60):
        for t, x in enumerate(w[start+i], i):
            path[t] += x
            if 24 <= i < 36:
                fast[t] += 5*x
    return peak(path), peak(fast)


def many(w):
    # Prefix sums across birth months at each fixed observation date.
    p = [[0]*(311) for _ in DATES]
    for i, v in enumerate(w):
        for t,x in enumerate(v,i):
            p[t][i+1] = x
    for t,a in enumerate(p):
        for j in range(max(1,t-58),311):
            a[j] += a[j-1]
    rows = []
    for s in range(251):
        window = p[s:s+119]
        slow = [z[s+60]-z[s] for z in window]
        fast = [5*(z[s+36]-z[s+24]) for z in window]
        rows.append((peak(slow), peak(fast)))
    return rows


def on_grid(k):
    return many(curves(rates(k, False), rates(k, False), False))


def bound(l, r):
    # Lower fresh survival occurs at r. Later survival decreases towards l.
    lower = many(curves(rates(r, False), rates(l, False), False))
    upper = many(curves(rates(l, True), rates(r, True), True))
    return min((a[1][0]-b[0][0], i) for i, (a,b) in enumerate(zip(lower,upper)))


def global_range():
    best = (SCALE+1, None)
    pending = []
    calls = 0
    @lru_cache(None)
    def candidate(k):
        nonlocal best
        low, high = on_grid(k), many(curves(rates(k,True), rates(k,True), True))
        for j, (a,b) in enumerate(zip(low, high)):
            trial = b[1][0]-a[0][0]
            assert 0 <= trial-(a[1][0]-b[0][0]) < TINY
            best = min(best, (trial,k,j,a[0][0],b[1][0],-a[0][1],-b[1][1]))
    def add(l, r):
        nonlocal calls
        candidate(l)
        candidate(r)
        val, t = bound(l, r)
        heapq.heappush(pending, (val,l,r,t))
        calls += 1
    add(-Q,0)
    add(0,Q)
    while best[0]-pending[0][0] > TARGET and calls+2 <= 5000:
        val,l,r,t = pending[0]
        if r-l <= 1:
            break
        heapq.heappop(pending)
        add(l,(l+r)//2)
        add((l+r)//2,r)
    cover = ['left right denominator min_numerator denominator_mass limiting_start'.split()]
    prev = -Q
    for val, l, r, t in sorted(pending, key=lambda x:x[1]):
        assert l == prev and l < r
        cover.append([l, r, Q, val, SCALE, DATES[t]])
        prev = r
    assert prev == Q
    y, k, j, s, f, d1, d2 = best
    assert pending[0][0] <= y
    header = 'left_bound right_bound denominator cells evaluated k k_den start slow_peak_lower fast_peak_upper slow_date fast_date'.split()
    record = [pending[0][0], y, SCALE, len(pending), calls, k, Q, DATES[j],
              s, f, DATES[j+d1], DATES[j+d2]]
    return cover, [header, record]


def clash(k, origin, item):
    # Entry t is first eligible for a job at t+1. Row indexed by t.
    def eval_one(up):
        pos, neg = rates(k, up), rates(-k, up)
        seq = neg[:origin+24]+pos[origin+24:origin+36]+neg[origin+36:]
        w = curves(seq, seq, up, item, item+60)
        return single(w)
    (sl,sd), (fl,fd) = eval_one(False)
    (sh,_), (fh,_) = eval_one(True)
    assert 0 <= fh-fl+sh-sl < TINY
    assert (fl-sh > TINY or fh-sl < -TINY or (-TINY <= fl-sh <= fh-sl <= TINY))
    return (fl-sh)/SCALE, (fh-sl)/SCALE, -sd, -fd, sl/SCALE, fl/SCALE


def calendar():
    main = ['rule amplitude n negative within_tolerance positive below_minus_one_pct min max'.split()]
    data = ['rule amplitude start theta_positive_first theta_positive_last slow_peak fast_peak slow_date fast_date gap'.split()]
    for rule, k in [('switch', j*Q//4) for j in range(1,5)]+[(j,Q) for j in (0,125,250)]:
        z = []
        for start in range(251):
            a = start if rule == 'switch' else rule
            lo,hi,s,f,ps,pf = clash(k,a,start)
            gap = (lo+hi)/2
            z.append(gap)
            data.append([rule, k/Q, DATES[start], DATES[a+24], DATES[a+35],
                         round(ps,10), round(pf,10), DATES[start+s], DATES[start+f], round(gap,10)])
        main.append([rule, k/Q, len(z), sum(x < -1e-9 for x in z), sum(abs(x) <= 1e-9 for x in z),
                     sum(x > 1e-9 for x in z),sum(x < -.01 for x in z), round(min(z),10),round(max(z),10)])
    return main, data


def run(folder=Path(__file__).resolve().parent):
    cover, result = global_range()
    main, data = calendar()
    for f, rows in [('peak-cover', cover), ('peak-min', result), ('switch', main), ('switch-paths', data)]:
        with (folder/(f+'.csv')).open('w', newline='') as buf:
            csv.writer(buf, lineterminator='\n').writerows(rows)
    return result, main


if __name__ == '__main__':
    print(run())
