"""Exact minimax discrepancies for a scalar mapping of rounded tables."""
from fractions import Fraction as F
from math import gcd
from core import check


def integer_line(name, a, b):
    d=a.denominator*b.denominator//gcd(a.denominator,b.denominator)
    return name, int(d*a), int(d*b), d


def fit(lines):
    """Smallest e>=0 allowing every a_j+b_j theta <= e for 0<=theta<=1.

    Constant, endpoint and pairwise constraints are necessary and sufficient.
    Incoming coefficients must be exact integers or fractions. Integer cross
    products avoid rounding and the construction of millions of fractions.
    """
    up,down=[],[]
    num,den,left,right=0,1,"",""
    for name,a,b in lines:
        check(isinstance(a,(F,int)) and isinstance(b,(F,int)))
        p,x,y,d=integer_line(name,a,b)
        if y>0:
            up.append((p,x,y,d))
        elif y<0:
            down.append((p,x,y,d))
        m=x+min(0,y)
        if m*den>num*d:
            num,den,left,right=m,d,p,""
    for p,x,y,d in down:
        for q,z,v,c in up:
            m=x*v-y*z
            n=d*v-y*c
            if m*den>num*n:
                num,den,left,right=m,n,p,q
    error=F(num,den)
    lo=max([F(0)]+[(error*d-x)/y for p,x,y,d in down])
    hi=min([F(1)]+[(error*d-x)/y for p,x,y,d in up])
    check(0<=lo<=hi<=1)
    for t in (lo,hi):
        check(max([0]+[a+b*t for p,a,b in lines])==error)
    return dict(compatible=int(error==0),theta_low=lo,theta_high=hi,
                minimum=error,numer=error.numerator,denom=error.denominator,
                witness1=left,witness2=right)


def bands(name, ylo,yhi,xlo,xhi,scale=1):
    """All slopes theta for y = theta*x with independent half-units.

    For same-sign positive scale, interval intersection at error zero is
    exact. A denominator upper bound used in scale gives a lower certificate
    for nonzero error measured per unit of that unknown denominator.
    """
    check(ylo<=yhi and xlo<=xhi and scale>0)
    return [(name+"/low",scale*ylo,-scale*xhi),
            (name+"/high",-scale*yhi,scale*xlo)]

