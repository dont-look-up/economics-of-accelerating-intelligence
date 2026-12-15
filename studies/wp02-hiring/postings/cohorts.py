"""Time-varying delay schedules that place every advertising cohort exactly once."""
from dataclasses import dataclass
from itertools import product
from calendar import monthrange
from math import prod, expm1, log
from fractions import Fraction as Q
from pathlib import Path
import argparse

from distributed import read_signal,HERE,MONTHS,MARKETS,S,I,output

# Window name, last observed initial month, last final month, window length.
WINDOWS=(('pre','2022-03','2022-09',3),('main','2022-09','2026-09',3),
         ('half','2022-09','2026-09',6),('year','2022-09','2026-09',12),
         ('two_years','2022-09','2026-09',24),('oct_year','2022-10','2026-10',12))
LAGS=(0,1,2,3,6)
VARY=tuple(map(Q,(0,'0.1','0.25','0.5',1)))
WEIGHTS=('equal','days')


def window(spec):
    name,b,e,w=spec
    first,last=MONTHS.index(b),MONTHS.index(e)
    assert 0<=first-w+1 and first<last-w+1 and w>0
    return (name,range(first-w+1,first+1),range(last-w+1,last+1))


def index_amounts(data,k,t,weight):
    return [data[k,t,m]*(monthrange(*map(int,m.split('-')))[1] if weight=='days' else 1)
            for m in MONTHS]


def place(a,b,e,L,maximize):
    """Construct a feasible schedule, including when possible sets overlap."""
    gain,avoid=(e,b) if maximize else (b,e)
    xb,xe=0,0
    assignments=[]
    for t,v in enumerate(a):
        # Beyond-sample start dates are permitted for the final cohorts.
        score=lambda u:(int(u in gain),-int(u in avoid),-u)
        placed=max(range(t,t+L+1),key=score)
        assert 0<=placed-t<=L and not (placed in b and placed in e)
        assignments.append((placed,v))
        xb+=v*int(placed in b)
        xe+=v*int(placed in e)
    assert sum(v for _,v in assignments)==sum(a)
    return xb,xe


@dataclass(frozen=True)
class Flow:
    fixed:tuple
    maximize:tuple
    minimize:tuple

    @classmethod
    def build(cls,a,b,e,L):
        if min(a)<=0 or L<0 or not (b.start>=L and e.start>=L and b.stop<=e.start):
            raise ValueError('invalid support')
        def possible(r):
            return sum(a[r.start-L:r.stop])
        def forced(r):
            # Empty forced sets when L is at least the length of a window.
            return sum(a[j] for j in range(r.start,r.stop-L))
        fixed=tuple((sum(a[t-h] for t in b),sum(a[t-h] for t in e)) for h in range(L+1))
        hi=(forced(b),possible(e))
        lo=(possible(b),forced(e))
        if place(a,b,e,L,True)!=hi or place(a,b,e,L,False)!=lo:
            raise ArithmeticError('bad flex schedule')
        return cls(fixed,hi,lo)

    def ratio(self,q,maximize):
        """Numerator, denominator and a best lag for the stationary mass."""
        if not 0<=q<=1:
            raise ValueError('invalid flexible fraction')
        r,d=q.as_integer_ratio()
        fb,fe=self.maximize if maximize else self.minimize
        best=None
        for lag,(b,e) in enumerate(self.fixed):
            n,m=(d-r)*e+r*fe,(d-r)*b+r*fb
            assert n+m>0
            if best is None or (n*best[1]-m*best[0])*(1 if maximize else -1)>0:
                best=n,m,lag
        return best


def components(pair,q):
    s,i=pair
    x,y=(f.ratio(q,True) for f in pair)
    p,u=(f.ratio(q,False) for f in pair)
    # Use an ordered pair to avoid an unbounded rational when a window can be empty.
    assert x[1] or y[1]==0
    lo=(p[0]*y[1],p[1]*y[0])
    hi=(x[0]*u[1],x[1]*u[0])
    assert lo[1]>0 and hi[0]>0 and lo[0]*hi[1]<=hi[0]*lo[1]
    return lo,hi,(p,x,u,y)


def bounds(flows,q,selected=MARKETS):
    vals=[components(flows[k],q) for k in selected]
    return tuple((prod(x[i][0] for x in vals),prod(x[i][1] for x in vals)) for i in (0,1))


def possible(b):
    (l,d),(u,v)=b
    return l<=d and u>=v


def hit(flows,selected=MARKETS,steps=18):
    """Nested sets yield a monotone zero test. Test by products, never logs."""
    lo,hi=Q(0),Q(1)
    if possible(bounds(flows,lo,selected)):
        return 0,0
    if not possible(bounds(flows,hi,selected)):
        return None,None
    for _ in range(steps):
        mid=(lo+hi)/2
        if possible(bounds(flows,mid,selected)):
            hi=mid
        else:
            lo=mid
    assert not possible(bounds(flows,lo,selected)) and possible(bounds(flows,hi,selected))
    return lo,hi


def percent(pair,n=1):
    num,den=pair
    if den==0:
        return '+inf'
    return 100*expm1(log(Q(num,den))/n) if num else -100.


def schedules(data,weight,spec,L):
    _,b,e=window(spec)
    return {k:tuple(Flow.build(index_amounts(data,k,t,weight),b,e,L) for t in (S,I))
            for k in MARKETS}


def run(dest):
    data=read_signal()
    series,countries,cutoffs=[],[],[]
    for wt,spec,L in product(WEIGHTS,WINDOWS,LAGS):
        section=spec[0]
        flows=schedules(data,wt,spec,L)
        base=dict(weight=wt,window=section,max_lag=L)
        last=None
        for q in VARY:
            a,b=bounds(flows,q)
            if last:
                x,y=last
                assert a[0]*x[1]<=a[1]*x[0] and b[0]*y[1]>=b[1]*y[0]
            last=a,b
            series.append(dict(**base,q=float(q),minimum=percent(a,len(flows)),
                               maximum=percent(b,len(flows)),can_equal=int(possible(last))))
            for k,f in flows.items():
                low,high,opts=components(f,q)
                ts=[percent(z[:2]) for z in opts]
                countries.append(dict(**base,q=float(q),country=k,minimum=percent(low),
                      maximum=percent(high),s_min=ts[0],s_max=ts[1],i_min=ts[2],i_max=ts[3],
                      stationary_lags=' '.join(str(z[-1]) for z in opts)))
        for omit in ['',*MARKETS]:
            sample=[k for k in MARKETS if k!=omit]
            x,y=hit(flows,sample)
            cutoffs.append(dict(**base,omit=omit,possible=int(x is not None),
                       lo=float(x) if x is not None else '',hi=float(y) if y is not None else ''))
    for records,name in [(series,'assignment'),(countries,'country'),(cutoffs,'cutoffs')]:
        output(dest/(name+'.csv'),records)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,default=HERE/'cohorts')
    run(p.parse_args().out)
