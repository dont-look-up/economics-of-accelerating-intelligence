"""Blind checks. Standard library only, independent of production code."""
from itertools import combinations
from math import fsum


def stats(n, residual, starts=None, D=.1):
    schedule = set(range(n) if starts is None else starts)
    stock = []
    x = 0.
    while len(stock) <= max(schedule) or x > 1e-16:
        if len(stock) in schedule:
            x += D/n
        stock.append(x)
        x = residual(x)
        if len(stock) > 4000:
            raise RuntimeError('no convergence')
    return fsum(stock), max(stock)


def check():
    for label, sign, r in [('convex', 1, lambda x:.6*x+3*x*x),
                           ('concave', -1, lambda x:.6*x-2*x*x),
                           ('linear', 0, lambda x:.6*x)]:
        losses, peaks = zip(*(stats(n,r) for n in range(1,241)))
        assert all(u >= v for u,v in zip(peaks,peaks[1:]))
        if sign:
            assert all(sign*(u-v) > 0 for u,v in zip(losses,losses[1:]))
        else:
            assert max(abs(u-.25) for u in losses)<1e-14
        for n in range(1,10):
            gapped = [stats(n,r,starts=c) for c in combinations(range(10),n)]
            assert all(sign*(losses[n-1]-w)>=-1e-14 for w,_ in gapped)
            assert all(peaks[n-1]>=p-1e-14 for _,p in gapped)
            assert sign*(fsum(w for w,_ in gapped)/len(gapped)-losses[9])>=-1e-14
        print(label, 'lifetime 12,60', losses[11],losses[59],
              'peak 12,60', peaks[11],peaks[59])


if __name__ == '__main__':
    check()
