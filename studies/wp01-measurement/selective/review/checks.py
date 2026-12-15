"""Small exact enumerations and direct covariance calculation."""
from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement, permutations
from math import fsum, lcm, log, sqrt
from collections import defaultdict

from estimates import incidence, ideal, avg, impute, time, ols
from rank import critical, rank_range, allowed


def check_paths():
    for m in range(2,10):
        for h in range(1,m):
            d,less,inside,total=critical(m,h)
            paths=[]
            for chosen in combinations(range(m),h):
                s=0
                trace=[0]
                for j in range(m):
                    s+=j in chosen
                    trace.append(s)
                distance=max(abs(m*v-h*t) for t,v in enumerate(trace))
                paths.append((distance,trace))
            for bound in range(m*h+1):
                assert sum(v<=bound for v,_ in paths)==allowed(m,h,bound)
            assert len(paths)==total and less*120<119*total<=inside*120
            for bound in {d,(m+1)//2,max(d//2,(m+1)//2)}:
                for b in range(4):
                    grouped=defaultdict(set)
                    for v,trace in paths:
                        if v>bound:continue
                        for k,s in enumerate(trace):
                            for u in range(b+1):
                                for w in range(3-b+1):
                                    grouped[s+u].add(k+u+w)
                    for a in range(h+b+1):
                        low,high=rank_range(m,h,b,3,bound,a)
                        assert grouped[a]==set(range(low,high+1))


def check_outcomes():
    for n in range(1,4):
        for m in range(1,4):
            size=lcm(n,m)
            for x in combinations_with_replacement([4,5,10],n):
                for y in combinations_with_replacement([3,4,5],m):
                    u=x*(size//n)
                    results=set()
                    for v in set(permutations(y*(size//m))):
                        pairs=list(zip(u,v))
                        results.add((sum(5*d<=4*c for c,d in pairs),
                                     sum(d<c for c,d in pairs),sum(max(c-d,0) for c,d in pairs)))
                    for i,expect in enumerate((incidence(x,y),incidence(x,y,0),ideal(x,y))):
                        a=[F(w[i],size) for w in results]
                        assert expect==(min(a),max(a))


def matrix_check(rows):
    fill=impute(rows)
    matrix=[]
    y=[]
    for x in rows:
        matrix.append([1.,float(x.z),log(x.f0)])
        y.append(log(time(x,fill)))
    trans=list(zip(*matrix))
    dot=lambda u,v:fsum(x*y for x,y in zip(u,v))
    inv=[[dot(a,b) for b in trans]+[float(i==j) for j in range(3)] for i,a in enumerate(trans)]
    for i in range(3):
        inv[i]=[v/inv[i][i] for v in inv[i]]
        for j in range(3):
            if j!=i:
                inv[j]=[a-inv[j][i]*b for a,b in zip(inv[j],inv[i])]
    inv=[v[3:] for v in inv]
    coef=[dot(v,[dot(t,y) for t in trans]) for v in inv]
    error=[q-dot(r,coef) for r,q in zip(matrix,y)]
    lev=[dot(r,[dot(col,r) for col in inv]) for r in matrix]
    w=[dot(inv[1],r) for r in matrix]
    by=defaultdict(float)
    for x,wi,err in zip(rows,w,error):
        by[x.who]+=wi*err
    target=ols(rows,fill)
    n=len(rows)
    for name,value in [("log_effect",coef[1]),("classical_se",sqrt(inv[1][1]*dot(error,error)/(n-3))),
                       ("hc3_se",sqrt(fsum((u*v/(1-h))**2 for u,v,h in zip(w,error,lev)))),
                       ("cluster_se",sqrt(fsum(s*s for s in by.values())*16/15*(n-1)/(n-3)))]:
        assert abs(target[name]-value)<1e-10,name
