"""Entrants assessed as disjoint cells. No imports from target model."""
import csv, math, sys
from pathlib import Path
from itertools import product
from heapq import heappop, heappush
base=Path(sys.argv[1]) if len(sys.argv)>1 else Path('../research-policy')
def rows(name):
    with open(base/f'synthetic_{name}.csv') as f:
        return list(csv.DictReader(f))

def gain(s,u,smooth,w,priority=1):
    c,d,v,h,delta,rho=s
    r=.15*c
    fees=.9*r*u*v*h
    added=.9*r*u*v*(1-h)*(1-delta)
    months=12 if smooth else 12-d
    # All waived, approved + their uncovered peers. Extra weight only on rejected.
    return (12*(priority*fees*(1-rho)+fees*rho+w*added)
            +(.2-fees*rho)*min(months,.92*r*(1-u)*12/.2375))
S=list(product((.5,1),(0,6),(.65,1),(.25,.75),(0,.75),(.55,1)))
k=1-.5*.2375/.138
P=[0,k,1]
def matrix(sm,w,scenario='full',priority=1):
    states=[s for s in S if scenario=='full' or scenario=='fast' and s[1]==0 or scenario=='spare' and s[4]==0]
    assert len(states)==(64 if scenario=='full' else 32)
    opt=[max(gain(s,p,sm,w,priority) for p in P) for s in states]
    return lambda x:[g-gain(s,x,sm,w,priority) for g,s in zip(opt,states)]
def verify(f,x):
    # Concave losses lower-bounded by the worse (larger) of their per-row interval minima.
    target=max(f(x))
    stack=[(0,k),(k,1)]
    while stack:
        a,b=stack.pop()
        low=max(map(min,f(a),f(b)))
        if target-low<1e-8: continue
        assert b-a>1e-12
        m=(a+b)/2
        stack.extend([(a,m),(m,b)])
    return target
for d in rows('frontier'):
    f=matrix(int(d['smoothing']),float(d['weight']),d['scenario'])
    assert abs(verify(f,float(d['u']))-float(d['regret']))<1e-8
print('uniform passed')
for d in rows('district'):
    f=matrix(int(d['smooth']),float(d['weight']))
    M=list(zip(*map(f,P)))
    p=[float(d[key]) for key in ('cash','knot','care')]
    q=[float(d['prob'+i]) for i in '123']
    assert min(p+q)>-1e-12 and max(abs(sum(x)-1) for x in [p,q])<1e-12
    primal=max(sum(a*b for a,b in zip(p,r)) for r in M)
    dual=min(sum(q[i]*M[int(d['state'+str(i+1)])][j] for i in range(3)) for j in range(3))
    assert abs(primal-dual)<1e-9 and abs(primal-float(d['worst']))<1e-9
    print(d['weight'],d['smooth'],round(dual,7))
for priority in (1,2):
    print(priority,[gain((1,0,1,.75,0,.55),u,0,0,priority) for u in (0,1)])
