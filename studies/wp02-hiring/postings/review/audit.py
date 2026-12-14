"""WP02-P, independent direct reconstruction from original country files."""
from pathlib import Path
import math,csv,statistics as st,sys,datetime as dt
from collections import defaultdict
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'upstream'
countries='AU CA DE FR GB US'.split()
S='Software Development'
I='Installation & Maintenance'
V='new postings','total postings'
B='Construction','Production & Manufacturing','Driving','Country'
day=dt.date(2020,2,1)
dates=set()
while day<dt.date(2026,12,1):
    dates.add(day.isoformat())
    day+=dt.timedelta(days=1)
q=lambda year:[str(year)+'-0'+m for m in '789']
windows={'main':(q(2022),q(2026)),'pre':(['2022-01','2022-02','2022-03'],q(2022)),
         'inclusive':(q(2022),['2022-10','2022-11']),
         'sep_oct':(q(2022),['2022-09','2022-10']),
         'no_marker':(q(2022),['2022-10'])}
results=defaultdict(list)
sector_sets=[]
for c in countries:
    series=defaultdict(dict)
    for file in ('sector','total'):
        with (root/(c+'_'+file+'.csv')).open() as f:
            src=csv.reader(f)
            next(src)
            for d,cc,x,z,w in src:
                if d not in dates:continue
                k=(z,w) if file=='sector' else (w,'Country')
                assert cc==c and d not in series[k] and k[0] in V,(d,c,cc,x,z,w)
                series[k][d]=float(x)
    sectors=set(k[1] for k in series)-{'Country'}
    sector_sets.append(sectors)
    assert len(series)==2*(len(sectors)+1)
    print(c,len(sectors),'non100',[(k,v['2020-02-01']) for k,v in series.items() if v.get('2020-02-01')!=100][:2])
    monthly={}
    for k,v in series.items():
        assert v.keys()==dates,(c,k,len(v))
        if min(v.values())<=0:
            dt0=[i for i in v if v[i]<=0]
            print('nonpositive',k,len(dt0),min(dt0),max(dt0),min(v.values()))
        sums=defaultdict(list)
        for t,x in v.items():sums[t[:7]].append(x)
        monthly[k]={m:math.log(st.fmean(vals)) for m,vals in sums.items() if st.fmean(vals)>0}
    for label,(a,b) in windows.items():
        for var in V:
            def change(s):
                m=monthly[var,s]
                return st.fmean(m[i] for i in b)-st.fmean(m[i] for i in a)
            for control in (I,)+B:
                if (var,control) in monthly:results[label,var,control].append(change(S)-change(control))
            if label in ('main','pre') and var==V[0]:
                print(c,label,*(round(x,7) for x in (change(S),change(I),change(S)-change(I))))
print('common sectors',len(set.intersection(*sector_sets)))
for key,v in results.items():
    if key[0] not in ('main','pre') and key[2]!=I: continue
    omit=[100*math.expm1(st.fmean(v[:i]+v[i+1:])) for i in range(len(v))]
    print(key,len(v),sum(x<0 for x in v),'neg',*(round(x,7) for x in [st.fmean(v),100*math.expm1(st.fmean(v)),min(omit),max(omit)]))

for m,a,b in [('main',-.3323445,-28.2759807),('pre',-.1694917,-15.5906217)]:
    v=results[m,V[0],I]
    assert len(v)==6 and max(v)<0
    assert abs(st.fmean(v)-a)<1e-7 and abs(100*math.expm1(st.fmean(v))-b)<1e-7
    for ctrl in B[:2]:
        print(m,ctrl,[(c,x) for c,x in zip(countries,results[m,V[0],ctrl]) if x>0])
with (root/'ai.csv').open() as f:
    data=list(csv.reader(f))[1:]
    for c in countries:
        days=[d for d,k,v in data if k==c]
        if days:print(c,len(days),min(days),max(days))
        else:print(c,'absent')
