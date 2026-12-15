"""Exact first radius at which the lower share ceases to imply a majority."""
from collections import defaultdict
from fractions import Fraction as Q
from math import sqrt
from bounds import chains,solve,calculate
from durations import emit,number,WEIGHTS,EU27,PROBES

def drops(hist,lag):
    pieces=[[hist[t] for t in chain] for chain in chains(hist,lag)]
    ratios=sorted({Q(1)} | {b/a for x in pieces for j,b in enumerate(x) for a in x[:j] if b>a})
    prior=None
    count={}
    for z in ratios:
        current=sum(len(solve([(a,z*a) for a in x])[1]) for x in pieces)
        if prior is None or current<prior: count[z]=current
        assert prior is None or current<=prior
        prior=current
    assert count[Q(1)]==calculate(hist,lag,0)[4] and prior==0
    assert count[max(x for x in count if x<=Q(9,4))]==calculate(hist,lag,20)[4]
    return count

def radius(z):
    u=sqrt(z.numerator/z.denominator)
    return (u-1)/(u+1)

def mix(steps,weights,n):
    assert sum(weights.values())==1
    loss=defaultdict(lambda:Q(0))
    affected=defaultdict(list)
    for c,w in sorted(weights.items()):
        prior=Q(n)
        for z,v in steps[c].items():
            loss[z]+=w*(prior-v)/n
            if prior>v:
                affected[z].append(c)
            prior=v
    lower=Q(1)
    at20=None
    hit=None
    for z in sorted(loss):
        prior=lower
        lower-=loss[z]
        if z<=Q(9,4): at20=lower
        if hit is None and lower<=Q(1,2):
            hit=dict(q_ratio=str(z),pct=number(100*radius(z)),
                     left=number(prior) if z>1 else '',at=number(lower),binding=' '.join(affected[z]))
    assert hit and at20 is not None and lower==0
    hit.update(lower_at_20=number(at20),above_half_at_20=int(at20>Q(1,2)))
    return hit

def run(panel,hs,dest):
    dates=set(range(1991,2002))
    codes=[c for c in panel.countries if all(dates<=set(hs[u,c]) for u in ('resident','worker'))]
    summary=[]; known=[]; graph=[]
    for unit in ('resident','worker'):
        for lag in (1,2,5):
            n=11-lag
            profiles={c:{t:a/b for t,(a,b) in hs[unit,c].items() if t in dates} for c in codes}
            steps={c:drops(p,lag) for c,p in profiles.items()}
            for c in sorted(set(EU27)|set(PROBES)):
                r=mix(steps,{c:Q(1)},n) if c in codes else {}
                known.append(dict(unit=unit,lag=lag,code=c,member=int(c in codes),EU27=int(c in EU27),
                     probe=int(c in PROBES),lower_at_20=r.get('lower_at_20',''),pct=r.get('pct','')))
            for kind in WEIGHTS:
                base=panel.weights(codes,kind)
                top=[c for c,x in base.items() if x==max(base.values())]
                groups={'all':codes,'EU27':set(codes)&set(EU27),'without_USA_CHN':set(codes)-{'USA','CHN'},
                        'without_DEU_RUS':set(codes)-{'DEU','RUS'}}
                for c in top:
                    groups['drop_'+c]=set(codes)-{c}
                for sub,ids in groups.items():
                    w=panel.weights(ids,kind)
                    result=mix(steps,w,n)
                    summary.append(dict(unit=unit,lag=lag,kind=kind,sample=sub,n=len(w),regions=panel.region_n(w),
                                        windows=len(w)*n,**result))
            # Right-continuous stairs, for the exact equal-country frontier only.
            total=len(codes)*n
            changes=defaultdict(int)
            for s in steps.values():
                last=n
                for z,v in s.items():
                    changes[z]+=last-v
                    last=v
            balance=total
            for z in sorted(changes):
                balance-=changes[z]
                graph.append(dict(unit=unit,lag=lag,ratio=str(z),error_pct=number(100*radius(z)),
                                  forced=balance,edges=total,pct=number(Q(balance*100,total))))
            assert balance==0
    emit(dest,'thresholds',summary)
    emit(dest,'probe_radius',known)
    emit(dest,'frontier',graph)
