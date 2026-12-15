"""Two possible readings of the July 2023 Swedish table.

No microdata. Witnesses are synthetic aggregate counts and pass inequalities
at the exact displayed precision. The bounds are conservative outer bounds.
"""
import argparse
from fractions import Fraction as Q
from math import isqrt
from pathlib import Path

from examine import load
from weights import rad
from examine import save


def interval(s):
    return Q(s)-rad(s), Q(s)+rad(s)


def fits(m,s):
    lo,hi = interval(s)
    return lo<=m<=hi


def variance(u):
    return u*(1-u)


def terms(row):
    m,M = interval(row['control'])
    d,D = interval(row['effect'])
    bounds=[]
    for lo,hi in ((m,M),(m+d,M+D)):
        assert 0<lo<=hi<1
        bounds.append((min(variance(lo),variance(hi)),
                       variance(max(lo,min(Q(1,2),hi)))))
    return bounds


def floor_sqrt(q):
    base = 10**18
    y = Q(isqrt(q.numerator*base**2//q.denominator),base)
    assert y*y<=q<(y+Q(1,base))**2
    return y


def moment(row, factor, delta):
    # Z = sum_j E[Y(1-Y)|j]/p_j. The SE includes the HC factor.
    n = int(row['n'])
    lo,hi = interval(row['se'])
    (a,A),(b,B) = terms(row)
    zmin = a+b+2*floor_sqrt(a*b)-n*hi**2/factor
    small = Q(1,2)-delta
    big = 1-small
    if small:
        zmax = max(A/small+B/big,A/big+B/small)-n*lo**2/factor
        assert zmax>=zmin and zmax>=0
        upper = min(Q(1,4),big**2*zmax)
    else:
        upper = Q(1,4)
    lower = max(0,zmin)*small**2
    assert 0<=lower<=upper<=Q(1,4)
    return lower,upper,zmin


def integer_band(n,lo,hi):
    return range(-(-lo*n//1),hi*n//1+1)


def compatible(n0,n1,unit,row):
    # Outcome is the number of ticks over unit. Use the ratio column as well.
    b,B = interval(row['control'])
    d,D = interval(row['effect'])
    g,G = interval(row['impact_pct'])
    for s in integer_band(n0*unit,b,B):
        m = Q(s,n0*unit)
        for t in integer_band(n1*unit,m+max(d,g*m/100),m+min(D,G*m/100)):
            yield s,t


def verify(row,groups,counts,hc):
    m=[]
    se2=Q(0)
    for n,nums in zip(groups,counts,strict=True):
        assert all(isinstance(a,int) and a>=0 for a in nums)
        assert sum(nums)==n
        u = Q(sum(t*a for t,a in enumerate(nums)),6*n)
        v = Q(sum(t*t*a for t,a in enumerate(nums)),36*n)-u*u
        m.append(u)
        se2+=v/n
    diff=m[1]-m[0]
    assert fits(m[0],row['control'])
    assert fits(diff,row['effect'])
    assert fits(100*diff/m[0],row['impact_pct'])
    a,b = interval(row['se'])
    assert a*a<=hc*se2<=b*b
    return m[0],diff,100*diff/m[0],hc*se2


def witness(a,b):
    n = int(a['n'])
    # Try both allocations of the odd observation before increasing imbalance.
    for j in range(51):
        for n0 in [n//2-j,n//2+j+1]:
            n1=n-n0
            ok=next(compatible(n0,n1,1,a),None)
            if ok:
                return j,n0,n1,ok,next(compatible(n0,n1,6,b))
    raise ValueError('No compatible marginal means')


def example(n,k,s,v):
    # Of the k positive outcomes choose a mixture of 2, 3 and 6 months.
    # For c at 6, b at 3, sum s=2k+b+4c; sum of squares =5s-6k+12c.
    u=Q(s,6*n)
    c=round((36*n*(v+u*u)-5*s+6*k)/12)
    b=s-2*k-4*c
    return (n-k,0,k-b-c,b,0,0,c)


def results(target):
    a,b=load('printed.csv')
    n=int(a['n'])
    assert a['n']==b['n'] and n==245209
    j,n0,n1,positive,sums=witness(a,b)
    print('First feasible split on means:',j,n0,n1)
    counts1=[(m-k,0,0,0,0,0,k) for m,k in zip((n0,n1),positive)]
    variance_target=Q(b['se'])**2*n/4
    counts3=[example(m,k,s,variance_target)
             for m,k,s in zip((n0,n1),positive,sums,strict=True)]
    assert [r[0] for r in counts1]==[r[0] for r in counts3]
    save(target,'ticks','arm n zero months2 months3 months6',
         [(arm,sum(r),r[0],r[2],r[3],r[6]) for arm,r in
          zip(('control','offer'),counts3)])
    all_bounds=[]
    shown=[]
    for kind,factor in [('HC0',Q(1)),('HC1',Q(n,n-2))]:
        for col,counts in [(a,counts1),(b,counts3)]:
            exact=verify(col,(n0,n1),counts,factor)
            shown.append((kind,col['column'],*map(str,exact)))
        for delta in [Q(1,2*n),Q(1,100),Q(1,40),Q(1,20),Q(1,10),Q(1,2)]:
            one,two,z1=moment(a,factor,delta)
            three,four,z3=moment(b,factor,delta)
            assert z3>0
            mid=min(1,two/Q(4,25))
            partial=min(1,two/Q(14,225))
            at_least=4*three
            overlap=max(0,at_least-partial)
            all_bounds.append((kind,*map(float,(delta,one,two,three,four,z1,z3,
                                               mid,partial,at_least,overlap))))
    save(target,'moment_check','variance column mean effect pct se_squared',shown)
    save(target,'outcomes',
         'variance delta r1_min r1_max r3_min r3_max z1_floor z3_floor '
         'middle1_upper partial1_upper15 partial3_lower nested_lower15',all_bounds)
    print('Verified both columns, both HC conventions,',len(all_bounds),'outer rows')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    results(parser.parse_args().folder)
