"""Integer enclosures for a discrete, initially critical mortgage book.

No floating-point quantity can drive the proof. The CSV display rounds
outward where an interval is asserted. Cases here are supercritical.
"""
from collections import deque
from fractions import Fraction as Q
from itertools import product
from core import check

S=10**72
K=28
ONE=(S,S)
ZERO=(0,0)
CAP=Q(1,10)
BOOK=Q(1,10**12)


def up(n,d):
    return -(-n//d)


def q(x):
    return x.numerator*S//x.denominator, up(x.numerator*S,x.denominator)


def plus(x,y):
    return x[0]+y[0],x[1]+y[1]


def times(x,y):
    check(x[0]>=0 and y[0]>=0)
    return x[0]*y[0]//S,up(x[1]*y[1],S)


def quotient(x,y):
    check(x[0]>=0 and y[0]>0)
    return x[0]*S//y[1],up(x[1]*S,y[0])


def exponential(x):
    check(0<=x[0]<=x[1]<=S)
    lo=hi=S
    a=b=S
    for k in range(1,K):
        a=a*x[0]//(S*k)
        b=up(b*x[1],S*k)
        lo+=a
        hi+=b
    return lo,hi+2*up(b*x[1],S*K)


def show(v,high=False):
    Qv=Q(v)*10**12
    fixed=up(Qv.numerator,Qv.denominator) if high else Qv.numerator//Qv.denominator
    return "%d.%012d"%divmod(fixed,10**12)


def certify(price,s):
    d=Q(1,12*s)
    A=1-Q(9,10)*price/Q(3,2)-CAP+d*Q(3,50)
    chi=Q(5,3)
    z=d*3
    a0=1-d*Q(19,40)
    L=1+d*Q(1,40)
    check(a0>0 and A>0 and a0+A*z*(1+chi)>1)
    # For g<.1 the coupon is below .11 and an instantaneous wage gap
    # never exceeds (5/3)(.75)(.1). Cash flows therefore remain positive.
    dA,dx,dz,da,dL=map(q,(A,chi,z,a0,L))
    n=ONE
    g=q(Q(1,10**6))
    history=deque([(ZERO,ONE)]*s,maxlen=s)
    high=g[1]
    low=g[0]
    target=CAP*S
    status="unfinished"
    answer={}
    for step in range(1,150*12*s+1):
        old,prior=history[0]
        x=times(dz,plus(g,times(dx,times(old,prior))))
        e=exponential(x)
        n=quotient(n,e)
        history.append((g,n))
        g=plus(times(da,g),times(plus(dA,times(dL,g)),(e[0]-S,e[1]-S)))
        check(n[0]>BOOK*S and 0<g[0]<=g[1])
        high=max(high,g[1])
        low=max(low,g[0])
        if g[0]>=target:
            status="capital"
            break
        if g[1]>=target:
            status="unresolved"
            break
        # Use a cheap filter that cannot remove any admissible proof date.
        if a0+A*z>=1:
            continue
        nu=Q(history[0][1][1],S)
        D=z*(1+chi*nu)
        if a0+A*D>=1:
            continue
        M=Q(max(g[1],max(v[0][1] for v in history)),S)
        if D*M>=1:
            continue
        R=a0+(A+L*M)*D/(1-D*M)
        if R>=1:
            continue
        U=M*(1+(s+1)*R/(1-R))
        tail=D*U+z*chi*nu*s*M
        floor=Q(n[0],S)*(1-tail)
        if floor>BOOK:
            status="survives"
            answer=dict(R_upper=show(R,True),tail_upper=show(tail,True),
                        forever_floor=show(floor),future_gap_upper=show(M,True))
            break
    return dict(P=str(float(price)),s=s,outcome=status,steps=step,
                at_month=str(Q(step,s)),n_lower=show(Q(n[0],S)),
                n_upper=show(Q(n[1],S),True),gap_lower=show(Q(g[0],S)),
                gap_upper=show(Q(g[1],S),True),
                peak_lower=show(Q(low,S)),peak_upper=show(Q(high,S),True),**answer)


def run(out):
    for price,s in product((Q(6,5),Q(27,20)),(1,4,16)):
        out["proof"].append(certify(price,s))

