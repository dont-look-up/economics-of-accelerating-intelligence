"""Named cases, finite-window comparisons and audit of the primary solver."""
from __future__ import annotations

from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
from math import exp,log1p,fsum
from itertools import combinations

from batch import ROOT,BASE,NAMED,SPAN,cases,batch,compile_model
from compare import blind,compare
from experiments import parts,diff,max_err,METRICS,PARTS,STEPS,DATES,dump,direction

WINDOWS={'all':(240,SPAN),'short':(60,(6,12,24,60))}
CLAIMS=('W','incumbent','ordinary','peak','Xpeak','Bpeak','U60','repeats','capacity','W03','W07')


def clock(window,T,alignment):
    start={'start':0,'center':(window-T)//2,'end':window-T}[alignment]
    assert start>=0 and start+T<=window and T%2==0
    return start


def cumulative(t,T):
    if t<0: return 0.
    if t>=T: return t-T/2
    return .5*t*t/T


def pick(times,start,t,T):
    h=max(0,t-start)
    r=times[h]
    x=r['fresh']+r['impaired']+r['entrant_fresh']+r['entrant_impaired']
    o=r['ordinary_change']
    wx=r['incumbent_months']+r['entrant_months']
    wo=r['ordinary_months']
    return (min(1,h/T),cumulative(h,T),x+o,x,o,wx+wo,wx,wo,
            r['W03']*exp(-log1p(.03)*start/12),r['W07']*exp(-log1p(.07)*start/12))


def paths(data,raw,directory):
    # The full tables have a duration-specific ID. All adjacent pairs
    # and the primary 12-v-60 pair can be joined by aligning these rows.
    specs=[]
    times=[]
    align=[]
    for family,p in NAMED.items():
        for T in SPAN:
            k=family+'_'+str(T)
            d=data[k]
            for label,(window,lengths) in WINDOWS.items():
                if T not in lengths: continue
                for match in ('start','center','end'):
                    start=clock(window,T,match)
                    key=(family,T,window,match)
                    before=pick(raw[k],start,window,T)
                    after=d['W']-before[5]
                    specs.append([*key,start,start+T,start+T/2,before[1],d['peak'],
                                  d['peak_t']+start,before[2],before[5],after,d['W'],
                                  d['W03']*exp(-log1p(.03)*start/12),
                                  d['W07']*exp(-log1p(.07)*start/12)])
                    if T in (12,60) or family=='reference':
                        for t in DATES:
                            times.append((*key,t,*pick(raw[k],start,t,T)))
        for label,(window,lengths) in WINDOWS.items():
            a,b=family+'_12',family+'_60'
            for match in ('start','center','end'):
                s1=clock(window,12,match)
                s2=clock(window,60,match)
                for t in DATES:
                    v=pick(raw[a],s1,t,12)
                    w=pick(raw[b],s2,t,60)
                    if match=='center' and t>=window:
                        assert abs(v[1]-w[1])<1e-12
                    align.append([family,window,match,t,*[x-y for x,y in zip(v,w)],
                                  data[a]['W']-data[b]['W']-(v[5]-w[5])])
    dump(directory,'calendars.csv','family T window align start end midpoint A_months peak peak_time residual to_window beyond lifetime pv03 pv07'.split(),specs)
    terms='A A_months U X O to_date X_months O_months pv03 pv07'.split()
    dump(directory,'dates.csv',['family','T','window','align','date',*terms],times)
    dump(directory,'date_gap.csv',['family','window','align','date',*terms,'after'],align)
    # Exact age-specific panels for examples. Remaining paths regenerate in memory.
    for sample,duration in (('fast',12),('slow',60)):
        out=[]
        for family in NAMED:
            k=f'{family}_{duration}'
            for t in range(121):
                row=raw[k][t]
                out.append([family,t,*pick(raw[k],0,t,duration)[2:8],row['first'],row['repeats'],
                            row['impaired'],row['lagged_capacity_change']])
        dump(directory,'profile_'+sample+'.csv','family date U X O W WX WO first repeats impaired V_lag_change'.split(),out)


def reports(rows,where):
    levels=[]
    shifts=[]
    annual=[]
    for name,p in NAMED.items():
        for t in SPAN:
            d=rows[f'{name}_{t}']
            f=parts(d,p)
            assert abs(fsum(f.values())-d['W'])<1e-9
            levels.append([name,t,*[d[k] for k in METRICS],
                           *[d[k] for k in ('peak_t','Xpeak_t','Bpeak_t','monthly_peak','tail_end','tail_bound','identity')]])
        for first,last in combinations(SPAN,2):
            a,b=[rows[f'{name}_{t}'] for t in (first,last)]
            delta=diff(a,b)
            f=parts(delta,p)
            shifts.append([name,first,last,*[delta[k] for k in CLAIMS],*[f[k] for k in PARTS]])
            if (first,last)==(12,60):
                for annual_rate in (0,.03,.07):
                    margin='W' if annual_rate==0 else f'W{int(annual_rate*100):02}'
                    for window in (60,240):
                        for label in ('start','center','end'):
                            s1=clock(window,first,label)
                            s2=clock(window,last,label)
                            present=lambda d,t: d[margin]*exp(-log1p(annual_rate)*t/12)
                            u,v=present(a,s1),present(b,s2)
                            annual.append([name,annual_rate,window,label,s1,s2,u,v,u-v,direction(u-v)])
    dump(where,'named.csv',['family','T',*METRICS,'peak_t','Xpeak_t','Bpeak_t','monthly_peak','end_time','bound','identity'],levels)
    dump(where,'contrasts.csv',['family','fast','slow',*CLAIMS,*PARTS],shifts)
    dump(where,'discount.csv','family annual window align start12 start60 fast slow gap direction'.split(),annual)


def check(where,exe,stage):
    settings=cases()
    runs={}
    failures=[]
    for s in STEPS:
        tab,dates,problems=batch(exe,stage,settings,s,s==16)
        failures.extend((k,s,v) for k,v in problems.items())
        runs[s]=tab
    dump(where,'failure.csv',('case','steps','reason'),failures)
    assert not failures,failures
    rows=runs[16]
    limits=compare(rows)
    dump(where,'independent.csv',('field','cases','worst','case','lead','reviewer'),
         [(k,len(v),*max(v)) for k,v in limits.items()])
    ref=blind()
    stability=[]
    for k,a in rows.items():
        assert max(abs(float(ref[k][n])-a[n]) for n in METRICS)<1e-8
        for s in STEPS[:-1]:
            w=runs[s][k]
            stability.append([k,s,max_err(a,w),w['W']-a['W'],w['peak']-a['peak'],
                            w['Bpeak']-a['Bpeak'],w['identity'],w['tail_bound'],a['peak']-a['monthly_peak']])
        assert max_err(a,runs[8][k])<1e-7,k
    dump(where,'refinement.csv','case steps worst_field W_difference peak_difference Bpeak_difference max_identity tail_bound between_months'.split(),stability)
    paths(rows,dates,where)
    reports(rows,where)
    print('Rebuilt',len(rows),'reference paths and',len(stability),'time-step comparisons')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('out',type=Path)
    args=p.parse_args()
    with TemporaryDirectory() as t:
        stage=Path(t)
        exe=stage/'solver'
        compile_model(exe)
        check(args.out,exe,stage)
