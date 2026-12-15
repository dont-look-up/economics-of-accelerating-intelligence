"""Exact three-marginal income bounds. No model code imported from the baseline.

Coefficients are integers in millionths of the numeraire per unit of output.
An integer determinant tableau supplies rational primal and dual certificates.
"""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import csv

ROOT=Path(__file__).resolve().parent
LAB=(8,13,19,25,35)
DIRECT=(0,0,3,7,90)
PENSION=(0,5,15,30,50)
CELLS=tuple(product(range(5),repeat=3))
CASES=tuple(product((125,150),(0,4,10)))
# One equality per labor slot, then all but the redundant last row per asset list.
MARGINS=tuple(tuple(int(idx[a]==i) for idx in CELLS)
              for a in range(3) for i in range(5 if not a else 4))


def levels(markup,payout):
    old,new=[],[]
    for i,j,k in CELLS:
        asset=10*DIRECT[j]+payout*PENSION[k]
        old.append(8000*LAB[i]+80*asset)
        new.append(4200*LAB[i]+(55 if markup==125 else 110)*asset)
    return tuple(old),tuple(new)


def quantile(array,weights):
    mass=0
    for level,w in sorted((array[i],w) for i,w in weights.items() if w):
        mass+=w
        if mass>=F(5,2):
            return level
    raise ValueError('Insufficient mass')


def solve(rows,rhs,c):
    """Maximize c'x subject to A x=b and x nonnegative. Return exact certificate.

    Assumes nonnegative right sides, independent constraint rows, bounded problem.
    A phase-one failure returns a separating dual vector. All pivot comparisons
    use Bland order. A row stores D times B^{-1}[A,I,b] for a common determinant D.
    """
    m,n=len(rows),len(c)
    T=[list(row)+[int(i==j) for j in range(m)]+[rhs[i]] for i,row in enumerate(rows)]
    assert len(rhs)==m and all(len(r)==n+m+1 and r[-1]>=0 for r in T)
    basis=list(range(n,n+m))
    D=1
    def pivot(i,j):
        nonlocal D
        row=T[i]
        p=row[j]
        assert p!=0 and (p>0 or row[-1]==0)
        sign=1 if p>0 else -1
        for h,r in enumerate(T):
            if i==h:
                continue
            q=r[j]
            if q:
                T[h]=[(p*a-q*b)//(D*sign) for a,b in zip(r,row)]
            elif p*sign!=D:
                T[h]=[p*sign*a//D for a in r]
        if sign<0:
            T[i]=[-a for a in row]
        basis[i],D=j,abs(p)

    def phase(obj):
        steps=0
        while True:
            costs=[obj[j] for j in basis]
            weighted=[(w,row) for w,row in zip(costs,T) if w]
            entering=next((j for j,cost in enumerate(obj)
                           if cost*D>sum(w*r[j] for w,r in weighted)),None)
            if entering is None:
                val=F(sum(w*r[-1] for w,r in weighted),D)
                dual=tuple(F(sum(w*r[j] for w,r in weighted),D) for j in range(n,n+m))
                return val,dual
            i=min((i for i,r in enumerate(T) if r[entering]>0),
                  key=lambda i:(F(T[i][-1],T[i][entering]),basis[i]))
            pivot(i,entering)
            steps+=1
            if steps>5000:
                raise ArithmeticError('Unexpected simplex iteration count')

    status,y=phase([0]*n+[-1]*m)
    if status<0:
        return None,{},y
    assert status==0
    for i,j in enumerate(basis):
        if j>=n:
            assert T[i][-1]==0
            pivot(i,next(h for h in range(n) if T[i][h]))
    val,y=phase(c)
    x={j:F(r[-1],D) for j,r in zip(basis,T) if r[-1]}
    assert all(j<n and w>0 for j,w in x.items())
    return val,x,y


def check_problem(rows,rhs,c,value,x,dual):
    """Check primal, dual or infeasibility directly, without the tableau."""
    dot=sum(a*b for a,b in zip(rhs,dual))
    if value is None:
        assert dot<0
    else:
        assert dot==value==sum(c[j]*w for j,w in x.items())
        assert min(x.values())>=0
        assert all(sum(row[j]*w for j,w in x.items())==b for row,b in zip(rows,rhs))
    for j,cost in enumerate(c):
        assert sum(row[j]*d for row,d in zip(rows,dual) if row[j])>=(0 if value is None else cost)


def encode(x):
    return '|'.join(''.join(str(k+1) for k in CELLS[j])+'='+str(w) for j,w in sorted(x.items()))


def search(markup,payout):
    old,new=levels(markup,payout)
    lo=F(21,40)
    assert all(F(y,x)>=lo for x,y in zip(old,new))
    bottom={CELLS.index((i,j,j)):F(1) for i,j in enumerate((1,2,0,3,4))}
    assert F(quantile(new,bottom),quantile(old,bottom))==lo
    # A known feasible common portfolio order supplies only a starting value.
    best={CELLS.index((i,j,j)):F(1) for i,j in enumerate((4,1,0,2,3))}
    incumbent=F(quantile(new,best),quantile(old,best))
    duals=[]
    for u in sorted(set(old)):
        # Scale each type to unit mass. 2 times old hits minus surplus = 5.
        rows=[row+(0,) for row in MARGINS]+[tuple(2*int(a<=u) for a in old)+(-1,)]
        rhs=[1]*13+[5]
        while True:
            c=tuple(int(b*incumbent.denominator>incumbent.numerator*u) for b in new)+(0,)
            value,x,y=solve(rows,rhs,c)
            check_problem(rows,rhs,c,value,x,y)
            if value is None or value<=F(5,2):
                duals.append(dict(markup=markup,payout=payout,threshold=u,
                                  ratio_test=str(incumbent),
                                  certificate='infeasible' if value is None else 'bound',
                                  ceiling='' if value is None else str(value),
                                  dual='|'.join(map(str,y))))
                break
            x.pop(len(CELLS),None)
            candidate=F(quantile(new,x),quantile(old,x))
            assert candidate>incumbent
            incumbent,best=candidate,x
    for z in duals:
        assert F(z['ratio_test'])<=incumbent
    return dict(markup=markup,payout=payout,minimum=str(lo),maximum=str(incumbent),
                lower=encode(bottom),upper=encode(best),old_q=quantile(old,best),
                new_q=quantile(new,best),certificates=len(duals)),duals


def write(name,rows):
    with (ROOT/'results'/(name+'.csv')).open('w',newline='',encoding='utf-8') as fp:
        stream=csv.DictWriter(fp,fieldnames=list(rows[0]),lineterminator='\n')
        stream.writeheader()
        stream.writerows(rows)


def main():
    rows,duals=[],[]
    for a,b in CASES:
        row,proof=search(a,b)
        print(a,b,row['maximum'],row['upper'],flush=True)
        rows.append(row)
        duals.extend(proof)
    write('three_way',rows)
    write('three_way_dual',duals)


if __name__=='__main__':
    main()
