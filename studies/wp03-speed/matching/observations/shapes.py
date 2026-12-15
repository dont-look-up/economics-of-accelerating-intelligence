"""Uniform distance and primal/dual witnesses. Dates can repeat in a certificate."""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction
from math import exp, log1p, inf


@dataclass(frozen=True)
class Fit:
    error: float
    dates: tuple
    a: float | None = None
    c: float | None = None
    q: int | None = None

    def predict(self,x):
        if not self.c: return self.a
        if not self.q: return self.a*min(1.,x/self.c)
        return self.a*shape(self.c/x,self.q)


def shape(r,q):
    return exp(-log1p(r**q)/q)


def roof(x,y):
    """Upper boundary of the points, continued horizontally after the maximum."""
    active=[]
    for i in sorted(range(len(x)),key=lambda i:(x[i],-y[i],i)):
        if active and (x[i]==x[active[-1]] or y[i]<=y[active[-1]]):
            continue
        while len(active)>=2:
            u,v=active[-2:]
            if (y[v]-y[u])*(x[i]-x[v]) > (y[i]-y[v])*(x[v]-x[u]):
                break
            active.pop()
        active.append(i)
    return active


def endpoints(X,Y,x,mode,eps):
    """All feasible point predictions given training discrepancy eps."""
    if mode=='mono':
        lo=max([0.]+[y-eps for z,y in zip(X,Y) if z<=x])
        hi=min([1.]+[y+eps for z,y in zip(X,Y) if z>=x])
    elif mode=='scale':
        lo=max(0.,max(min(1.,x/z)*(y-eps) for z,y in zip(X,Y)))
        hi=min(1.,min(max(1.,x/z)*(y+eps) for z,y in zip(X,Y)))
    else:
        raise KeyError(mode)
    assert lo<=hi+1e-10
    return lo,hi


def interpolate(x,z0,z1,y0,y1):
    if z1==z0: return y0
    return y0+(x-z0)*(y1-y0)/(z1-z0)


def span(i,x,y,active):
    u=active[0]
    for v in active[1:]:
        if x[v]>=x[i]:
            return u,v,interpolate(x[i],x[u],x[v],y[u],y[v])
        u=v
    return u,u,y[u]


def raw(rows,check=False):
    """Solve constant, monotone, scale, concave and capped cases."""
    X=[r.x for r in rows]
    Y=[r.y for r in rows]
    n=len(Y)
    modes={'mono':(-inf,()),'scale':(-inf,()),'cap':(-inf,()),'concave':(-inf,())}
    j=max(range(n),key=Y.__getitem__)
    k=min(range(n),key=Y.__getitem__)
    out={'constant':Fit((Y[j]-Y[k])/2,(rows[k].t,rows[j].t),(Y[j]+Y[k])/2,0.)}
    active=roof(X,Y)
    for i,(x,y) in enumerate(zip(X,Y)):
        mono=scale=beta=-inf
        for h,(z,w) in enumerate(zip(X,Y)):
            rev=(x*w-z*y)/(z+x)
            if rev>beta:
                beta=rev
                ib=h
            e=(w-y)/2 if z<=x else rev
            if e>scale:
                scale=e
                ix=h
            if z<=x and e>mono:
                mono=e
                im=h
        cap=min((Y[j]-y)/2,beta)
        l,r,level=span(i,X,Y,active)
        concave=(level-y)/2
        if concave<scale:
            concave=scale
            witness=(i,ix)
        else:
            witness=(i,l,r)
        for mode,bound,which in (('mono',mono,(i,im)),('scale',scale,(i,ix)),
                                  ('concave',concave,witness),('cap',cap,(i,j,ib))):
            if bound>modes[mode][0]:
                modes[mode]=(bound,which)
    for mode,(d,idx) in modes.items():
        ts=tuple(rows[i].t for i in idx)
        if mode=='cap':
            a=max(Y)-d
            b=max((y-d)/x for x,y in zip(X,Y))
            out[mode]=Fit(max(d,0.),ts,a,a/b)
        else:
            out[mode]=Fit(max(d,0.),ts)
    ordered=[out[k].error for k in ('mono','scale','concave','cap','constant')]
    assert all(u<=v+1e-12 for u,v in zip(ordered,ordered[1:])),ordered
    if check:
        for name,fit in out.items():
            verify(rows,name,fit)
    return out


def exact(rows,mode,fit):
    """Reconstruct the lower bound in exact arithmetic from at most three dates."""
    dates={r.t:r for r in rows}
    pts=[dates[t] for t in fit.dates]
    z,t=pts[:2]
    if mode in ('constant','mono'):
        return (t.rate-z.rate)/2
    rate=(t.rate-z.rate)/2 if t.ratio<=z.ratio else (
        z.ratio*t.rate-t.ratio*z.rate)/(z.ratio+t.ratio)
    if mode=='scale' or (mode=='concave' and len(pts)==2):
        return rate
    j=pts[2]
    if mode=='concave':
        chord=interpolate(z.ratio,t.ratio,j.ratio,t.rate,j.rate)
        return (chord-z.rate)/2
    if mode=='cap':
        return min((t.rate-z.rate)/2,(z.ratio*j.rate-j.ratio*z.rate)/(z.ratio+j.ratio))
    raise KeyError(mode)


