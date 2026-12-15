"""Certify the counterexample independently of the floating-point integrator.

All algebra operating on the proof uses directed integer rounding. The emitted
digits give endpoints, not precision claims about any actual labor market.
"""
from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import csv
import argparse

SCALE=10**44


@dataclass(frozen=True,slots=True)
class Band:
    lo:int
    hi:int

    def __post_init__(self):
        assert type(self.lo) is int and type(self.hi) is int and self.lo<=self.hi

    def __neg__(self): return Band(-self.hi,-self.lo)

    def __add__(self,other):
        return Band(self.lo+other.lo,self.hi+other.hi)

    def __sub__(self,other):
        return Band(self.lo-other.hi,self.hi-other.lo)

    def __mul__(self,other):
        if isinstance(other,int):
            if other<0: return -self*(-other)
            return Band(self.lo*other,self.hi*other)
        q=(self.lo*other.lo,self.lo*other.hi,self.hi*other.lo,self.hi*other.hi)
        return Band(min(q)//SCALE,-(-max(q)//SCALE))

    def __truediv__(self,other):
        if isinstance(other,int):
            assert other>0
            return Band(self.lo//other,-(-self.hi//other))
        assert other.lo>0
        return self*Band(SCALE*SCALE//other.hi,-(-SCALE*SCALE//other.lo))


def c(n,d=1):
    return Band(n*SCALE,n*SCALE)/d


def written(n):
    assert type(n) is int
    return ('-' if n<0 else '')+str(abs(n)//SCALE)+'.'+str(abs(n)%SCALE).zfill(44)


B,D,h,z,r,k,eta=c(12,100),c(3,100),c(1,8),c(12,100),c(2),c(1,2),c(6,100)
ZERO=c(0)
DEGREE=14


def convolution(x,y,j):
    bottom=top=0
    for a,b in zip(x[:j+1],reversed(y[:j+1])):
        term=a*b
        bottom+=term.lo
        top+=term.hi
    return Band(bottom,top)


def series(state,T,n):
    """Intervals for the four normalized derivatives from degree zero through n."""
    b,f,a,y=([v] for v in state)
    V=B+eta/h/T
    turning=r/T
    intake=D/T
    den=[]
    m=[]
    for j in range(n):
        den.append(b[j]+V+f[j]+k*a[j] if j==0 else b[j]+f[j]+k*a[j])
        numerator=V*h*2 if j==0 else -convolution(den[1:],m,j-1)
        m.append(numerator/den[0])
        ob=convolution(b,m,j)
        fr=convolution(f,m,j)
        im=k*convolution(a,m,j)
        rep=turning*y[j]
        aged=z*f[j]
        b.append(((h*B if j==0 else ZERO)-ob)/(j+1))
        f.append(((intake if j==0 else ZERO)+rep-aged-fr)/(j+1))
        a.append((aged-im)/(j+1))
        y.append((fr+im-rep)/(j+1))
    return b,f,a,y


def horner(coef,dt):
    t=coef[-1]
    for x in reversed(coef[:-1]): t=t*dt+x
    return t


def excess(state):
    b,f,a,_=state
    return b+f+a-B


def certify(T,per=8,order=DEGREE):
    assert T in (12,60)
    dt=c(1,per)
    segment=Band(0,dt.hi)
    current=B,ZERO,ZERO,ZERO
    slack=Band(-SCALE//500,SCALE//500)
    low=SCALE
    high=-SCALE
    ceiling=0
    ledger=[]
    for j in range(T*per):
        box=[i+slack for i in current]
        test=series(box,T,1)
        for narrow,coords,wide in zip(current,test,box):
            candidate=narrow+segment*coords[1]
            assert wide.lo<candidate.lo and candidate.hi<wide.hi, (T,j,'enclosure')
        # The box excludes the pole and strictly contains its Picard image.
        # Enclose the remainder on the full box and all lower orders at the left endpoint.
        left=series(current,T,order)
        remainder=series(box,T,order+1)
        approx=[x+[w[-1]] for x,w in zip(left,remainder)]
        b,f,a,y=approx
        powers=[(b[i]+f[i]+a[i])*i for i in range(1,order+2)]
        velocity=horner(powers,segment)
        low=min(low,velocity.lo)
        high=max(high,velocity.hi)
        following=tuple(horner(field,dt) for field in approx)
        level=excess(following)
        # Fallback for a possible early nonmonotone region.
        bound=level.hi if velocity.lo>=0 else (excess(current)+segment*velocity).hi
        if velocity.lo<0: ceiling=max(ceiling,bound)
        if (j+1)%per==0:
            ledger.append((T,(j+1)//per,written(level.lo),written(level.hi),
                           written(low),written(high),written(ceiling)))
        current=following
    finish=excess(current)
    assert finish.lo>ceiling and finish.lo>0
    b0,f0,a0,y0=current
    assert a0.hi<(finish*2).lo
    X=f0+a0
    mmin=B*h*2/(B*2+finish)
    margin=(z+k*mmin)*finish*2-z*X
    # At all times after T, X is nonincreasing. The rectangle
    # U<=U(T), a<=2U(T) is inward pointing at both upper faces.
    assert margin.lo>0
    return (T,per,order,written(finish.lo),written(finish.hi),
            written(low),written(ceiling),written(a0.hi),written(X.hi),written(margin.lo)),finish,ledger


def run(folder):
    folder.mkdir(parents=True,exist_ok=True)
    rp=[]
    book=[]
    for T in (12,60):
        info,peak,rows=certify(T)
        rp.append(info)
        book+=rows
        if T==12: fast=peak
        else: slow=peak
    gap=fast-slow
    assert gap.hi<0
    for name,headers,values in (
        ('interval','T subdivisions order lower upper min_derivative early_upper impaired_upper X_upper margin_lower',rp),
        ('tube','T date lower upper min_derivative_so_far max_derivative_so_far early_upper_so_far',book),
        ('peak_sign','low high',[(written(gap.lo),written(gap.hi))])):
        with (folder/(name+'.csv')).open('w',newline='') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow(headers.split())
            w.writerows(values)
    print('Continuous fast minus slow peak lies in',written(gap.lo),written(gap.hi))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    run(p.parse_args().folder)
