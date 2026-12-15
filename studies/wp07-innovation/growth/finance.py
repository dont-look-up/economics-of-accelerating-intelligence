"""Renewal spending rival. Synthetic elapsed time, Python standard library only."""
from dataclasses import dataclass
from math import exp, expm1, inf, isfinite, log, sqrt

from mixture import Path, STARTS, hitting_time
import vintage


@dataclass(frozen=True)
class Budget:
    beta: float
    rho: float = 0.
    q: float = 1.25
    k: float = .4
    h: float = .2
    mu0: float = 1.
    p: float = 1.5
    tau: int = 1
    L: int = 2

    def __post_init__(self):
        if (not all(isfinite(x) for x in (self.q,self.k,self.h,self.mu0,
                                           self.p,self.rho,self.beta))
                or min(self.p,self.q)<=1 or min(self.k,self.h,self.mu0)<=0
                or not 0<=self.beta<=1 or self.rho<0
                or type(self.tau)!=int or type(self.L)!=int or min(self.tau,self.L)<1):
            raise ValueError('outside budget model domain')

    @property
    def power(self):
        return self.q*(1-self.beta)


CASES=[Budget(beta) for beta in (0.,.1,.2,.4,.6,1.)]+[Budget(1.,rho) for rho in (.2,1.)]


def integrate(m,n=256,T=55,stop=True):
    """Exact K update with midpoint-delayed forcing and damping held constant.
    Decreasing hazard is evaluated at both K substeps from the same lagged input.
    """
    if type(n)!=int or type(T)!=int or n<1 or T<1:
        raise ValueError('invalid grid')
    dt=1/n
    x,K=[1.],[1.]
    for i in range(T*n):
        def midpoint(d):
            j=i-d*n
            return 1. if j<0 else .5*(x[j]+x[j+1])
        proposed=m.k*midpoint(m.tau)**m.p
        B=midpoint(m.L)**m.q
        mu=m.mu0*B**(-m.beta)
        damping=mu+m.rho
        slope=mu*(B-K[-1])+m.rho*(1-K[-1])
        def inc(t):
            return -expm1(-damping*t)/damping*slope
        x.append(x[-1]+dt*min(proposed,m.h*(K[-1]+inc(.5*dt))))
        K.append(K[-1]+inc(dt))
        if not (isfinite(x[-1]) and isfinite(K[-1]) and x[-1]>=x[-2]
                and K[-2]-1e-10<=K[-1]<=B+1e-10):
            raise ArithmeticError('invalid path')
        if stop and i+1>=25*n and x[-1]>=2*x[20*n]:
            break
    return Path(x,K,n)


def rate(m):
    """Positive root in the spending-constrained critical case."""
    if m.rho or m.power!=1.:
        raise ValueError('outside critical case')
    lo,hi=0.,sqrt(m.h*m.mu0)
    for _ in range(70):
        r=(lo+hi)/2
        if r*r>m.h*m.mu0*exp(-r*m.L):
            hi=r
        else:
            lo=r
    return .5*(lo+hi)


def limiting_h(m):
    if m.rho:
        if m.beta!=1:
            raise ValueError('retirement results only for proportional costs')
        return inf
    if m.power>1:
        return 0.
    if m.power==1:
        return log(2)/rate(m)
    return inf


def summary(m):
    a,b=[integrate(m,n) for n in (128,256)]
    coarse,fine=a.x[25*a.n],b.x[25*b.n]
    row=dict(beta=m.beta,rho=m.rho,lam=m.power,x25=fine,K25=b.K[25*b.n],
             end=(len(b.x)-1)/b.n,log_refinement=abs(log(fine/coarse)))
    for i in STARTS:
        x,y=hitting_time(a,i),hitting_time(b,i)
        if (x is None)!=(y is None):
            raise ArithmeticError('inconsistent censoring')
        row[f'H{i}']=y
        row[f'diff{i}']=None if y is None else abs(x-y)
    return dict(**row,H_limit=limiting_h(m))


def slope(m,path):
    return min(m.k*path.x[-1-m.tau*path.n]**m.p,m.h*path.K[-1])


def checks():
    for m in CASES:
        lam=m.power
        if lam>1:
            continue
        for t in ((150,) if lam==1 or m.rho else (25,1000)):
            path=integrate(m,n=256,T=t,stop=False)
            if m.rho:
                target=m.h*(1+m.mu0/m.rho)
                observed=slope(m,path)
                stat='slope'
            elif lam==1:
                target=rate(m)
                observed=log(path.x[-1]/path.x[-1-path.n])
                stat='log_slope'
            else:
                e=(1-lam)/2
                target=e*sqrt(2*m.h*m.mu0/(1+lam))
                observed=e*path.x[-1]**(e-1)*slope(m,path)
                stat='transformed_slope'
            yield dict(beta=m.beta,rho=m.rho,lam=lam,t=t,statistic=stat,
                       target=target,observed=observed,abs_error=abs(observed-target),
                       rel_error=observed/target-1)


def horizons():
    for duration in (1,4,5,6,50,100):
        for F in (8.,inf):
            m=vintage.Model(1.25,F,1,2,1/duration)
            x,K=vintage.solve(m,48)
            y=vintage.solve(m,96)[0]
            yield dict(duration=duration,F=F,mu=1/duration,x25=x[-1],K25=K[-1],
                       annual100=100*log(x[-1]/x[-49]),diff_frozen=x[-1]-6,
                       log_refinement=abs(log(x[-1]/y[-1])))
