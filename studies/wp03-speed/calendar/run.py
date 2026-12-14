"""Reproduce the calendar experiment and optionally export every contrast."""
from collections import defaultdict
from csv import DictWriter
from io import StringIO
from math import fsum
from statistics import median
import argparse

from flows import (HERE, FIRST, LAST, HORIZONS, MODES, METRICS, EPS, entries, months,
                   kernels, precompute, schedule, contrasts, forecasts, scores)


def table(name, rows, write=False):
    """Compare all displayed cells. Units are documented in README.md."""
    rows=list(rows)
    out=StringIO(newline='')
    writer=DictWriter(out,fieldnames=rows[0].keys(),lineterminator='\n')
    writer.writeheader()
    for row in rows:
        def fmt(x):
            if not isinstance(x,float):
                return x
            return f'{x:.10f}' if abs(x)>=.5e-10 else '0.0000000000'
        writer.writerow({k:fmt(x) for k,x in row.items()})
    file=HERE/'results'/f'{name}.csv'
    if write:
        file.parent.mkdir(exist_ok=True,parents=True)
        file.write_bytes(out.getvalue().encode('utf-8'))
    elif file.read_bytes()!=out.getvalue().encode('utf-8'):
        raise AssertionError(f'changed output {name}')
    print(f'{name} {len(rows)} rows')


def describe(series,dates):
    lo,hi=min(series),max(series)
    return dict(n=len(series),mean=fsum(series)/len(series),median=median(series),
                minimum=lo,min_start=dates[series.index(lo)] if hi-lo>EPS else '',
                maximum=hi,max_start=dates[series.index(hi)] if hi-lo>EPS else '',
                negative=sum(t < -EPS for t in series),zero=sum(abs(t)<=EPS for t in series),
                positive=sum(t > EPS for t in series))


def run(write=False,full=False):
    observed=entries()
    dates=months(FIRST,LAST)
    counts=[observed[m] for m in dates]
    starts=dates[:-118]
    if len(starts)!=251:
        raise ValueError('unexpected sample size')
    primary=[dict(start=m) for m in starts]
    summary,allrows=[],[]
    forecast=list(forecasts(counts,dates))
    table('forecast',forecast,write)
    table('loss',scores(forecast),write)
    worst=0.
    n=0
    for mode in MODES:
        wait,stats=precompute(kernels(counts,mode),mode=='exit_as_job')
        for h in HORIZONS:
            grid=defaultdict(list)
            for j,row in enumerate(primary):
                for d,alignment,delta,base,fast,err in contrasts(wait,stats,j,h):
                    worst=max(worst,err)
                    n+=1
                    grid[d,alignment].append(delta)
                    if full:
                        allrows.append(dict(start=starts[j],mode=mode,age=h,
                                            duration=d,alignment=alignment,**dict(zip(METRICS,delta))))
                    if h==60 and d==12 and alignment=='midpoint':
                        if mode=='calendar':
                            for k,metric in enumerate(METRICS):
                                row['slow_'+metric]=base[k]
                                row['fast_'+metric]=fast[k]
                                row['gap_'+metric]=delta[k]
                        else:
                            for key,x in [('slow',base),('fast',fast),('gap',delta)]:
                                row[mode+'_'+key]=x[0]
                    if mode=='constant' and max(map(abs,delta[:5]))>EPS:
                        raise ArithmeticError('calendar-free fixed-age means must be invariant')
            for (d,a),data in grid.items():
                for m,series in zip(METRICS,zip(*data)):
                    summary.append(dict(mode=mode,age=h,duration=d,alignment=a,
                                        metric=m,**describe(series,starts)))
        if mode=='calendar':
            low=min(range(len(primary)),key=lambda i:primary[i]['gap_wait'])
            high=max(range(len(primary)),key=lambda i:primary[i]['gap_wait'])
            selected=[0,len(primary)//2,len(primary)-1,low,high]
            paths=[]
            for j in sorted(set(selected)):
                slow=schedule(wait,stats,j,60,0,60)[1]
                fast=schedule(wait,stats,j,12,24,60)[1]
                for t,(x,y) in enumerate(zip(slow,fast)):
                    paths.append(dict(start=starts[j],index=t+1,month=dates[j+t],
                                      slow=x,fast=y,gap=y-x))
            table('paths',paths,write)
    if n!=45180 or len(summary)!=1440:
        raise AssertionError('missing combinations')
    table('summary',summary,write)
    table('primary',primary,write)
    if full:
        table('expanded/contrasts',allrows,True)
    print(f'{n} paired comparisons. Maximum absolute path identity residual {worst:.3g}')


if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('--write',action='store_true',help='replace archived tables')
    args.add_argument('--full',action='store_true',help='also export a long CSV of all gaps')
    run(**vars(args.parse_args()))
