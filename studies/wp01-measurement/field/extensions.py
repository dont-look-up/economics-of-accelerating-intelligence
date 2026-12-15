"""Exploratory restrictions motivated by the results. See amendment.md."""
from argparse import ArgumentParser
from collections import namedtuple
import csv
from fractions import Fraction as Q
from itertools import permutations
from math import gcd
from pathlib import Path

import destinations as d
import lp

Cell=namedtuple('Cell','occ any top y chosen frequency')

# (few/monthly, weekly, daily) with y in 1/26 minute.
# Within each frequency category and top code take the smallest and
# largest possible daily minutes, filling by mixtures. For the first
# category this spans few times and monthly.
SUPPORT=[(3,45,36,108),(39,195,468,468),(195,975,2340,2340)]
FREQ=dict(daily=16,weekly=35,ever=64)  # E.2 all workers, Any (a–c), percent


def expanded(groups):
    return [Cell(g,s,t,y,k,f) for g in groups for f,(a,b,h,j) in enumerate(SUPPORT)
            for s,t,y,k in [(0,0,0,0)]+[(1,t,y,k) for t,y in sorted(set(
                [(0,a),(0,b),(1,h),(1,j)])) for k in (0,1)]]


def benefits():
    with (d.ROOT/'additional.csv').open(encoding='utf-8') as f:
        return {r['cell']:{k:int(v) for k,v in r.items() if k!='cell'}
                for r in csv.DictReader(f)}


def matrix(resolution=1,allcols=False,minimum=False,frequency=None,top=90):
    data=d.load()
    cells,A,b,names=d.build(data,resolution=resolution,
        extension=None if frequency is None else expanded)
    def add(tag,r):
        g=gcd(*r) or 1
        A.append([j//g for j in r])
        b.append(0)
        names.append(tag)
    if allcols:
        vals=benefits()
        for k,mid in vals['all'].items():
            for s in (-1,1):
                add(f'margin.{k}.{s}',[s*(vals[v.occ][k]-mid)-resolution for v in cells])
    if minimum:
        for g in data:
            if g!='all':
                add(f'floor.{g}',[1-100*(v.occ==g) for v in cells])
    if frequency is not None:
        # Frequency f=0 when use is below weekly, f=1 weekly and f=2 daily.
        # There is a common positive respondent mass R with all of
        # L_i R <= mass_i <= U_i R iff mass_i/U_i <= mass_j/L_j for all i,j.
        assert frequency in (0,1)
        level={'daily':2,'weekly':1,'ever':0}
        for i,j in permutations(FREQ,2):
            add(f'common.{i}.{j}',[(2*FREQ[j]-frequency)*(v.frequency>=level[i])
                                  -(2*FREQ[i]+frequency)*(v.frequency>=level[j])
                                  for v in cells])
    if top not in (60,90,120):
        raise ValueError('top bracket')
    weights=[v.y*(top//30 if v.top else 3) for v in cells]
    A[names.index('scale')]=weights
    return cells,A,b,names,weights


def runs():
    for top in (60,120):
        yield f'top_{top}',dict(top=top)
    yield 'floor',dict(minimum=True)
    for w in (0,1):
        yield f'all_E3_{w}',dict(allcols=True,resolution=w)
        yield f'E2_{w}',dict(frequency=w,resolution=w)
        yield f'all_E3_E2_{w}',dict(allcols=True,frequency=w,resolution=w)
    yield 'all_E3_E2_floor',dict(frequency=1,allcols=True,minimum=True)


def run(out,cached=None):
    out.mkdir(exist_ok=True,parents=True)
    rows,certs=[],[]
    previous={}
    if cached is not None:
        with cached.open(encoding='utf-8') as f:
            for z in csv.DictReader(f):
                previous.setdefault(z['key'],[]).append((z['kind'],z['index'],z['value']))
    for case,params in runs():
        cells,A,b,names,weights=matrix(**params)
        ends=[]
        for direction in ('lo','hi'):
            key=case+'.'+direction
            c=[w*(i.chosen==(direction=='hi')) for i,w in zip(cells,weights)]
            if cached is None:
                val,x,y,steps=lp.optimize(c,A,b)
                cert=[('worker',str(i),str(v)) for i,v in enumerate(x) if v]+[
                    ('bound',names[i],str(v)) for i,v in enumerate(y) if v]
            else:
                cert=previous.pop(key)
                x,y=[Q()]*len(c),[Q()]*len(A)
                for kind,index,v in cert:
                    if kind=='worker': x[int(index)]=Q(v)
                    elif kind=='bound': y[names.index(index)]=Q(v)
                    else: raise ValueError('bad record')
                val=lp.check(c,A,b,x,y)
            certs.extend(dict(key=key,kind=t,index=i,value=v) for t,i,v in cert)
            # Both saver groups have positive lower shares and strictly
            # positive minutes. Optimum zero iff only the origin is feasible.
            if val==0 and not sum(x):
                ends.append(None)
            elif sum(a*w for a,w in zip(x,weights))!=1 or val<=0 or val>1:
                raise ArithmeticError('normalization')
            else:
                ends.append(val if direction=='hi' else 1-val)
        if (ends[0] is None)!=(ends[1] is None) or (ends[0] is not None and ends[0]>ends[1]):
            raise ArithmeticError('support inconsistent')
        rows.append(dict(case=case,feasible=int(ends[0] is not None),
                         minimum_pct=d.display(ends[0]),maximum_pct=d.display(ends[1])))
    if previous: raise ValueError('obsolete certificate')
    d.dump(out/'extensions.csv',rows)
    d.dump(out/'extra-proofs.csv',certs)


if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('--out',type=Path,default=d.ROOT/'results')
    p.add_argument('--verify',action='store_true')
    a=p.parse_args()
    run(a.out,d.ROOT/'results/extra-proofs.csv' if a.verify else None)
