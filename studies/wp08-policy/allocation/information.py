"""Exact value of a service signal and a two-action measurement-error bound."""
from dataclasses import replace
from fractions import Fraction as R
from algebra import BASE, ZERO, ONE, YEAR, K, loss
from allocation import FLOOR

# Two affine tests at v=1. With x=v(1-3 delta/4) the high-fee case
# has effective use (2+x)/3. The low-fee case has effective use x.
A=YEAR*BASE[41].old*4
B=A*(1-K)/3
FAST=loss(BASE[41]).gain(ZERO)
CUT=(FAST-FLOOR+B)/(A+B)
VALUE=FAST-A*CUT
EPS_STAR=(1-CUT)*(A+B)/(2*A)
LIMIT=R(13,20)
ALL=((LIMIT,LIMIT/4),(ONE,ONE/4),(ONE,ONE),(LIMIT,LIMIT))


def cost(e):
    assert e>=0
    e=min(e,EPS_STAR)
    threshold=CUT+(A-B)*e/(A+B)
    return threshold, VALUE+2*A*B*e/(A+B)


def rows(v,w):
    return {i:loss(replace(z,v=v,delta=1-w/v)) for i,z in enumerate(BASE)
            if z.v==ONE and z.delta==ZERO}


def vertex_table():
    """For movable boundaries the relevant vertices move affinely in e.

    Maximize at the two e endpoints since state regret is convex in (v,w)
    for fixed policy. For weak inequalities retain the boundary on both sides.
    """
    for e in (ZERO,EPS_STAR):
        threshold,value=cost(e)
        lo,hi=threshold-e,threshold+e
        assert LIMIT<lo<=CUT<=hi<=ONE
        for u,x in ((K,hi),(ONE,lo)):
            old=[z for z in ALL if ((z[0]+3*z[1])/4<=x if u==K else (z[0]+3*z[1])/4>=x)]
            # At hi=1 the upper corner is covered by the two moving
            # vertices, as in the limit from below.
            if u==K:
                old=[z for z in old if z!=(ONE,ONE)]
            vertices=old+[(x,x),(ONE,(4*x-1)/3)]
            for v,w in vertices:
                val,i=max((row(u),i) for i,row in rows(v,w).items())
                assert val<=value
                yield dict(error=str(e),share=str(u),v=str(v),w=str(w),
                           worst=str(val),state=i,ceiling=str(value))


def verify():
    assert A==R('1.62') and B==R('.54')*(1-K)
    assert len(list(vertex_table()))==16
    # At the exact signal crossing certificate, no continuous share improves.
    delta=4*(1-CUT)/3
    p=loss(replace(BASE[61],delta=delta))
    q=loss(replace(BASE[41],delta=delta))
    mid=R(18,25)
    assert min(p(0),p(K),p(mid),q(mid),q(1))==VALUE
    assert p(K)==q(1)==VALUE and p.k==K and q.k==0
    # The two feasible states below share a possible measurement.
    for e in (ZERO,R(1,100),R(1,10),EPS_STAR):
        x,target=cost(e)
        high=loss(replace(BASE[61],delta=4*(1-(x+e))/3))
        low=loss(replace(BASE[41],delta=4*(1-(x-e))/3))
        assert high(K)==target and low(ONE)==target
    assert cost(EPS_STAR)[1]==FLOOR
    return True


def curve():
    for e in sorted({EPS_STAR}|{R(i,1000) for i in range(0,201,2)}):
        threshold,value=cost(e)
        yield dict(error=e,cutoff=threshold if e<EPS_STAR else None,regret=value,
                   common=FLOOR,always_k=int(e>=EPS_STAR))
