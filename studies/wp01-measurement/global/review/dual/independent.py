"""Support dual over column polygons. Fractions only. Independent of implementation."""
from fractions import Fraction as F
import csv
from itertools import product,combinations
from pathlib import Path
BASE=Path(__file__).resolve().parents[2]
def support(m,c,p,q,lo=-100,hi=100):
    p,q,lo,hi=map(F,(p,q,lo,hi))
    if not (0<=p<=100 and 0<=q<=100 and lo<=q-p<=hi and all(x>0 for x in m)): raise ValueError
    w=[F(v)/sum(m) for v in m]
    r=[F(z)/v for z,v in zip(c,w)]
    levels={max(-100,lo),min(100,hi)}
    if lo<=0<=hi: levels.add(F(0))
    V=[(F(x),F(x+d)) for d in levels for x in (max(0,-d),min(100,100-d))]
    return min(l*p+u*q+sum(v*max((k-u)*z-(k+l)*x for x,z in V)
        for k,v in zip(r,w)) for l,u in product(set(-k for k in r),set(r)))

def direct2(m,c,p,q,lo,hi):
    # Eliminate second member. Intersect strips for x1,z1,z1-x1.
    def strip(t,a,b):
        return max(F(a),F(sum(m)*t-m[1]*b,m[0])),min(F(b),F(sum(m)*t-m[1]*a,m[0]))
    X,Z,D=strip(p,0,100),strip(q,0,100),strip(q-p,lo,hi)
    vals=[]
    for x,z in list(product(X,Z))+[(z-d,z) for z,d in product(Z,D)]+[(x,x+d) for x,d in product(X,D)]:
        if X[0]<=x<=X[1] and Z[0]<=z<=Z[1] and D[0]<=z-x<=D[1]:
            vals.append(c[0]*(z-x)+c[1]*F(sum(m)*(q-p)-m[0]*(z-x),m[1]))
    return max(vals)

def validate():
    import random
    rng=random.Random(1214)
    for it in range(500):
        p,q=rng.choice([0,100,rng.randint(0,100)]),rng.randint(0,100)
        lo,hi=rng.randint(-100,q-p),rng.randint(q-p,100)
        m=[rng.randint(1,100) for _ in range(2)]
        c=[rng.randint(-10,10) for _ in range(2)]
        args=m,c,p,q,lo,hi
        assert support(*args)==direct2(*args),args
    print('500 exact polygon comparisons passed')

def frame():
    with (BASE/'data/frame.csv').open() as f:
        rows=list(csv.DictReader(f))
    full=sorted([row for row in rows if row['status']=='in frame'],key=lambda x:(F(x['gdp'])/F(x['population']),x['code']))
    k=len(full)//4
    for i,r in enumerate(full):
        r['c']=F((i>=len(full)-k)-(i<k),k)
        r['d']=F(r['q2_26'])-F(r['q1_26'])
    groups={g:[r for r in rows if r['repeated']==g] for g in sorted(set(r['repeated'] for r in rows)-{''})}
    return full,groups

def interval(mode,choices,nondec=False,cap=200):
    full,groups=frame()
    fixed=sum(r['c']*r['d'] for r in full if r['repeated'] not in choices)
    def extreme(sign):
        value=sign*fixed
        for g in choices:
            rr=groups[g]
            p,q=F(rr[0]['q1_26']),F(rr[0]['q2_26'])
            m=[F(r['age'] or 0) if mode=='age' else F(1) for r in rr]
            c=[sign*r.get('c',0) for r in rr]
            lo=max(0 if nondec else -100,q-p-cap)
            hi=min(100,q-p+cap)
            value+=support(m,c,p,q,lo,hi) if min(m)>0 else sum(max(x*lo,x*hi) for x in c)
        return sign*value
    return extreme(-1),extreme(1)

if __name__=='__main__':
    validate()
    full,groups=frame()
    print('N:',len(full),'headline:',sum(r['c']*r['d'] for r in full))
    for k,g in groups.items(): print(k,[(r['code'],str(r.get('c')),r['age']) for r in g])
    for m in ['age','equal']:
        for keys in [[k for k in groups if len(groups[k])==8],list(groups)]:
            for nondec in [False,True]:
                print(m,keys,nondec,*map(float,interval(m,keys,nondec)))
