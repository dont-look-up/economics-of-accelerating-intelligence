"""WP08-S annual support, deterministic synthetic cases only."""
from dataclasses import dataclass, asdict
from itertools import product, combinations
from math import sqrt
import csv
from pathlib import Path

H, Q, S, F = 12, .25, .80, .05
A, M = Q*S, Q*S+(1-Q)*F
BASE=Path(__file__).parent

@dataclass(frozen=True)
class Case:
    collect: float
    wait: int
    use: float
    prior: float
    displacement: float
    overlap: float

    def inputs(self, smooth=False):
        r = .15*self.collect
        n = H if smooth else H-self.wait
        t = .92*r*H/(n*M)
        slots = .90*r*self.use
        old = slots*self.prior
        new = slots*(1-self.prior)
        assert old*self.overlap <= A and old*(1-self.overlap) <= Q-A and .90*r <= Q
        return n,t,old,new*(1-self.displacement)

    def gain(self,u,weight,smooth=False):
        n,t,old,net=self.inputs(smooth)
        return H*u*(old+weight*net)+n*(A-u*old*self.overlap)*min(1,(1-u)*t)

    def knot(self,smooth):
        return max(0,1-1/self.inputs(smooth)[1])

    def coeff(self,weight,smooth,u):
        n,t,old,net=self.inputs(smooth)
        base=H*(old+weight*net)
        joint=self.overlap*old
        if u<self.knot(smooth):
            return 0,base-n*joint,n*A
        return n*t*joint,base-n*t*(A+joint),n*t*A

    def oracle(self,weight,smooth):
        return max((self.gain(u,weight,smooth),u) for u in (0,self.knot(smooth),1))

    def threshold(self,smooth):
        n,t,old,net=self.inputs(smooth)
        return (n*A*min(1,t)/H-old)/net if net>0 else None


def states():
    return [Case(*z) for z in product((.5,1),(0,6),(.65,1),(.25,.75),(0,.75),(.55,1))]


def roots(a,b,c):
    if abs(a)<1e-12:
        return [] if abs(b)<1e-12 else [-c/b]
    d=b*b-4*a*c
    if d < -1e-12:
        return []
    return [(-b+s*sqrt(max(d,0)))/(2*a) for s in (-1,1)]


def solve(cases,weight,smooth):
    knots=sorted({0,1}|{z.knot(smooth) for z in cases})
    oracle={z:z.oracle(weight,smooth)[0] for z in cases}
    candidates=set(knots)
    for l,r in zip(knots,knots[1:]):
        poly=set()
        for z in cases:
            a,b,c=z.coeff(weight,smooth,(l+r)/2)
            poly.add((-a,-b,oracle[z]-c))
        for p,q in combinations(poly,2):
            candidates.update(x for x in roots(*(v-w for v,w in zip(p,q))) if l<x<r)
    def worst(u):
        return max(value-z.gain(u,weight,smooth) for z,value in oracle.items())
    regret,u=min((worst(c),c) for c in candidates)
    return dict(u=u,regret=regret,cash_regret=worst(0),care_regret=worst(1),
                binds='|'.join(str(states().index(z)) for z,v in oracle.items()
                               if abs(v-z.gain(u,weight,smooth)-regret)<1e-9))


def tables():
    cases=states()
    detail=[]
    front=[]
    for smooth,weight in product((False,True),(0,.5,1,2)):
        key=dict(smoothing=int(smooth),weight=weight)
        for tag,group in [('full',cases),('fast',[z for z in cases if not z.wait]),
                          ('spare',[z for z in cases if not z.displacement])]:
            result=solve(group,weight,smooth)
            front.append(dict(**key,scenario=tag,**result))
            if tag=='full':
                for i,z in enumerate(cases):
                    best,share=z.oracle(weight,smooth)
                    detail.append(dict(id=i,**key,**asdict(z),cash=z.gain(0,weight,smooth),
                                       care=z.gain(1,weight,smooth),threshold=z.threshold(smooth),
                                       best=best,share=share,robust=z.gain(result['u'],weight,smooth)))
    return {'synthetic_states.csv':detail,'synthetic_frontier.csv':front}


if __name__=='__main__':
    for name,rows in tables().items():
        with (BASE/name).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
            w.writeheader()
            for row in rows:
                w.writerow({k:round(v,10) if isinstance(v,float) else v for k,v in row.items()})
