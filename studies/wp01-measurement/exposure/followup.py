"""WP01-X post-review analysis. All interval calculations use integer units."""
from itertools import combinations, product
from functools import lru_cache
from pathlib import Path
from collections import Counter
import argparse
from inputs import ROOT, read, write, indexed
from analyze import load, CASES, XUNIT, YUNIT, units
from ranking import corr


def cuts(series,k):
    """At threshold t: all lower ends >t required, all upper ends >=t eligible."""
    assert 1<=k<=len(series)
    for t in sorted(set(b for a,b in series.values()),reverse=True):
        must={i for i,(a,b) in series.items() if a>t}
        can={i for i,(a,b) in series.items() if b>=t}
        if len(must)<=k<=len(can):
            yield t,must,can
        if len(must)>k:
            return


def joint(X,Y,k):
    """Yield both sharp overlap bounds, thresholds and attaining selections."""
    assert X.keys()==Y.keys() and all(a<=b for arr in (X,Y) for a,b in arr.values())
    best={}
    for (u,A,B),(v,C,D) in product(cuts(X,k),cuts(Y,k)):
        for label,sign in [('min',1),('max',-1)]:
            # Exchange dominance. A mandatory Y member is at least as
            # valuable to include as an optional one, then an impossible one.
            keys=sorted(B-A,key=lambda i:(sign*((i in C)+(i in D)),i))
            P=A|set(keys[:k-len(A)])
            opts=sorted(D-C,key=lambda i:(sign*(i in P),i))
            Q=C|set(opts[:k-len(C)])
            assert len(P)==len(Q)==k
            value=len(P&Q)
            if label not in best or sign*value<sign*best[label][0]:
                best[label]=(value,u,v,sorted(P),sorted(Q))
    return best


def score(tag,X,Y):
    """Pair counts on scalar points. Membership is set by the caller."""
    assert X.keys()==Y.keys()
    q=[(X[i]-X[j])*(Y[i]-Y[j]) for i,j in combinations(sorted(X),2)]
    n=sum(d!=0 for d in q)
    rev=sum(d<0 for d in q)
    return dict(case=tag,n=len(X),comparable=n,reversed=rev,share=rev/n if n else None,
                rho=corr(X,Y) if len(X)>1 else None)


def best(x,k):
    return set(sorted(x,key=lambda i:(-x[i],i))[:k])


