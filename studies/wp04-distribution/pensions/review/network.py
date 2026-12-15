"""Exact independent pension ETF placement with a separate cut certificate."""
from __future__ import annotations
from fractions import Fraction as F
from math import lcm
from itertools import combinations

TYPES=tuple("ABCDE")
GROUP="CDE"
ISSUER={"VUG":"Vanguard","VOO":"Vanguard","VTV":"Vanguard","VGT":"Vanguard",
        "IVV":"BlackRock","EWT":"BlackRock","smallcap":"BlackRock","BNP":"BNP"}
PRICED=("VUG","VOO","IVV")
VISIBLE=PRICED+("VTV",)
ALL=VISIBLE+("VGT","EWT","smallcap","BNP")


def partitions(names,by):
    if by=="group":
        return {k:ISSUER[k] for k in names}
    assert by=="single"
    return {k:k for k in names}


def subsets(items):
    for k in range(1,len(items)+1):
        yield from combinations(items,k)


def eligibility(item,mode,t):
    if mode=="free" or item not in PRICED:
        return True
    assert mode in ("all","none")
    return (t in GROUP)==(mode=="all")


def cutoff(x,capacity,base,by,mode):
    """Smallest type-asset cap permitted by every cut.

    For given wrapper subset U, each type can absorb up to min(C_t,
    k Assets_t d_t(U)), where d counts eligible providers for this type.
    A zero denominator on a violated cut means no finite k suffices.
    """
    label=partitions(x,by)
    signature={}
    for keep in subsets(tuple(x)):
        counts=tuple(len({label[j] for j in keep if eligibility(j,mode,t)}) for t in TYPES)
        amount=sum(x[j] for j in keep)
        if counts not in signature or amount>signature[counts][0]:
            signature[counts]=(amount,keep)
    best=F(0)
    cut=None
    for counts,(amount,keep) in signature.items():
        # Explicitly enumerate which type rows are cut instead of the
        # provider arcs. This covers the whole piecewise-linear frontier.
        for closed in [(),*subsets(TYPES)]:
            short=amount-sum(capacity[t] for t in closed)
            if short<=0:
                continue
            rate=sum(base[t]*n for t,n in zip(TYPES,counts) if t not in closed)
            if not rate:
                return None,(keep,closed,short,rate)
            fraction=F(short,rate)
            if fraction>best:
                best=fraction
                cut=(keep,closed,short,rate)
    assert cut is not None
    return best,cut


class Ledger:
    """Minimize cost by augmenting shortest paths in a residual network."""
    def __init__(self):
        self.edges={}
        self.arcs=[]

    def add(self,x,y,cap,cost=0):
        assert cap>=0
        a=self.edges.setdefault(x,[])
        b=self.edges.setdefault(y,[])
        a.append([y,len(b),F(cap),cost])
        b.append([x,len(a)-1,F(0),-cost])
        self.arcs.append((x,len(a)-1,y,F(cap)))
        return a[-1]

    def distances(self,start=None):
        # Simultaneous zero initialization checks every component for
        # negative cycles, including nodes cut off from the supply.
        dist={x:0 for x in self.edges} if start is None else {start:0}
        pred={}
        for _ in range(len(self.edges)):
            better=False
            for x,links in self.edges.items():
                if x not in dist:
                    continue
                for i,(y,_,capacity,cost) in enumerate(links):
                    if not capacity:
                        continue
                    candidate=dist[x]+cost
                    if y not in dist or candidate<dist[y]:
                        dist[y]=candidate
                        pred[y]=(x,i)
                        better=True
            if not better:
                return dist,pred
        raise ArithmeticError("Negative cycle in residual graph")

    def flow(self,target):
        value=F(0)
        cost=F(0)
        iterations=0
        while value<target:
            dist,pred=self.distances("origin")
            if "finish" not in dist:
                cut=sum(cap for x,i,y,cap in self.arcs if x in dist and y not in dist)
                assert cut==value
                return value,None
            steps=[]
            extra=target-value
            here="finish"
            while here!="origin":
                prev,idx=pred[here]
                a=self.edges[prev][idx]
                extra=min(extra,a[2])
                steps.append((a,self.edges[here][a[1]]))
                here=prev
                assert len(steps)<len(self.edges)
            assert extra>0
            for a,b in steps:
                a[2]-=extra
                b[2]+=extra
            value+=extra
            cost+=extra*dist["finish"]
            iterations+=1
            assert iterations<5000
        # Dual certificate at the computed allocation.
        p,_=self.distances()
        for x,links in self.edges.items():
            for y,_,capacity,price in links:
                assert not capacity or price+p[x]-p[y]>=0
        return value,cost


def allocate(x,weights,capacity,base,by,rate,target=GROUP,upper=False,force="free"):
    groups=partitions(x,by)
    book=Ledger()
    total=sum(x.values())
    routes={}
    sign=-1 if upper else 1
    scale=lcm(*(a.denominator for a in weights.values()))
    for j,amount in x.items():
        book.add("origin",j,amount)
        for t in TYPES:
            if eligibility(j,force,t):
                price=sign*int(weights.get(j,0)*scale) if t in target else 0
                routes[t,j]=book.add(j,(groups[j],t),amount,price)
    for t in TYPES:
        for g in sorted(set(groups.values())):
            book.add((g,t),t,total if rate is None else rate*base[t])
        book.add(t,"finish",capacity[t])
    placed,bill=book.flow(total)
    if placed<total:
        return None,{},total-placed
    slots={(t,j):x[j]-routes[t,j][2] for t,j in routes}
    used={k:z for k,z in slots.items() if z}
    for j in x:
        assert sum(z for (t,k),z in slots.items() if k==j)==x[j]
    for t in TYPES:
        assert sum(z for (v,j),z in slots.items() if v==t)<=capacity[t]
        if rate is not None:
            for g in groups.values():
                assert sum(z for (v,j),z in slots.items() if v==t and groups[j]==g)<=rate*base[t]
    objective=sum(z*weights.get(j,0) for (t,j),z in slots.items() if t in target)
    assert objective==F(bill,sign*scale)
    return objective,used,F(0)


def fractional(x,weights,capacity,target=GROUP,upper=False):
    """Unrestricted independent extremum by filling the preferred side."""
    room=sum(value for t,value in capacity.items() if (t in target)==upper)
    assert sum(x.values())<=sum(capacity.values())
    value=F(0)
    for key in sorted(x,key=lambda j:-weights.get(j,0)):
        amount=min(room,x[key])
        room-=amount
        if upper:
            value+=amount*weights.get(key,0)
        else:
            value+=(x[key]-amount)*weights.get(key,0)
    return value
