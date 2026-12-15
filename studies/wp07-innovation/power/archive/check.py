"""From this folder run python3 check.py. All calculations rational until display."""
from fractions import Fraction as F
import csv
from datetime import date
from pathlib import Path
from itertools import product
from collections import defaultdict

def loss(x,c,rho,b,r):
    # x, c, b are MW. LHS units are unmet source-equivalent MW.
    if min(x,c,b,rho)<0 or rho>1 or r<=0:
        raise ValueError("inadmissible")
    return max(0,(1-rho)*x-c,x-c-F(b,r))

def bounds(e,h,c,m,rho=0,b=0,r=1):
    """Energy MWh, h elapsed hours. Returns mean MW, lower/upper MWh."""
    if h<=0 or m<=0 or e<0 or e>m*h:
        raise ValueError("infeasible")
    return F(e,h), h*loss(F(e,h),c,rho,b,r), F(e,m)*loss(m,c,rho,b,r)

def unknown(e,h,c,m,rho,b,r,bmax):
    if bmax<=0 or not 0<=b<=bmax: raise ValueError("bad spare capacity")
    _,lo,_=bounds(e,h,c,m,rho,b,r)
    active=F(e,m)
    overlap=max(0,active+h*F(b,bmax)-h)
    return lo,(active-overlap)*loss(m,c,rho,0,r)+overlap*loss(m,c,rho,bmax,r)

def coincidence():
    n=0
    for c,rho,r in product((1,2),(0,F(1,2),1),(1,F(3,2))):
        vals=defaultdict(list)
        for xs in product(range(5),repeat=3):
            for bs in product(range(3),repeat=3):
                y=sum(max(0,x-min(rho*x,F(b,r))-c) for x,b in zip(xs,bs))
                vals[sum(xs),sum(bs)].append(y)
                n+=1
        for (e,t),v in vals.items():
            lo,hi=unknown(e,3,c,4,rho,F(t,3),r,2)
            assert lo<=min(v)<=max(v)<=hi
            if e%3==0 and t%3==0: assert min(v)==lo
            if e%4==0 and t%2==0: assert max(v)==hi
    return n

def schedules():
    # Independent exhaustive solution: among portable units send as many as
    # admitted by receiver. No envelope formula used to determine dispatch.
    n=0
    for m,c,rho,b,r in product((4,6),(1,3),(0,F(1,2),1),(0,1,3),(1,F(3,2))):
        vals=defaultdict(list)
        for xs in product(range(m+1),repeat=3):
            y=sum(max(0,x-min(rho*x,F(b,r))-c) for x in xs)
            vals[sum(xs)].append(y)
            n+=1
        for e,v in vals.items():
            _,lo,hi=bounds(e,3,c,m,rho,b,r)
            assert lo<=min(v)<=max(v)<=hi
            if e%3==0: assert min(v)==lo
            if e%m==0: assert max(v)==hi
    return n

def run():
    assert __debug__, "run without -O"
    print("Schedules checked",schedules())
    print("Paired schedules checked",coincidence())
    print("id hours meanMW excessMinMWh excessMaxMWh postMinMWh postMaxMWh variableMaxMWh")
    with Path(__file__).with_name('inputs.csv').open() as f:
        for i,_,a,z,g,c,m in csv.reader(list(f)[1:]):
            h=(date.fromisoformat(z)-date.fromisoformat(a)).days*24
            e,c,m=1000*int(g),int(c),int(m)
            u=bounds(e,h,c,m)
            v=bounds(e,h,c,m,F(1,5),100,F(6,5))
            print(i,h,*(f"{float(x):.4f}" for x in u+v[1:]+unknown(e,h,c,m,F(1,5),100,F(6,5),200)[1:]))
            if i=='IE25Q4':
                print('Q4 robust minimum MWh',bounds(e-500,h+1,c,m)[1])
                assert bounds(e-500,h+1,c,m)[1]==2400
                print('Q4 break-even scaling',float(c*h/e))
            if i=='SG24':
                print('annual ceiling MWh',c*h,'break-even scaling',float(c*h/e))
                print('6.45 TWh minimum MWh',bounds(e-50000,h,c,m)[1])
                assert c*h==6148800
    assert bounds(0,1,1,1)==(0,0,0)
    assert bounds(10,1,8,10,1,2,1)==(10,0,0)
    assert bounds(10,1,8,10,0,2,1)==(10,2,2)
    try: bounds(11,1,8,10)
    except ValueError: pass
    else: raise AssertionError("impossible average")
if __name__=="__main__": run()
