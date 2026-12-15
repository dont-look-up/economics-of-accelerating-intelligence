"""Independent rough model. Floats for exploration only."""
import csv,itertools
from pathlib import Path

def read():
    with Path('flows.csv').open() as f:
        data=[r for r in csv.DictReader(f) if "1995-01"<=r["month"]<="2025-09"]
    assert len(data)==369
    counts=[[[int(r[a+b]) for b in 'EUN'] for a in 'EUN'] for r in data]
    pop=list(map(sum,counts[0]))
    coeff=[]
    for t,row in enumerate(counts):
        prob=[[x/sum(v) for x in v] for v in row]
        pi=[[p*x for x in v] for p,v in zip(pop,prob)]
        pop=list(map(sum,zip(*pi)))
        if t==len(data)-1: break
        r,d=[a/b for a,b in zip(pi[0],pop)][1:]
        p,q=[v[0]/sum(v) for v in counts[t+1][1:]]
        u,n=[v[1]/(v[1]+v[2]) for v in counts[t+1][1:]]
        def aux(r,p):
            return (1-p, (1-r)/r, min(r*p/(1-r),1-p), min(r*(1-p)/(1-r),p))
        coeff.append((u,n,*aux(r,p),*aux(d,q)))
    return [x['month'] for x in data],coeff

D,C=read()
def matrix(row,cu,cn):
    u,n,r,b,a,c,s,bb,aa,cc=row
    z=(a if cu<0 else c)*cu
    w=(aa if cn<0 else cc)*cn
    return (u,n,r-b*z,r+z,s+w)
def advance(m,a,x,y):
    u,n,p,s,t=m
    aa=p*a+s*x; b=t*y
    return u*aa+n*b,(1-u)*aa+(1-n)*b

def line(data,control,active,start,end):
    x=y=0
    stocks=[]
    for t,row in enumerate(data):
        a=int(start<=t<=end)
        stocks.append((a+x+y,x,y))
        c,d=control(t,a,x,y,row)
        x,y=advance(matrix(row,c,d),a,x,y)
    return stocks
def bounds(i,b):
    rows=C[i:i+60]
    def extreme(z):
        return lambda t,a,x,y,r:(z if x>=a*r[3] else -z,z)
    s=line(rows,extreme(b),1,0,59)
    f=line(rows,extreme(-b),1,24,35)
    return 5*max(f)[0]-max(s)[0],i,s.index(max(s)),f.index(max(f)),max(s),max(f)
def initial(i,b,broad=False,switch=26):
    rows=C[i:i+60]
    def action(t,a,x,y,row):
        j=b if 24<=t<35 else -b
        return j,(-b if switch<=t<35 else b) if broad else j
    s=line(rows,action,1,0,59); f=line(rows,action,1,24,35)
    return 5*max(f)[0]-max(s)[0],i,s.index(max(s)),f.index(max(f)),max(s),max(f)
def root(f):
    lo,hi=0,1
    for j in range(29):
        b=(lo+hi)/2
        v=min(f(i,b) for i in range(251))
        if v[0]<0: hi=b
        else: lo=b
    print(lo,hi,D[v[1]],v)
if __name__=="__main__":
    for func in [bounds,initial,lambda i,b:initial(i,b,True)]:
        root(func)
    print("ratios",min(v[3] for v in C),max(v[3] for v in C))
    for b in [.55,.60,.70,.75,.8]:
        x=sorted(bounds(i,b) for i in range(251))
        print(b,len([j for j in x if j[0]<0]),[(D[r[1]],round(r[0],3),r[2:4]) for r in x[:4]])
