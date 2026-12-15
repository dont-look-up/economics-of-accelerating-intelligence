"""Top-list overlap when repeated rates conserve hypothetical block totals."""
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path
import argparse
from inputs import ROOT, read, write, indexed, world_folder
from analyze import load
from followup import best


def affordable(target,rate,matched,weights):
    assert 0<=rate<target<=100
    capacity=sum(weights.values())*rate
    chosen=[]
    for i in sorted(matched,key=lambda t:(weights[t],t)):
        if weights[i]*target>capacity: break
        capacity-=weights[i]*target
        chosen.append(i)
    return chosen


def allocate(target,rate,matched,weights,chosen,free=False):
    lower={i:target if i in chosen else F(0) for i in weights}
    upper={i:F(100) if (i in chosen or i not in matched) else target for i in weights}
    total=lambda y:sum(weights[i]*v for i,v in y.items())
    if free: return lower
    desired=sum(weights.values())*rate
    denom=total(upper)-total(lower)
    slope=(desired-total(lower))/denom if denom else 0
    assert 0<=slope<=1
    y={i:v+slope*(upper[i]-v) for i,v in lower.items()}
    assert total(y)==desired
    return y


def run(global_dir=None,folder=None):
    if not __debug__: raise RuntimeError('Enable assertions')
    d=load(global_dir)[0]
    frame=indexed(read(world_folder(global_dir)/'data/frame.csv'))
    S={i for i,r in d.items() if r['core'] and r['q2_26'] is not None}
    Fset={i for i,r in d.items() if r['marker']}
    fixed={i:F(frame[i]['q2_26']) for i in S-Fset}
    X={i:F(str(d[i]['x'])) for i in S}
    labels=sorted(fixed,key=lambda i:(-fixed[i],i))
    blocks=defaultdict(set)
    for i in sorted(Fset):
        blocks[frame[i]['repeated']].add(i)
    assert len(S)==107 and len(blocks)==6 and len(Fset)==36
    assert {i for i in Fset if not frame[i]['age']}=={'GUF'}
    rows,certificates,feasible=[],[],[]
    for mode in ['free','equal','age_observed','age_complete']:
        for k in [5,10,26]:
            top=best(X,k)
            assert not (top & Fset)
            assert min(X[i] for i in top)>max(X[i] for i in S-top)
            feasible_counts=[]
            for m in range(k+1):
                t=fixed[labels[m]]
                pools={}
                capacity={}
                for g in sorted(blocks):
                    all_codes=sorted(blocks[g])
                    observed=sorted(blocks[g]&S)
                    free=mode=='free' or (mode=='age_complete' and 'GUF' in all_codes)
                    w={i:1 if mode=='equal' or free else int(frame[i]['age'] or 0) for i in all_codes}
                    rates={F(frame[i]['q2_26']) for i in all_codes}
                    assert len(rates)==1
                    rate=rates.pop()
                    assert rate<t
                    take=observed if free else affordable(t,rate,observed,w)
                    pools[g]=take,w,observed,free,rate
                    capacity[g]=len(take)
                can=sum(capacity.values())>=k-m
                feasible.append(dict(mode=mode,k=k,unmarked=m,threshold_pct=float(t),required=k-m,
                                     affordable=sum(capacity.values()),feasible=can,**capacity))
                if can:
                    feasible_counts.append((m,t,pools))
            values=[]
            for m,t,pools in feasible_counts:
                # Sorted unmarked prefixes are nested with the same tie preference.
                minOrder=sorted(fixed,key=lambda i:(-fixed[i],i in top,i))
                maxOrder=sorted(fixed,key=lambda i:(-fixed[i],i not in top,i))
                values.append((len(top&set(minOrder[:m])),len(top&set(maxOrder[:m]))))
            assert all(a<=b and c<=e for (a,c),(b,e) in zip(values,values[1:]))
            first=feasible_counts[0]
            rows.append(dict(mode=mode,k=k,minimum=values[0][0],maximum=values[-1][1],
                             max_marked=k-first[0],threshold_pct=float(first[1])))
            for side,idx,order in [('min',0,minOrder),('max',-1,maxOrder)]:
                m,t,pools=feasible_counts[idx]
                needed=k-m
                selected=set(order[:m])
                rates=dict(fixed)
                for g,(take,w,observed,free,rate) in pools.items():
                    keep=take[:needed]
                    needed-=len(keep)
                    selected.update(keep)
                    assigned=allocate(t,rate,observed,w,set(keep),free)
                    for i,q in assigned.items():
                        assert 0<=q<=100
                        rates[i]=q
                        certificates.append(dict(mode=mode,k=k,goal=side,block=g,code=i,
                            member=i in S,selected=i in keep,weight=w[i] if not free else None,
                            reference_pct=float(rate),num=q.numerator,den=q.denominator))
                assert not needed and len(selected)==k
                assert min(rates[i] for i in selected)>=max(rates[i] for i in S-selected)
                assert len(top&selected)==values[idx][0 if side=='min' else 1]
    dest=folder or ROOT/'extension'
    dest.mkdir(parents=True,exist_ok=True)
    write(dest/'pooled.csv',rows)
    write(dest/'affordable.csv',feasible)
    write(dest/'allocations.csv',certificates)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--global-dir',type=Path)
    cli.add_argument('--out',type=Path)
    ns=cli.parse_args()
    run(ns.global_dir,ns.out)
