from monthly import *
from cohort import integer_input
from itertools import product
from math import prod,log

def setup(series,target,origin,q):
    assert len(target)==len(origin)==3
    assert set(range(target.start-3,target.stop)).isdisjoint(range(origin.start-3,origin.stop))
    y=integer_input(series,False)
    n,d=q.numerator,q.denominator-q.numerator
    fixed={j:tuple(d*y[t-j] for t in (*target,*origin)) for j in range(4)}
    z=[n*y[t] for t in range(target.start-3,target.stop)]
    low=(z[0],0,z[-1])
    high=tuple(sum(z[t:t+4]) for t in range(3))
    return fixed,z,low,high

def fill(x,z,lo,hi):
    bottom=tuple(a+b for a,b in zip(x,lo))
    top=tuple(a+b for a,b in zip(x,hi))
    mass=sum(x[:3])+sum(z)
    cuts=sorted(set(bottom+top))
    f=lambda y:tuple(max(a,min(b,y)) for a,b in zip(bottom,top))
    if sum(bottom)==mass:
        return bottom
    for a,b in zip(cuts,cuts[1:]):
        l,h=sum(f(a)),sum(f(b))
        if l<=mass<=h and l<h:
            return f(a+F((b-a)*(mass-l),h-l))
    raise ValueError((x,z,lo,hi))

def value(x,z,l,h):
    p=fill(x,z,l,h)
    return F(prod(p),prod(x[3:]))

def derivative(model):
    fixed,z,lo,hi=model
    N=list(fixed)
    while True:
        alive=[]
        bottom=tuple(map(min,zip(*(fixed[h] for h in N))))
        top=tuple(map(max,zip(*(fixed[h] for h in N))))
        a=fill(bottom,z,lo,hi)+bottom[3:]
        b=fill(top,z,lo,hi)+top[3:]
        for i in N:
            def better(j):
                x,y=fixed[i],fixed[j]
                delta=[(d-c)*(1 if k<3 else -1) for k,(c,d) in enumerate(zip(x,y))]
                return sum(F(t, h if t>0 else l) for t,l,h in zip(delta,a,b))>0
            if not any(better(j) for j in N):
                alive.append(i)
        if len(alive)==len(N):
            return alive
        assert alive
        N=alive

def aggregate(series,period,side,q):
    A,B=windows(period)
    rows=[]
    for m in MARKETS:
        for index,k in enumerate(OCC):
            target,origin=((B,A) if (index==0)==(side>0) else (A,B))
            model=setup(series[m][k],target,origin,q)
            indices=derivative(model)
            vals=[(value(model[0][i],*model[1:]),i) for i in indices]
            r,i=max(vals)
            rows.append((m,k,r,i,indices))
    return prod(row[2] for row in rows),rows

if __name__=='__main__':
    series=data(source())
    for period,side in product(('pre','main'),(1,-1)):
        for q in map(F,['0','.01','.05','.07','.075','.08','.10','.25','.50']):
            result,rows=aggregate(series,period,side,q)
            fails=[(m,k,inds) for m,k,r,i,inds in rows if len(inds)>1]
            print(period,side,q,round(side*log(result)/18,8),fails)
