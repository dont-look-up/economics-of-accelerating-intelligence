"""How many dates or entire years must be given up? Integer witnesses for all masks."""
from __future__ import annotations
from collections import Counter, deque
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import argparse

from data import inputs, panel, variants, SPLIT, save


def bands(rows,e,law):
    low=[r.rate-e for r in rows]
    high=[r.rate+e for r in rows]
    X=[r.ratio for r in rows]
    # A lower event at i collides with an upper event at j exactly when
    # both of its ordered coordinates lie weakly above the upper event.
    # Tie priority implements the appropriate strict or weak restriction.
    A=[(a,0) for a in low]
    C=[(c,1) for c in high]
    if law=='mono':
        B=D=[(-x,0) for x in X]
    else:
        assert law=='scale'
        B=[(a/x,0) for a,x in zip(low,X)]
        D=[(c/x,1) for c,x in zip(high,X)]
    keys={v:i for i,v in enumerate(sorted(set(A+C)))}
    val={v:i for i,v in enumerate(sorted(set(B+D)))}
    return [(keys[a],val[b],keys[c],val[d]) for a,b,c,d in zip(A,B,C,D)]


def graph(rects):
    return [[j for j,(_,_,c,d) in enumerate(rects) if c<=a and d<=b]
            for a,b,_,_ in rects]


def certify(edges):
    """Maximum matching and the antichain of the same size as its chain cover."""
    n=len(edges)
    match=[-1]*n
    def augment(i,seen):
        for j in edges[i]:
            if j in seen: continue
            seen.add(j)
            if match[j]<0 or augment(match[j],seen):
                match[j]=i
                return True
        return False
    size=sum(augment(i,set()) for i in range(n))
    succ={i:j for j,i in enumerate(match) if i>=0}
    assert len(succ)==size
    L=set(range(n))-set(succ)
    R=set()
    todo=deque(sorted(L))
    while todo:
        i=todo.popleft()
        for j in edges[i]:
            if j in R or succ.get(i)==j: continue
            R.add(j)
            k=match[j]
            assert k>=0
            if k not in L:
                L.add(k)
                todo.append(k)
    kept=L-R
    assert len(kept)==n-size
    assert all(kept.isdisjoint(edges[i]) for i in kept)
    chains=[]
    for j in range(n):
        if match[j]>=0: continue
        part=[j]
        while part[-1] in succ: part.append(succ[part[-1]])
        chains.append(part)
    assert len(chains)==len(kept)
    assert sorted(i for chain in chains for i in chain)==list(range(n))
    assert all(b in edges[a] for chain in chains for a,b in zip(chain,chain[1:]))
    return kept,chains


def valid(rows,e,kept,law):
    observed=[rows[i] for i in sorted(kept)]
    if not observed: return True
    if law=='cap':
        a=max([F(0)]+[r.rate-e for r in observed])
        b=max([F(0)]+[(r.rate-e)/r.ratio for r in observed])
        return all(abs(min(a,r.ratio*b)-r.rate)<=e for r in observed)
    return not any(graph(bands(observed,e,law)))


def years(rows,edges):
    calendar=sorted(set(p.t[:4] for p in rows))
    count=len(calendar)
    conflicts=[0]*count
    weights=[0]*count
    y=[calendar.index(p.t[:4]) for p in rows]
    for i,nexts in enumerate(edges):
        a=y[i]
        weights[a]+=1
        for j in nexts:
            b=y[j]
            conflicts[a]|=1<<b
            conflicts[b]|=1<<a
    start=sum(1<<i for i in range(count) if not conflicts[i]>>i&1)
    @lru_cache(None)
    def optimum(mask):
        if not mask: return 0,0,0
        sel=[i for i in range(count) if mask>>i&1]
        i=max(sel,key=lambda i:(conflicts[i]&mask).bit_count())
        cut=mask^(1<<i)
        n,s,bits=optimum(cut&~conflicts[i])
        here=(n+1,s+weights[i],bits|(1<<i))
        if not conflicts[i]&mask: return here
        return max(here,optimum(cut))

    q,m,chosen=optimum(start)
    kept={i for i,yr in enumerate(y) if (chosen>>yr)&1}
    assert len(kept)==m and all(kept.isdisjoint(edges[i]) for i in kept)
    return [calendar[i] for i in range(count) if not (chosen>>i)&1],kept


def mask(points,n):
    return ''.join('1' if i in points else '0' for i in range(n))


def categories(rows):
    groups=[k for k in SPLIT if k!='pandemic']
    tags=[]
    for p in rows:
        tags.append(next(j for j,k in enumerate(groups)
                         if SPLIT[k][0]<=p.t<=SPLIT[k][1]))
    counts=tuple(tags.count(i) for i in range(len(groups)))
    assert min(counts)>0
    return tags,counts


def quality(seq,counts):
    return min(F(n,N) for n,N in zip(seq,counts)),sum(seq),seq


def prune(states):
    """Keep points maximal in remaining height and all four counts."""
    points=sorted(states,reverse=True)
    axis=[]
    for j in range(1,len(points[0])):
        subsets=[0]*(1+max(p[j] for p in points))
        for i,p in enumerate(points): subsets[p[j]]|=1<<i
        for i in range(len(subsets)-1,0,-1): subsets[i-1]|=subsets[i]
        axis.append(subsets)
    earlier=0
    ans={}
    for i,p in enumerate(points):
        cover=earlier
        for j,k in enumerate(p[1:]): cover &= axis[j][k]
        if not cover: ans[p]=states[p]
        earlier|=1<<i
    return ans


