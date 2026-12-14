"""WP02-P. Relative advertising intensities, timing and falsification."""
import argparse
import calendar
import csv
from collections import Counter
from itertools import product
from bisect import bisect_left
import json
from math import expm1, fsum, log
from pathlib import Path
from statistics import median

from prepare import ALL, DAYS, MARKETS, save

HERE=Path(__file__).resolve().parent
S='Software Development'
I='Installation & Maintenance'
C='Construction'
F='Production & Manufacturing'
D='Driving'
OFFICE=['Accounting','Administrative Assistance']
MEDIAN='Other common median'
CONTROLS=[I,C,F,D,ALL,MEDIAN,*OFFICE]
MONTHS=[f'{y}-{m:02}' for y in range(2020,2027) for m in range(1,13) if '2020-02'<=f'{y}-{m:02}'<='2026-11']
SERIES=['new','total']


def records(path):
    with path.open(encoding='utf-8',newline='') as f:
        yield from csv.DictReader(f)


def output(path,data):
    if not data:
        raise ValueError(f'empty table {path}')
    save(path,[{k:(f"{v:.10f}" if isinstance(v,float) else v) for k,v in row.items()} for row in data])


def average(values):
    return fsum(values)/len(values)


def pc(d):
    return 100*expm1(d)


def window(start,n=3):
    i=MONTHS.index(start)
    if n<1 or i+n>len(MONTHS):
        raise ValueError("window outside common support")
    return MONTHS[i:i+n]


def q3(year):
    return window(str(year)+'-07')


EARLY=window('2022-01')
BASE=q3(2022)
END=q3(2026)
NAMES={
    'main':(BASE,END), 'pre':(EARLY,BASE),
    'reverse':(END,BASE), '2021base':(q3(2021),END),
    '2022q1base':(EARLY,END), '2023base':(q3(2023),END),
    'final':(BASE,MONTHS[-3:]),
    'late_pre_back':(window('2022-09',2),BASE),
    'late_pre_forward':(window('2022-09',2),END),
    'oct_only':(BASE,window('2022-10',1)),
    'oct_nov':(BASE,window('2022-10',2)),
    'oct_nov_back':(window('2022-10',2),BASE),
    'oct_nov_forward':(window('2022-10',2),END),
    'event':(window('2022-09'),window('2022-12')),
    **{f'since_2022_to_{y}':(BASE,q3(y)) for y in range(2023,2026)},
    **{f'yoy_{y}':(q3(y-1),q3(y)) for y in range(2021,2027)},
    **{f'jan_jul_{y}':(window(f'{y}-01'),q3(y)) for y in [2021,2023,2024,2025,2026]}
}


def weekdays(month):
    first,n=calendar.monthrange(*map(int,month.split('-')))
    return Counter((first+i)%7 for i in range(n))


def load(folder=HERE/'data'):
    labels={r['sector']:r for r in records(folder/'categories.csv')}
    categories={k:sorted(r['label'] for r in labels.values() if r[k]=='1' and r['label']!=ALL)
                for k in MARKETS}
    spine={m:weekdays(m) for m in MONTHS}
    cells={}
    missing=[]
    for k in MARKETS:
        for r in records(folder/(k+'.csv')):
            t={'n':'new','t':'total'}[r['series']]
            s=labels[r['sector']]['label']
            m=r['month']
            day_counts=spine[m]
            key=(k,t,s,m)
            if key in cells or (s!=ALL and s not in categories[k]):
                raise ValueError('duplicate cell or invalid code')
            sums=[int(r[day]) for day in DAYS]
            if int(r['bad']):
                cells[key]=None
                missing.append(dict(market=k,series=t,sector=s,month=m,days=int(r['bad'])))
                continue
            if min(sums)<=0:
                raise ValueError('unmarked nonpositive monthly partial sum')
            # Position zero is the daily mean, then Monday through Sunday.
            cells[key]=[sum(sums)/(100*sum(day_counts.values()))]+[
                     sums[i]/(100*day_counts[i]) for i in range(7)]
        if any((k,t,s,m) not in cells for t,s,m in product(SERIES,categories[k]+[ALL],MONTHS)):
            raise ValueError("incomplete panel")
    return categories,cells,missing


def delta(cells,k,t,s,baseline,end,day=0):
    def value(months):
        v=[cells[k,t,s,m] for m in months]
        if None in v:
            return None
        return average([log(x[day]) for x in v])
    a,b=value(baseline),value(end)
    return b-a if a is not None and b is not None else None


def percentile(values,v):
    # Mid-distribution percentile. Repeated changes split ties with the focal.
    return 100*(sum(x<v for x in values)+sum(x==v for x in values)/2)/len(values)


