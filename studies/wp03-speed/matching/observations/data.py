"""US observations paired without bridging the two missing CPS transitions."""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
import csv
import hashlib
import math


ROOT = Path(__file__).resolve().parent
CAL = ROOT.parent.parent / 'calendar/data'
CPS = 'EE UE NE EU UU NU EN UN NN'.split()
VERSIONS = ('main','origin','lag2','hires','conditional')
SPLIT = {'train':('2001-01','2007-12'), 'crisis':('2008-01','2019-12'),
         'pandemic':('2020-01','2021-12'), 'recent':('2022-01','2025-09'),
         'restart':('2025-12','2026-11')}


def dates(a,b):
    while a<=b:
        yield a
        a=lag(a,-1)


def lag(t,k=1):
    y,m = divmod(12*int(t[:4])+int(t[5:])-1-k,12)
    return f'{y:04}-{m+1:02}'


def assert_frozen():
    for title in ('DESIGN.sha256','INPUTS.sha256'):
        for line in (ROOT/title).read_text().splitlines():
            first,last=line.split(maxsplit=1)
            if hashlib.sha256((ROOT/last).read_bytes()).hexdigest()!=first:
                raise ValueError(last)


def table(path, stamps, columns):
    out={}
    with path.open(newline='') as stream:
        rows=csv.DictReader(stream)
        assert rows.fieldnames==['month']+columns
        for row in rows:
            m=row.pop('month')
            assert m not in out and None not in row
            if '.' in row.values():
                assert set(row.values())=={'.'}
                out[m]=None
            else:
                out[m]={k:int(v) for k,v in row.items()}
                assert min(out[m].values())>0
    assert list(out)==list(dates(*stamps))
    return out


def inputs():
    assert_frozen()
    j=table(ROOT/'jolts.csv',('2000-12','2026-10'),['JTSJOL','JTSHIL'])
    f=table(CAL/'flows.csv',('1990-02','2026-11'),CPS)
    assert len(j)==311 and all(j.values())
    assert [m for m,r in f.items() if not r]==['2025-10','2025-11']
    return j,f


def source(row):
    return row['UE']+row['UU']+row['UN']


def destination(row):
    return row['EU']+row['UU']+row['NU']


@dataclass(frozen=True)
class Point:
    t:str
    offers:int
    stock:int
    hits:int
    risk:int
    denom_count:int=3

    @property
    def ratio(self): return Fraction(self.offers,self.stock)

    @property
    def rate(self): return Fraction(self.hits,self.risk)

    @property
    def x(self): return self.offers/self.stock

    @property
    def y(self): return self.hits/self.risk

    def boxes(self):
        v,u,z,n = self.offers,self.stock,self.hits,self.risk
        return ((v-.5)/(u+1.5), (v+.5)/(u-1.5),
                (z-.5)/(n+.5*(self.denom_count-2)), (z+.5)/(n-.5*(self.denom_count-2)))


def panel(j,f,version='main'):
    assert version in VERSIONS
    rows=[]
    omitted=[]
    for m in dates('2001-01','2026-11'):
        prev=lag(m,2 if version=='lag2' else 1)
        reason=[]
        if not f[m]: reason.append('transition')
        if not j.get(prev): reason.append('indicator')
        if not f[prev] and version!='origin': reason.append('denominator')
        if reason:
            omitted.append([version,m,prev,'+'.join(reason)])
            continue
        u=source(f[m]) if version=='origin' else destination(f[prev])
        units=source(f[m])
        conditional=version=='conditional'
        if conditional: units-=f[m]['UN']
        rows.append(Point(m,j[prev]['JTSHIL' if version=='hires' else 'JTSJOL'],
                          u,f[m]['UE'],units,3-int(conditional)))
    assert len(rows)+len(omitted)==311
    assert all(0<r.y<1 and r.x>0 for r in rows)
    return rows,omitted


def variants(rows):
    yield 'full',rows
    for k,(s,e) in SPLIT.items():
        yield k,[r for r in rows if s<=r.t<=e]
    yield 'ex2020_21',[r for r in rows if r.t[:4] not in ('2020','2021')]


def save(where,name,columns,rows):
    where.mkdir(parents=True,exist_ok=True)
    def value(x):
        if x is None: return ''
        if isinstance(x,float):
            assert math.isfinite(x), (name,x)
            s=f'{x:.12f}'
            return '0.000000000000' if s=='-0.000000000000' else s
        return x
    with (where/(name+'.csv')).open('w',encoding='utf8',newline='') as file:
        w=csv.writer(file,lineterminator='\n')
        w.writerow(columns.split())
        for row in rows:
            assert len(row)==len(columns.split()), (name,row)
            w.writerow([value(x) for x in row])
