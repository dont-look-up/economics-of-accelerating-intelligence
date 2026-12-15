"""Local shortfall perturbations, independent of the stress-test tables."""
from collections import deque
from dataclasses import replace
from itertools import product
from math import exp, expm1
from core import check, same
from ledger import BASE,run_path


def threshold(h,s,n0=1.):
    d=1/(12*s)
    A=1-h.bid*h.P0/h.b-h.k+h.r0*d
    check(A>0 and h.rho>h.i0)
    return (h.rho-h.i0)/(A*h.b*h.rho*(1+h.alpha*n0/(1-h.alpha)))


def dominant(a,b,h):
    check(a>=0 and b>=0 and h>=1)
    lo,hi=0.,max(a+b,1.)
    for _ in range(80):
        m=(lo+hi)/2
        if m**h*(m-a)<b:
            lo=m
        else:
            hi=m
    r=(lo+hi)/2
    same(r**h*(r-a),b)
    return r


def local_case(s,shock,ratio,mode="linear",n0=1.):
    h=replace(BASE,P0=1.2,vx=0.,vw=0.,vq=0.,transfer=0.,
      minimum=1-BASE.r0*BASE.b,m=.006 if mode=="earnings" else 0.,
      quadratic=mode=="smooth",initial=-shock)
    crit=threshold(h,s,n0)
    h=replace(h,mu=ratio*crit)
    return h,crit


def pulse(out,s,shock,ratio,mode="linear",n0=1.):
    h,crit=local_case(s,shock,ratio,mode,n0)
    d=1/(12*s)
    A=1-h.bid*h.P0/h.b-h.k+h.r0*d
    a0=1+(h.i0-h.rho)*d
    chi=h.alpha/(1-h.alpha)
    slope=h.mu*d*h.b*h.rho
    a=(a0+A*slope if mode=="linear" else a0 if mode=="smooth" else 0.)
    c=A*slope*chi*n0 if mode=="linear" else 0.
    root=dominant(a,c,s) if a or c else 0.
    if mode=="linear":
        same(a+c-1,(h.rho-h.i0)*d*(ratio-1))
    meta=dict(mode=mode,s=s,ratio=ratio,pulse=shock,n0=n0)
    g=z=peak=shock
    n=n0
    lag=deque([(0.,0.)]*s,maxlen=s)
    status="horizon"
    # The closed recurrence avoids subtracting two nearly equal balance sheets.
    first=[]
    for j in range(120*12*s):
        delayed,lz=lag[0]
        e=h.b*h.rho*(g+chi*delayed)
        H=d*h.mu*(e**2/.05 if h.quadratic else e)
        nn=n*exp(-H)
        z1=a*z+c*lz
        new=max(0.,a0*g+(A+(1+h.i0*d)*g)*expm1(H)-d*h.m*exp(H))
        if j<6*s:
            first.append((nn,new))
        lag.append((nn*g,z))
        z,g,n=z1,new,nn
        peak=max(peak,g)
        if g>=.02:
            status="cutoff"
        elif n<1e-12:
            status="book"
        if (j+1) in [w*s for w in (1,3,6,12,24,60)] or status!="horizon":
            out["pulse_dates"].append(dict(**meta,months=(j+1)/s,n=n,g=g,linear=z,
                                            gap_difference=g-z))
        if status!="horizon":
            break
    # Full, independently posted sector accounts over the first six months.
    def probe(t,n1,K1,*args):
        nq,gq=first[t]
        same(n1,nq)
        same(h.k-K1/(n1*h.b),gq)
    run_path(h,0,0,6,s,initial_n=n0,stop_gap=.02,observer=probe)
    out["pulses"].append(dict(**meta,A=A,mu_critical=crit,mu=h.mu,
        a=a,c=c,root=root,annual=root**(s*12),peak=peak,final=g,
        exit_share=n0-n,months=(j+1)/s,status=status))


def derivative(out):
    h=BASE
    d=1/12
    r=h.r0
    i=h.i0
    step=1e-6
    for strain,ell,mu in product((-.01,.03),(.04,.18,.34),(1.,2.,4.,8.)):
        def value(coupon):
            q=-expm1(-d*mu*max(0.,strain+h.b*(coupon-r)))
            inc=d*((1-q)*coupon-i*(1-h.k)-(r-i*(1-h.k)-h.m))
            K=h.k+inc-q*ell
            B=h.k*(1-q)-K
            payment=h.b*(coupon*(1-q)+r*q)
            C=(h.alpha*(1/h.alpha-1+r*h.b)-payment)/(1-h.alpha)
            return (K,B,B/(1-q),C)
        K,B,g,C=value(r)
        m=mu if strain>0 else 0.
        n=exp(-d*m*strain)
        theoretical=(d*n*(1-m*h.b*(ell+d*r)),
                   d*n*(-1+m*h.b*(ell-h.k+d*r)),
                   d*(-1+m*h.b*(ell-h.k+d*r+g)),
                   -n*h.b/(1-h.alpha))
        right,left=value(r+step),value(r-step)
        empirical=tuple((x-y)/(2*step) for x,y in zip(right,left))
        err=max(abs(x-y) for x,y in zip(theoretical,empirical))
        check(err<5e-9)
        out["derivative"].append(dict(strain=strain,loss=ell,mu=mu,
            capital=theoretical[0],gap=theoretical[1],ratio=theoretical[2],
            consumption=theoretical[3],max_error=err))


def run(out):
    derivative(out)
    for s,shock,ratio in product((1,4,16),(1e-4,1e-6,1e-8,1e-10),(.5,1.,1.5)):
        pulse(out,s,shock,ratio)
        if s==4:
            for mode in ("smooth","earnings"):
                pulse(out,s,shock,ratio,mode)

