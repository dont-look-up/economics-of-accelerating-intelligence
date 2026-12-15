"""Independent coverage computations using exact rational levels and quotas."""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction as Q
from functools import lru_cache
from bisect import bisect_left,bisect_right
from itertools import product

ZERO=Q(0)
ONE=Q(1)
EMPTY=(0,0,0,0)


@dataclass(frozen=True)
class Band:
    date:str
    phase:int
    x:Q
    p:Q
    l:Q
    u:Q


def interval(date,phase,x,p,e):
    assert x>0 and ZERO<=p<=ONE and e>=ZERO
    return Band(date,phase,x,p,max(ZERO,p-e),min(ONE,p+e))


def partition(obs):
    return tuple(sum(v.phase==j for v in obs) for j in range(4))


def floor(counts,sizes):
    return min(Q(n,d) for n,d in zip(counts,sizes,strict=True) if d)


def summary(obs,levels):
    assert len(obs)==len(levels)
    accepted=[v for v,z in zip(obs,levels,strict=True) if v.l<=z<=v.u]
    counts=partition(accepted)
    return len(accepted),counts,floor(counts,partition(obs))


def check_path(obs,levels,law):
    assert len(obs)==len(levels)
    assert all(ZERO<=z<=ONE for z in levels)
    for a,b,x,y in zip(obs,obs[1:],levels,levels[1:]):
        assert a.x<=b.x and x<=y
        if a.x==b.x:
            assert x==y
        if law!="order":
            assert a.x*y<=b.x*x


def cap_sweep(obs,quota=False):
    # Test each grid point by intersecting four support masks. The lower
    # restrictions are joint, while either branch can meet an upper bound.
    n=len(obs)
    sizes=partition(obs)
    phase=[sum(1<<i for i,v in enumerate(obs) if v.phase==g) for g in range(4)]
    def check(z,vals):
        low,high=0,0
        for i,(left,right) in enumerate(vals):
            if left<=z:
                low|=1<<i
            if z<=right:
                high|=1<<i
        return low,high
    cap=[(v.l,v.u) for v in obs]
    slope=[(v.l/v.x,v.u/v.x) for v in obs]
    aa=[(z,*check(z,cap)) for z in sorted({ZERO,*[v[0] for v in cap]})]
    bb=[(z,*check(z,slope)) for z in sorted({ZERO,*[v[0] for v in slope]})]
    best=None
    for a,al,ah in aa:
        for b,bl,bh in bb:
            active=al&bl&(ah|bh)
            total=active.bit_count()
            if quota:
                if best is not None and total<best[0][0]*n:
                    continue
                counts=tuple((active&mask).bit_count() for mask in phase)
                score=floor(counts,sizes),total
            else:
                score=total,
            if best is None or score>best[0]:
                best=score,a,b
    score,a,b=best
    levels=[min(a,b*v.x) for v in obs]
    check_path(obs,levels,"cap")
    total,counts,share=summary(obs,levels)
    assert score==((share,total) if quota else (total,))
    return levels,dict(cap=a,slope=b,pairs=len(aa)*len(bb))


def chains(obs,law):
    # Every edge goes from a higher lower requirement to a strictly lower
    # allowed value. Products of ray weights prove transitivity.
    n=len(obs)
    def conflicts(v,w):
        if v.x<=w.x:
            return v.l>w.u
        return law=="ratio" and v.l*w.x>w.u*v.x
    adj=[[k for k,w in enumerate(obs) if conflicts(v,w)] for v in obs]
    predecessor=[None]*n
    def augment(j,seen):
        for k in adj[j]:
            if k not in seen:
                seen.add(k)
                if predecessor[k] is None or augment(predecessor[k],seen):
                    predecessor[k]=j
                    return True
        return False
    for j in range(n):
        augment(j,set())
    successor={p:k for k,p in enumerate(predecessor) if p is not None}
    groups=[]
    for j,p in enumerate(predecessor):
        if p is None:
            group=[j]
            while group[-1] in successor:
                group.append(successor[group[-1]])
            groups.append(group)
    assert sorted(k for group in groups for k in group)==list(range(n))
    assert all(conflicts(obs[q],obs[r]) for g in groups for i,q in enumerate(g) for r in g[i+1:])
    return groups


