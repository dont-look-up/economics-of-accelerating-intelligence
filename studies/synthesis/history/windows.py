"""Fixed-window diagnostics from amendment.md. Calculations use exact rational products."""
from fractions import Fraction as Q
from statistics import median
from math import log2
from extract import OLD
from durations import WEIGHTS,EU27,emit,number

def logs(q):
    return log2(q.numerator)-log2(q.denominator)
def positive(q):
    return int(q>1)
def series(panel,c,m):
    return {y:a/p/(100 if m=='power' else 1) for y,(a,p) in panel.series[m,c].items() if y<=2003}
def windows(panel,c,m):
    x=series(panel,c,m)
    assert all(v>0 for v in x.values())
    return {y:(v,x[y+5]/v,int(all(j in x for j in range(y,y+6)))) for y,v in sorted(x.items()) if y+5 in x}
def condition(t):
    return 1<=t[0]<4
def compare_window(pc,old,t,u):
    p,g,a=pc[t]
    o,h,b=old[u]
    if t==u: assert p>0 and o>0
    return dict(pc_year=t,old_year=u,pc_start=number(p),old_start=number(o),
                within_25=int(max(p/o,o/p)<=Q(5,4)),six_both=int(a*b),
                pc_log2=number(logs(g)),old_log2=number(logs(h)),
                difference=number(logs(g/h)),pc_ahead=positive(g/h),
                pc_four=int(g>=4),old_four=int(h>=4),
                pc_fell=int(g<1),old_fell=int(h<1),
                pc_higher=int(p>o),same_year=int(t==u),both_band=int(condition(pc[t]) and condition(old[u])),
                log_gap=logs(g/h))

def select(panel,c,m):
    p=windows(panel,c,'pc')
    q=windows(panel,c,m)
    i=next((t for t in p if condition(p[t])),None)
    j=next((t for t in q if condition(q[t])),None)
    result={}
    if i is not None and j is not None:
        r=compare_window(p,q,i,j)
        result['band']=r
        if r['within_25']: result['band_near']=r
        if r['six_both']: result['band_no_gaps']=r
    years=sorted(set(p)&set(q))
    if years:
        ww={t:compare_window(p,q,t,t) for t in years}
        for t in years:
            a0=panel.series['pc',c][t][0]
            a1=panel.series['pc',c][t+5][0]
            b0=panel.series[m,c][t][0]
            b1=panel.series[m,c][t+5][0]
            assert p[t][1]/q[t][1]==a1*b0/(a0*b1)
        result['date']=ww[years[0]]
        result['date_last']=ww[years[-1]]
        for k,label in [('both_band','date_band'),('six_both','date_no_gaps')]:
            matches=[r for r in ww.values() if r[k]]
            if matches: result[label]=matches[0]
            if ww[years[0]][k]: result[label+'_keep']=ww[years[0]]
        # Median of log differences is sign(log(product)) for the two central order statistics.
        ratios=sorted(p[t][1]/q[t][1] for t in years)
        mid=len(years)//2
        prod=ratios[mid]*ratios[(len(years)-1)//2]
        diff=logs(prod)/2
        assert abs(diff-median(r['log_gap'] for r in ww.values()))<1.e-11
        result['date_median']={k:None for k in result['date']}
        result['date_median'].update(log_gap=diff,difference=number(diff),pc_ahead=positive(prod),same_year=1)
    return result,len(years)

def describe(panel,h,key):
    scores=sorted(r['log_gap'] for r in h.values())
    n=len(scores)
    def total(var):
        vals=[r[var] for r in h.values() if r[var]!=None]
        return sum(vals) if vals else ''
    def quantile(x):
        if not n: return ''
        # Linear empirical quantile with positions 0,...,n-1.
        a=(n-1)*x
        lo=int(a)
        return number(scores[lo]+(a-lo)*(scores[min(lo+1,n-1)]-scores[lo]))
    return dict(**key,**panel.reach(h),pc_ahead=total('pc_ahead'),pc_four=total('pc_four'),
           old_four=total('old_four'),pc_fell=total('pc_fell'),old_fell=total('old_fell'),
           pc_higher=total('pc_higher'),same_year=total('same_year'),
           both_band=total('both_band'),six_both=total('six_both'),near_25=total('within_25'),
           minimum=quantile(0),q25=quantile(.25),median=quantile(.5),q75=quantile(.75),maximum=quantile(1))

def run(panel,dest):
    out=[]; stats=[]; weights=[]; members=[]; obs={}; cover=[]
    order=('band','band_near','band_no_gaps','date','date_last','date_median','date_band','date_no_gaps','date_band_keep','date_no_gaps_keep')
    for m in OLD:
        d={label:{} for label in order}
        for c in panel.countries:
            res,k=select(panel,c,m)
            cover.append(dict(code=c,older=m,pc_starts=len(windows(panel,c,'pc')),old_starts=len(windows(panel,c,m)),
                           pc_band_starts=sum(condition(v) for v in windows(panel,c,'pc').values()),
                           old_band_starts=sum(condition(v) for v in windows(panel,c,m).values()),
                           joint_starts=k))
            for label,r in res.items():
                row=dict(older=m,sample=label,code=c,common_windows=k,**r)
                row.pop('log_gap')
                out.append(row)
                d[label][c]=r
        for label,h in d.items():
            obs[m,label]=h
            lead=dict(older=m,sample=label)
            members.append(dict(**lead,n=len(h),members=' '.join(sorted(h))))
            stats.append(describe(panel,h,lead))
            for k in WEIGHTS:
                w=panel.weights(h,k)
                tests={'all':set(h),'without_DEU_RUS':set(h)-{'DEU','RUS'},
                       'without_USA_CHN':set(h)-{'USA','CHN'},'EU27':set(h)&set(EU27)}
                largest=[c for c in w if w[c]==max(w.values())]
                if len(largest)==1: tests['drop_'+largest[0]]=set(h)-set(largest)
                for sub,ids in tests.items():
                    v=panel.weights(ids,k)
                    f=[h[c]['pc_ahead'] for c in v]
                    weights.append(dict(**lead,scheme=sub,weight=k,n=len(v),regions=panel.region_n(v),
                            count=sum(f),share=number(sum(v[c]*h[c]['pc_ahead'] for c in v)) if v else '',
                            maximum_weight=number(max(v.values())) if v else ''))
    for label in order:
        common=set.intersection(*(set(obs[m,label]) for m in OLD))
        for m in OLD:
            h={c:obs[m,label][c] for c in sorted(common)}
            lead=dict(older=m,sample=label+'_same3')
            members.append(dict(**lead,n=len(h),members=' '.join(h)))
            stats.append(describe(panel,h,lead))
    emit(dest,'window_coverage',cover)
    emit(dest,'windows',out)
    emit(dest,'window_stats',stats)
    emit(dest,'window_members',members)
    emit(dest,'window_weights',weights)
    return obs