def selection(d,ids,folder):
    S=sorted(ids)
    x={i:units(d[i]['x'],XUNIT) for i in S}
    y={i:units(d[i]['q2_26'],YUNIT) for i in S}
    X={i:(v,v) for i,v in x.items()}
    Y={i:(v,v) for i,v in y.items()}
    rows=[]
    for k in range(1,len(S)+1):
        pair=joint(X,Y,k)
        h=len(best(x,k)&best(y,k))
        rows.append(dict(k=k,overlap=h,minimum=pair['min'][0],maximum=pair['max'][0],
                         capture_pct=100*h/k,random_pct=100*k/len(S)))
    write(folder/'tail.csv',rows)
    bounds=[]
    certificates=[]
    def calculate(case,A,B,sizes):
        for k in sizes:
            result=joint(A,B,k)
            bounds.append(dict(panel=case,n=len(A),k=k,lower=result['min'][0],
                               upper=result['max'][0]))
            for goal,(n,u,v,P,Q) in result.items():
                for data,chosen,t in [(A,P,u),(B,Q,v)]:
                    assert min(data[i][1] for i in chosen)>=t
                    assert max(data[i][0] for i in data if i not in chosen)<=t
                certificates.append(dict(panel=case,k=k,goal=goal,n_common=n,
                                         x_threshold=u,y_threshold=v,
                                         x_set=' '.join(P),y_set=' '.join(Q)))
    for name,dx,dy,free in CASES:
        A={i:(max(0,v-dx),min(XUNIT,v+dx)) for i,v in x.items()}
        B={i:(0,100*YUNIT) if free and d[i]['marker'] else
           (max(0,v-dy),min(100*YUNIT,v+dy)) for i,v in y.items()}
        calculate(name,A,B,[5,10,26])
    U=sorted(i for i,r in d.items() if r['core'] or r['q2_26'] is not None)
    A={i:((units(d[i]['x'],XUNIT),)*2 if d[i]['core'] else (0,XUNIT)) for i in U}
    B={i:((units(d[i]['q2_26'],YUNIT),)*2 if d[i]['q2_26'] is not None else (0,100*YUNIT)) for i in U}
    calculate('union',A,B,[5,10,26,len(U)//4])
    write(folder/'selection.csv',bounds)
    write(folder/'attaining.csv',certificates)
    baseline=[]
    sub=[i for i in S if all(d[i].get(t)!=None for t in ['gdppc','wc'])]
    Y={i:y[i] for i in sub}
    for key in ['x','gdppc','wc']:
        Z={i:d[i][key] for i in sub}
        out=score(key,Z,Y)
        baseline.append(dict(out,**{'common_'+str(k):len(best(Z,k)&best(Y,k)) for k in [5,10,26]}))
    write(folder/'selectors.csv',baseline)
    q=len(S)//4
    order=sorted(S,key=lambda i:(-x[i],i))
    cells=dict(top=order[:q],middle=order[q:-q],bottom=order[-q:])
    rows=[]
    for i,(a,left) in enumerate(cells.items()):
        for b,right in list(cells.items())[i:]:
            signs=[(x[t]-x[u])*(y[t]-y[u]) for t in left for u in right if a!=b or t<u]
            total=sum(t!=0 for t in signs)
            neg=sum(t<0 for t in signs)
            rows.append(dict(first=a,second=b,pairs=len(signs),strict=total,reversed=neg,share=neg/total))
    write(folder/'bands.csv',rows)


def extensions(data,columns):
    """Sharp inversion counts over all total orders extending agreed comparisons."""
    ids=sorted(data)
    n=len(ids)
    full=(1<<n)-1
    prereq=[]
    below=[]
    accepted=0
    disagree=0
    for i in ids:
        req=less=0
        for a,j in enumerate(ids):
            if all(col.get(j) and col.get(i) and col[j]<col[i] for col in columns):
                req|=1<<a
                accepted+=int(data[i]!=data[j])
                disagree+=int(data[i]<data[j])
            if data[j]<data[i]:
                less|=1<<a
        prereq.append(req)
        below.append(less)
    @lru_cache(None)
    def solve(chosen):
        if chosen==full: return (0,()),(0,())
        low=[]
        high=[]
        for i in range(n):
            if chosen & (1<<i) or prereq[i] & ~chosen: continue
            new=chosen | (1<<i)
            cost=(below[i] & ~new).bit_count()
            (p,o),(q,r)=solve(new)
            low.append((p+cost,(ids[i],)+o))
            high.append((q+cost,(ids[i],)+r))
        return min(low),max(high)
    lo,hi=solve(0)
    return accepted,disagree,lo,hi


def survey(d,folder):
    work=indexed(read(ROOT/'data/work.csv'))
    extra=indexed(read(ROOT/'data/layout.csv'))
    assert work.keys()==extra.keys()
    groups=sorted({r['group'] for r in work.values()})
    out,tri=[],[]
    for g in groups:
        roster={i for i in work if work[i]['group']==g}
        assert all(extra[i]['group']==g for i in roster)
        keys=sorted(i for i in roster if d.get(i,{}).get('core'))
        pos=[{i:int(src[i][col]) for i in roster if src[i][col]} for src,col in
             [(work,'b15'),(work,'b14'),(extra,'unique_within_roster_position')]]
        assert all(len(v)==len(set(v.values())) for v in pos)
        X={i:d[i]['x'] for i in keys}
        Y={i:d[i]['q2_26'] for i in keys if d[i]['q2_26'] is not None}
        for case,chosen in [('base',pos[:1]),('two',pos[:2]),('three',pos)]:
            valid=sum(X[i]!=X[j] for i,j in combinations(keys,2))
            agree,bad,(minimum,first),(maximum,last)=extensions(X,chosen)
            out.append(dict(case=case,group=g,n=len(X),strict=valid,accepted=agree,
                            discordant=bad,minimum=minimum,maximum=maximum,
                            order_min=' '.join(first),order_max=' '.join(last)))
        for clean in [False,True]:
            labels=[i for i in Y if not clean or int(work[i]['c1_flag'])==0]
            counts=Counter()
            for i,j in combinations(labels,2):
                if X[i]==X[j] or Y[i]==Y[j]:
                    counts['tie']+=1
                elif (X[i]<X[j])==(Y[i]<Y[j])==(pos[0][i]<pos[0][j]):
                    counts['agree']+=1
                elif (X[i]<X[j])==(Y[i]<Y[j]):
                    counts['oecd']+=1
                elif (X[i]<X[j])==(pos[0][i]<pos[0][j]):
                    counts['ms']+=1
                else:
                    counts['exposure']+=1
            tri.append(dict(unflagged=clean,group=g,n=len(labels),pairs=sum(counts.values()),
                            **{k:counts[k] for k in ['tie','agree','oecd','ms','exposure']}))
    write(folder/'order_bounds.csv',out)
    write(folder/'triangles.csv',tri)


def run(global_dir=None,folder=None):
    if not __debug__: raise RuntimeError('Please enable assertions')
    d=load(global_dir)[0]
    ids=sorted(i for i in d if d[i]['core'] and d[i]['q2_26'] is not None)
    dest=folder or ROOT/'extension'
    dest.mkdir(parents=True,exist_ok=True)
    selection(d,ids,dest)
    survey(d,dest)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--global-dir',type=Path)
    cli.add_argument('--out',type=Path)
    ns=cli.parse_args()
    run(ns.global_dir,ns.out)