def compare(cells,common,k,t,s,b,e,day):
    if s==MEDIAN:
        others=[delta(cells,k,t,name,b,e,day) for name in common if name!=S]
        return median(others) if None not in others else None
    if (k,t,s,b[0]) not in cells:
        return None
    return delta(cells,k,t,s,b,e,day)


def summarize(rows,base):
    dif=[r['dlog'] for r in rows]
    if not dif:
        raise ValueError('no market support')
    n=len(dif)
    val=average(dif)
    loo=[average(dif[:i]+dif[i+1:]) for i in range(n)] if n>=2 else []
    return dict(**base,markets='+'.join(r['market'] for r in rows),n=n,negative=sum(x<0 for x in dif),
                dlog=val,pct=pc(val),software_pct=pc(average([r['software_log'] for r in rows])),
                comparator_pct=pc(average([r['comparator_log'] for r in rows])),
                loo_min_pct=pc(min(loo)) if loo else None,loo_max_pct=pc(max(loo)) if loo else None)


def contrast(cells,common,name,b,e,t,s,day):
    base=dict(window=name,start=b[0],start_last=b[-1],end=e[0],end_last=e[-1],series=t,
              comparator=s,weekday=(DAYS[day-1] if day else 'all'))
    rows=[]
    for k in MARKETS:
        a=delta(cells,k,t,S,b,e,day)
        c=compare(cells,common,k,t,s,b,e,day)
        if a is None or c is None:
            continue
        rows.append(dict(**base,market=k,software_log=a,comparator_log=c,dlog=a-c,
                         software_pct=pc(a),comparator_pct=pc(c),pct=pc(a-c)))
    return rows,summarize(rows,base) if rows else None


def timing(cells):
    """Fixed lags per sector-market. Independent across sectors or shared."""
    table=[]
    def shifted(months,lag):
        start=MONTHS.index(months[0])-lag
        if start<0:
            raise ValueError('lag support')
        return MONTHS[start:start+len(months)]
    for case in ['main','pre']:
        b,e=NAMES[case]
        for k in MARKETS:
            for a,l in product(range(4),repeat=2):
                start,finish=shifted(b,a),shifted(e,a)
                start_c,finish_c=shifted(b,l),shifted(e,l)
                ds=delta(cells,k,'new',S,start,finish)
                dc=delta(cells,k,'new',I,start_c,finish_c)
                table.append(dict(window=case,market=k,soft_lag=a,install_lag=l,dlog=ds-dc,pct=pc(ds-dc)))
    return table


def distance_to_zero(by_country):
    """Nearest attainable absolute mean using independent finite choices.

    A convex hull crossing zero does not establish that zero is attainable.
    Split the six markets into two sets and match their sorted partial sums.
    """
    half=len(by_country)//2
    left=[fsum(items) for items in product(*by_country[:half])]
    right=sorted(fsum(items) for items in product(*by_country[half:]))
    if not left or not right:
        raise ValueError('missing lag choices')
    return min(abs(x+right[j]) for x in left
               for pos in [bisect_left(right,-x)] for j in [pos-1,pos]
               if 0<=j<len(right))/len(by_country)


def identification(lags):
    out=[]
    for case in ['main','pre']:
        sample=[r for r in lags if r['window']==case]
        for model in ['same_month','uniform_lag','same_by_market','different']:
            if model=='uniform_lag':
                vals=[average([r['dlog'] for r in sample if r['soft_lag']==r['install_lag']==lag])
                      for lag in range(4)]
                lo,hi=min(vals),max(vals)
                distance=min(map(abs,vals))
            else:
                def ok(r):
                    a,b=r['soft_lag'],r['install_lag']
                    return model=='different' or (model=='same_by_market' and a==b) or a==b==0
                by_country=[[r['dlog'] for r in sample if r['market']==k and ok(r)] for k in MARKETS]
                lo,hi=[average([fun(v) for v in by_country]) for fun in (min,max)]
                distance=distance_to_zero(by_country)
            for cap in [0,.025,.05,.1,.2,.4]:
                # cap concerns the change in the *relative* factor, in log units.
                out.append(dict(window=case,lag=model,log_cap=cap,lower_log=lo-cap,upper_log=hi+cap,
                                lower_pct=pc(lo-cap),upper_pct=pc(hi+cap),
                                smallest_log_cap_allowing_zero=distance,zero_attainable=int(cap>=distance)))
    return out


