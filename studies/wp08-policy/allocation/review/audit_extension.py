"""An alternative certificate check for the added district results.

Standard library only. No imports from the allocation model. Independently
rebuild the disjoint beneficiaries, read supplied witnesses, and verify the
finite counts by an interval method allowing TWO interior districts.
This is a computational cross-check by the revising author, not peer review.
"""
import csv
from functools import lru_cache
from itertools import product
from fractions import Fraction as F
from pathlib import Path

HERE=Path(__file__).resolve().parents[1]
ZERO,ONE=F(0),F(1)
K=ONE-F('.2375')*6/(12*F('.92')*F('.15'))
STATES=list(product((F(1,2),ONE),(0,6),(F('.65'),ONE),
                    (F('.25'),F('.75')),(ZERO,F('.75')),(F('.55'),ONE)))
TOL=F(1,10**8)


def saved(name):
    with (HERE/'results'/f'{name}.csv').open() as fp:
        return list(csv.DictReader(fp))


def relief(s,u):
    collection,delay,taken,paid,displaced,covered=s
    total=12*F('.15')*collection
    places=total*u*F('.90')*taken
    waived=places*paid/12
    cash=(1-u)*total*F('.92')/(F('.2375')*(12-delay))
    overlap=waived*covered
    cells=((overlap,True,True),(waived-overlap,True,False),
           (F('.20')-overlap,False,True),(F('.05')-waived+overlap,False,False))
    assert min(x for x,_,_ in cells)>=0
    income=sum(mass*(delay*fee+(12-delay)*min(1,fee+approved*cash))
               for mass,fee,approved in cells)
    return income+places*(1-paid)*(1-displaced)


def piece(i,a,b):
    """Interpolate regret independently from the ledger at three points."""
    s=STATES[i]
    star=max(relief(s,x) for x in [ZERO,K,ONE])
    def g(x):
        return star-relief(s,x)
    l,m,r=g(a),g((a+b)/2),g(b)
    q=2*(l+r-2*m)/(b-a)**2
    d=(r-l)/(b-a)-q*(a+b)
    assert q<=0
    return q,d,l-q*a*a-d*a


def val(p,t):
    return (p[0]*t+p[1])*t+p[2]


def minimum(f,a,b):
    ans=min(val(f,a),val(f,b))
    if f[0]>0:
        x=-f[1]/(2*f[0])
        if a<x<b:
            ans=min(ans,val(f,x))
    return ans


INTERVALS=((ZERO,K),(K,ONE))
P=[[piece(i,a,b) for a,b in INTERVALS] for i in range(64)]


@lru_cache(maxsize=100000)
def pair(u):
    return tuple(val(P[i][int(u>K)],u) for i in (35,61))


def check_dominance():
    rows=saved('dominance')
    assert len(rows)==64
    for i,row in enumerate(rows):
        w=F(row['weight_X'])
        assert ZERO<=w<=ONE and int(row['id'])==i
        for j,(a,b) in enumerate(INTERVALS):
            diff=tuple(w*x+(1-w)*y-z for x,y,z in zip(P[35][j],P[61][j],P[i][j]))
            assert minimum(diff,a,b)==F(row[('left_min','right_min')[j]])>=0
    assert P[35][0]==P[35][1]
    q,d,_=P[35][1]
    assert d+2*q>0


def check_caps():
    rows=saved('ceilings')
    assert len(rows)==69
    for r in rows:
        u,p,w,t,L,lb,ub=[F(r[k]) for k in ('high_exact','p_exact','weight_exact',
                       'outer_exact','limit_exact','lower_exact','upper_exact')]
        assert ZERO<=p<=ONE and ZERO<=w<=ONE and K<=u<=t<=ONE
        assert max(*pair(K),*pair(u))<=L
        assert max((1-p)*x+p*y for x,y in zip(pair(K),pair(u)))==ub
        # All u>t violate the limit because state 35 is increasing.
        assert t==ONE or pair(t)[0]>=L
        assert min(w*pair(u)[0]+(1-w)*pair(u)[1] for u in (ZERO,K,t))>=lb
        assert ZERO<=ub-lb<TOL


def exhaustive(n,ub):
    """Allow one adjustable share in each branch, without changing variables.

    Holding u1 + u2 fixed, a move to the boundary weakly lowers both losses
    when the two shares are in the same branch. Check all resulting boxes.
    Other states are unnecessary for a lower bound. The upper bound above
    is checked against *all* states.
    """
    threshold=n*(ub-TOL)
    visited=0
    starts=(((ZERO,K),(K,ONE)),) if n>1 else ()
    # All possessions could be in a single branch. Also check one and zero
    # residual shares. The latter are included at the endpoints.
    starts+=(((ZERO,K),),((K,ONE),))
    for initial in starts:
        k=n-len(initial)
        for h in range(k+1):
            for j in range(k-h+1):
                constant=[h*a+(k-h-j)*b+j*c for a,b,c in zip(pair(ZERO),pair(K),pair(ONE))]
                stack=[initial]
                while stack:
                    box=stack.pop()
                    visited+=1
                    costs=constant.copy()
                    for a,b in box:
                        la,lb=pair(a),pair(b)
                        for idx in (0,1):
                            costs[idx]+=min(la[idx],lb[idx])
                    if max(costs)>=threshold:
                        continue
                    side=max(range(len(box)),key=lambda i:box[i][1]-box[i][0])
                    a,b=box[side]
                    assert b-a>F(1,10**12)
                    mid=(a+b)/2
                    for edge in ((a,mid),(mid,b)):
                        stack.append(box[:side]+(edge,)+box[side+1:])
    return visited


def check_counts():
    rows=saved('counts')
    assert len(rows)==20
    visited=0
    for n,r in enumerate(rows,1):
        assert n==int(r['n'])
        h,j,k=[int(r[c]) for c in ('n_cash','n_knot','n_care')]
        x,ub=F(r['last_exact']),F(r['upper_exact'])
        assert min(h,j,k)>=0 and h+j+k==n-1 and 0<=x<=1
        losses=[]
        for left,right in P:
            part=h*val(left,ZERO)+j*val(left,K)+k*val(right,ONE)
            losses.append((part+val(left if x<=K else right,x))/n)
        assert max(losses)==ub
        visited+=exhaustive(n,ub)
    return visited


if __name__=='__main__':
    check_dominance()
    check_caps()
    count=check_counts()
    print(f'64 rows, 69 ceilings, N=1..20, {count} boxes, tolerance {float(TOL):g}')
