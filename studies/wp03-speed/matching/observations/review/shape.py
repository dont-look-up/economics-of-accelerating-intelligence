"""Exact one-dimensional lower envelopes for a bounded response.

A support point z=(x,y) imposes f(x)>=y-e. Each query imposes f(x)<=y+e.
The two lists may differ for corner checks. Only fractions and exact integer
comparisons enter the optimization. The domain is positive observed x.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as Q
from bisect import bisect_right

CLASSES=("order","ratio","concave","cap")
ZERO=Q(0)
ONE=Q(1)


@dataclass(frozen=True)
class Point:
    time:str
    x:Q
    y:Q


@dataclass(frozen=True)
class Certificate:
    error:Q=ZERO
    at:str=""
    kind:str="zero"
    left:str=""
    right:str=""

    def better(self,other):
        return self if self.error>=other.error else other


def chord(left,right,x):
    assert left.x<=x<=right.x and left.x<right.x
    return left.y+(x-left.x)*(right.y-left.y)/(right.x-left.x)


def hull(support):
    """Nondecreasing upper concave hull of unshifted data, without origin."""
    nodes=[]
    for v in sorted(support,key=lambda p:(p.x,-p.y,p.time)):
        if nodes and (v.x==nodes[-1].x or v.y<=nodes[-1].y):
            continue
        while len(nodes)>1:
            a,b=nodes[-2:]
            if b.y>chord(a,v,b.x):
                break
            nodes.pop()
        nodes.append(v)
    return nodes


def query(w,support,cap,nodes,abscissa):
    # Integer products avoid needlessly reducing every fractional candidate.
    # Track maxima by cross-multiplication. A tie keeps the first time.
    pivot=None
    ratio=None
    line=None
    rn=ln=0
    rd=ld=1
    y,g=w.y.numerator,w.y.denominator
    a,b=w.x.numerator,w.x.denominator
    for v in support:
        u=a*v.x.denominator
        t=b*v.x.numerator
        # u/t = x_at / x_support
        if u>=t and (pivot is None or v.y>pivot.y):
            pivot=v
        num=u*v.y.numerator*g-t*y*v.y.denominator
        if num<=0:
            continue
        den=(u+t)*g*v.y.denominator
        if num*ld>ln*den:
            line,ln,ld=v,num,den
        if u<t and num*rd>rn*den:
            ratio,rn,rd=v,num,den
    order=Certificate()
    if pivot and pivot.y>w.y:
        order=Certificate((pivot.y-w.y)/2,w.time,"order",pivot.time)
    elasticity=order
    if ratio:
        elasticity=order.better(Certificate(Q(rn,rd),w.time,"ray",ratio.time))
    curved=elasticity
    k=bisect_right(abscissa,w.x)
    if 0<k<len(nodes):
        v,z=nodes[k-1:k+1]
        raw=chord(v,z,w.x)
        if raw>w.y:
            curved=curved.better(Certificate((raw-w.y)/2,w.time,"chord",v.time,z.time))
    hard=Certificate()
    if line and cap.y>w.y:
        e=min((cap.y-w.y)/2,Q(ln,ld))
        hard=Certificate(e,w.time,"cap_and_ray",cap.time,line.time)
    return order,elasticity,curved,hard


def solve(support,targets=None):
    if targets is None:
        targets=support
    assert support and targets
    for seq in (support,targets):
        assert len({v.time for v in seq})==len(seq)
        assert all(v.x>0 and 0<=v.y<=1 for v in seq)
    raw=hull(support)
    xs=[v.x for v in raw]
    top=max(support,key=lambda v:v.y)
    best=[Certificate() for _ in CLASSES]
    for target in targets:
        row=query(target,support,top,raw,xs)
        best=[left.better(right) for left,right in zip(best,row,strict=True)]
    result=dict(zip(CLASSES,best))
    assert sorted(c.error for c in best)==[c.error for c in best]
    return result


def certificate_value(c,lows,highs):
    if c.kind=="zero":
        return ZERO
    t=highs[c.at]
    z=lows[c.left]
    if c.kind=="order":
        assert z.x<=t.x
        return (z.y-t.y)/2
    if c.kind=="ray":
        assert z.x>t.x
        return (z.y*t.x-t.y*z.x)/(z.x+t.x)
    w=lows[c.right]
    if c.kind=="chord":
        return (chord(z,w,t.x)-t.y)/2
    assert c.kind=="cap_and_ray"
    return min((z.y-t.y)/2,(w.y*t.x-t.y*w.x)/(w.x+t.x))


def cap_bounds(support,targets,e):
    a=max(ZERO,max(v.y-e for v in support))
    b=max(ZERO,max((v.y-e)/v.x for v in support))
    # Maximize one coordinate holding the other at its least feasible value.
    limits_a=[w.y+e for w in targets if b*w.x>w.y+e]
    limits_b=[(w.y+e)/w.x for w in targets if a>w.y+e]
    hi_a=min([ONE]+limits_a)
    hi_b=min(limits_b) if limits_b else None
    assert a<=hi_a and (hi_b is None or b<=hi_b)
    return a,b,hi_a,hi_b


def assignment(support,targets,law,e):
    """Build a primal fit independently of the denominator comparisons."""
    raw=sorted(support,key=lambda v:v.x)
    xs=[v.x for v in raw]
    highs=[ZERO]
    for v in raw:
        highs.append(max(highs[-1],v.y-e))
    rays=[ZERO]
    for v in reversed(raw):
        rays.append(max(rays[-1],(v.y-e)/v.x))
    rays.reverse()
    if law=="concave":
        shifted=[Point(v.time,v.x,max(ZERO,v.y-e)) for v in raw]
        up=hull([Point("origin",ZERO,ZERO),*shifted])
        knots=[v.x for v in up]
    elif law=="cap":
        a,b,_,_=cap_bounds(support,targets,e)
    def value(x):
        j=bisect_right(xs,x)
        if law=="order":
            return highs[j]
        if law=="ratio":
            return max(highs[j],x*rays[j])
        if law=="concave":
            k=bisect_right(knots,x)
            if k==len(knots):
                return up[-1].y
            return chord(up[k-1],up[k],x)
        assert law=="cap"
        return min(a,b*x)
    nodes=sorted({ZERO,*xs,*[v.x for v in targets]})
    vals={x:value(x) for x in nodes}
    assert all(0<=z<=1 for z in vals.values())
    assert vals[ZERO]==0
    previous_slope=None
    for x,y in zip(nodes,nodes[1:]):
        assert vals[x]<=vals[y]
        if law!="order":
            assert vals[x]*y>=vals[y]*x
        slope=(vals[y]-vals[x])/(y-x)
        if law in ("concave","cap") and previous_slope is not None:
            assert slope<=previous_slope
        previous_slope=slope
    assert all(vals[v.x]>=v.y-e for v in support)
    assert all(vals[w.x]<=w.y+e for w in targets)
    return {v.time:vals[v.x] for v in targets}


def verify(support,targets,certificates):
    lower={v.time:v for v in support}
    upper={w.time:w for w in targets}
    out={}
    for law,c in certificates.items():
        assert certificate_value(c,lower,upper)==c.error
        out[law]=assignment(support,targets,law,c.error)
    return out
