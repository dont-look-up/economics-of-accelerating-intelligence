"""WP03-C H1, fixed-vintage retrospective forecast comparison. Standard library only."""
import argparse
import csv
from hashlib import sha256
from math import ceil, exp, isfinite, log, sqrt
from pathlib import Path
from statistics import fmean, median

ROOT = Path(__file__).resolve().parent
STATUS = "EUN"
CELLS = tuple(i+j for i in STATUS for j in STATUS)
PREDICTORS = ('fixed','last','pool3','pool12','damped','ridge','ridge_un','blend')
PAIRS = (('fixed','pool3'),('fixed','pool12'),('fixed','last'),('pool3','ridge'),
         ('pool12','ridge'),('ridge_un','ridge'),('pool3','blend'))
HORIZONS = (6,12,24,60)
TASKS = ('UE',)+tuple('D'+str(h) for h in HORIZONS)
BANDS = (('2008_09','2008-01','2009-12'),('2010_17','2010-01','2017-12'),
         ('2018_19','2018-01','2019-12'),('2020_21','2020-01','2021-12'),
         ('2022_25','2022-01','2025-09'))
TRAIN, END = '2007-12', '2025-09'
FIRST, REF = '1995-01', 156
EPS = 1e-10
def require(test, message):
    if not test:
        raise ValueError(message)

def key(date):
    y,m=map(int,date.split('-'))
    require(1<=m<=12 and date==f'{y:04d}-{m:02d}','invalid date')
    return y*12+m-1

def month(k):
    return f'{k//12:04d}-{k%12+1:02d}'

def read_counts(path, end):
    """Training-only calls stop immediately at the December 2007 record."""
    history=[]
    with path.open(encoding='utf-8-sig',newline='') as stream:
        rows=csv.DictReader(stream)
        require(set(rows.fieldnames)=={'month',*CELLS} and len(rows.fieldnames)==10,'wrong header')
        for row in rows:
            stamp=row['month']
            if stamp<FIRST:
                continue
            require(key(stamp)==key(FIRST)+len(history),'missing/duplicate in-scope month '+stamp)
            rec=tuple(float(row[k]) for k in CELLS)
            validate_counts(rec)
            history.append(rec)
            if stamp==end:
                break
    require(len(history)==key(end)-key(FIRST)+1,'incomplete date range')
    return history

def validate_counts(x):
    require(len(x)==9 and all(isfinite(z) and z>=0 for z in x),'invalid counts')
    require(all(sum(x[i:i+3])>0 for i in (0,3,6)),'empty origin')

def checked(p):
    require(len(p)==9 and all(isfinite(v) and 0<=v<=1 for v in p),'invalid probability')
    require(all(abs(sum(p[i:i+3])-1)<EPS for i in (0,3,6)),'row mass')
    return tuple(p)

