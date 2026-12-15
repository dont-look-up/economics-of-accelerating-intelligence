"""Post-comparison extraction audit on locally held archives.

Run python3 -B physical.py path/to/study path/to/raw
Never writes data. Only summary checks are reported.
"""
from pathlib import Path
from collections import defaultdict,Counter
from decimal import Decimal
import csv
import gzip
import sys
import hashlib

root,raw=map(Path,sys.argv[1:])
uses='HFCE NPISH GGFC GFCF INVNT DPABR'.split()
years=('2019','2022')
checks=Counter()


def check(label,a,b):
    if a!=b:
        raise ValueError((label,a,b))
    checks[label]+=1


def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def integer(t,factor=10000):
    q=Decimal(t)*factor
    assert q==q.to_integral_exact()
    return int(q)


def dollar(t):
    if t=='0':
        return 0
    a,b,c=t.partition('.')
    if len(c)>4 or 'E' in t or 'e' in t:
        return integer(t)
    if a.startswith('-'):
        return -(int(a[1:])*10000+int((c+'0000')[:4]))
    return int(a)*10000+int((c+'0000')[:4])


def bucket(label):
    a,k=label.split('_',1)
    return a+'_'+('E' if k=='C26' else 'M' if k.startswith('C') else 'R')


def sdmx():
    obs={}
    wanted={'VALU':('USD','6'),'LABR':('USD','6'),'EMPN':('PS','3'),'VALU_EMPN':('USD_PS','0')}
    for dataset in ['tim','tiva']:
        with gzip.open(raw/('oecd_'+dataset+'.csv.gz'),'rt',encoding='utf-8-sig',newline='') as f:
            for r in csv.DictReader(f):
                m=r['MEASURE']
                if (r['TIME_PERIOD'] not in years or m not in wanted
                    or r['COUNTERPART_AREA']!='W' or r['FREQ']!='A'
                    or wanted[m]!=(r['UNIT_MEASURE'],r['UNIT_MULT'])):
                    continue
                k=(r['TIME_PERIOD'],r['REF_AREA'],r['ACTIVITY'],m)
                assert k not in obs
                obs[k]=r['OBS_VALUE']
    return obs


def upstream(y,obs):
    d=root/'data'/y
    acc=read(d/'accounts.csv')
    labs=[r['node'] for r in acc]
    loc={z:j for j,z in enumerate(labs)}
    areas={v.split('_')[0] for v in labs}
    n=len(labs)
    Z=[[0]*n for _ in range(n)]
    investment=defaultdict(int)
    totals=defaultdict(int)
    def crosswalk(s):
        a,k=s.split('_',1)
        return [(a,z) for z in ('_T',k)]+([(a,'C')] if k.startswith('C') else [])
    with (raw/(y+'_SML.csv')).open(encoding='utf-8-sig',newline='') as f:
        rows=csv.reader(f)
        h=next(rows)
        assert len(h)==4538 and h[-1]=='OUT' and len(set(h[1:]))==4537
        detail=h[1:4051]
        assert {v.split('_',1)[0] for v in detail}==areas
        codes=Counter(v.split('_',1)[1] for v in detail)
        assert len(codes)==50 and set(codes.values())=={81}
        dest=[loc[bucket(v)] for v in detail]
        use=[v.split('_',1) for v in h[4051:-1]]
        assert set(tuple(x) for x in use)=={(a,u) for a in areas for u in uses}
        for key in detail:
            line=next(rows)
            assert len(line)==len(h) and key==line[0]
            i=loc[bucket(key)]
            z=Z[i]
            for j,t in zip(dest,line[1:4051]):
                z[j]+=dollar(t)
            a,k=key.split('_',1)
            for (b,u),t in zip(use,line[4051:-1]):
                w=dollar(t)
                totals[i,u]+=w
                if u=='GFCF' and k=='C26':
                    investment[a,b]+=w
            totals[i,'out']+=dollar(line[-1])
        for label in ('TLS','VA','OUT'):
            v=next(rows)
            assert v[0]==label
            for j,t,key in zip(dest,v[1:4051],detail):
                num=dollar(t)
                totals[j,'column'+label]+=num
                for unit in crosswalk(key):
                    totals[unit,label]+=num
        assert next(rows,None) is None
    for f0 in 'EMR':
        for r in read(d/('z_'+f0+'.csv')):
            i=loc[r['supplier']]
            for j,key in enumerate(labs):
                check('interindustry',Z[i][j],int(r[key]))
    for r in read(d/'investment.csv'):
        for b in areas:
            check('investment',investment[r['supplier'],b],int(r[b]))
    for i,r in enumerate(acc):
        a,g=r['node'].split('_')
        for k in uses+['out']:
            check('row_totals',totals[i,k],int(r[k]))
        for col in ('VA','TLS','OUT'):
            check('primary_columns',totals[i,'column'+col],int(r[col.lower()]))
        for m,s in (('EMPN','emp_100'),('LABR','pay_usd100k')):
            base=[obs.get((y,a,k,m)) for k in ('C26','C','_T')]
            if base==[None]*3:
                check('missing',r[s],'')
            else:
                e,c,total=[integer(t,10) for t in base]
                check('labour',int(r[s]),dict(E=e,M=c-e,R=total-c)[g])
    fails=Counter()
    for r in read(d/'concordance.csv'):
        a,k=r['area'],r['industry']
        u=totals[(a,k),'VA']
        t=totals[(a,k),'TLS']
        v=integer(obs[y,a,k,'VALU'])
        for col,truth in [('icio_usd100',u),('tiva_usd100',v),('tax_usd100',t),
                          ('difference_usd100',u-v),('tax_adjusted_gap_usd100',u+t-v)]:
            check('concordance',int(r[col]),truth)
        n0=50 if k=='_T' else sum(x.startswith('C') for x in codes) if k=='C' else 1
        for tag,extra in (('',0),('tax_',t)):
            count=2*n0 if tag else n0
            ok=2*abs(u+extra-v)<=count+10
            check('agreement',ok,bool(int(r[tag+'compatible'])))
            fails[tag+'fails']+=int(not ok)
    print(y,'failed value comparisons',fails['fails'],'after adding input product taxes',fails['tax_fails'])
    maroc=lambda m:obs[y,'MAR','C26',m]
    print('MAR C26, raw TiM EMPN thousands',maroc('EMPN'),'LABR USD millions',maroc('LABR'),
          'VALUE/person USD',maroc('VALU_EMPN'))
    print('independent TiVA VALU/person USD',
          format(Decimal(obs[y,'MAR','C26','VALU'])*1000/Decimal(maroc('EMPN')),'.2f'))


if not __debug__:
    raise SystemExit('Use assertions')
for s in (root/'RAW.sha256').read_text().splitlines():
    h,name=s.split(maxsplit=1)
    check('hash',hashlib.sha256((raw/name).read_bytes()).hexdigest(),h)
a=sdmx()
for y in years:
    upstream(y,a)
for k,v in sorted(checks.items()):
    print(k,v)
print('post-comparison input check complete')
