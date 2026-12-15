"""Rebuild from the two frozen aggregate inputs. No interpolation or downloads."""
from __future__ import annotations

import argparse
from collections import defaultdict
from fractions import Fraction
from math import sqrt, fsum
from pathlib import Path

from data import ROOT, VERSIONS, SPLIT, inputs, panel, source, destination, variants, lag, dates, save
from shapes import raw, smooth, exact, endpoints, cap_range, values

POWERS=(1,2,4,16,64)
NAMES=('constant','mono','scale','concave','cap')+tuple('q'+str(q) for q in POWERS)


def solve(r,check=True):
    fits=raw(r,check)
    for q in POWERS:
        fit=smooth(r,q)
        assert fits['concave'].error-2e-9<=fit.error<=fits['constant'].error+2e-9
        assert fit.error<=fits['cap'].error+fits['cap'].a*(1-2**(-1/q))+2e-9
        fits['q'+str(q)]=fit
    return fits


def audit(where,j,f,rows):
    jobs=[]
    mismatch=[]
    for r in rows:
        t=r.t
        earlier=lag(t)
        h=j[t]['JTSHIL'] if t in j else None
        ne=f[t]['NE']
        jobs.append((t,r.offers,r.stock,r.hits,r.risk,h,ne,r.x,r.y,
                     f[earlier]['UE'],r.risk-r.stock,
                     h-r.offers if h else None,h-r.hits if h else None,
                     h-r.hits-ne if h else None))
    save(where,'paired','date openings stock UE risk hires NE x p previous_UE risk_minus_stock hires_minus_openings hires_minus_UE hires_minus_two_inflows',jobs)
    for key,data in variants(rows):
        take={p.t for p in data}
        valid=[r for r in jobs if r[0] in take]
        paired=[r for r in valid if r[5]]
        mismatch.append((key,len(valid),len(paired),sum(r[10]!=0 for r in valid),
                         min(r[10] for r in valid),max(r[10] for r in valid),
                         sum(r[11]>0 for r in paired),
                         sum(r[12]<0 for r in paired),sum(r[12]==0 for r in paired),
                         sum(r[13]<0 for r in paired),
                         min(r[11] for r in paired),max(r[11] for r in paired)))
    save(where,'reconcile','sample dates observed_hires denominators_differ min_diff max_diff hires_gt_open UE_gt_hires UE_eq_hires two_inflows_gt_hires min_h_minus_v max_h_minus_v',mismatch)


def rounding(rows,fits):
    boxes=[p.boxes() for p in rows]
    delta_y=max(max(p.y-i[2],i[3]-p.y) for p,i in zip(rows,boxes))
    delta_x=max(max(1-i[0]/p.x,i[1]/p.x-1) for p,i in zip(rows,boxes))
    mandatory=max([0.]+[(a[2]-b[3])/2 for a in boxes for b in boxes if a[1]<=b[0]])
    possible=max([0.]+[(a[3]-b[2])/2 for i,a in enumerate(boxes)
                       for j,b in enumerate(boxes) if i!=j and a[0]<=b[1]])
    for k in NAMES:
        e=fits[k].error
        z=delta_y+(0 if k=='constant' else delta_x)
        lo,hi=(mandatory,possible) if k=='mono' else (max(0.,e-z),e+z)
        assert lo<=e+1e-12 and e<=hi+1e-12
        yield (k,e,lo,hi,delta_y,delta_x)


def estimates(where,j,f):
    main=None
    tab=[]
    misses=[]
    intervals=[]
    boxes=[]
    witnesses=[]
    years=[]
    omitted=[]
    hull=[]
    for name in VERSIONS:
        rows,skip=panel(j,f,name)
        omitted+=skip
        if name=='main':
            main=rows
            audit(where,j,f,main)
        for key,data in variants(rows):
            fits=solve(data)
            left=min(v.x for v in data)
            right=max(v.x for v in data)
            for k in NAMES:
                w=fits[k]
                ds='|'.join(w.dates)
                tab.append((name,key,k,len(data),left,right,w.error,w.a,w.c,ds))
                if k in NAMES[:5]:
                    r=exact(data,k,w)
                    assert abs(float(r)-w.error)<1e-12
                    witnesses.append((name,key,k,ds,r.numerator,r.denominator))
            for pad in (0,5,10):
                lo,hi=cap_range(data,fits['cap'],Fraction(pad,1000))
                support=sum(lo<=v.ratio<=hi for v in data)
                intervals.append((name,key,pad/10,fits['cap'].error+pad/1000,
                                  float(lo),float(hi),left,right,support,len(data),
                                  int(float(lo)<=left),int(float(hi)>=right)))
            if name!='main': continue
            boxes.extend((key,*a) for a in rounding(data,fits))
            if key in ('full','ex2020_21','train','recent','crisis'):
                w=[values(data,k,fits[k]) for k in NAMES]
                for i,r in enumerate(data):
                    hull.append([key,r.t,r.x,r.y]+[col[i] for col in w])
            if key not in ('full','ex2020_21'): continue
            for y in sorted(set(p.t[:4] for p in data)):
                subset=[p for p in data if p.t[:4]!=y]
                now=solve(subset,False)
                for k in NAMES:
                    gap=fits[k].error-now[k].error
                    assert gap>=-2e-9
                    years.append((key,y,k,len(subset),now[k].error,gap))
            for k in NAMES:
                w=fits[k]
                removed=set(w.dates)-{'cap'}
                subset=[p for p in data if p.t not in removed]
                other=raw(subset)[k] if k in NAMES[:5] else smooth(subset,w.q)
                assert w.error>=other.error-2e-9
                misses.append((key,k,'|'.join(sorted(removed)),len(subset),w.error,other.error))
    save(where,'shape','input sample law n xmin xmax error a c contact_dates',tab)
    save(where,'certificates','input sample law contact_dates numerator denominator',witnesses)
    save(where,'breaks','input sample add_pp error c_min c_max xmin xmax inside n all_plateau_allowed all_rising_allowed',intervals)
    save(where,'rounding','sample law error outer_low outer_high max_p_error max_ratio_fraction',boxes)
    save(where,'deletions','sample omitted_year law n error reduction',years)
    save(where,'contacts_out','sample law removed n error_before error_after',misses)
    save(where,'omitted','input date predictor_date reason',omitted)
    save(where,'curves','sample date x p '+' '.join(NAMES),hull)
    return main


