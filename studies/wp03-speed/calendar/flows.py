"""Three labor states. All probabilities use the origin row as denominator.

Entries are BLS core flows in thousands. The mark '.' is a missing month.
No imputation. This is a linear transport exercise, not a causal model.
"""
from pathlib import Path
import csv
from math import fsum, sqrt
from statistics import median

HERE=Path(__file__).resolve().parent
STATES='EUN'
HORIZONS=(6,12,24,60)
MODES=('calendar','constant','half','one_half','exit_as_job')
DURATIONS=(6,12,24)
ALIGNMENTS=('start','midpoint','end')
FIRST='1995-01'
LAST='2025-09'
TEST='2018-01'
EPS=1e-10


def months(first,last):
    def idx(s):
        year,mth=map(int,s.split('-'))
        return year*12+mth-1
    return [f'{t//12}-{t%12+1:02d}' for t in range(idx(first),idx(last)+1)]


def entries(path=HERE/'data/flows.csv'):
    with path.open(encoding='utf-8',newline='') as f:
        rows=list(csv.DictReader(f))
    if [r['month'] for r in rows]!=months('1990-02','2026-11'):
        raise ValueError('calendar changed')
    answer={}
    for r in rows:
        k=r['month']
        if k in ['2025-10','2025-11']:
            if not all(r[i+j]=='.' for i in STATES for j in STATES):
                raise ValueError('vintage changed')
            continue
        if not all(r[i+j].isdigit() for i in STATES for j in STATES):
            raise ValueError('invalid series or gap')
        numbers=tuple(tuple(int(r[i+j]) for j in STATES) for i in STATES)
        if min(map(sum,numbers))<=0:
            raise ValueError('zero origin total')
        answer[k]=numbers
    return answer


def normalize(row):
    s=sum(row)
    if s<=0 or min(row)<0:
        raise ValueError('nonpositive mass or negative count')
    return tuple(v/s for v in row)


def check(p):
    if len(p)!=3 or any(len(row)!=3 or min(row)<0 or abs(sum(row)-1)>EPS for row in p):
        raise ValueError('invalid transition matrix')
    return p


def pooled(counts):
    if not counts:
        raise ValueError('empty training data')
    return check(tuple(normalize([sum(t[i][j] for t in counts) for j in range(3)])
                       for i in range(3)))


def shift(row,factor):
    p,u,n=row
    match=factor*p
    if not 0<=match<=1 or (u+n==0 and match!=1):
        raise ValueError('infeasible first-job rate')
    scale=(1-match)/(u+n) if u+n else 0
    return match,u*scale,n*scale


def kernels(counts,mode):
    if mode=='constant':
        return [pooled(counts)]*len(counts)
    if mode not in MODES:
        raise ValueError(mode)
    factor={'half':.5,'one_half':1.5}.get(mode,1)
    result=[]
    for mat in counts:
        e,u,n=map(normalize,mat)
        result.append(check((e,shift(u,factor),shift(n,factor))) if factor!=1 else check((e,u,n)))
    return result


def move(v,p):
    return tuple(fsum(v[i]*p[i][j] for i in range(3)) for j in range(3))


def life(ps,entry,length=60,exit_as_job=False):
    """Outcomes by age for a unit injection. First transition is entry+1.

    net is relative to exposure to the ordinary E row, allowing repeat
    spells. Under exit_as_job only first-spell accounting is misspecified.
    """
    if not 0<=entry or length<1 or entry+length>len(ps):
        raise ValueError('cohort followed outside contiguous data')
    u,n=1.,0.
    diff=(-1.,1.,0.)
    wait,unemp,inactive,net=[],[],[],[]
    for age in range(length):
        if age:
            p=ps[entry+age]
            prev=u+n
            u,n=(u*p[1][1]+n*p[2][1],0. if exit_as_job else u*p[1][2]+n*p[2][2])
            diff=move(diff,p)
            if min(u,n)<0 or u+n>prev+EPS or abs(sum(diff))>EPS:
                raise ArithmeticError('state conservation failure')
        wait.append(u+n)
        unemp.append(u)
        inactive.append(n)
        net.append(-diff[0])
    return wait,unemp,inactive,net


