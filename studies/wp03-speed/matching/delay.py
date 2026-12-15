"""Delay and duration at the local sign threshold. Pure Python, deterministic.

The time-domain method uses the controllability Gramian and scale-and-double
quadrature of the matrix exponential. It works without characteristic roots.
The other method is the earlier pole calculation. See delay-design.md.
"""
from decimal import Decimal as R, localcontext
from functools import cache
from pathlib import Path
from itertools import product
import sys

from experiments import dump
from local import exact, INTERVALS

A = R('.125')
H = 2*A
BETAS = (0,.25,.5,.75,1)
RATIOS = (2,2.5,4,5)
C = (.01,.1,.5,1.,10.,100.)
GAP = 1e-8


def mm(u,v):
    a,b,c,d = u
    e,f,g,h = v
    return a*e+b*g, a*f+b*h, c*e+d*g, c*f+d*h


def add(x,y):
    return tuple(a+b for a,b in zip(x,y))


def mul(x,k):
    return tuple(a*k for a in x)


def integrated_matrix(A_times_T):
    """Return integral from 0 to 1 of (1-r) exp(r A T) dr."""
    I = (R(1),R(0),R(0),R(1))
    k=0
    while max(map(abs,A_times_T)) > R('.0625'):
        k+=1
        A_times_T=mul(A_times_T,R('.5'))
    e,j,l = I,I,mul(I,R('.5'))
    r=I
    for p in range(1,70):
        r=mul(mm(r,A_times_T),R(1)/p)
        e=add(e,r)
        j=add(j,mul(r,R(1)/(p+1)))
        l=add(l,mul(r,R(1)/((p+1)*(p+2))))
        if max(map(abs,r)) < R('1e-44'):
            break
    else:
        raise ArithmeticError('Series failed')
    for _ in range(k):
        i=add(I,e)
        l=mul(add(mm(i,l),j),R('.25'))
        j=mul(mm(i,j),R('.5'))
        e=mm(e,e)
    return l


def autocorr(u):
    """Expected exp(-u |X-Y|) for independent unit uniforms."""
    return 2*(u-1+(-u).exp())/u**2


def correction(u):
    """Expected (1+u |X-Y|) exp(-u |X-Y|)."""
    return 3*autocorr(u)-2*(1-(-u).exp())/u


@cache
def energy(T,beta,tau):
    b,t=R(beta),R(tau)
    if not tau:
        return (1-b)**2 * autocorr(A*(1+b)*T)/(2*A*(1+b))
    g0=1/(2*A)
    g12=b*g0/((1+b)*(1+A*t))
    G=(g0-g12,g12,g12,b*g12)
    L=integrated_matrix(mul((-A,-A,b/t,-1/t),R(T)))
    r=mm(L,G)
    return 2*(r[0]-r[1]-r[2]+r[3])


@cache
def fast_slow(T,F):
    # T=fast, F=slow
    dx=(autocorr(H*T)-autocorr(H*F))/(2*H)
    fixed=(autocorr(A*T)-autocorr(A*F))/(4*A*dx)
    diff=(correction(A*T)-correction(A*F))/(4*A*dx)
    assert dx>0 and diff>0
    return dx,fixed,diff


@cache
def poles_at(T,beta,lag):
    return exact(T,beta,lag)[:2]


def check(T,F,beta,lag):
    dx,_,_=fast_slow(T,F)
    threshold=(energy(T,beta,lag)-energy(F,beta,lag))/(2*dx)
    x,z=poles_at(T,beta,lag)
    y,w=poles_at(F,beta,lag)
    expected=(z-w)/(2*(x-y))
    return float(threshold),expected,abs(expected-float(threshold))


def sweep(folder):
    grid=[]
    summary=[]
    turning=[]
    p=[0.]+[2**(i/8) for i in range(-48,129)]
    for (T,F),beta in product(INTERVALS,BETAS):
        _,fix,rate=fast_slow(T,F)
        fixed=float(fix)
        initial=float(R(beta)*rate)
        line=[]
        for t in p:
            tau=t/float(A)
            value,poles,err=check(T,F,beta,tau)
            line.append(value)
            grid.append([T,F,beta,t,tau,value,poles,err,fixed,value-fixed,
                         t*(value-fixed),initial])
        cross=next((p[i] for i,v in enumerate(line) if v>fixed+GAP),'')
        slopes=[(b>a+GAP)-(b<a-GAP) for a,b in zip(line,line[1:])]
        changes=0
        sign=0
        for i,new in enumerate(slopes):
            if sign*new<0:
                turning.append([T,F,beta,'max' if sign>0 else 'min',
                                p[i],p[i]/float(A),line[i]])
                changes+=1
            if new:
                sign=new
        highest=max(line)
        which=line.index(highest)
        summary.append([T,F,beta,line[0],fixed,cross,p[which],
                        p[which]/float(A),highest,changes,
                        slopes.count(1),slopes.count(-1),p[-1]*(line[-1]-fixed),initial])
    dump(folder,'delay.csv',
         'T F beta p lag threshold poles discrepancy fixed difference scaled limit'.split(),grid)
    dump(folder,'turning.csv','T F beta kind p lag threshold'.split(),turning)
    dump(folder,'comparisons.csv',
         'T F beta immediate fixed first_above_p max_p max_lag max_value '
         'turns'.split()+' up down scaled limit'.split(),summary)
    return max(row[7] for row in grid)


def joint_limit(n,b,k):
    z=(1+b)/k
    gain=2*b*(autocorr(z)-autocorr(z*n))/(k*(1+b)*(1-1/n))
    return 2*(1-gain)


def together(folder):
    rows=[]
    for n,b,c in product(RATIOS,BETAS,C):
        value=float(joint_limit(R(n),R(b),R(str(c))))
        for i in range(7):
            T=12*10**i
            F=int(T*n)
            tau=T*c
            actual,pole,err=check(T,F,b,tau)
            rows.append([n,b,c,T,F,tau,actual,pole,err,value,actual-value])
    dump(folder,'joint.csv',
         'ratio beta delay_per_fast T F lag threshold poles discrepancy limit difference'.split(),rows)
    return max(r[8] for r in rows)


def tests():
    for u in map(R,['.1','1','100']):
        assert autocorr(u)<correction(u)<1
    for t in (0,.125,1.,3.,64.,4096.):
        for T in [12,60]:
            assert abs(energy(T,0,t)-energy(T,0,0))<R('1e-28')
    assert check(12,60,1,0)[0]==0
    assert abs(check(12,60,.5,3)[0]-.328529871049)<1e-12
    for n,beta in product(RATIOS,BETAS[1:]):
        vals=[joint_limit(R(n),R(beta),R(str(c))) for c in C]
        assert all(y>x for x,y in zip(vals,vals[1:]))
        assert vals[0]>2*((1-R(beta))/(1+R(beta)))**2 and vals[-1]<2


def run(folder):
    with localcontext() as ctx:
        ctx.prec=47
        tests()
        original=sweep(folder)
        scaled=together(folder)
        print('Maximum discrepancy',original,scaled)
        assert max(original,scaled)<GAP


if __name__=='__main__':
    run(Path(sys.argv[1]))