def pooled(rows):
    require(len(rows)>0,'no observations')
    x=tuple(sum(col) for col in zip(*rows,strict=True))
    validate_counts(x)
    return checked(tuple(x[k]/sum(x[3*(k//3):3*(k//3)+3]) for k in range(9)))

def latent(x):
    return tuple(log((x[3*i+j]+0.0005)/(x[4*i]+0.0005)) for i in range(3)
                 for j in range(3) if i!=j)

def invert(z):
    vals=[]
    for i in range(3):
        v=list(z[2*i:2*i+2])
        v.insert(i,0.0)
        top=max(v)
        a=[exp(x-top) for x in v]
        s=sum(a)
        vals.extend(x/s for x in a)
    return checked(vals)

def solve(a,rhs):
    """Solve a positive definite system for multiple columns by Cholesky."""
    n=len(a)
    l=[[0.0]*n for _ in range(n)]
    for i in range(n):
        for j in range(i+1):
            x=a[i][j]-sum(l[i][k]*l[j][k] for k in range(j))
            if i==j:
                require(x>0 and isfinite(x),'singular penalized matrix')
                l[i][j]=sqrt(x)
            else:
                l[i][j]=x/l[j][j]
    b=[list(row) for row in rhs]
    for i in range(n):
        for k,val in enumerate(b[i]):
            b[i][k]=(val-sum(l[i][j]*b[j][k] for j in range(i)))/l[i][i]
    for i in range(n-1,-1,-1):
        for k,val in enumerate(b[i]):
            b[i][k]=(val-sum(l[j][i]*b[j][k] for j in range(i+1,n)))/l[i][i]
    return b

def features(z,i,start):
    require(i>=11,'short feature history')
    return tuple(sum(z[r][k] for r in range(i-w+1,i+1))/w
                  for w in (1,3,12) for k in range(start,6))

def regression(history, steps, start):
    z=[latent(x) for x in history]
    limits=[(min(col),max(col)) for col in zip(*z)]
    x=[features(z,i,start) for i in range(11,len(z)-1)]
    responses=z[12:]
    centers=list(map(fmean,zip(*x)))
    scales=[max(1e-10,sqrt(fmean((a-c)**2 for a in col)))
            for c,col in zip(centers,zip(*x))]
    def normalize(v):
        return tuple((a-c)/d for a,c,d in zip(v,centers,scales,strict=True))
    xf=list(zip(*map(normalize,x)))
    intercept=list(map(fmean,zip(*responses)))
    yf=[[a-c for a in col] for c,col in zip(intercept,zip(*responses))]
    gram=[[sum(a*b for a,b in zip(u,v))+(24 if i==j else 0)
           for j,v in enumerate(xf)] for i,u in enumerate(xf)]
    rhs=[[sum(a*b for a,b in zip(u,v)) for v in yf] for u in xf]
    coef=list(zip(*solve(gram,rhs)))
    path, clips=[],[]
    for _ in range(steps):
        new=normalize(features(z,len(z)-1,start))
        pred=[c+sum(a*b for a,b in zip(new,s)) for c,s in zip(intercept,coef)]
        require(all(isfinite(y) for y in pred),'nonfinite prediction')
        bounded=tuple(min(hi,max(lo,y)) for y,(lo,hi) in zip(pred,limits))
        clips.append(sum(y!=p for y,p in zip(bounded,pred)))
        z.append(bounded)
        path.append(invert(bounded))
    return path,clips

def predict(history, steps=59):
    require(len(history)>=REF,'training sample too short')
    p={'fixed':pooled(history[:REF]),'last':pooled(history[-1:]),
       'pool3':pooled(history[-3:]),'pool12':pooled(history[-12:])}
    paths={k:[v]*steps for k,v in p.items()}
    clips={k:[0]*steps for k in PREDICTORS}
    long=pooled(history[-60:])
    paths['damped']=[]
    for j in range(steps):
        w=2**(-j/12)
        paths['damped'].append(checked([w*a+(1-w)*b for a,b in zip(p['pool3'],long)]))
    for name,k in [('ridge',0),('ridge_un',2)]:
        paths[name],clips[name]=regression(history,steps,k)
    paths['blend']=[checked([(a+b+c)/3 for a,b,c in zip(p['pool3'],p['pool12'],r)])
                    for r in paths['ridge']]
    clips['blend']=clips['ridge'][:]   # clips inherited from the ridge component
    return paths,clips

def forecast_at(sequence,index,steps=59):
    return predict(sequence[:index+1],steps)

def passage(u_path,n_path,ages):
    """Observed statuses include arrival at age zero. Row-wise path swaps are allowed."""
    u,n,ut,nt=1.0,0.0,1.0,0.0
    out={}
    for age,(p,q) in enumerate(zip(u_path,n_path,strict=True),start=2):
        before=u+n
        u,n=u*p[4]+n*q[7],u*p[5]+n*q[8]
        require(u>=0 and n>=0 and u+n<=before+EPS,'invalid survival')
        ut+=u
        nt+=n
        if age in ages:
            require(1-EPS<=ut+nt<=age+EPS,'invalid duration')
            out[age]=(ut+nt,ut,nt,u+n)
    require(set(ages)==set(out),'missing horizon')
    return out

def get_scores(counts):
    tasks={t:[] for t in TASKS}
    for ix in range(REF-1,len(counts)-1):
        # No realization is read by any model, including within a projected path.
        estimates,clips=forecast_at(counts,ix)
        origin=month(key(FIRST)+ix)
        first=month(key(origin)+1)
        actual=[pooled([x]) for x in counts[ix+1:ix+60]]
        horizons=[h for h in HORIZONS if h-1<=len(actual)]
        target=passage(actual,actual,horizons)
        z=actual[0]
        for model in PREDICTORS:
            path=estimates[model][:len(actual)]
            pred=path[0]
            base=dict(origin=origin,first=first,model=model)
            cell_errors=[abs(p-v)*100 for p,v in zip(pred,z)]
            row=dict(**base,last=first,actual=z[3]*100,prediction=pred[3]*100,
                     error=100*(pred[3]-z[3]),all9_mae_pp=fmean(cell_errors),
                     un6_mae_pp=fmean(cell_errors[3:]),clips=clips[model][0])
            row.update({'actual_'+s:100*v for s,v in zip(CELLS,z)})
            row.update({'pred_'+s:100*v for s,v in zip(CELLS,pred)})
            tasks['UE'].append(row)
            pred_spell=passage(path,path,horizons)
            only_u=passage(path,actual,horizons)
            only_n=passage(actual,path,horizons)
            for h in horizons:
                a,b=target[h],pred_spell[h]
                err=b[0]-a[0]
                du=((only_u[h][0]-a[0])+(b[0]-only_n[h][0]))/2
                dn=((only_n[h][0]-a[0])+(b[0]-only_u[h][0]))/2
                require(abs(du+dn-err)<EPS,'nonadditive row contributions')
                tasks['D'+str(h)].append(dict(**base,last=month(key(origin)+h-1),
                    actual=a[0],prediction=b[0],error=err,u_contribution=du,n_contribution=dn,
                    actual_U=a[1],pred_U=b[1],actual_N=a[2],pred_N=b[2],
                    actual_remaining_pct=100*a[3],pred_remaining_pct=100*b[3],
                    terminal_error_pp=100*(b[3]-a[3]),clips=sum(clips[model][:h-1])))
    return tasks

def corr(x,y):
    require(len(x)==len(y),'correlation mismatch')
    if len(x)<2:
        return None
    a,b=fmean(x),fmean(y)
    dx=[v-a for v in x]
    dy=[v-b for v in y]
    scale=sqrt(sum(u*u for u in dx)*sum(v*v for v in dy))
    return sum(u*v for u,v in zip(dx,dy))/scale if scale>1e-20 else None

def intersects(r,a,b):
    return r['first']<=b and r['last']>=a

def subsets(rows):
    yield 'all',rows
    yield 'common60',[r for r in rows if key(r['origin'])+59<=key(END)]
    for name,a,b in BANDS:
        yield 'start_'+name,[r for r in rows if a<=r['first']<=b]
        yield 'inside_'+name,[r for r in rows if a<=r['first'] and r['last']<=b]
    yield 'avoid_08_09_20_21',[r for r in rows if not any(intersects(r,a,b)
                                                for _,a,b in (BANDS[0],BANDS[3]))]

def summarize(task,model,label,rows):
    ans=dict(task=task,model=model,window=label,n=len(rows))
    columns=('actual','prediction','mae','rmse','bias','p95','worst','worst_origin',
             'all9_mae_pp','un6_mae_pp','terminal_mae_pp','abs_u_effect','abs_n_effect',
             'clips_per_path')
    ans.update({k:None for k in columns})
    if not rows:
        return ans
    errors=[r['error'] for r in rows]
    losses=[abs(v) for v in errors]
    ans.update(actual=fmean(r['actual'] for r in rows),
           prediction=fmean(r['prediction'] for r in rows),mae=fmean(losses),
           rmse=sqrt(fmean(v*v for v in errors)),bias=fmean(errors),
           p95=sorted(losses)[ceil(len(rows)*.95)-1],worst=max(losses),
           worst_origin=rows[losses.index(max(losses))]['origin'],
           clips_per_path=fmean(r['clips'] for r in rows))
    if task=='UE':
        ans.update(all9_mae_pp=fmean(r['all9_mae_pp'] for r in rows),
                   un6_mae_pp=fmean(r['un6_mae_pp'] for r in rows))
    else:
        ans.update(terminal_mae_pp=fmean(abs(r['terminal_error_pp']) for r in rows),
                   abs_u_effect=fmean(abs(r['u_contribution']) for r in rows),
                   abs_n_effect=fmean(abs(r['n_contribution']) for r in rows))
    return ans

def paired(task,ref,cand,rows,other):
    require([r['origin'] for r in rows]==[r['origin'] for r in other],'unpaired dates')
    ar=[abs(r['error']) for r in rows]
    ac=[abs(r['error']) for r in other]
    delta=[a-b for a,b in zip(ar,ac)]
    step=12 if task=='UE' else int(task[1:])-1
    base=dict(task=task,reference=ref,candidate=cand)
    details=[]
    for j in range(step):
        v=delta[j::step]
        require(len(v)>0,'empty phase')
        details.append(dict(**base,kind='phase',subset=str(j),n=len(v),advantage=fmean(v)))
    for y in range(2008,2026,2):
        a,b=f'{y}-01',min(END,f'{y+1}-12')
        v=[d for r,d in zip(rows,delta) if not intersects(r,a,b)]
        require(len(v)>0,'empty deletion')
        details.append(dict(**base,kind='exclude',subset=a+'_'+b,n=len(v),advantage=fmean(v)))
    phases=[r['advantage'] for r in details if r['kind']=='phase']
    deletes=[r['advantage'] for r in details if r['kind']=='exclude']
    result=dict(**base,n=len(rows),advantage=fmean(delta),median=median(delta),
                share_win=sum(d>1e-12 for d in delta)/len(delta),
                ties=sum(abs(d)<=1e-12 for d in delta),loss_corr=corr(ar,ac),
                advantage_lag1=corr(delta[:-1],delta[1:]),
                min_phase=min(phases),max_phase=max(phases),
                min_deletion=min(deletes),max_deletion=max(deletes))
    return result,details

def correlations(rows):
    ans=[]
    for name,block in subsets(rows):
        if name!='all' and not name.startswith('start_'):
            continue
        for cell in ('EU','NE','UN','NU'):
            x=[r['actual_UE'] for r in block]
            y=[r['actual_'+cell] for r in block]
            dx=[b-a for a,b in zip(x,x[1:])]
            dy=[b-a for a,b in zip(y,y[1:])]
            ans.append(dict(window=name,cell=cell,n=len(x),levels=corr(x,y),changes=corr(dx,dy)))
    return ans

def tabulate(tasks):
    output={'monthly':tasks['UE'],'durations':[],'scores':[],'contrasts':[],
            'robustness':[],'decision':[],'examples':[]}
    for task,rows in tasks.items():
        width=1 if task=='UE' else int(task[1:])-1
        by_model={m:[r for r in rows if r['model']==m] for m in PREDICTORS}
        if task=='UE':
            output['co_movement']=correlations(by_model['fixed'])
        else:
            output['durations'].extend(dict(task=task,**r) for r in rows)
        for m,block in by_model.items():
            require(len(block)==214-width,'wrong forecast count')
            for label,window in subsets(block):
                if label=='common60':
                    require(len(window)==155,'common-window mismatch')
                output['scores'].append(summarize(task,m,label,window))
            for origin in ('2007-12','2017-12','2020-02','2021-12',block[-1]['origin']):
                r=next((a for a in block if a['origin']==origin),None)
                output['examples'].append(dict(task=task,model=m,origin=origin,
                    complete=int(r is not None),
                    actual=r['actual'] if r else None,prediction=r['prediction'] if r else None,
                    error=r['error'] if r else None))
        for i,j in PAIRS:
            contrast,details=paired(task,i,j,by_model[i],by_model[j])
            output['contrasts'].append(contrast)
            output['robustness'].extend(details)
            if task in ('UE','D12') and (i,j) in (PAIRS[0],PAIRS[1],PAIRS[3],PAIRS[4]):
                cutoff=.5 if task=='UE' else .1
                d=contrast['advantage']
                output['decision'].append(dict(criterion='stability' if i=='fixed' else 'ridge',
                   task=task,reference=i,candidate=j,advantage=d,cutoff=cutoff,
                   passes=int(d>=cutoff)))
    require(len(output['decision'])==8,'wrong number of decisions')
    return output

def emit(path,rows):
    def fmt(x):
        if isinstance(x,float):
            require(isfinite(x),'invalid output')
            return f'{x:.10f}'
        return x
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        for row in rows:
            w.writerow({k:fmt(v) for k,v in row.items()})

def source_hash(path):
    return sha256(path.read_bytes()).hexdigest()

def checks(path):
    counts=read_counts(path,TRAIN)
    require(len(counts)==REF,'incorrect training length')
    # Asymmetric cells verify origin conditioning irrespective of input column order.
    require(counts[0]==(119303.,1969.,3317.,2062.,3483.,1678.,3214.,1892.,60515.),
            'first training row disagrees with source mapping')
    require(abs(pooled([counts[0]])[3]-2062/(2062+3483+1678))<EPS,'UE orientation')
    p=checked((1,0,0,1,0,0,1,0,0))
    q=checked((1,0,0,0,1,0,0,0,1))
    n=checked((1,0,0,0,0,1,0,1,0))
    fixed=checked((1,0,0,.2,.8,0,.1,0,.9))
    for h in HORIZONS:
        require(passage([p]*(h-1),[p]*(h-1),[h])[h]==(1,1,0,0),'immediate exit')
        require(passage([q]*(h-1),[q]*(h-1),[h])[h]==(h,h,0,1),'no exit')
        require(passage([n]*(h-1),[n]*(h-1),[h])[h]==(h,h/2,h/2,1),'N misclassified')
        un=passage([fixed]*(h-1),[fixed]*(h-1),[h])[h]
        require(abs(un[0]-(1-.8**h)/.2)<EPS,'geometric duration')
    require(passage([n,p],[n,p],[3])[3]==(2,1,1,0),'ordered transition')
    c=(100.,1.,2.,3.,4.,5.,6.,7.,8.)
    smooth=pooled([tuple(v+.0005 for v in c)])
    require(max(abs(x-y) for x,y in zip(invert(latent(c)),smooth))<EPS,'inverse log odds')
    tests=solve([[4,1],[1,3]],[[1,2],[2,4]])
    require(abs(tests[0][0]-1/11)<EPS and abs(tests[1][1]-14/11)<EPS,'linear solve')
    for bad in ((0.,)*9,(-1.,)*9,(float('nan'),)*9):
        try:
            validate_counts(bad)
        except ValueError:
            continue
        raise ValueError('invalid input accepted')
    a=forecast_at(counts+[c]*59,REF-1)
    b=forecast_at(counts+[counts[0]]*59,REF-1)
    require(a==b,'lead contamination')
    require(a[0]['fixed'][0]==pooled(counts),'reference mismatch')
    require(a[0]['damped'][0]==a[0]['pool3'][0],'damping order')
    stationary=predict([c]*REF,steps=4)[0]
    for name in ('ridge','ridge_un'):
        require(max(abs(x-y) for x,y in zip(stationary[name][-1],smooth))<EPS,
                'constant history')
    synthetic=get_scores(counts+[c]*60)
    require(len(synthetic['UE'])==60*len(PREDICTORS) and
            len(synthetic['D60'])==2*len(PREDICTORS),'synthetic sample size')
    print('Analytic, orientation, chronology, mass, ridge and synthetic forecast checks passed.')

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('action',choices=('check','score'))
    ap.add_argument('--data',type=Path,default=ROOT.parent/'calendar'/'data'/'flows.csv')
    ap.add_argument('--out',type=Path,default=ROOT/'results')
    args=ap.parse_args()
    checks(args.data)
    if args.action=='check':
        return
    counts=read_counts(args.data,END)
    output=tabulate(get_scores(counts))
    args.out.mkdir(parents=True,exist_ok=True)
    for name,rows in output.items():
        emit(args.out/(name+'.csv'),rows)
        print(name,len(rows))
    for file in (args.data,args.data.with_name('manifest.csv'),Path(__file__),ROOT/'protocol.md'):
        print(source_hash(file),file.name)

if __name__=='__main__':
    main()
