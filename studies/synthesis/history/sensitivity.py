"""Post-result checks from followup.md on censoring, denominators, saturation and unusual observations."""
from collections import Counter,defaultdict
from fractions import Fraction as Q
from math import sqrt,log2
from statistics import median
from durations import emit,number,CENTRAL,episode
from geography import read
from extract import OLD
from windows import series,logs,positive,windows

def partial(panel,dest):
    state=defaultdict(list)
    sample={}
    for c in panel.countries:
        s=episode(panel,'tractor',c)
        p=episode(panel,'pc',c)
        state[s['state'],p['state']].append(c)
        if s['U'] is not None and p['U'] is not None:
            sample[c]=(s,p)
    labels=('absent','right','left','both','complete')
    emit(dest,'states',[dict(tractor=s,pc=p,n=len(state[s,p]),codes=' '.join(state[s,p])) for s in labels for p in labels])
    # Before the first record a hidden high followed by a drop is admissible under the free rule.
    # 'Local' needs persistence only until the first recorded crossing of each respective milestone.
    def bounds(c,m,row,model,floor):
        z=series(panel,c,m)
        l,u=row['L'],row['U']
        assert floor<=l<=u and z[l]>=1 and z[u]>=4
        if model=='free':
            k=next((y for y in range(floor,u) if y not in z),u)
            return max(0,k-l),u-min(l,k)
        f=max([floor]+[y+1 for y in z if y<l and z[y]<1])
        g=max([floor]+[y+1 for y in z if y<u and z[y]<4])
        return max(0,g-l),u-f
    rows=[]; stats=[]
    for model,floor in [('free',1750)]+[('local',v) for v in (1750,1900,1945,1960,1970,'observed')]:
        a=[]
        for c,(s,p) in sample.items():
            t0,t1=bounds(c,'tractor',s,model,1750)
            p0,p1=bounds(c,'pc',p,model,p['L'] if floor=='observed' else floor)
            assert t0<=s['U']-s['L']<=t1 and p0<=p['U']-p['L']<=p1
            a.append(dict(code=c,model=model,pc_floor=floor,tractor_lo=t0,tractor_hi=t1,
                      pc_lo=p0,pc_hi=p1,min_saved=t0-p1,max_saved=t1-p0))
        rows+=a
        for h in (1,5):
            stats.append(dict(model=model,pc_floor=floor,at_least=h,**panel.reach(sample),
                     certain=sum(v['min_saved']>=h for v in a),possible=sum(v['max_saved']>=h for v in a)))
    emit(dest,'censored',rows)
    emit(dest,'censored_counts',stats)

def anomalies(panel,dest):
    out=[]
    flags=defaultdict(set)
    jumps=defaultdict(set)
    for c in panel.countries:
        for m in ('pc','tractor'):
            z={t:a for t,(a,p) in panel.series[m,c].items()}
            for t,a in sorted(z.items()):
                if t-1 not in z: continue
                b=z[t-1]
                if max(a/b,b/a)>4:
                    jumps[c].add(t)
                    out.append(dict(code=c,measure=m,year=t,flag='jump',ratio_lag=number(a/b),ratio_lead=''))
                if t+1 not in z: continue
                d=z[t+1]
                if max(d/b,b/d)<=Q(5,4) and max(a*a/(d*b),d*b/(a*a))>4:
                    flags[c].add(t)
                    out.append(dict(code=c,measure=m,year=t,flag='isolated',ratio_lag=number(a/b),ratio_lead=number(a/d)))
    emit(dest,'unusual',out)
    return flags,jumps

