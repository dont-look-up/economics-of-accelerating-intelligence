"""python3 review/check.py [path-to-entry [path-to-chart-body]]. Verification only, no writes."""
from decimal import Decimal as D
from pathlib import Path
from statistics import median
import csv, hashlib, sys, itertools
if not __debug__:
    raise RuntimeError("Run without -O")
root=Path(__file__).resolve().parent
target=Path(sys.argv[1]) if len(sys.argv)>1 else root.parent
ages='ymo'
groups='hehc helc le code'.split()
header=['date']+[a+'_'+g for a in ages for g in groups]
months='January February March April May June July August September October November December'.split()
def table(path):
    with path.open(encoding='utf-8',newline='') as f:
        return list(csv.reader(f))
digest='119ebaab43b770a7fd50665d12a4e531e21127a448900813b2018f576d363114'
assert hashlib.sha256((target/'canada.csv').read_bytes()).hexdigest()==digest
parsed=table(target/'canada.csv')
assert len(parsed)==249 and parsed[0]==header
for idx,row in enumerate(parsed[1:]):
    assert row[0]==f'{2006+idx//12}-{idx%12+1:02d}' and len(row)==13
    assert all(0<=D(x)<=100 and D(x).as_tuple().exponent==-1 for x in row[1:])
print('248 months, 2976 values, digest matches the original independent transcription')
if len(sys.argv)>2:
    year=None
    idx=0
    for line in Path(sys.argv[2]).read_text(encoding='utf-8').splitlines():
        name,*values=map(str.strip,line.split('|'))
        if name.isdigit():
            year=int(name)
            continue
        assert year==2006+idx//12 and name==months[idx%12] and len(values)==12
        assert parsed[idx+1]==[f'{year}-{idx%12+1:02d}',*values]
        idx+=1
    assert idx==248
    print('Formatting and cells also match the supplied rendering')
obs={r[0]:dict(zip(header[1:],map(D,r[1:]))) for r in parsed[1:]}
dates=list(obs)
def contrast(g,a,start,end):
    delta={k:obs[end][k]-obs[start][k] for k in header[1:]}
    u,v=[delta[t+'_'+g]-delta[t+'_le'] for t in ('y',a)]
    return u,v,u-v
def check(file,n,expected):
    rows=table(target/(file+'.csv'))[1:]
    actual={tuple(r[:n]):tuple(map(D,r[n:])) for r in rows}
    assert len(actual)==len(rows) and actual==expected,file
    print(file,len(rows),'verified')
raw,summary,composition={},{},{}
for g,a in itertools.product(['helc','code','hehc'],'mo'):
    x=[]
    for i in [*range(10,155,12),*range(192,204)]:
        t=dates[i]
        e=dates[i+45] if i<192 else dates[-1]
        r=contrast(g,a,t,e)
        raw[g,a,t,e]=r
        x.append(r[2])
    old,new=x[:13],x[13:]
    summary[g,a,'2022-11',dates[-1]]=raw[g,a,'2022-11',dates[-1]]+(min(new),max(new),min(old),median(old),max(old))
    fixed=[contrast(g,a,dates[i],dates[i+45])[2] for i in range(192,203)]
    print(g,a,'45 months Jan-Nov 2022:',*(str(k) for k in fixed),'strictly below -.4:',sum(k<D('-.4') for k in fixed),'above .4:',sum(k>D('.4') for k in fixed))
for g,b,d in itertools.product(groups,[25,50,75],[-15,-5,0,5,15]):
    u,v=[obs[t]['y_'+g] for t in ('2022-11','2026-08')]
    composition[g,str(b),str(b+d)]=((v-u)*b/100+v*d/100,round(u*b/v,4))
check('contrasts',4,raw)
check('summary',4,summary)
check('composition',3,composition)
