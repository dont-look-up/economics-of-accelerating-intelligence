"""Second construction from supplied input CSVs. No calls into original programs."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
import json
from math import sqrt
from pathlib import Path
from itertools import combinations
from argparse import ArgumentParser

ROOT=Path(__file__).resolve().parents[1]


def load(file):
    with (ROOT/file).open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))


X={r['code']:r for r in load('exposure.csv')}
NAMES=('ai','robots')
ALL=sorted(X)
SECTOR={k:'M' if k[0]=='3' else 'S' for k in ALL}
RAW={t:{r['code']:r for r in load('abs.csv') if r['table']==tag}
     for t,tag in zip(NAMES,('74','80'))}
P={k:int(RAW['ai'][k]['companies']) for k in ALL}
L={t:{k:F(r['used']) for k,r in records.items()} for t,records in RAW.items()}
W={t:{k:F(r['unknown']) for k,r in records.items()} for t,records in RAW.items()}


def run_checks():
    if any(not set(ALL)<=set(r) for r in RAW.values()): raise AssertionError('sample')
    if RAW['ai'].keys()!=RAW['robots'].keys(): raise AssertionError('frame')
    for k,r in RAW['ai'].items():
        if r['companies']!=RAW['robots'][k]['companies']: raise ArithmeticError('counts')
    for r in load('bls_check.csv'):
        if r['all_occupations']!=X[r['code']]['oes_jobs']: raise AssertionError('occupation totals')
    for x in X.values():
        if x['ai_rank']!=x['ai_published_rank']: raise AssertionError('published rank')
        if not int(x['matched_jobs'])<=int(x['published_detailed'])<=int(x['oes_jobs']):
            raise ArithmeticError('employment')
    if len(load('robot_weights.csv'))!=52: raise ArithmeticError('loading count')
    return dict(matched_companies=sum(P.values()),
                manufacturing=sum(P[k] for k in ALL if SECTOR[k]=='M'),
                omitted=sorted(set(RAW['ai'])-set(ALL)-{'US','MFG'}),
                all_employment=sum(int(r['oes_jobs']) for r in X.values()),
                matched_employment=sum(int(r['matched_jobs']) for r in X.values()))


def ordered(tech,keys=ALL):
    rank=lambda k:int(X[k][tech+'_rank'])
    if len({rank(k) for k in keys})!=len(keys): raise AssertionError('rank tie')
    return sorted(keys,key=rank)


def sign(x): return int(x>0)-int(x<0)


def concordance(tech,values,keys=ALL,company=False,region='all'):
    freq=defaultdict(Counter)
    counts=Counter()
    for k in ordered(tech,keys):
        unit=P[k] if company else 1
        current=SECTOR[k]
        for group,hist in freq.items():
            if region=='between' and current==group: continue
            if region in ('M','S') and not (current==group==region): continue
            for past,n in hist.items():
                counts[sign(values[k]-past)]+=unit*n
        freq[current][values[k]]+=unit
    C,D,T=counts[1],counts[-1],counts[0]
    den=sqrt((C+D+T)*(C+D))
    return dict(C=C,D=D,T=T,tau=round((C-D)/den,10) if den else None)


def envelope(tech,reverse=False,keys=ALL):
    lower=L[tech]
    room=W[tech]
    order=ordered(tech,keys)
    if reverse: order.reverse()
    floor=F()
    extra={}
    ratio={}
    for k in order:
        floor=max(floor,lower[k])
        extra[k]=floor-lower[k]
        ratio[k]=extra[k]/room[k]
    cutoff=max(ratio.values())
    q=sum(P[k]*extra[k] for k in order)/sum(P[k]*room[k] for k in order)
    return dict(feasible=cutoff<=1,largest=str(cutoff),max_share=round(float(cutoff),9),
                aggregate=round(float(q),9) if cutoff<=1 else None,
                binding=[k for k,v in ratio.items() if v==cutoff],
                increments={k:str(v) for k,v in extra.items()})


def common(tech):
    l,w=L[tech],W[tech]
    cuts={F(0),F(1)}
    for i,j in combinations(ALL,2):
        if w[i]!=w[j]:
            a=(l[i]-l[j])/(w[j]-w[i])
            if 0<a<1: cuts.add(a)
    ordered_cuts=sorted(cuts)
    sample=sorted(cuts|{(a+b)/2 for a,b in zip(ordered_cuts,ordered_cuts[1:])})
    out=[(concordance(tech,{k:l[k]+q*w[k] for k in ALL})['tau'],str(q)) for q in sample]
    return dict(minimum=min(out),maximum=max(out),breakpoints=len(cuts))


def matching():
    out=defaultdict(Counter)
    for i,j in combinations(ALL,2):
        block=SECTOR[i] if SECTOR[i]==SECTOR[j] else 'between'
        k,l=[sign(int(X[i][t+'_rank'])-int(X[j][t+'_rank'])) for t in NAMES]
        a,b=[sign(L[t][i]-L[t][j]) for t in NAMES]
        if k==l: result='same_exposure_order'
        else: result={2:'aligned',1:'partial_aligned',0:'no_use_signal',
                     -1:'partial_swapped',-2:'swapped'}[k*(a-b)]
        for g in ('all',block):
            out[g][result]+=1
            out[g]['pairs']+=1
            out[g]['signed_numerator']+=(k-l)*(a-b)
    return dict(out)


def other():
    m={r['item']:F(r['value']) for r in load('marginals.csv')}
    def lag(level,growth):
        lo=100*level/(100+growth+F(1,2))
        hi=100*level/(100+growth-F(1,2))
        return int(lo)+1,int(hi)
    n=m['stock_2025']
    f=m['installed_2025']
    r,s=lag(n,m['stock_growth_2025'])
    a,b=m['automation_motive'],m['fewer_workers']
    d=m['average_weekly_hours']+m['employment']
    z1,z2=m['average_weekly_hours_se'],m['employment_se']
    return dict(lag_stock=[r,s],lag_flow=lag(f,m['installation_growth_2025']),
                residual_units=[int(f+r-n),int(f+s-n)],
                joint=[float(max(a+b-100,0)),float(min(a,b))],
                sum_coefficient=float(d),sum_se=[float(abs(z1-z2)),float(z1+z2)])


def assemble():
    report=dict(checks=run_checks(),matching=matching(),supplement=other())
    for t in NAMES:
        leave_out=[(concordance(t,L[t],set(ALL)-{k})['tau'],k) for k in ALL]
        report[t]=dict(primary={g:concordance(t,L[t],region=g)
                              for g in ('all','M','S','between')},
                      weighted=concordance(t,L[t],company=True),
                      omission_range=[min(leave_out),max(leave_out)],
                      increasing=envelope(t),decreasing=envelope(t,True),
                      common_path=common(t))
    return report


def run(dest):
    dest.mkdir(exist_ok=True,parents=True)
    (dest/'reconstruction.json').write_text(json.dumps(assemble(),indent=2,sort_keys=True)+'\n')


if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('--out',type=Path,default=ROOT/'audit')
    run(p.parse_args().out)