def balanced(rects,tags,counts):
    """Sweep over all supporting downward-closed sets, retaining Pareto states."""
    events=sorted([(a,b, 1,i) for i,(a,b,c,d) in enumerate(rects)]+
                  [(c,d,-1,i) for i,(a,b,c,d) in enumerate(rects)])
    peak=1
    states={(max(d for a,b,c,d in rects),)+(0,)*len(counts):0}
    for x,y,sgn,i in events:
        now={}
        g=tags[i]+1
        for p,chosen in states.items():
            if p[0]<y:
                now[p]=chosen
            else:
                if sgn<0:
                    assert chosen>>i&1
                    now[(y-1,)+p[1:]]=chosen
                k=p[:g]+(p[g]+sgn,)+p[g+1:]
                now[k]=chosen^(1<<i)
        states=prune(now)
        peak=max(peak,len(states))
    best=max(states,key=lambda z:quality(z[1:],counts))
    keep={i for i in range(len(rects)) if (states[best]>>i)&1}
    assert best[1:]==tuple(sum(tags[i]==j for i in keep) for j in range(len(counts)))
    return keep,peak


def cap(rows,e,tags=None,counts=None):
    """Sweep lower a events. For fixed a, each accepted date gives a closed b interval."""
    n=len(rows)
    if tags is None:
        tags=[0]*n
        counts=(n,)
    dim=len(counts)
    low=[max(r.rate-e,F(0)) for r in rows]
    high=[r.rate+e for r in rows]
    opening=[a/r.ratio for a,r in zip(low,rows)]
    ending=[b/r.ratio for b,r in zip(high,rows)]
    starts=sorted(set(opening))
    first={s:i for i,s in enumerate(starts)}
    # first candidate strictly after the inclusive upper endpoint
    from bisect import bisect_right
    bottom=[first[w] for w in opening]
    end=[bisect_right(starts,z) for z in ending]
    # Integer ranks preserve equality and reduce the cost of sweeps.
    levels=sorted(set(low+high))
    index={u:i for i,u in enumerate(levels)}
    rank=[index[z] for z in low]
    ceiling=[index[z] for z in high]
    best=None
    for l in sorted(set(rank)):
        delta=[[0]*len(starts) for _ in counts]
        for i in range(n):
            if rank[i]>l: continue
            r=delta[tags[i]]
            r[bottom[i]]+=1
            if ceiling[i]<l and end[i]<len(starts): r[end[i]]-=1
        sums=[0]*dim
        for j in range(len(starts)):
            if dim==1:
                sums[0]+=delta[0][j]
                val=sums[0]
            else:
                for g in range(dim): sums[g]+=delta[g][j]
                val=quality(tuple(sums),counts)
            if best is None or val>best:
                best=val
                a,b=levels[l],starts[j]
    keep={i for i,r in enumerate(rows) if abs(min(a,b*r.ratio)-r.rate)<=e}
    sizes=tuple(sum(tags[i]==g for i in keep) for g in range(dim))
    assert best==(len(keep) if dim==1 else quality(sizes,counts))
    return keep,a,b


def balance_tests(rows,e):
    tags,counts=categories(rows)
    for law in ('mono','scale','cap'):
        if law=='cap':
            keep,a,b=cap(rows,e,tags,counts)
            peak=0
        else:
            keep,peak=balanced(bands(rows,e,law),tags,counts)
        assert valid(rows,e,keep,law)
        hits=tuple(sum(tags[i]==j for i in keep) for j in range(4))
        score=quality(hits,counts)[0]
        yield [float(e)*100,law,float(score),str(score),len(keep),*hits,*counts,
               peak,mask(keep,len(rows))]


def run(directory):
    panel_results=[]
    year_results=[]
    balance=[]
    j,f=inputs()
    for version in ('main','origin'):
        series,_=panel(j,f,version)
        for label,rows in variants(series):
            n=len(rows)
            for z in (0,5,10,15,20,25,30,40,50,60,80,100):
                e=F(z,1000)
                key=[version,label,n,z/10]
                for law in ('mono','scale'):
                    edges=graph(bands(rows,e,law))
                    keep,chains=certify(edges)
                    dual='|'.join('-'.join(map(str,v)) for v in chains if len(v)>1)
                    panel_results.append(key+[law,n-len(keep),mask(keep,n),dual])
                    if label in ('full','ex2020_21'):
                        lost,accept=years(rows,edges)
                        year_results.append(key+[law,len(lost),n-len(accept),
                                                 '|'.join(lost),mask(accept,n)])
                keep,a,b=cap(rows,e)
                assert valid(rows,e,keep,'cap')
                panel_results.append(key+['cap',n-len(keep),mask(keep,n),str(a)+'|'+str(b)])
                if version=='main' and label=='ex2020_21' and z in (10,20):
                    balance.extend(list(balance_tests(rows,e)))
    save(directory,'pruning','input sample n pp law min_removed kept dual_or_coefficients',panel_results)
    save(directory,'whole_years','input sample n pp law years_removed months_removed removed kept',year_results)
    save(directory,'balanced','pp law max_min fraction total train crisis recent restart n_train n_crisis n_recent n_restart peak_states kept',balance)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    run(parser.parse_args().output)
