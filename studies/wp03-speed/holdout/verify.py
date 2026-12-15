"""Independent post-freeze checks. Run only after the forecast outputs are released."""
from argparse import ArgumentParser
import csv,lzma
from hashlib import sha256
from math import exp, log, sqrt
from pathlib import Path
from statistics import mean

BASE=Path(__file__).resolve().parent
LOCKS={'protocol.md':'e3a80f0579ab6e599817511dca1fd43e7a524d0657afdbee754249864777e28a',
       'holdout.py':'4a970a91bc6d0c714092bcb5f26896d15f519d51489e490699af448361a30c79'}
def ensure(test,label):
    if not test: raise AssertionError(label)
def compare(x,y):
    ensure(abs(float(x)-float(y))<2e-8,(x,y))
def read(path):
    if not path.exists() and path.name in ('durations.csv','monthly.csv'):
        with lzma.open(path.with_suffix('.csv.xz'),'rt',encoding='utf-8') as f:
            return list(csv.DictReader(f))
    with path.open(encoding='utf-8') as f:
        return list(csv.DictReader(f))
def freeze():
    for f,h in LOCKS.items():
        ensure(sha256((BASE/f).read_bytes()).hexdigest()==h,'freeze mismatch '+f)

def aggregate(data):
    out={}
    for i in 'EUN':
        totals={j:sum(int(x[i+j]) for x in data) for j in 'EUN'}
        out[i]={j:v/sum(totals.values()) for j,v in totals.items()}
    return out

def average(kernels,weights):
    return {i:{j:sum(p[i][j]*w for p,w in zip(kernels,weights)) for j in 'EUN'} for i in 'EUN'}

def bellman(path):
    # Starting in U or N on the last status date contributes one nonemployment month.
    d={'U':1.,'N':1.}
    remaining={'U':1.,'N':1.}
    for p in reversed(path):
        d={i:1+p[i]['U']*d['U']+p[i]['N']*d['N'] for i in 'UN'}
        remaining={i:sum(p[i][j]*remaining[j] for j in 'UN') for i in 'UN'}
    return d['U'],100*remaining['U']

def eliminate(matrix,cols):
    """Gauss-Jordan independent of the primary Cholesky routine."""
    n=len(matrix)
    a=[r+v for r,v in zip(matrix,cols)]
    for j in range(n):
        k=max(range(j,n),key=lambda i:abs(a[i][j]))
        a[j],a[k]=a[k],a[j]
        pivot=a[j][j]
        ensure(abs(pivot)>1e-12,'rank failure')
        a[j]=[x/pivot for x in a[j]]
        for i in range(n):
            if i!=j:
                multiple=a[i][j]
                a[i]=[x-multiple*y for x,y in zip(a[i],a[j])]
    return [row[n:] for row in a]

def ridge(data,omit_e):
    names=('EU','EN','UE','UN','NE','NU')
    series=[{n:log((int(r[n])+.0005)/(int(r[n[0]*2])+.0005)) for n in names} for r in data]
    ranges={n:(min(r[n] for r in series),max(r[n] for r in series)) for n in names}
    def features(history):
        return [sum(r[n] for r in history[-w:])/w for n in names
                if not (omit_e and n[0]=='E') for w in (1,3,12)]
    xx=[features(series[:k]) for k in range(12,len(series))]
    yy=[[row[n] for n in names] for row in series[12:]]
    means=[sum(a)/len(a) for a in zip(*xx)]
    std=[max(1e-10,sqrt(sum((b-c)**2 for b in a)/len(a))) for c,a in zip(means,zip(*xx))]
    def design(x):
        return [1.]+[(x[j]-means[j])/std[j] for j in range(len(x))]
    # Use the uncentered intercept design; the intercept is never penalized.
    xcols=list(zip(*(design(r) for r in xx)))
    cov=[[sum(a*b for a,b in zip(x,y))+(24 if i==j and i else 0)
          for j,y in enumerate(xcols)] for i,x in enumerate(xcols)]
    rhs=[[sum(a*b for a,b in zip(x,y)) for y in zip(*yy)] for x in xcols]
    coefficients=eliminate(cov,rhs)
    out=[]
    for _ in range(59):
        x=design(features(series))
        values={n:max(ranges[n][0],min(ranges[n][1],sum(c*t for c,t in zip(col,x))))
                for n,col in zip(names,zip(*coefficients))}
        series.append(values)
        p={}
        for i in 'EUN':
            row={j:exp(values.get(i+j,0)) for j in 'EUN'}
            p[i]={j:x/sum(row.values()) for j,x in row.items()}
        out.append(p)
    return out