def histories(panel,data):
    labour={(r['code'],int(r['year'])):r for r in read(data/'labour.csv')}
    result=defaultdict(dict)
    for c in panel.countries:
        p=series(panel,c,'pc')
        t=series(panel,c,'tractor')
        for y in sorted(set(p)&set(t)):
            result['resident',c][y]=(p[y],t[y])
            if (c,y) not in labour: continue
            row=labour[c,y]
            a,b=Q(row['pc_per_1000_nonfarm']),Q(row['tractor_per_1000_farm'])
            assert a/b==p[y]/t[y]/Q(row['nonfarm_over_farm'])
            result['worker',c][y]=(a,b)
    return result

def ends(history,k=5):
    return {y:(a,b,history[y+k][0]/a,history[y+k][1]/b) for y,(a,b) in sorted(history.items()) if y+k in history}

def stage(row):
    a,b,_,_=row
    return 1<=a<4 and 1<=b<4

def threshold(g):
    # Fractional reporting radius that makes strict leads disappear.
    s=sqrt(float(g))
    return (s-1)/(s+1)

def calendar(panel,hs,flags,jumps,dest):
    allrows=[]; sample=defaultdict(list); screens=[]
    for c in panel.countries:
        w=ends(hs['worker',c])
        r=ends(hs['resident',c])
        for y,(a,b,g,h) in r.items():
            bad=int(any(y<=j<=y+5 for j in flags[c]))
            big=int(any(y<j<=y+5 for j in jumps[c]))
            at=dict(code=c,year=y,isolated=bad,jump=big,in_band=int(stage(r[y])),pc_higher=int(a>b),
                    resident_start=number(a/b),resident_diff=number(logs(g/h)),resident_lead=positive(g/h),
                    resident_radius=number(max(0,threshold(g/h))),worker_start=None,worker_diff=None,
                    worker_lead=None,worker_radius=None,shift=None)
            if y in w:
                p,t,u,v=w[y]
                at.update(worker_start=number(p/t),worker_diff=number(logs(u/v)),
                          worker_lead=positive(u/v),worker_radius=number(max(0,threshold(u/v))),
                          shift=number(logs(g/h)-logs(u/v)))
            allrows.append(at)
            if y in w:
                if y==min(w): sample['earliest'].append(at)
                if y in (1991,1996):
                    sample[str(y)].append(at)
                    if 1991 in w and 1996 in w:
                        sample[str(y)+'_balanced'].append(at)
    emit(dest,'all_dates',allrows)
    for rule in ('all','no_isolated','no_jump','both'):
        pool=[r for r in allrows if not ((rule in ('no_isolated','both') and r['isolated']) or
                                           (rule in ('no_jump','both') and r['jump']))]
        d=defaultdict(list)
        for row in pool: d[row['code']].append(row)
        def summarize(rows,what):
            screens.append(dict(screen=rule,which=what,n=len(rows),economies=len(d),
                             pc_faster=sum(s['resident_lead'] for s in rows),
                             ever_not_faster=sum(any(not r['resident_lead'] for r in z) for z in d.values()),
                             median_gap=number(median(float(r['resident_diff']) for r in rows)) if rows else ''))
        summarize(pool,'windows')
        summarize([v[0] for v in d.values()],'first')
        summarize([v[-1] for v in d.values()],'last')
        sample['resident_'+rule]=[v[0] for v in d.values()]
    emit(dest,'screen_dates',screens)
    comparisons=[]
    radius=[]
    for name,rows in sorted(sample.items()):
        if not name.startswith('resident_'):
            comparisons.append(dict(sample=name,**panel.reach([r['code'] for r in rows]),
                              pc_faster=sum(r['resident_lead'] for r in rows),wf_faster=sum(r['worker_lead'] for r in rows),
                              changed=sum(r['resident_lead']!=r['worker_lead'] for r in rows),
                              median=number(median(float(r['resident_diff']) for r in rows)),
                              wf_median=number(median(float(r['worker_diff']) for r in rows)),
                              median_shift=number(median(float(r['shift']) for r in rows))))
        for u in ('resident','worker'):
            h=[r for r in rows if r[u+'_diff'] is not None]
            if not h: continue
            ratios=[]
            for s in h:
                a,b,g,t=ends(hs[u,s['code']])[s['year']]
                ratios.append(g/t)
            for bps in (0,5,10,20,30,50):
                cutoff=Q(100+bps,100-bps)**2
                radius.append(dict(sample=name,unit=u,error_pct=bps,n=len(h),robust=sum(v>cutoff for v in ratios),
                          raw=sum(v>1 for v in ratios),min_radius=number(max(0,threshold(min(ratios)))),
                          median_radius=number(median(max(0,threshold(v)) for v in ratios))))
    emit(dest,'workforce_counts',comparisons)
    emit(dest,'reporting',radius)
    a={r['code']:r for r in sample['1991_balanced']}
    b={r['code']:r for r in sample['1996_balanced']}
    assert set(a)==set(b)
    delta=[]
    for c in sorted(a):
        def ratio(unit,y):
            _,_,g,h=ends(hs[unit,c])[y]
            return g/h
        r=ratio('resident',1996)/ratio('resident',1991)
        w=ratio('worker',1996)/ratio('worker',1991)
        delta.append(dict(code=c,resident_change=number(logs(r)),worker_change=number(logs(w)),
                     resident_narrow=int(r<1),worker_narrow=int(w<1)))
    emit(dest,'calendar_change',delta)
    shared=[]
    for c in panel.countries:
        win={m:windows(panel,c,m) for m in ('pc',*OLD)}
        years=sorted(set.intersection(*(set(z) for z in win.values())))
        if not years: continue
        y=years[0]
        for m in OLD:
            x=win['pc'][y][1]/win[m][y][1]
            shared.append(dict(code=c,year=y,older=m,difference=number(logs(x)),pc_ahead=positive(x)))
    emit(dest,'common_four',shared)

