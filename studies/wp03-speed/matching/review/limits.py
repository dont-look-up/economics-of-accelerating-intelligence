"""Closed-form checks for algebraic recruitment cases throughout both phases."""
from math import exp,expm1
from field import B,D,H


def inverse(increasing,value):
    if not value:
        return 0.
    low=0.
    high=1.
    while increasing(high)<value:
        high*=2
    for _ in range(96):
        mid=(low+high)/2
        if increasing(mid)>value:
            high=mid
        else:
            low=mid
    return (low+high)/2


def exact(T,t):
    f=(D/(H*T))*(-expm1(-H*min(T,t)))*exp(-H*max(0,t-T))
    return dict(ordinary=0.,exposed=f,total=f)


def fixed_ramp(T,t):
    assert 0<=t<=T
    d=D/T
    l=d-H*B
    assert l!=0 # the assigned durations all have nonzero l
    sign=1 if l>0 else -1
    def elapsed(z):
        r=sign*z
        return (2*B/(l*l))*(d*expm1(r)-H*B*r)
    w=sign*inverse(elapsed,t)
    g=(2*B*d/l)*expm1(w)
    exponent=2*H*B/l
    a=d/(d+H*B)
    stock=a*(g-B*expm1(-exponent*w))
    integral=(2*B*g+g*g/2-2*B*d*t)/l
    def phi(q):
        return expm1(q*w)/q if q else w
    z=(2*B/(l*l))*(d*phi(1-exponent)-H*B*phi(-exponent))
    total_x=a*(integral+B*t-B*z)
    return g,stock,integral,total_x


def fixed(T,t):
    g,x,_,_=fixed_ramp(T,min(t,T))
    if t>T:
        decay=inverse(lambda u:2*B*u-g*expm1(-u),H*B*(t-T))
        g*=exp(-decay)
        x*=exp(-2*decay)
    return dict(ordinary=g-x,exposed=x,total=g)


def full(T):
    g,x,ig,ix=fixed_ramp(T,T)
    ig+=(2*g+g*g/(2*B))/H
    ix+=x*(1+g/(3*B))/H
    return dict(ordinary=ig-ix,exposed=ix,total=ig)