def replay(source,out):
    data=[r for r in read(source) if '1995-01'<=r['month']<='2025-09']
    actual=[aggregate([r]) for r in data]
    ensure(len(data)==369,'truncation')
    monthlies=read(out/'monthly.csv')
    spells=read(out/'durations.csv')
    ensure(len(monthlies)==1704 and len(spells)==6064,'wrong sample')
    m={(r['origin'],r['model']):r for r in monthlies}
    s={(r['origin'],r['model'],r['task']):r for r in spells}
    fixed=[aggregate(data[:156])]*59
    for t in range(156,len(data)):
        origin=data[t-1]['month']
        train=data[:t]
        tests=actual[t:t+59]
        p3,p12,p60=(aggregate(train[-i:]) for i in (3,12,60))
        full=ridge(train,False)
        models={'fixed':fixed,'last':[actual[t-1]]*59,'pool3':[p3]*59,'pool12':[p12]*59,
                'ridge':full,'ridge_un':ridge(train,True),
                'blend':[average([p3,p12,p],[1/3]*3) for p in full],
                'damped':[average([p3,p60],[2**(-i/12),1-2**(-i/12)]) for i in range(59)]}
        for name,path in models.items():
            row=m[origin,name]
            ensure(row['first']==data[t]['month'],'forecast chronology')
            for i in 'EUN':
                for j in 'EUN':
                    compare(row['actual_'+i+j],100*actual[t][i][j])
                    compare(row['pred_'+i+j],100*path[0][i][j])
            for h in (6,12,24,60):
                if h-1>len(tests): continue
                row=s[origin,name,'D'+str(h)]
                ensure(row['last']==data[t+h-2]['month'],'duration timing')
                a,b=bellman(tests[:h-1])
                c,d=bellman(path[:h-1])
                for field,value in [('actual',a),('actual_remaining_pct',b),
                                    ('prediction',c),('pred_remaining_pct',d),('error',c-a)]:
                    compare(row[field],value)
                compare(float(row['u_contribution'])+float(row['n_contribution']),c-a)
    scores=read(out/'scores.csv')
    checks={}
    for row in scores:
        if row['window']!='all': continue
        task,model=row['task'],row['model']
        raw=(monthlies if task=='UE' else [x for x in spells if x['task']==task])
        losses=[abs(float(x['error'])) for x in raw if x['model']==model]
        compare(row['mae'],mean(losses))
        compare(row['rmse'],sqrt(mean(x*x for x in losses)))
        checks[task,model]=mean(losses)
    for row in read(out/'decision.csv'):
        x=checks[row['task'],row['reference']]-checks[row['task'],row['candidate']]
        compare(x,row['advantage'])
        ensure((x>=float(row['cutoff']))==bool(int(row['passes'])),'wrong decision')
    print('Verified 1,704 nine-cell forecasts, 6,064 first-passage windows, full MAE/RMSE and eight decision cells.')

if __name__=='__main__':
    ap=ArgumentParser()
    ap.add_argument('--data',type=Path,default=BASE.parent/'calendar'/'data'/'flows.csv')
    ap.add_argument('--out',type=Path,default=BASE/'results')
    ap.add_argument('--lock-only',action='store_true')
    args=ap.parse_args()
    freeze()
    print('Both frozen files match.')
    if not args.lock_only:
        replay(args.data,args.out)