def precompute(ps,exit_as_job=False):
    lives=[life(ps,j,60,exit_as_job) for j in range(len(ps)-59)]
    stats={}
    for h in HORIZONS:
        stats[h]=[tuple(fsum(v[:h]) for v in hist)+(hist[0][h-1],)
                  for hist in lives]
    return [l[0] for l in lives],stats


METRICS=('wait','unemployed','inactive','net','last','peak','at60','through60')


def schedule(wait,stats,j,d,offset,h):
    """A cohort's h status observations include arrival. Calendar spans 119 dates."""
    if offset<0 or offset+d>60 or j+60>len(wait):
        raise ValueError('schedule outside admissible range')
    lo,hi=j+offset,j+offset+d
    base=tuple(fsum(col)/d for col in zip(*stats[h][lo:hi]))
    if abs(base[0]-base[1]-base[2])>EPS:
        raise ArithmeticError('first-spell accounting')
    path=[0.]*119
    for b in range(lo,hi):
        a=b-j
        for t,v in enumerate(wait[b][:h]):
            path[a+t]+=v
    path=[x/d for x in path]
    if abs(fsum(path)-base[0])>EPS or max(path)>1+EPS:
        raise ArithmeticError('cohort timing identity failed')
    return base+(max(path),path[59],fsum(path[:60])),path


def offset_for(d,align):
    if d not in DURATIONS or align not in ALIGNMENTS:
        raise ValueError('invalid ramp')
    return {'start':0,'midpoint':(60-d)//2,'end':60-d}[align]


def contrasts(wait,stats,j,h):
    baseline,slow=schedule(wait,stats,j,60,0,h)
    offsets={k:schedule(wait,stats,j,12,k,h) for k in range(0,60,12)}
    max_residual=max(abs(fsum(v)/5-s) for v,s in zip(zip(*(v[1] for v in offsets.values())),slow))
    for k in [0,1,2,3,4,6,7]:
        if abs(fsum(v[0][k] for v in offsets.values())/5-baseline[k])>EPS:
            raise ArithmeticError('block linearity')
    if max_residual>EPS or fsum(v[0][5] for v in offsets.values())/5+EPS<baseline[5]:
        raise ArithmeticError('mixture or peak inequality')
    for d in DURATIONS:
        for align in ALIGNMENTS:
            off=offset_for(d,align)
            fast,path=offsets[off] if d==12 else schedule(wait,stats,j,d,off,h)
            difference=tuple(u-v for u,v in zip(fast,baseline))
            yield d,align,difference,baseline,fast,max_residual


def forecasts(counts,dates,split=TEST):
    """Prequential scores. The training-only comparator remains fixed."""
    if dates!=months(dates[0],dates[-1]) or len(dates)!=len(counts):
        raise ValueError('contiguous observations required')
    left=dates.index(split)
    if left<12:
        raise ValueError('short training period')
    static=pooled(counts[:left])
    for i in range(left,len(counts)):
        actual=pooled([counts[i]])
        prior=[('train',static)]+[(f'lag_{k}',pooled(counts[i-k:i])) for k in [1,12,3]]
        for name,p in prior:
            diffs=[100*(actual[r][c]-p[r][c]) for r in [1,2] for c in range(3)]
            yield dict(month=dates[i],method=name,latest_input=dates[left-1 if name=='train' else i-1],
                       observed_ue=100*actual[1][0],forecast_ue=100*p[1][0],
                       ue_error=diffs[0],row_mae=fsum(map(abs,diffs))/6)


def scores(rows):
    for name in ['train','lag_1','lag_12','lag_3']:
        for block,start,end in [('test',TEST,LAST),('pre',TEST,'2019-12'),
                                ('shock','2020-01','2021-12'),('later','2022-01',LAST)]:
            use=[r for r in rows if r['method']==name and start<=r['month']<=end]
            n=len(use)
            yield dict(method=name,period=block,n=n,ue_mae=fsum(abs(r['ue_error']) for r in use)/n,
                       ue_rmse=sqrt(fsum(r['ue_error']**2 for r in use)/n),
                       two_rows_mae=fsum(r['row_mae'] for r in use)/n)