def restrictions(panel,hist,flags,jumps,dest):
    rows=[]; fx=[]
    for unit in ('resident','worker'):
        for rule in ('all','clean','band','band_clean','no_jump','band_no_jump','both','band_both'):
            values=[]
            for c in panel.countries:
                h=ends(hist[unit,c])
                for t,(a,b,g,q) in h.items():
                    if rule.endswith(('clean','both')) and any(t<=y<=t+5 for y in flags[c]): continue
                    if rule.endswith(('no_jump','both')) and any(t<y<=t+5 for y in jumps[c]): continue
                    if rule.startswith('band') and not stage(h[t]): continue
                    values.append((a/b,c,t,g/q))
            def summarize(seq):
                lo=max((v for v in seq if v[3]>1),default=None)
                hi=min((v for v in seq if v[3]<1),default=None)
                return dict(windows=len(seq),economies=len({v[1] for v in seq}),
                       rejects_equal=sum((v[0]>=1 and v[3]>1) or (v[0]<=1 and v[3]<1) for v in seq),
                       pc_ahead=sum(v[3]>1 for v in seq),pc_behind=sum(v[3]<1 for v in seq),
                       strict_lo=number(lo[0]) if lo else '0',lo_case=f'{lo[1]} {lo[2]}' if lo else '',
                       strict_hi=number(hi[0]) if hi else 'infinity',hi_case=f'{hi[1]} {hi[2]}' if hi else '',
                       feasible=int(not (lo and hi and lo[0]>=hi[0])) if seq else '')
            rows.append(dict(unit=unit,sample=rule,**summarize(values)))
            for c in sorted({v[1] for v in values}):
                fx.append(dict(unit=unit,sample=rule,code=c,**summarize([v for v in values if v[1]==c])))
    emit(dest,'saturation',rows)
    emit(dest,'by_economy',fx)

def run(panel,data,dest):
    partial(panel,dest)
    hs=histories(panel,data)
    flags,jumps=anomalies(panel,dest)
    calendar(panel,hs,flags,jumps,dest)
    restrictions(panel,hs,flags,jumps,dest)
    return hs,flags
