"""Finite LP with a feasible zero point. Rational certificates, Python 3.10+.

Ax <= b, x >= 0, b >= 0 with integer coefficients. Fraction-free dictionary
updates use the same Bareiss principle as the WP01-G review. This version
stores only nonbasic columns and returns primal and dual certificates. No
estimate or observation is shared between the two analyses.
"""
from fractions import Fraction as Q


def check(c, A, b, x, y):
    if len(x) != len(c) or len(y) != len(A) or len(A) != len(b):
        raise ValueError('nonconforming certificate')
    if min(x)<0 or min(y)<0:
        raise ValueError('negative certificate')
    def dot(v,w):
        return sum((a*d for a,d in zip(v,w) if a and d),Q(0))
    if any(dot(row,x)>rhs for row,rhs in zip(A,b)):
        raise ValueError('primal infeasible')
    if any(dot(col,y)<obj for col,obj in zip(zip(*A),c)):
        raise ValueError('dual infeasible')
    val=dot(x,c)
    if val != dot(y,b):
        raise ValueError('duality gap')
    return val


def optimize(c,A,b):
    n,m=len(c),len(b)
    if min(b)<0 or len(A)!=m or any(len(row)!=n for row in A):
        raise ValueError('bad LP dimensions or origin')
    T=[list(a)+[u] for a,u in zip(A,b)]+[[-v for v in c]+[0]]
    if not all(isinstance(k,int) for row in T for k in row):
        raise ValueError('use integers')
    basis, nonbasic=list(range(n,n+m)),list(range(n))
    D=1
    previous=set()
    bland=False
    for steps in range(20000):
        state=frozenset(basis)
        if state in previous:
            bland=True
        previous.add(state)
        candidates=[j for j in range(n) if T[-1][j]<0]
        if not candidates:
            break
        if bland:
            j=min(candidates,key=lambda k:nonbasic[k])
        else:
            j=min(candidates,key=lambda k:(T[-1][k],nonbasic[k]))
        i=None
        for h in range(m):
            if T[h][j]<=0:
                continue
            if i is None:
                i=h
            else:
                diff=T[h][-1]*T[i][j]-T[i][-1]*T[h][j]
                if diff<0 or (diff==0 and basis[h]<basis[i]):
                    i=h
        if i is None:
            raise ValueError('unbounded')
        pivotrow=T[i]
        piv=pivotrow[j]
        for h,row in enumerate(T):
            if i==h:
                continue
            v=row[j]
            if v:
                T[h]=[(piv*t-v*p)//D for t,p in zip(row,pivotrow)]
                T[h][j]=-v
            elif D!=piv:
                T[h]=[t*piv//D if t else 0 for t in row]
        pivotrow[j]=D
        D=piv
        basis[i],nonbasic[j]=nonbasic[j],basis[i]
    else:
        raise ArithmeticError('pivot budget')
    x=[Q()] * n
    y=[Q()] * m
    for h,i in enumerate(basis):
        if i<n:
            x[i]=Q(T[h][-1],D)
    for k,j in enumerate(nonbasic):
        if j>=n:
            y[j-n]=Q(T[-1][k],D)
    val=check(c,A,b,x,y)
    if val!=Q(T[-1][-1],D):
        raise ArithmeticError('value disagreement')
    return val,x,y,steps
