"""Additional Danish bounds. Time measured in 1/26 minute units."""
from argparse import ArgumentParser
from collections import namedtuple
import csv
from fractions import Fraction as Q
from math import gcd
from pathlib import Path
import lp

ROOT=Path(__file__).resolve().parent
EVENTS=('different','same','breaks','leisure')
SCALE=480*26
V=namedtuple('Cell','occ any top y chosen')
SUPPORT=[(0,3),(0,975),(1,36),(1,2340)]  # 7.5/65, 37.5, 90/65, 90


def load():
    with (ROOT/'reported.csv').open(encoding='utf-8') as f:
        rows=list(csv.DictReader(f))
    data={r['cell']:{k:int(v) for k,v in r.items() if k!='cell'} for r in rows}
    if len(data)!=len(rows) or len(data)!=12 or 'all' not in data:
        raise ValueError('check group definitions')
    return data


def build(data,target='different',resolution=1,joint='all',scope=None,extension=None):
    if target not in EVENTS or resolution not in (0,1,10):
        raise ValueError('design')
    if joint=='row':
        groups=[scope]
    elif joint in ('single','all'):
        groups=[g for g in data if g!='all']
    else:
        raise ValueError('design scope')
    specs=groups if joint=='row' else groups+['all']
    cells=[]
    for g in groups:
        cells.append(V(g,0,0,0,0))
        cells.extend(V(g,1,t,y,n) for t,y in SUPPORT for n in (0,1))
    if extension is not None:
        cells=extension(groups)
    A,b,rows=[],[],[]

    def add(tag,row,rhs=0):
        g=gcd(*row,rhs) or 1
        A.append([i//g for i in row])
        b.append(rhs//g)
        rows.append(tag)

    def measured(v,k):
        if k=='saves':
            return v.any,1
        if k=='top':
            return v.top,1
        if k=='time':
            return v.y,SCALE
        return v.chosen,v.any

    for g in specs:
        d=data[g]
        if not sum(2*d[k]-resolution for k in EVENTS)>=2000:
            raise ValueError('coverage of at least one allocation would need separate treatment')
        for k in ('saves','top','time',target):
            for s in (-1,1):
                def entry(v):
                    if g!='all' and v.occ!=g:
                        return 0
                    num,den=measured(v,k)
                    return s*(2000*num-(2*d[k]+s*resolution)*den)
                add(f'{g}.{k}.{s}',[entry(v) for v in cells])
    if joint=='all':
        for k in EVENTS:
            if k==target: continue
            for s in (-1,1):
                # Overlap permitted. A feasible overall incidence must lie
                # both in the aggregate interval and the weighted row ranges.
                add(f'joint.{k}.{s}',[v.any*(s*(data[v.occ][k]-data['all'][k])-resolution)
                                     for v in cells])
    add('scale',[v.y for v in cells],1)
    return cells,A,b,rows


def objective(cells,direction):
    if direction=='hi':
        return [v.y*v.chosen for v in cells]
    if direction=='lo':
        return [v.y*(1-v.chosen) for v in cells]
    raise ValueError('direction')


def direct(d,k):
    """One-row formula at the reported centers using the extrema in each bin."""
    n=Q(d['saves'],1000)
    top=Q(d['top'],1000)
    m=Q(d['time']*SCALE,1000)
    b=n*Q(d[k],1000)
    def large(z):
        return 2340*min(z,top)+975*max(0,z-top)
    def small(z):
        return 3*min(z,n-top)+36*max(0,z-(n-top))
    if not small(n)<=m<=large(n):
        raise ValueError('impossible centers')
    return max(small(b),m-large(n-b))/m, min(large(b),m-small(n-b))/m


def solve(cells,A,b,rows,direction,cert=None):
    c=objective(cells,direction)
    if cert is None:
        val,x,y,steps=lp.optimize(c,A,b)
        cert=[('worker',str(i),str(v)) for i,v in enumerate(x) if v]+[
              ('bound',rows[i],str(v)) for i,v in enumerate(y) if v]
    else:
        x,y=[Q()]*len(c),[Q()]*len(A)
        for kind,index,v in cert:
            if kind=='worker': x[int(index)]=Q(v)
            elif kind=='bound': y[rows.index(index)]=Q(v)
            else: raise ValueError('unrecognized certificate')
        val=lp.check(c,A,b,x,y)
    if val>1:
        raise ArithmeticError('normalization')
    if not val and not sum(x):
        # The strict positive lower response bands for all four events
        # and for their complements, and positive time per saver, imply
        # zero optimum only if there is no nonzero feasible solution.
        return None,cert,x
    if sum(a*i.y for a,i in zip(x,cells))!=1:
        raise ArithmeticError('sum of minutes')
    return val if direction=='hi' else 1-val,cert,x


def settings():
    for target in EVENTS:
        for scale in [0,1,10]:
            yield target,scale,'row','all'
            if target=='different':
                yield target,scale,'single',None
            yield target,scale,'all',None


def dump(path,rows):
    with path.open('w',encoding='utf-8',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        wr.writeheader()
        wr.writerows(rows)


def display(num):
    return '' if num is None else f'{100*float(num):.9f}'


def run(dest,cached=None):
    data=load()
    out,certs,witness,rows=[],[],[],[]
    isolated=[]
    dest.mkdir(exist_ok=True,parents=True)
    previous={}
    if cached is not None:
        with cached.open(encoding='utf-8') as f:
            for z in csv.DictReader(f):
                previous.setdefault(z['key'],[]).append((z['kind'],z['index'],z['value']))
    for name,d in data.items():
        for k in EVENTS:
            m=Q(d['time'],1000)
            counts=Q(d['saves']*d[k],10**6)
            lo,hi=direct(d,k)
            matrix=build(data,k,0,'row',name)
            for sense,endpoint in zip(('lo','hi'),(lo,hi)):
                if solve(*matrix,sense)[0]!=endpoint: raise ArithmeticError('formula')
            rows.append(dict(occupation=name,target=k,among_users_pct=display(counts),
                             mean_minutes=f'{float(m*480):.4f}',
                             minimum_pct=display(lo),maximum_pct=display(hi)))
        for scale in (0,1,10):
            matrix=build(data,'different',scale,'row',name)
            low,high=[solve(*matrix,s)[0] for s in ('lo','hi')]
            isolated.append(dict(group=name,scale=scale,minimum_pct=display(low),
                         maximum_pct=display(high),majority=int(2*low>1)))
    dump(dest/'isolated.csv',isolated)
    for target,resolution,joint,scope in settings():
        matrix=build(data,target,resolution,joint,scope)
        cells=matrix[0]
        ends=[]
        for direction in ('lo','hi'):
            key=f'{target}.{resolution}.{joint}.{direction}'
            ans,cert,sol=solve(*matrix,direction,None if cached is None else previous.pop(key))
            ends.append(ans)
            certs.extend(dict(key=key,kind=t,index=i,value=v) for t,i,v in cert)
            if ans is None or (target,resolution,joint)!=('different',1,'all'): continue
            total=sum(sol)
            for v,u in zip(cells,sol):
                if not u: continue
                witness.append(dict(end=direction,group=v.occ,saver=v.any,long=v.top,
                       selects_different=v.chosen,minutes=str(Q(v.y,26)),user_mass=str(u/total),
                       coded_minute_share=str(u*v.y)))
        if (ends[0] is None)!=(ends[1] is None) or (ends[0] is not None and ends[0]>ends[1]):
            raise ArithmeticError('support inconsistency')
        out.append(dict(target=target,widening=resolution,restriction=joint,
                        feasible=int(ends[0] is not None),minimum_pct=display(ends[0]),
                        maximum_pct=display(ends[1])))
    if previous: raise ValueError('obsolete certificate')
    dump(dest/'employees.csv',rows)
    dump(dest/'destination.csv',out)
    dump(dest/'certificates.csv',certs)
    dump(dest/'witness.csv',witness)


if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('--out',type=Path,default=ROOT/'results')
    p.add_argument('--verify',action='store_true',help='Check all saved rational certificates instead of optimizing joint models again')
    a=p.parse_args()
    run(a.out,ROOT/'results/certificates.csv' if a.verify else None)
