"""Pointwise sharp ranges for C2. All cohorts share their law across schedules."""
import argparse
from math import fsum
from statistics import median

from flows import (FIRST, LAST, EPS, entries, months, kernels, check, life)
from run import table,describe


def vertex(row,values,radius,maximize):
    """Extremize a three-outcome linear return in a total-variation ball."""
    if not 0<=radius<=1:
        raise ValueError('bad radius')
    order=sorted(range(3),key=values.__getitem__,reverse=maximize)
    dst=order[0]
    q=list(row)
    budget=min(radius,1-q[dst])
    for src in order[:0:-1]:
        shifted=min(budget,q[src])
        q[src]-=shifted
        q[dst]+=shifted
        budget-=shifted
    if (abs(fsum(q)-1)>EPS or min(q)<-EPS or
            fsum(abs(x-y) for x,y in zip(row,q))/2>radius+EPS):
        raise ArithmeticError('infeasible transition witness')
    return tuple(q)


def continuation(ps,radius,maximize,h=60,verify=False):
    """V_i(t,h) includes the current status. E terminates first-spell counting."""
    if not 1<=h<=len(ps):
        raise ValueError('invalid horizon')
    values=[(0.,1.,1.)]*len(ps)
    if verify:
        policy={}
    for width in range(2,h+1):
        next_values=[]
        for t in range(len(values)-1):
            v=values[t+1]
            _,u,n=ps[t+1]
            q=vertex(n,v,radius,maximize)
            if verify:
                policy[t,width]=q
            next_values.append((0.,1+u[1]*v[1]+u[2]*v[2],1+q[1]*v[1]+q[2]*v[2]))
        values=next_values
    if verify:
        for t,(_,val,nval) in enumerate(values):
            witness=[ps[t]]+[(ps[t+a][0],ps[t+a][1],policy[t+a-1,h-a+1]) for a in range(1,h)]
            if abs(fsum(life(witness,0,h)[0])-val)>EPS:
                raise ArithmeticError('backward value not attainable')
            if radius==1 and abs(nval-(h if maximize else 1))>EPS:
                raise ArithmeticError('full mobility limit')
    return [v[1] for v in values]


def signed_bounds(lo,hi):
    """Each entry is a distinct cohort. Endpoints share laws on common entries."""
    if len(lo)!=len(hi) or any(x>y+EPS for x,y in zip(lo,hi)):
        raise ValueError('inconsistent endpoint vectors')
    def edge(j,pos,neg):
        return (4*fsum(pos[j+24:j+36])-fsum(neg[j:j+24])-fsum(neg[j+36:j+60]))/60
    return [(edge(j,lo,hi),edge(j,hi,lo)) for j in range(len(lo)-59)]


def band(ps,radius,verify=False):
    return signed_bounds(*(continuation(ps,radius,up,verify=verify) for up in (False,True)))


def counts(b):
    pos=sum(a>EPS for a,z in b)
    neg=sum(z< -EPS for a,z in b)
    return dict(positive=pos,negative=neg,includes_zero=len(b)-pos-neg)


def median_threshold(ps,n):
    """If the absolute interval contains zero in half the starts, stop expanding."""
    def reached(e):
        return counts(band(ps,e))['includes_zero']*2>=n
    if reached(0):
        return 0.,0.
    if not reached(1):
        return '>1','>1'
    a,b=0.,1.
    while b-a>1e-7:
        m=(a+b)/2
        if reached(m):
            b=m
        else:
            a=m
    return a,b


def experiment(write=False):
    dates=months(FIRST,LAST)
    obs=entries()
    ps=kernels([obs[d] for d in dates],'calendar')
    by_radius,details,previous=[],[],None
    reference=None
    observed=[fsum(life(ps,j)[0]) for j in range(len(ps)-59)]
    for radius in (0.,.001,.01,.05,1.):
        b=band(ps,radius,verify=True)
        if previous is not None and any(x>a+EPS or y<z-EPS for (a,z),(x,y) in zip(previous,b)):
            raise ArithmeticError('non-nested range')
        previous=b
        if radius==0:
            reference=[x for x,y in b]
            for j,(x,y) in enumerate(b):
                base=fsum(observed[j+24:j+36])/12-fsum(observed[j:j+60])/60
                if max(abs(x-base),abs(y-base))>EPS:
                    raise ArithmeticError('reference mismatch')
        details.extend(dict(radius=radius,start=d,lower=x,upper=y) for d,(x,y) in zip(dates,b))
        by_radius.append(dict(radius=radius,n=len(b),**counts(b),
                              median_width=median(z-a for a,z in b)))
    table('radii',by_radius,write)
    table('bounds',details,write)
    lo,hi=median_threshold(ps,len(reference))
    table('threshold',[dict(order=len(b)//2+1,n=len(b),low=lo,high=hi)],write)
    alternatives=[]
    for a in (0.,.25,.5,.75,1.):
        p=[check((e,u,tuple((1-a)*n[k]+a*u[k] for k in range(3)))) for e,u,n in ps]
        values=[fsum(life(p,j)[0]) for j in range(len(p)-59)]
        y=[x for x,z in signed_bounds(values,values)]
        alternatives.append(dict(a=a,reversals=sum((x<-EPS and z>EPS) or (x>EPS and z<-EPS)
                                                    for x,z in zip(y,reference)),**describe(y,dates)))
    table('common',alternatives,write)


if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('--write',action='store_true')
    experiment(**vars(args.parse_args()))