def topology(obs,law):
    # Each fitted value can be the maximum of the lower anchors selected
    # by a retained subset. This enumerates the possible knot values.
    assert law in ("order","ratio")
    last=[ZERO]
    previous_x=ZERO
    network=[]
    for v in obs:
        fixed={w.l for w in obs if w.x<=v.x}
        if law=="ratio":
            fixed.update(w.l*v.x/w.x for w in obs if w.x>v.x)
        knots=sorted({ZERO,*fixed})
        bounds=[]
        for z in knots:
            minimum=z if v.x==previous_x else z*previous_x/v.x if law=="ratio" else ZERO
            a=bisect_left(last,minimum)
            b=bisect_right(last,z)
            bounds.append((a,b))
        network.append((knots,bounds))
        previous_x=v.x
        last=knots
    return network


def scalar(obs,law):
    network=topology(obs,law)
    prev=[0]
    store=[]
    for v,(knots,arcs) in zip(obs,network,strict=True):
        scores=[]
        parent=[]
        for z,(a,b) in zip(knots,arcs,strict=True):
            if a==b:
                p,score=-1,-1
            else:
                p=max(range(a,b),key=prev.__getitem__)
                score=prev[p]+int(v.l<=z<=v.u) if prev[p]>=0 else -1
            parent.append(p)
            scores.append(score)
        prev=scores
        store.append(parent)
    j=max(range(len(prev)),key=prev.__getitem__)
    top=prev[j]
    levels=[]
    for (knots,_),parent in reversed(list(zip(network,store))):
        levels.append(knots[j])
        j=parent[j]
        assert j>=0
    levels.reverse()
    check_path(obs,levels,law)
    assert top==summary(obs,levels)[0]
    groups=chains(obs,law)
    assert top==len(groups)
    return levels,groups


def join(left,right):
    """Nondominated count vectors. Lexicographic order handles coordinate 1."""
    if not left or left==right:
        return right
    if not right:
        return left
    keep=[]
    for point in sorted(left|right,reverse=True):
        if not any(y>=point[1] and z>=point[2] and w>=point[3] for _,y,z,w in keep):
            keep.append(point)
    return frozenset(keep)


def ranges(previous,arcs,merge):
    # Sliding predecessor ranges for each sorted level. Union followed by
    # dominance removal is associative. Aggregate both queue stacks.
    front=[]
    back=[]
    low=high=0
    for a,b in arcs:
        assert a>=low and b>=high and a<=b
        while high<b:
            v=previous[high]
            agg=merge(v,back[-1][1]) if back else v
            back.append((v,agg))
            high+=1
        while low<a:
            if not front:
                while back:
                    v=back.pop()[0]
                    front.append(merge(v,front[-1]) if front else v)
            front.pop()
            low+=1
        yield merge(front[-1] if front else frozenset(),back[-1][1] if back else frozenset())


def simultaneous(obs,law):
    net=topology(obs,law)
    sizes=partition(obs)
    assert sum(sizes)==len(obs)
    last=[frozenset([EMPTY])]
    store=[]
    peak=0
    for v,(knots,arcs) in zip(obs,net,strict=True):
        j=v.phase
        def add(active):
            return frozenset(q[:j]+(q[j]+1,)+q[j+1:] for q in active)
        advance=lru_cache(maxsize=None)(add)
        merge=lru_cache(maxsize=None)(join)
        current=[advance(prev) if v.l<=z<=v.u else prev
                 for z,prev in zip(knots,ranges(last,arcs,merge),strict=True)]
        advance.cache_clear()
        merge.cache_clear()
        peak=max(peak,max(map(len,current)))
        store.append(current)
        last=current
    score=lambda counts:(floor(counts,sizes),sum(counts),counts)
    score0,idx,vector=max((score(counts),i,counts) for i,states in enumerate(last) for counts in states)
    levels=[]
    for i in range(len(obs)-1,-1,-1):
        v=obs[i]
        knots,arcs=net[i]
        z=knots[idx]
        levels.append(z)
        if v.l<=z<=v.u:
            k=v.phase
            vector=vector[:k]+(vector[k]-1,)+vector[k+1:]
        a,b=arcs[idx]
        if i:
            idx=next(q for q in range(a,b) if vector in store[i-1][q])
    assert vector==EMPTY
    levels.reverse()
    check_path(obs,levels,law)
    assert score0==score(summary(obs,levels)[1])
    return levels,dict(largest_frontier=peak)
