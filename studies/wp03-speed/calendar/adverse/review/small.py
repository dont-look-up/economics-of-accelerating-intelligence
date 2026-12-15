"""Small exact tests, including a control-vertex counterexample."""
from fractions import Fraction as F
from itertools import product

from enclose import BOTH, FULL, Q, DATA, RATIOS, kernels, step, hull


def counterexample():
    """Five vs three centered arrivals, one free control at offset two.

    At offset one, (E,U,N)=(.4,.4,.2), U fails with probability .7, E to U
    is .175. N stays in N or moves to E. Thus current U at offset two is
    recent with probability .2. New and old failures both remain in U.
    """
    r=F(4,10)*F(175,1000)/(F(4,10)*F(175,1000)+F(4,10)*F(7,10))
    assert r==F(1,5)
    out=[]
    for a in (-1,0,F(28,33),1):
        p=F(3,10)
        joint=r*p+abs(a)*((min(r,p) if a>=0 else max(0,r+p-1))-r*p)
        fresh,old=1-joint/r,1-(p-joint)/(1-r)
        assert r*fresh+(1-r)*old==1-p
        def path(first,last):
            x=0
            series=[]
            for t in range(5):
                arrival=int(first<=t<=last)
                series.append(x+arrival)
                if t==2:
                    x=fresh*arrival+old*x
                else:
                    x=series[-1]*(F(7,10) if t<2 else F(87,100))
            return series
        slow=path(0,4)
        fast=path(1,3)
        gap=F(max(fast),3)-F(max(slow),5)
        assert (gap<0)==(a==F(28,33))
        if gap<0:
            assert fast[2]==fast[3] and gap==-F(1217,825000)
        out.append((str(a),str(gap)))
    return out


def short_unrounded():
    # Exhaust all three actions, even for the two independent origins.
    # Compare true transitions from exact counts with every enclosing matrix.
    k=F(5,8)
    K=kernels(k.numerator,k.denominator)
    maps=[]
    for t in range(4):
        tab={}
        for controls in product((-1,0,1),repeat=2):
            terms=[]
            for j,(h,c) in enumerate(RATIOS[t]):
                r=F(h,h+c)
                e,u,n=DATA[t+1][j+1]
                p=F(e,e+u+n)
                target=min(p,r) if controls[j]>0 else max(0,p+r-1)
                joint=p*r+abs(controls[j])*k*(target-p*r)
                old=1-(p-joint)/(1-r)
                new=1-joint/r
                terms.append((old,new,F(u,u+n)))
            tab[controls]=terms
            if controls in K[t]:
                low,high=K[t][controls]
                for col in range(4):
                    term=terms[col%2]
                    for j,weight in enumerate((term[2],1-term[2])):
                        value=term[col//2]*weight
                        assert low[j][col]<=Q*value<=high[j][col]
        maps.append(tab)
    for wide in (False,True):
        points=[(0,0)]
        exact=[(F(0),F(0))]
        for t in range(4):
            z=[]
            for controls,((ou,nu,u),(on,nn,n)) in maps[t].items():
                if not wide and controls[0]!=controls[1]:
                    continue
                for x,y in exact:
                    a,b=ou*x+nu,on*y
                    z.append((u*a+n*b,(1-u)*a+(1-n)*b))
            exact=z
            points=step(points,K[t],wide)
            for a,b in [(0,1),(1,0),(1,1),(1,3),(7,2)]:
                upper=max(a*x+b*y for x,y in points)
                truth=Q*max(a*x+b*y for x,y in exact)
                assert 0<=upper-truth<1000
        assert len(exact)==(9 if wide else 3)**4


def geometric():
    # A support test on small clouds challenges the orientation, equality and
    # dominance rules without assuming anything about transition probabilities.
    p=list(product(range(3),repeat=2))
    for z in range(1,2**len(p)):
        points=[v for i,v in enumerate(p) if z&(1<<i)]
        line=hull(points+points)
        for a,b in product(range(4),repeat=2):
            assert max(a*x+b*y for x,y in points)==max(a*x+b*y for x,y in line)


def check_small():
    assert len(counterexample())==4
    geometric()
    short_unrounded()


if __name__=="__main__":
    check_small()
    print(counterexample())
