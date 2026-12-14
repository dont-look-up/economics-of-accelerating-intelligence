"""Sharp certificate for main result independent of hull routines."""
from validate import load, S
import csv, sys
from pathlib import Path
src=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'data/flows.csv'
P=load(src)
# Push endpoint reward backwards through calendar transition kernels.
def reward(terminal):
    x=dict(zip(S,terminal))
    values=[]
    for p in P[:0:-1]:
        x={s:sum(p[s+j]*x[j] for j in S) for s in S}
        values.append(x['U'])
    return values[::-1]

e,u,n=[reward(row) for row in ((1,0,0),(0,1,0),(0,0,1))]
w=(e[0]-e[-1])/(u[-1]-u[0])
assert 0<w<1
score=reward((1,w,0))
c=max(score)
assert abs(score[0]-c)<1e-12 and abs(score[-1]-c)<1e-12
Y=(.657,.161,.182)
a=(Y[1]-u[-1])/(u[0]-u[-1])
gap=Y[0]+w*Y[1]-c
alpha=gap/(1-c)
assert 0<=a<=1
print('dual weight, limit, observed, TV, contamination',w,c,gap+c,gap,alpha)
for name,t,z in [('TV',a,0),('exception', (Y[1]/(1-alpha)-u[-1])/(u[0]-u[-1]),alpha)]:
    x=[(t*s[0]+(1-t)*s[-1])*(1-z) for s in (e,u,n)]
    x[0]+=z
    print(name,'Jan 2021 weight',t,'predicted',x)
    assert 0<=t<=1
    assert abs(max(abs(xi-yi) for xi,yi in zip(x,Y))-(gap if not z else 0.))<1e-11
with src.open() as f:
    rows=[r for r in csv.DictReader(f) if '2010-01'<=r['month']<='2011-01']
p=[int(x['UE'])/sum(int(x['U'+j]) for j in S) for x in rows]
assert len(p)==13
print('2010 union range, destination mean, origin mean',min(p),max(p),sum(p[:12])/12,sum(p[1:])/12)
