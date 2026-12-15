"""P2. Certified distributed-lag bounds from integer monthly sufficient statistics.

Amounts in each factor are parallel sums of vertex arrays; all levels in a
cell share a positive integer scaling. No numerical optimizer is required.
"""
from datetime import date
from math import lcm, prod, log, expm1
from calendar import monthrange
from fractions import Fraction as Q
from heapq import heappush, heappop
from itertools import product, combinations, count
from pathlib import Path
import argparse

from analyze import DAYS, MARKETS, S, I, HERE, MONTHS, NAMES, records, output

UNIT=lcm(28,29,30,31)
TARGET=Q(1,10**9)  # relative gap on a single-market, three-month product
COST_CAP=25000     # cell guards, never a tolerance for a failed solve


def read_signal(base=HERE/'data'):
    cats={row['sector']:row['label'] for row in records(base/'categories.csv')}
    data={}
    for k in MARKETS:
        for row in records(base/(k+'.csv')):
            t=cats[row['sector']]
            if t not in (S,I) or row['series']!='n':
                continue
            m=row['month']
            days=monthrange(*map(int,m.split('-')))[1]
            value=sum(int(row[j]) for j in DAYS)*(UNIT//days)
            if (k,t,m) in data or int(row['bad']) or value<=0:
                raise ValueError('missing, duplicated or invalid month')
            data[k,t,m]=value
    assert len(data)==len(MONTHS)*len(MARKETS)*2
    return data


def inputs(data,k,case,L):
    if not 0<=L<=6:
        raise ValueError('unsupported lag')
    b,e=NAMES[case]
    def seq(t,a,h):
        return tuple(data[k,t,MONTHS[MONTHS.index(m)-h]] for m in a)
    # Each row is one pure delay. First six slots in numerator order,
    # then six in denominator order. Final slots carry the two kernels.
    z=(0,)*3
    rows=[]
    for h in range(L+1):
        mass=tuple(int(i==h) for i in range(L+1))
        no=(0,)*(L+1)
        rows.append((seq(S,e,h)+z+seq(S,b,h)+z+mass+no,
                     z+seq(I,b,h)+z+seq(I,e,h)+no+mass))
    return rows


def add(x,y):
    return tuple(i+j for i,j in zip(x,y))


def mul(x,p):
    return tuple(z*p for z in x)


def space(rows,rho):
    """Common, residual software, residual installation simplices."""
    a,b=rho.as_integer_ratio()
    if a<0 or a>b:
        raise ValueError('TV radius outside [0,1]')
    factors=[]
    if a<b:
        factors.append(tuple(mul(add(u,v),b-a) for u,v in rows))
    if a:
        factors.extend(tuple(mul(row[j],a) for row in rows) for j in range(2))
    return tuple(factors)


def vertices(cell):
    for p in product(*cell):
        yield tuple(map(sum,zip(*p)))


def dimensions(inverse):
    return (6,0) if inverse else (0,6)


def value(v,inverse=False):
    a,b=dimensions(inverse)
    return Q(prod(v[a:a+6]),prod(v[b:b+6]))


def prices(v,a):
    # Establish a tangent to the geometric mean of the numerator at v.
    p=prod(v[a:a+6])
    return p,tuple(p//x for x in v[a:a+6])


def support(cell,inverse):
    """Return attained and certified upper values for the ratio of products.

    At the best vertex V use GM(A(z)) <= GM(A(V)) mean(A(z)/A(V)).
    Concavity gives a chord below GM(B(z)) on the convex hull. A ratio
    of positive affine combinations is bounded by the largest vertex
    ratio of those same terms. Compare sixth powers in exact arithmetic.
    """
    a,b=dimensions(inverse)
    points=[(v,prod(v[a:a+6]),prod(v[b:b+6])) for v in vertices(cell)]
    v,p,d=points[0]
    for z,n,m in points[1:]:
        if n*d>p*m:
            v,p,d=z,n,m
    p,der=prices(v,a)
    f=6**6*p**5
    best=Q(p,d)
    num=f*p
    den=d
    for z,n,m in points:
        dot=sum(q*x for q,x in zip(der,z[a:a+6]))
        if dot**6*den>num*m:
            num,den=dot**6,m
    upper=Q(num,f*den)
    assert upper>=best
    return best,v,upper


def split(cell):
    """Bisect a longest edge in the product of simplices, scale all vertices by 2."""
    length,k,l,h=max((sum((x-y)**2 for x,y in zip(f[i][:12],f[j][:12])),k,i,j)
                 for k,f in enumerate(cell) for i,j in combinations(range(len(f)),2))
    if not length:
        raise ArithmeticError('non-exact constant cell')
    both=add(cell[k][l],cell[k][h])
    twice=tuple(tuple(mul(z,2) for z in f) for f in cell)
    for i in (l,h):
        part=twice[k][:i]+(both,)+twice[k][i+1:]
        yield twice[:k]+(part,)+twice[k+1:]


def optimize(cell,inverse=False,tol=TARGET):
    if tol<=0:
        raise ValueError('relative tolerance must be positive')
    heap=[]
    best=Q(0)
    seq=count()
    nodes=0
    def insert(h):
        nonlocal best,solution,nodes
        c,v,u=support(h,inverse)
        if c>best:
            best,solution=c,v
        if u>best:
            heappush(heap,(-u,next(seq),h))
        nodes+=1
    solution=None
    insert(cell)
    while heap and -heap[0][0]>(1+tol)*best:
        if nodes>COST_CAP:
            raise ArithmeticError('cell guard reached without precision certificate')
        for h in split(heappop(heap)[2]):
            insert(h)
    upper=max(best,-heap[0][0]) if heap else best
    assert value(solution,inverse)==best and best<=upper<=(1+tol)*best
    return best,solution,upper,nodes


def witness(rows,rho,v):
    n=len(rows)
    s=v[12:12+n]
    i=v[12+n:]
    d=sum(s)
    assert d==sum(i)>0 and min(s+i)>=0
    tv=Q(sum(abs(a-b) for a,b in zip(s,i)),2*d)
    assert tv<=rho
    rebuilt=tuple(map(sum,zip(*(mul(row[j],w) for row,x,y in zip(rows,s,i)
                                for j,w in enumerate((x,y))))))
    assert rebuilt==v
    return tv,' '.join(str(Q(x,d)) for x in s),' '.join(str(Q(x,d)) for x in i)


def sides(data,case,L,rho,inverse=False,tol=TARGET):
    interior,exterior=Q(1),Q(1)
    entries=[]
    for country in MARKETS:
        rows=inputs(data,country,case,L)
        best,sol,bound,work=optimize(space(rows,rho),inverse,tol)
        tv,soft,inst=witness(rows,rho,sol)
        inside,outside=(1/best,1/bound) if inverse else (best,bound)
        interior*=inside
        exterior*=outside
        entries.append(dict(window=case,max_lag=L,cap=str(rho),direction='min' if inverse else 'max',
                            market=country,attained=inside,enclosure=outside,
                            tv=tv,soft=soft,install=inst,nodes=work))
    return interior,exterior,entries

def rootlog(q,power=18):
    return log(q)/power


def bracketed(data,case,L=3,steps=21):
    """Smallest maximum within-country distance that permits zero, if any.

    A negative value with no lags is attainable for every cap. For a
    reversal it suffices to find some attainable product >=1. Both sides
    of each binary decision must be resolved by the rational certificate.
    """
    checks=[]
    def possible(r):
        x,y,rows=sides(data,case,L,r)
        if x<1<=y:
            raise ArithmeticError('ambiguous boundary, tighten certificate')
        checks.append(dict(window=case,max_lag=L,cap=str(r),attained=str(x),
                           outer=str(y),yes=int(x>=1)))
        return x>=1
    lo,hi=Q(0),Q(1)
    if possible(lo):
        return lo,lo,checks
    if not possible(hi):
        return None,None,checks
    for _ in range(steps):
        m=(lo+hi)/2
        if possible(m):
            hi=m
        else:
            lo=m
    return lo,hi,checks


def flexible_signal(data,case,L):
    """Ex post check. These relative signals need not conserve input cohorts."""
    out=[Q(1),Q(1)]
    for k in MARKETS:
        pure=[add(a,b) for a,b in inputs(data,k,case,L)]
        for j,(f,g) in enumerate(((min,max),(max,min))):
            out[j]*=Q(prod(f(v[i] for v in pure) for i in range(6)),
                      prod(g(v[i] for v in pure) for i in range(6,12)))
    return out


def pct(x):
    return 100*expm1(x)


def run(dest):
    data=read_signal()
    curves,certs,omits,thresholds,checks,loose=[],[],[],[],[],[]
    for case in ['pre','main']:
        for L in (1,2,3,6):
            fx,fy=flexible_signal(data,case,L)
            loose.append(dict(window=case,max_lag=L,minimum_pct=pct(rootlog(fx)),
                              maximum_pct=pct(rootlog(fy))))
            caps=[Q(i,4) for i in range(5)] if L==3 else [Q(0),Q(1)]
            prev=None
            for rho in caps:
                a,x,lower=sides(data,case,L,rho,True)
                b,y,upper=sides(data,case,L,rho)
                assert fx<=a<=b<=fy and x<=a<=b<=y
                if prev:
                    assert a<=prev[0] and b>=prev[1]
                prev=(a,b)
                certs.extend(lower+upper)
                for row in lower+upper:
                    u,v=rootlog(row['attained'],3),rootlog(row['enclosure'],3)
                    row.update(attained_pct=pct(u),enclosure_pct=pct(v),tv=float(row['tv']))
                for k in MARKETS:
                    low=a/next(row['attained'] for row in lower if row['market']==k)
                    up=b/next(row['attained'] for row in upper if row['market']==k)
                    omits.append(dict(window=case,max_lag=L,cap=str(rho),omit=k,
                                      min_witness_pct=pct(rootlog(low,15)),
                                      max_witness_pct=pct(rootlog(up,15))))
                slack=max(0.,rootlog(a),-rootlog(b))
                exterior=max(0.,rootlog(x),-rootlog(y))
                for c in [0,.05,.1,.2]:
                    assert not (exterior<=c<slack)
                    curves.append(dict(window=case,max_lag=L,tv=float(rho),log_error=c,
                          low_bound_pct=pct(rootlog(x)-c),low_witness_pct=pct(rootlog(a)-c),
                          high_witness_pct=pct(rootlog(b)+c),high_bound_pct=pct(rootlog(y)+c),
                          log_radius_lo=exterior,log_radius_hi=slack,can_match=int(c>=slack)))
            if L==3:
                a,b,s=bracketed(data,case,L)
                checks.extend(s)
                thresholds.append(dict(window=case,max_lag=L,allowable=int(a is not None),
                    lower=float(a) if a is not None else '',upper=float(b) if b is not None else ''))
    for var,name in [(curves,'continuous'),(certs,'certificates'),(checks,'bisection'),
                     (thresholds,'thresholds'),(omits,'omissions'),(loose,'flexible')]:
        output(dest/(name+'.csv'),var)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Use assertions')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,default=HERE/'delays')
    run(p.parse_args().out)
