"""Compress daily Hiring Lab files to lossless monthly sufficient statistics.

Prices or raw posting numbers are not present. The index is in hundredths,
with seven non-overlapping sums for weekday sensitivity. Never add different
occupations' indices or add stocks and recent postings to one another.
"""
import argparse
import calendar
import csv
from collections import Counter, defaultdict
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]/'shared/data'))
from source import checked  # noqa: E402

MARKETS = 'AU CA DE FR GB US'.split()
SERIES = {'new postings':'new','total postings':'total'}
START, END, STOP = date(2020,2,1), date(2026,12,4), date(2026,12,1)
DAYS = ['mon','tue','wed','thu','fri','sat','sun']
ALL = 'National index'


def save(path,rows):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def consecutive(start,end):
    return [start+timedelta(days=i) for i in range((end-start).days+1)]


def rows(path,heading):
    with path.open(encoding='utf-8-sig',newline='') as f:
        data=csv.reader(f)
        if next(data)!=heading.split(','):
            raise ValueError(f"{path.name}: schema changed")
        yield from data


def hundredths(v):
    whole,_,digits=v.partition('.')
    if len(digits)>2 or (digits and not digits.isdigit()) or not whole.removeprefix('-').isdigit():
        raise ValueError("precision changed")
    return (-1 if whole.startswith('-') else 1)*(100*abs(int(whole))+int(digits.ljust(2,'0')))


def scan(folder,cc):
    """The daily spine and duplicates are checked before any date restriction."""
    dates = consecutive(START,END)
    pos = {d.isoformat():i for i,d in enumerate(dates)}
    empty = [None]*len(dates)
    data = defaultdict(lambda:empty.copy())
    stats = []
    issues = []
    for kind,fields in [('sector','indeed_job_postings_index,variable,display_name'),
                        ('total','indeed_job_postings_index_SA,indeed_job_postings_index_NSA,variable')]:
        name=cc+'_'+kind+'.csv'
        n=0
        for dt,market,val,x,y in rows(checked(folder,name),'date,jobcountry,'+fields):
            if market!=cc or dt not in pos:
                raise ValueError('unexpected market or date')
            series,sector = (SERIES[x],y) if kind=='sector' else (SERIES[y],ALL)
            if not sector or (kind=='sector' and sector==ALL):
                raise ValueError('invalid label')
            i=pos[dt]
            obs=data[series,sector]
            if obs[i] is not None:
                raise ValueError('duplicate date')
            units=hundredths(val)
            if not i and units!=10000:
                raise ValueError("normalization changed")
            if units<=0:
                issues.append(dict(market=cc,date=dt,series=series,sector=sector,value=val))
            obs[i]=units
            n+=1
        stats.append(dict(market=cc,source=kind,rows=n))
    if {s for t,s in data if t=='new'}!={s for t,s in data if t=='total'}:
        raise ValueError('series label disagreement')
    months=defaultdict(list)
    for i,d in enumerate(dates):
        if d<STOP:
            months[d.strftime('%Y-%m')].append((i,d.weekday()))
    summary=[]
    for (t,s),obs in sorted(data.items()):
        if None in obs:
            raise ValueError(f"{cc}, {t}, {s}: gaps. Revisit eligibility before analysis")
        for m,days in months.items():
            n=calendar.monthrange(*map(int,m.split('-')))[1]
            if len(days)!=n:
                raise ValueError("incomplete calendar month")
            sums=[0]*7
            for i,day in days:
                sums[day]+=obs[i]
            summary.append(dict(month=m,series=t,sector=s,
                         bad=sum(obs[i]<=0 for i,_ in days),**dict(zip(DAYS,sums))))
    return summary,stats,issues


def ai(folder,dest):
    by_month=defaultdict(list)
    days=consecutive(date(2019,1,1),date(2026,10,31))
    times={d.isoformat():d for d in days}
    seen=set()
    for dt,k,val in rows(checked(folder,'ai.csv'),'date,jobcountry,AI_share_postings'):
        if k not in MARKETS:
            continue
        if dt not in times or (k,dt) in seen or not 0<=Decimal(val)<=100:
            raise ValueError('invalid aggregate AI share')
        seen.add((k,dt))
        by_month[k,dt[:7]].append(Decimal(val))
    if len(seen)!=len(days)*len(MARKETS):
        raise ValueError("AI tracker gaps, cannot average")
    save(dest/'keyword.csv',[dict(market=k,month=m,n=len(v),mean_pct=f"{sum(v)/len(v):.10f}")
         for (k,m),v in sorted(by_month.items())])


def main(folder,dest):
    stats,problems=[],[]
    examples={label:titles for label,titles in rows(checked(folder,'jobs.csv'),'sector,job_titles')}
    panels={}
    for c in MARKETS:
        series,counts,errors=scan(folder,c)
        panels[c]=series
        stats+=counts
        problems+=errors
    coverage={c:{r['sector'] for r in panel} for c,panel in panels.items()}
    codes={s:i for i,s in enumerate(sorted(set.union(*coverage.values())))}
    for c,panel in panels.items():
        for r in panel:
            r['sector']=codes[r['sector']]
            r['series']=r['series'][0]
        save(dest/(c+'.csv'),panel)
    save(dest/'categories.csv',[dict(sector=i,label=s,example=examples.get(s,''),
         **{c:int(s in coverage[c]) for c in MARKETS}) for s,i in codes.items()])
    save(dest/'support.csv',stats)
    save(dest/'nonpositive.csv',problems)
    ai(folder,dest)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    p.add_argument('destination',type=Path)
    a=p.parse_args()
    main(a.folder,a.destination)
