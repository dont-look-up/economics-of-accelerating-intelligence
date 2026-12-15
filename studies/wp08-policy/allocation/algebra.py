"""Exact annual gain and regret algebra, independently coded from the written design."""
from dataclasses import dataclass
from fractions import Fraction as R
from functools import lru_cache
from itertools import product

ZERO, ONE, YEAR = R(0), R(1), R(12)
Q, LEVY, CARE, CASH = R(1, 4), R(3, 20), R(9, 10), R(23, 25)
K = R(77, 552)
GRID = ((R(1, 2), ONE), (ONE, R(1, 2)), (R(13, 20), ONE),
        (R(1, 4), R(3, 4)), (ZERO, R(3, 4)), (R(11, 20), ONE))


@dataclass(frozen=True)
class Profile:
    # m is the effective fraction of the year in which cash can cover a gap.
    c: R
    m: R
    v: R
    h: R
    delta: R
    rho: R
    s: R = R(4, 5)
    f: R = R(1, 20)

    def __post_init__(self):
        assert all(ZERO <= x <= ONE for x in vars(self).values())
        assert self.m > 0 and self.M > 0 and CARE*self.r <= Q
        assert self.rho*self.old <= self.A
        assert (1-self.rho)*self.old <= Q-self.A

    @property
    def r(self):
        return LEVY*self.c

    @property
    def old(self):
        return CARE*self.r*self.v*self.h

    @property
    def new(self):
        return CARE*self.r*self.v*(1-self.h)

    @property
    def A(self):
        return Q*self.s

    @property
    def M(self):
        return self.A+(1-Q)*self.f

    @property
    def flow(self):
        return CASH*self.r/self.M

    @property
    def knot(self):
        return max(ZERO, 1-self.m/self.flow) if self.flow else ZERO


@dataclass(frozen=True)
class Values:
    access: R = ONE
    rejected: R = ONE
    lost: R = ONE


@dataclass(frozen=True)
class Quad:
    a: R
    b: R
    c: R

    def __call__(self, u):
        return (self.a*u+self.b)*u + self.c

    def __sub__(self, other):
        return Quad(self.a-other.a, self.b-other.b, self.c-other.c)

    def minimum(self, lo, hi):
        possible=[self(lo), self(hi)]
        if self.a > 0:
            u=-self.b/(2*self.a)
            if lo < u < hi:
                possible.append(self(u))
        return min(possible)


@dataclass(frozen=True)
class Loss:
    k: R
    left: Quad
    right: Quad
    best: R

    def __call__(self, u):
        return self.branch(u)(u)

    def branch(self, u):
        return self.left if u < self.k else self.right

    def gain(self, u):
        return self.best-self(u)


BASE=tuple(Profile(*z) for z in product(*GRID))
FAIL=tuple(Profile(c, R(1, 4), R(1, 5), h, d, R(1, 5), R(1, 5))
           for c,h,d in product(GRID[0],GRID[3],GRID[4]))


@lru_cache(maxsize=None)
def loss(z, values=Values(), smooth=False):
    flow, rate, m = z.flow, z.A, ONE if smooth else z.m
    k = ZERO if smooth and flow <= 1 else max(ZERO,1-m/flow) if flow else ZERO
    overlap = z.rho*z.old
    term = z.old*(z.rho+(1-z.rho)*values.rejected)
    term += values.access*z.new*(1-values.lost*z.delta)
    gain_0=YEAR*rate*min(m,flow)
    gain_1=YEAR*term
    gain_k=YEAR*(term*k + (rate-overlap*k)*min(m,flow*(1-k)))
    best=max(gain_0,gain_k,gain_1)
    left=Quad(ZERO, YEAR*(overlap*m-term), best-YEAR*rate*m)
    right=Quad(-YEAR*overlap*flow, YEAR*((rate+overlap)*flow-term), best-YEAR*rate*flow)
    assert k == 0 or left(k)==right(k)
    result=Loss(k,left,right,best)
    assert all(result.gain(u)==v for u,v in [(ZERO,gain_0),(k,gain_k),(ONE,gain_1)])
    return result


def unique_rows(cases=BASE, values=Values(), smooth=False):
    rows={}
    for i,z in enumerate(cases):
        for j,val in enumerate(values if isinstance(values,tuple) else (values,)):
            row=loss(z,val,smooth)
            key=(row.k, row.left if row.k else None, row.right)
            rows.setdefault(key,(i+len(cases)*j,row))
    return dict(rows.values())


def dominates(p,q):
    """Does p give at least as much regret as q everywhere?"""
    cuts=sorted({ZERO,ONE,p.k,q.k})
    return all((p.branch(a)-q.branch(a)).minimum(a,b) >= 0
               for a,b in zip(cuts,cuts[1:]))


@lru_cache(maxsize=100)
def reduced(cases=BASE, values=Values(), smooth=False):
    rows=unique_rows(cases,values,smooth)
    return {i:q for i,q in rows.items() if not any(
        i!=j and dominates(p,q) and (j<i or not dominates(q,p))
        for j,p in rows.items())}
