"""WP07-D | synthetic delayed research production. Python 3.10+ standard library."""
from dataclasses import dataclass, replace
from itertools import product
from math import exp, inf, isclose, isfinite, log
from pathlib import Path
import csv
import sys
import unittest

BASE = Path(__file__).resolve().parent
HORIZONS = (.5, 1, 2, 5, 10, 25)


@dataclass(frozen=True)
class Model:
    q: float
    F: float
    tau: int
    L: int
    mu: float
    smooth_floor: bool = False
    smooth_min: bool = False
    p: float = 1.5
    k: float = .4
    h: float = .2

    def __post_init__(self):
        if not (self.tau > 0 and self.L > 0 and self.mu > 0 and self.q >= 0
                and self.F >= 1 and self.p > 1 and self.k > 0 and self.h > 0):
            raise ValueError('invalid model')
        if self.tau != int(self.tau) or self.L != int(self.L):
            raise ValueError('align lags to whole years for this experiment')


CASES = [Model(q,F,t,L,mu) for q,F,(t,L),mu in
         product((.75,1,1.25),(8,inf),((1,2),(4,1)),(.25,1))]
SMOOTH = [Model(1.25,F,1,2,1,a,b)
          for F,a,b in product((8,inf),(False,True),(False,True))]


def root(m):
    """Positive characteristic exponent for q=1 without ceiling."""
    if m.q != 1 or isfinite(m.F):
        raise ValueError('not the characteristic case')
    low, high = 0.,m.h
    for _ in range(65):
        r = (low+high)/2
        if r*(r+m.mu) > m.mu*m.h*exp(-r*m.L):
            high = r
        else:
            low = r
    return (low+high)/2


def solve(m,n=48,T=25):
    """RK4, exact grid histories and linear interpolation at half steps."""
    if not isinstance(n,int) or n < 1:
        raise ValueError('positive integer grid required')
    h = 1/n
    x,K = [1.],[1.]
    d,e = int(m.tau*n),int(m.L*n)
    for i in range(T*n):
        def rate(v,cap):
            def past(j):
                return 1. if j<0 else x[j]+v*(x[j+1]-x[j])
            prop = m.k*past(i-d)**m.p
            lim = m.h*cap
            y = past(i-e)**m.q
            if m.smooth_floor:
                front = ((1-m.F**-4)*y**-4+m.F**-4)**(-.25)
            else:
                front = min(y,m.F)
            dx = (prop**-4+lim**-4)**(-.25) if m.smooth_min else min(prop,lim)
            return dx,m.mu*(front-cap)

        a,b = rate(0.,K[-1])
        c,f = rate(.5,K[-1]+h*b/2)
        g,j = rate(.5,K[-1]+h*f/2)
        l,o = rate(1.,K[-1]+h*j)
        x.append(x[-1]+h*(a+2*c+2*g+l)/6)
        K.append(K[-1]+h*(b+2*f+2*j+o)/6)
        if not (isfinite(x[-1]) and isfinite(K[-1]) and x[-1]>=x[-2] and
                1-1e-10 <= K[-1] <= m.F+1e-10 and K[-1]>=K[-2]-1e-10):
            raise ArithmeticError('integration check failed')
    return x,K


def euler(m,n=2048):
    """Separate left-rectangle recursion, hard cases only."""
    a,b = int(m.tau*n),int(m.L*n)
    stock = [1.]*(max(a,b)+1)
    installed = 1.
    for _ in range(25*n):
        proposed = stock[-a-1]**m.p*m.k
        replacement = min(m.F,stock[-b-1]**m.q)
        stock.append(stock[-1]+min(m.h*installed,proposed)/n)
        installed += (replacement-installed)*m.mu/n
    return stock[-1]


def label(m):
    return [m.q,m.F,m.tau,m.L,m.mu]


