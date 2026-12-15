"""Independent exponential-midpoint calculation for fixed lag mixtures."""
from bisect import bisect_left
from dataclasses import dataclass
from itertools import product
from math import exp,expm1,inf,isfinite,log
from typing import NamedTuple


@dataclass(frozen=True)
class Site:
    q: float
    F: float
    w: float
    mu: float = 1.
    k: float = .4
    h: float = .2
    p: float = 1.5
    tau: int = 1

    def __post_init__(self):
        if (not all(isfinite(x) for x in (self.q,self.w,self.mu,self.k,self.h,self.p))
                or self.q<0 or self.p<=1 or not self.F>=1
                or not 0<=self.w<=.5 or min(self.mu,self.k,self.h)<=0
                or type(self.tau)!=int or self.tau<1):
            raise ValueError('outside model domain')

    @property
    def mix(self):
        return tuple((i,v) for i,v in enumerate((self.w,1-2*self.w,self.w),start=1) if v>0)


SCENARIOS = [Site(q,F,w) for q,F,w in product((.75,1.,1.25),(8.,inf),(0.,.01,.1,.5))]
STARTS = (0,5,10,20)


class Path(NamedTuple):
    x: list[float]
    K: list[float]
    n: int


def rate(site):
    """r at q=1 with no floor. Positive-root bisection."""
    if site.q!=1 or site.F!=inf:
        raise ValueError('outside critical case')
    lo,hi=0.,site.h
    for _ in range(60):
        mid=(lo+hi)/2
        v=site.h*site.mu*sum(w*exp(-a*mid) for a,w in site.mix)
        if mid*(mid+site.mu)>v:
            hi=mid
        else:
            lo=mid
    return (lo+hi)/2


def intensity(site,r):
    """Asymptotic level C for normalized x, in the always-slack proposal case."""
    if site.k < site.h*exp(site.h*site.tau) or site.q!=1 or site.F!=inf:
        raise ValueError('outside sufficient condition')
    b=site.mu+r
    tilt=[(a,w*exp(-a*r)) for a,w in site.mix]
    denom=sum(w for _,w in tilt)
    delays=[(a,w/denom) for a,w in tilt]
    I=1/r+site.h/(r*b)+sum(w*expm1(r*a)/r for a,w in delays)
    return I/(1/r+1/b+sum(a*w for a,w in delays))


def integrate(site,n=256,T=55,stop=True):
    """Hold the midpoint delayed target constant and evolve installed stock exactly.
    stop=True only returns early if all scheduled first passages are represented.
    """
    if type(n)!=int or n<1 or type(T)!=int or T<1:
        raise ValueError('invalid grid')
    step=1/n
    uptake=-expm1(-site.mu*step)
    half=-expm1(-site.mu*step/2)
    x,y=[1.],[1.]
    ages=tuple((a*n,w) for a,w in site.mix)
    d=n*site.tau
    for i in range(n*T):
        def midpoint(index):
            return 1.0 if index<0 else .5*(x[index]+x[index+1])
        frontier=sum(w*min(site.F,midpoint(i-j)**site.q) for j,w in ages)
        midway=y[-1]+half*(frontier-y[-1])
        proposal=site.k*midpoint(i-d)**site.p
        x.append(x[-1]+step*min(proposal,site.h*midway))
        y.append(y[-1]+uptake*(frontier-y[-1]))
        if not (isfinite(x[-1]) and isfinite(y[-1]) and x[-1]>=x[-2]
                and y[-1]>=y[-2]-1e-11 and 1.-1e-11<=y[-1]<=site.F+1e-11):
            raise ArithmeticError('path domain')
        if stop and i+1>=25*n and x[-1]>=2*x[20*n]:
            break
    return Path(x,y,n)


def hitting_time(path,origin,gain=2):
    if gain<=1 or not isfinite(gain) or origin<0 or int(origin*path.n)!=origin*path.n:
        raise ValueError('non-aligned origin or invalid gain')
    start=int(origin*path.n)
    x=path.x
    if start>=len(x):
        raise ValueError('origin unavailable')
    goal=gain*x[start]
    j=bisect_left(x,goal,lo=start+1)
    if j==len(x):
        return None
    return ((j-1-start)+(goal-x[j-1])/(x[j]-x[j-1]))/path.n


def summarize(site):
    a,b=[integrate(site,n) for n in (128,256)]
    groups=site.mix
    xc,xf=a.x[25*a.n],b.x[25*b.n]
    row=dict(q=site.q,F=site.F,w=site.w,mean=sum(i*w for i,w in groups),
             first=groups[0][0],x25=xf,K25=b.K[25*b.n],
             log_refinement=abs(log(xf/xc)),end=(len(b.x)-1)/b.n)
    for i in STARTS:
        co,fi=hitting_time(a,i),hitting_time(b,i)
        if (co is None)!=(fi is None):
            raise ArithmeticError('censoring disagreement')
        row[f'H{i}']=fi
        row[f'diff{i}']=abs(co-fi) if fi is not None else None
    if site.q==1. and site.F==inf:
        r=rate(site)
        row['H_limit']=log(2)/r
        row['double_log_rate']=0.
    elif site.q>1 and site.F==inf:
        row['H_limit']=0.
        row['double_log_rate']=min(log(site.p)/site.tau,log(site.q)/groups[0][0])
    else:
        row['H_limit']=inf
        row['double_log_rate']=0.
    return row


def critical(site):
    r=rate(site)
    C=intensity(site,r)
    path=integrate(site,n=256,T=150,stop=False)
    rhat=log(path.x[-1]/path.x[-1-path.n])
    xhat=path.x[-1]*exp(-150*r)
    yhat=path.K[-1]*exp(-150*r)*site.h/r
    return dict(w=site.w,r=r,rate150=rhat,error=abs(rhat-r),C=C,
                x150_normalized=xhat,K150_normalized=yhat,
                max_relative=max(abs(xhat/C-1),abs(yhat/C-1)))