def run(dest,folder=HERE/'data'):
    cats,cells,missing=load(folder)
    common=sorted(set.intersection(*(set(xs) for xs in cats.values())))
    dest.mkdir(parents=True,exist_ok=True)
    output(dest/'suppressed.csv',missing)
    results,summary,days=[],[],[]
    for name,(b,e) in NAMES.items():
        for t in SERIES:
            for s in CONTROLS:
                rows,avg=contrast(cells,common,name,b,e,t,s,0)
                if avg:
                    summary.append(avg)
                    results+=rows
                if name in ('main','pre'):
                    for day in range(1,8):
                        _,alt=contrast(cells,common,name,b,e,t,s,day)
                        if alt:
                            days.append(alt)
    output(dest/'markets.csv',results)
    output(dest/'windows.csv',summary)
    output(dest/'weekday.csv',days)
    ranks,detail=[],[]
    for name in ('main','pre'):
        b,e=NAMES[name]
        for k,t in product(MARKETS,SERIES):
            observed={s:delta(cells,k,t,s,b,e) for s in cats[k]}
            if any(v is None for v in observed.values()):
                raise ValueError("rank frame must be complete")
            for s,v in observed.items():
                detail.append(dict(window=name,market=k,series=t,sector=s,dlog=v,pct=pc(v),
                                   percentile=percentile(observed.values(),v)))
            ranks.append(dict(window=name,market=k,series=t,n_sectors=len(observed),
                         percentile=percentile(observed.values(),observed[S]),
                         n_lower=sum(x<observed[S] for x in observed.values()),
                         n_tied=sum(x==observed[S] for x in observed.values())))
    output(dest/'ranks.csv',ranks)
    output(dest/'changes.csv',detail)
    paths=[]
    for t,k in product(SERIES,MARKETS):
        def level(s,m):
            return cells[k,t,s,m][0]
        def rel(m):
            return log(level(S,m)/level(I,m))
        baseline=average([rel(m) for m in BASE])
        for m in MONTHS:
            paths.append(dict(month=m,market=k,series=t,software=level(S,m),installation=level(I,m),
                              national=level(ALL,m),log_ratio=rel(m),rebased=100+pc(rel(m)-baseline)))
    output(dest/'paths.csv',paths)
    rolling=[]
    for j in range(len(MONTHS)-8):
        b,e=MONTHS[j:j+3],MONTHS[j+6:j+9]
        for t in SERIES:
            _,avg=contrast(cells,common,'rolling',b,e,t,I,0)
            if not avg or avg['n']!=6:
                raise ValueError('incomplete focal calendar')
            rolling.append(avg)
    output(dest/'rolling.csv',rolling)
    lags=timing(cells)
    output(dest/'lags.csv',lags)
    output(dest/'identified.csv',identification(lags))
    keyword={(r['market'],r['month']):float(r['mean_pct']) for r in records(folder/'keyword.csv')}
    output(dest/'mentions.csv',[dict(market=k,**{'q3_'+str(y):average([keyword[k,m] for m in q3(y)])
                for y in range(2020,2027)}) for k in MARKETS])
    # Retrospective measurement check. October-to-May is borrowed from
    # Woessner and Bernard (2026), not a newly identified policy effect.
    checks=[]
    for year in range(2019,2026):
        x,y=f'{year}-10',f'{year+1}-05'
        values=[keyword[k,y]-keyword[k,x] for k in MARKETS]
        ca=MARKETS.index('CA')
        other=[n for i,n in enumerate(values) if i!=ca]
        checks.append(dict(start=x,end=y,canada_start=keyword['CA',x],canada_end=keyword['CA',y],
                           canadian_change_pp=values[ca],other_mean_pp=average(other),
                           difference_pp=values[ca]-average(other),other_min=min(other),other_max=max(other)))
    output(dest/'disclosure.csv',checks)
    diagnostics={}
    for name in ('main','pre'):
        def stable(s):
            x=[r for r in summary if r['window']==name and r['comparator']==s]
            return len(x)==2 and all(r['n']==6 and r['loo_max_pct']<0 for r in x)
        main=[r for r in summary if r['window']==name and r['series']=='new' and r['comparator']==I][0]
        diagnostics[name]=dict(primary_pct=round(main['pct'],8),
                               stable=all(stable(s) for s in (I,C,F)),
                               log_cap_4cells=round(abs(main['dlog'])/4,8))
    diagnostics.update(months=len(MONTHS),common_sectors=len(common),
                       sectors={k:len(v) for k,v in cats.items()},suppressed_months=len(missing),
                       nonpositive_days=sum(x['days'] for x in missing),
                       source_rows=sum(int(r['rows']) for r in records(folder/'support.csv')))
    (dest/'checks.json').write_text(json.dumps(diagnostics,indent=2,sort_keys=True)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,default=HERE/'results')
    run(p.parse_args().out)