def paths():
    yield 'q F tau L mu t x K log_rate diff12_24 diff24_48'.split()
    for m in CASES:
        a,b,c = [solve(m,n) for n in (12,24,48)]
        for t in HORIZONS:
            x,y,z = [r[0][int(n*t)] for n,r in zip((12,24,48),(a,b,c))]
            yield label(m)+[t,z,c[1][int(48*t)],log(z)/t,abs(log(x/y)),abs(log(y/z))]


def sensitivity():
    yield 'q F tau L mu smooth_floor smooth_min x25 K25'.split()
    for m in SMOOTH:
        x,K = solve(m)
        yield label(m)+[int(m.smooth_floor),int(m.smooth_min),x[-1],K[-1]]


def asymptotes():
    yield 'q F tau L mu statistic target observed abs_error'.split()
    for m in CASES:
        if m.F==inf and m.q!=1:
            continue
        x,K = solve(m,T=150)
        if m.F==inf:
            target,y,stat = root(m),log(x[-1]/x[-49]),'log_slope'
        else:
            target,y,stat = m.h*m.F,min(m.h*K[-1],m.k*x[-48*m.tau-1]**m.p),'slope'
        yield label(m)+[stat,target,y,abs(y-target)]


def equivalence():
    yield 'q F tau L mu alternate_F hard_gap25 smooth_gap25'.split()
    for m in CASES:
        if isfinite(m.F):
            continue
        x = solve(m)[0]
        F = 2*x[-1]**m.q
        alt = replace(m,F=F)
        y = solve(alt)[0]
        z = solve(replace(alt,smooth_floor=True))[0]
        yield label(m)+[F,max(abs(a-b) for a,b in zip(x,y)),log(x[-1]/z[-1])]


class Verification(unittest.TestCase):
    def test_bad_delay(self):
        for delay in (-1,0):
            with self.assertRaises(ValueError):
                replace(CASES[0],tau=delay)
            with self.assertRaises(ValueError):
                replace(CASES[0],L=delay)

    def test_stage(self):
        for m in CASES:
            x,K = solve(m)
            i = 48*min(m.L,m.tau)
            self.assertAlmostEqual(x[i],1+m.h*i/48,places=10)
            self.assertAlmostEqual(K[i],1)
        x,K = solve(replace(CASES[0],F=1))
        self.assertAlmostEqual(x[-1],6,places=10)

    def test_time_step(self):
        self.assertLess(max(v[-1] for v in list(paths())[1:] if v[5]==25),.001)

    def test_independent(self):
        for m in CASES:
            if m.q>=1 and m.tau==1 and m.mu==1:
                self.assertLess(abs(log(solve(m)[0][-1]/euler(m))),.01)

    def test_limits(self):
        for row in list(asymptotes())[1:]:
            tol = 1e-5 if row[5]=='log_slope' else 1e-4*row[6]
            self.assertLess(row[-1],tol)

    def test_coincidence(self):
        for row in list(equivalence())[1:]:
            self.assertEqual(row[-2],0)


def tables(write):
    for gen in (paths,asymptotes,sensitivity,equivalence):
        path = BASE/('synthetic_'+gen.__name__+'.csv')
        rows = list(gen())
        if write:
            with path.open('w',newline='') as f:
                csv.writer(f,lineterminator='\n').writerows(
                    [[f'{v:.13g}' if isinstance(v,float) else v for v in row] for row in rows])
        with path.open() as f:
            for saved,new in zip(csv.reader(f),rows,strict=True):
                for v,w in zip(saved,new,strict=True):
                    if v!=str(w) and not isclose(float(v),float(w),abs_tol=1e-11,rel_tol=1e-11):
                        raise ValueError(path.name)
        print(path.name,len(rows)-1,'rows verified')


if __name__ == '__main__':
    if sys.argv[1:] not in ([],['--write']):
        raise SystemExit('python3 vintage.py [--write]')
    tables(sys.argv[1:]==['--write'])
    unittest.main(argv=[sys.argv[0]],verbosity=2)