def cap_range(rows,fit,pad=Fraction(0)):
    d=exact(rows,'cap',fit)+pad
    a=max(max(p.rate-d for p in rows),Fraction(0))
    b=max(max((p.rate-d)/p.ratio for p in rows),Fraction(0))
    assert a>0 and b>0
    amin_candidates=[(p.rate+d)/p.ratio for p in rows if p.rate+d<a]
    top=min([Fraction(1)]+[p.rate+d for p in rows if p.ratio*b>p.rate+d])
    lower=a/min(amin_candidates) if amin_candidates else Fraction(0)
    upper=top/b
    assert lower<=a/b<=upper
    return lower,upper


def values(rows,mode,fit):
    X=[r.x for r in rows]
    Y=[r.y for r in rows]
    if mode in ('mono','scale'):
        return [endpoints(X,Y,x,mode,fit.error)[0] for x in X]
    if mode=='concave':
        active=roof(X,Y)
        return [max(span(i,X,Y,active)[2]-fit.error,
                    x*max((y-fit.error)/z for z,y in zip(X,Y) if z>=x))
                for i,x in enumerate(X)]
    return [fit.predict(x) for x in X]


def verify(rows,mode,fit):
    X=[p.x for p in rows]
    Y=[p.y for p in rows]
    v=values(rows,mode,fit)
    assert min(v)>=-1e-10 and max(v)<=1+1e-10
    assert abs(max(abs(u-y) for u,y in zip(v,Y))-fit.error)<2e-9
    if mode in ('mono','scale','concave','cap','constant'):
        assert abs(float(exact(rows,mode,fit))-fit.error)<2e-10
    a=b=0.
    slope=inf
    for x,w in sorted(zip(X,v)):
        assert b<=w+1e-10
        if mode!='mono':
            assert a*w<=x*b+1e-10
        if mode not in ('mono','scale') and x>a:
            assert (w-b)<=slope*(x-a)+2e-10
            slope=(w-b)/(x-a)
        if a==x: assert abs(b-w)<2e-10
        a,b=x,w
    return v


def equioscillation(S,Y):
    """Chebyshev scale of a fixed vector with an upper bound of one."""
    a=1.
    lower,upper=0.,1.
    for _ in range(80):
        high,low=-inf,inf
        for i,(g,y) in enumerate(zip(S,Y)):
            z=y-a*g
            if z>high: high,j=z,i
            if z<low: low,k=z,i
        score=max(high,-low)
        if a==1 and high+low>1e-15:
            return a,score,j,k,True
        if abs(high+low)<2e-15 or upper-lower<5e-15:
            return a,score,j,k,False
        if high+low>0:
            lower=a
        else:
            upper=a
        trial=(Y[j]+Y[k])/(S[j]+S[k])
        if not lower<trial<upper:
            trial=(lower+upper)*.5
        a=trial
    raise ArithmeticError('inner solver did not converge')


def smooth(rows,q):
    """f=a*(1+(c/x)^q)^(-1/q). Bisect c using the active pair's monotone ratio."""
    X=[p.x for p in rows]
    Y=[p.y for p in rows]
    low=0.
    high=max(X)/(0.5*(max(Y)+min(Y)))
    c=0.
    best=None
    for _ in range(72):
        S=[shape(c/x,q) for x in X]
        a,e,j,k,at_cap=equioscillation(S,Y)
        dates=(rows[j].t,rows[k].t)+(('cap',) if at_cap else ())
        if best is None or e<best.error:
            best=Fit(e,dates,a,c,q)
        if at_cap or X[j]<=X[k]:
            high=c
        else:
            low=c
        if low==high: break
        c=(low+high)/2
    # Feasibility at this tolerance at the left edge minimizes a and then b.
    # Equality of X, a flat objective or finite precision can otherwise change predictions.
    eps=best.error+3e-14
    lo=0.
    hi=best.c
    for i in range(60):
        c=0. if i==0 else (lo+hi)/2
        S=[shape(c/x,q) for x in X]
        lower=max((y-eps)/s for y,s in zip(Y,S))
        upper=min(1.,min((y+eps)/s for y,s in zip(Y,S)))
        if lower<=upper:
            hi=c
        else:
            lo=c
        if lo==hi: break
    c=hi
    a=min(1.,max((y-eps)/shape(c/x,q) for x,y in zip(X,Y)))
    # For positive lower bands and finite q each binding requirement
    # strictly increases in c. Thus there is no second smaller b at this a.
    # c=0 represents the limit b=infinity, allowed by design.
    if c==0.:
        assert max(Y)-min(Y)<=2*eps+1e-10
    fit=Fit(best.error,best.dates,a,c,q)
    verify(rows,'smooth',fit)
    return fit
