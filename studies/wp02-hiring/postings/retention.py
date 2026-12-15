"""P5. Sharp bounds for near-common conserved timing with positive volumes."""
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import product
from math import prod,lcm
from pathlib import Path
import argparse
from cohorts import WINDOWS, WEIGHTS, window, index_amounts, percent
from distributed import read_signal, HERE, MARKETS, S, I, output

FLOORS = tuple(map(Q,['0','.25','.5','.75','.9','1']))
TV = tuple(map(Q,['0','.01','.025','.05','.10','.20','1']))


@dataclass(frozen=True)
class Side:
    mandatory: tuple
    zero: tuple
    optional: tuple

    @classmethod
    def build(cls,x,y,r,L):
        assert min(x)>0 and min(y)>0 and r.start>=L>=0 and r.stop<=len(x)==len(y)
        forced = range(r.start,r.stop-L)
        options = [(x[t],y[t],t) for t in range(r.start-L,r.stop) if t not in forced]
        options.sort(key=lambda p: Q(p[0],p[1]),reverse=True)
        def totals(times):
            return tuple(sum(v[t] for t in times) for v in (x,y))
        return cls(totals(forced),totals(r),tuple(options))

    def choices(self):
        """Coordinates divided by 1-d or d. First use matched mass,
        then add denominator alone after all numerator mass is admitted."""
        return [(x,y) for x,y,t in self.optional]+[(0,y) for x,y,t in self.optional]

    def best(self,f,d,check=True):
        if not 0<=d<=1 or not 0<=f<=1:
            raise ValueError('invalid sensitivity parameters')
        z = lcm(f.denominator,d.denominator)
        b,c = (f.numerator*(z//f.denominator)*x for x in self.zero)
        rad = d.numerator*(z//d.denominator)
        x = z*self.mandatory[0]+rad*sum(a for a,_,_ in self.optional)
        y = z*self.mandatory[1]
        top = None
        def update(i,num,den,u,v):
            nonlocal top
            assert num>=b*v and den>=c*v
            if num and (top is None or num*top[1]>den*top[0]):
                top = (num,den,i,u,v)
        if x>=b and y>=c:
            update(-1,x,y,0,1)
        for i,(m,n) in enumerate(self.choices()):
            step = z-rad if i<len(self.optional) else rad
            dx,dy = step*m,step*n
            if not dy:
                continue
            if x+dx>=b and y+dy>=c:
                if x<b or y<c:
                    # Larger of the two fractional steps needed for the floors.
                    u,v = max(c-y,0),dy
                    if x<b and (b-x)*v>dx*u:
                        u,v = b-x,dx
                    assert 0<u<=v
                    update(i,x*v+u*dx,y*v+u*dy,u,v)
                update(i,x+dx,y+dy,1,1)
            x,y = x+dx,y+dy
        assert top is not None
        if check:
            self.verify(top,f,d)
        return top[:2]

    def verify(self,point,f,d):
        """Rebuild cohort weights independently of the frontier arithmetic."""
        num,den,i,u,v = point
        x,y = self.mandatory
        for k,(a,b,t) in enumerate(self.optional):
            def step(j):
                return 1 if j<i else Q(u,v) if j==i else 0
            s = d+(1-d)*step(k)
            r = (1-d)*step(k)+d*step(k+len(self.optional))
            assert 0<=r<=s<=1 and s-r<=d
            x += s*a
            y += r*b
        assert x>0 and x>=self.zero[0]*f and y>=self.zero[1]*f and x*den==y*num


def prepare(data,wt,spec,L,inverse=False):
    _,b,e = window(spec)
    if b.stop>e.start-L:
        raise ValueError('origin months overlap')
    if inverse:
        e,b = b,e
    panel = {}
    for k in MARKETS:
        s,i = (index_amounts(data,k,t,wt) for t in (S,I))
        panel[k] = Side.build(s,i,e,L),Side.build(i,s,b,L)
    return panel


def high(panel,f,d,check=True):
    pairs = [w.best(f,d,check) for v in panel.values() for w in v]
    return tuple(prod(p[j] for p in pairs) for j in (0,1))


def boundary(panel,f,steps=18):
    def allowed(d):
        a,b = high(panel,f,d,False)
        return a>=b
    a,b = Q(0),Q(1)
    if allowed(a):
        return 'attained',a,a
    if not allowed(b):
        return 'impossible',None,None
    if f==0 and all(x.mandatory==(0,0) for s in panel.values() for x in s):
        assert allowed(Q(1,2**35))
        return 'open',a,a
    for _ in range(steps):
        m = (a+b)/2
        if allowed(m):
            b=m
        else:
            a=m
    p,q = high(panel,f,a)
    u,v = high(panel,f,b)
    assert p<q and u>=v
    return 'attained',a,b


def run(dest):
    data = read_signal()
    bounds,thresholds = [],[]
    for wt,spec,L in product(WEIGHTS,WINDOWS,(3,6)):
        name = spec[0]
        if name=='pre' and L==6:
            continue
        p,h = (prepare(data,wt,spec,L,inv) for inv in (True,False))
        for f in FLOORS:
            base = dict(weight=wt,window=name,max_lag=L,floor=float(f))
            last = None
            for d in TV:
                low,hi = high(p,f,d)[::-1],high(h,f,d)
                assert low[0]*hi[1]<=low[1]*hi[0] and low[0]<low[1]
                if last:
                    x,y = last
                    assert x[0]*low[1]>=low[0]*x[1] and y[0]*hi[1]<=hi[0]*y[1]
                last = low,hi
                bounds.append(dict(**base,tv=float(d),minimum=percent(low,6),
                                   maximum=percent(hi,6),zero=int(hi[0]>=hi[1])))
            omissions = ['']
            if name=='main' and f in (Q(1,2),Q(9,10),1):
                omissions.extend(MARKETS)
            for omit in omissions:
                status,a,b = boundary({k:v for k,v in h.items() if k!=omit},f)
                thresholds.append(dict(**base,omit=omit,status=status,
                                       low='' if a is None else float(a),
                                       high='' if b is None else float(b)))
    output(dest/'volume.csv',bounds)
    output(dest/'separation.csv',thresholds)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Use assertions')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,default=HERE/'floors')
    run(p.parse_args().out)
