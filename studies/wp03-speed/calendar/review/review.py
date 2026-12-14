"""Backward value recursion independent of the forward stock simulator."""
import csv, sys, hashlib
from statistics import median, mean
from math import sqrt, fsum
from pathlib import Path
src=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'data'
def read(name):
    with (src/name).open() as f:
        return list(csv.DictReader(f))

def write(name, header, rows):
    with open(name+'.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)

keys=[i+j for i in 'UN' for j in 'EUN']
assert sorted(x['cell'] for x in read('manifest.csv'))==sorted(i+j for i in 'EUN' for j in 'EUN')
raw=read('flows.csv')
print('sha256',hashlib.sha256((src/'flows.csv').read_bytes()).hexdigest())
print('missing',[r['month'] for r in raw if '.' in r.values()])
rows=[r for r in raw if '1995-01'<=r['month']<='2025-09']
dates=[r['month'] for r in rows]
assert dates==[f'{1995+i//12}-{i%12+1:02}' for i in range(369)]
def pool(rows):
    x={i+j:sum(int(r[i+j]) for r in rows) for i in 'EUN' for j in 'EUN'}
    return {k:v/sum(x[k[0]+j] for j in 'EUN') for k,v in x.items()}
P=[pool([r]) for r in rows]
assert all(0<=v<=1 for p in P for v in p.values())

def continuation(P,mode):
    # Rewards by current state. First-spell E absorbing at zero.
    reward={'U':1.,'N':1.,'E':0.}
    if mode=='direct': reward['N']=0.
    V=[reward]*len(P)
    for _ in range(59):
        W=[]
        for p,v in zip(P[1:],V[1:]):
            w={i:reward[i]+fsum(p[i+j]*v[j] for j in 'EUN') for i in 'EUN'}
            if mode!='unrestricted': w['E']=0.
            if mode=='direct': w['N']=0.
            W.append(w)
        V=W
    return [v['U']-v['E'] for v in V]

def experiment(P):
    series=[continuation(P,m) for m in ['first','direct','unrestricted']]
    assert all(f>=d for f,d in zip(*series[:2]))
    out=[]
    for i in range(len(P)-118):
        diff=[]
        for x in series:
            blocks=[mean(x[j:j+12]) for j in range(i,i+60,12)]
            slow=mean(x[i:i+60])
            assert abs(mean(blocks)-slow)<1e-12
            diff.extend([blocks[2]-slow,blocks[2],slow])
        out.append([dates[i]]+diff)
    return out

out=experiment(P)
write('comparison','start gap fast slow direct_gap direct_fast direct_slow unrestricted_gap unrestricted_fast unrestricted_slow',out)
assert len(out)==251
for i in [1,4,7]:
    x=[r[i] for r in out]
    print(i,min(x),median(x),max(x),sum(v>0 for v in x),out[x.index(min(x))][0],out[x.index(max(x))][0])
print('opposite signs direct / unrestricted',sum(r[1]*r[4]<0 for r in out),sum(r[1]*r[7]<0 for r in out))
print('levels',*[mean(r[i] for r in out) for i in [2,3,5,6]])
print('most different direct',max(out,key=lambda r:abs(r[1]-r[4])))
assert max(abs(r[1]) for r in experiment([pool(rows)]*len(rows)))<1e-12
train=dates.index('2018-01')
scores=[]
for label,window in [('train',0),('lag',1),('quarter',3),('year',12)]:
    errors={dates[i]:[100*(P[i][j]-pool(rows[i-window:i] if window else rows[:train])[j]) for j in keys] for i in range(train,len(P))}
    for period,lo,hi in [('all',2018,2025),('early',2018,2019),('pandemic',2020,2021),('late',2022,2025)]:
        e=[v for k,v in errors.items() if lo<=int(k[:4])<=hi]
        scores.append([label,period,len(e),mean(abs(r[0]) for r in e),sqrt(mean(r[0]**2 for r in e)),mean(abs(x) for r in e for x in r)])
write('forecast','method period months UE_MAE_pp UE_RMSE_pp matrix_MAE_pp',scores)