MODELS=('trail3','fixed','cap','q1','q4','q16')


def mean(values):
    z=list(values)
    return fsum(z)/len(z)


def terms(rows,name):
    errors=[r[name]-r['p'] for r in rows]
    return mean(errors),mean(abs(z) for z in errors),sqrt(mean(z*z for z in errors)),max(map(abs,errors))


def partitions(test,year):
    yield 'all',test
    for k,(a,b) in list(SPLIT.items())[1:]:
        if int(b[:4])<=year: continue
        yield k,[r for r in test if a<=r['t']<=b]
    yield 'ex2020_21',[r for r in test if r['t'][:4] not in ('2020','2021')]


def predict(where,rows,f):
    score=[]
    detail=[]
    excluded=[]
    sensitivity=[]
    decision=[]
    bands=[]
    for year in (2007,2019):
        train=[r for r in rows if int(r.t[:4])<=year]
        train_x=[r.x for r in train]
        train_y=[r.y for r in train]
        xmin=min(train_x)
        xmax=max(train_x)
        fixed=sum(r.hits for r in train)/sum(r.risk for r in train)
        fits=solve(train)
        test=[]
        by={r.t:r for r in rows}
        for t in dates(str(year+1)+'-01','2026-11'):
            prev=[f[lag(t,k)] for k in (1,2,3)]
            if t not in by or not all(prev):
                excluded.append([year,t,int(t not in by),int(not all(prev))])
                continue
            p=by[t]
            r={'t':t,'x':p.x,'p':p.y,'outside':int(p.x<xmin or p.x>xmax),'fixed':fixed}
            r['trail3']=sum(z['UE'] for z in prev)/sum(source(z) for z in prev)
            for m in MODELS[2:]:
                r[m]=fits[m].predict(p.x)
            for k in ('mono','scale'):
                r[k+'_lo'],r[k+'_hi']=endpoints(train_x,train_y,p.x,k,fits[k].error)
            test.append(r)
            detail.append([year,t,p.x,p.y,r['outside']]+[r[k] for k in MODELS]+
                          [r[k+d] for k in ('mono','scale') for d in ('_lo','_hi')])
        gains=defaultdict(list)
        checks=defaultdict(list)
        for key,trial in partitions(test,year):
            base=terms(trial,'trail3')[1]
            for m in MODELS:
                bias,mae,rmse,high=terms(trial,m)
                month=max(trial,key=lambda z:abs(z[m]-z['p']))['t']
                wins=sum(abs(z[m]-z['p'])+1e-8<abs(z['trail3']-z['p']) for z in trial)
                score.append([year,key,m,len(trial),sum(r['outside'] for r in trial),
                              bias,mae,rmse,high,month,mae-base,wins])
                if key not in ('all','ex2020_21'): gains[m].append(base-mae)
            for method in ('mono','scale'):
                w=method
                gap=[max(0.,r[w+'_lo']-r['p'],r['p']-r[w+'_hi']) for r in trial]
                bands.append((year,key,method,len(trial),
                              mean(r[w+'_hi']-r[w+'_lo'] for r in trial),
                              sum(g>1e-8 for g in gap),max(gap),mean(gap)))
        for omitted in sorted(set(r['t'][:4] for r in test)):
            use=[r for r in test if r['t'][:4]!=omitted]
            base=terms(use,'trail3')[1]
            for m in MODELS[1:]:
                gap=terms(use,m)[1]-base
                sensitivity.append((year,omitted,m,len(use),gap))
                checks[m].append(-gap)
        for m in MODELS[1:]:
            a,b=gains[m],checks[m]
            decision.append((year,m,len(a),sum(z>1e-8 for z in a),min(a),max(a),len(b),
                             sum(z>1e-8 for z in b),min(b),max(b),int(min(a+b)>1e-8)))
    save(where,'targets','through date x p outside '+' '.join(MODELS)+' mono_lo mono_hi scale_lo scale_hi',detail)
    save(where,'score','through sample law n outside bias mae rmse maximum worst_date delta_mae_to_trail wins',score)
    save(where,'bands','through sample law n mean_width miss max_distance mean_distance',bands)
    save(where,'year_out','through omitted_year law n delta_mae_to_trail',sensitivity)
    save(where,'preference','through law regimes wins worst best deletions deletion_wins worst_after best_after pass',decision)
    save(where,'unscored','through date unavailable_pair unavailable_pool',excluded)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    args=p.parse_args()
    j,f=inputs()
    series=estimates(args.output,j,f)
    predict(args.output,series,f)
    print('Shape and prediction checks complete on',len(series),'eligible paired dates')


if __name__=='__main__':
    main()
