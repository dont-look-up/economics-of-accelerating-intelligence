"""Row-specific prices and equilibrium demand under a fixed paired asset list.

Compute exact bounds for the lower median over every common split assignment
via a three-row LP on permutation weights. All real growth comparisons use
20th powers of positive rational amounts. Printed decimals are for reading.
"""
from fractions import Fraction as F
from itertools import permutations
from decimal import Decimal,localcontext

from transport import LAB,DIRECT,PENSION,solve,check_problem,write

ORDERS=tuple(permutations(range(5)))
BASKETS={'common':(3,)*5,'low_wage_high':(5,4,3,2,1),'high_wage_high':(1,2,3,4,5)}
CLAIM=tuple(10*d+4*r for d,r in zip(DIRECT,PENSION))
MULT=1_000_000


def pct(power):
    with localcontext() as c:
        c.prec=60
        z=(Decimal(power.numerator)/Decimal(power.denominator))**Decimal('.05')
        return f'{100*(z-1):.10f}'


def name(i):
    return ''.join(str(h+1) for h in ORDERS[i])


def encode(weights):
    return '|'.join(name(j)+'='+str(w) for j,w in sorted(weights.items()))


def tables(markup,b):
    p=F(markup*55,10000)
    rent=55 if markup==125 else 110
    X=tuple((8000*LAB[i]+80*CLAIM[j])**20 for i in range(5) for j in range(5))
    Y=tuple((4200*LAB[i]+rent*CLAIM[j])**20*p**(-b[i]) for i in range(5) for j in range(5))
    L=F(sum(x*y for x,y in zip(b,LAB)),2000)
    D=tuple(sum(b[i]*CLAIM[j] for i,j in enumerate(order)) for order in ORDERS)
    c0,c1=1-F(80,100)*L,1-F(42,100)*L/p
    d0,d1=F(80,20_000_000),F(rent,20_000_000)/p
    def corr(z):
        assert 0<c0-d0*z<=1 and 0<c1-d1*z<=1
        return (c0-d0*z)/(c1-d1*z)
    def take(mat):
        return [tuple(mat[i*5+j] for i,j in enumerate(order)) for order in ORDERS]
    cells=take(X),take(Y)
    levels=tuple(tuple(sorted(row)[2] for row in period) for period in cells)
    return p,D,corr,cells,levels


def limits(markup,b):
    p,D,corr,cells,levels=tables(markup,b)
    def factor(j,independent):
        v=F(levels[1][j],levels[0][j])*p**(-30)
        return v*corr(D[j])**20 if independent else v
    increasing=corr(max(D))>=corr(min(D))
    for lower in (False,True):
        sign=1 if increasing!=lower else -1
        A,B=(1,0) if lower else (0,1)
        # A comparison set selects a lower quantile no larger than u and a
        # second lower quantile no smaller than v. Reverse times for infima.
        choose=min if lower else max
        bound=choose(factor(j,True) for j in range(120))
        closed=choose(factor(j,False) for j in range(120))
        tied=False
        result=None
        tested=0
        for u in sorted(set(t for item in cells[A] for t in item)):
            a=tuple(sum(t<=u for t in item) for item in cells[A])
            if max(a)<3:
                continue
            for v in sorted(set(t for item in cells[B] for t in item)):
                bcount=tuple(sum(t>=v for t in item) for item in cells[B])
                # One fixed common portfolio order across all rows.
                pivot=next((j for j in range(120) if a[j]>=3 and bcount[j]>=3),None)
                if pivot is None:
                    continue
                ratio=F(u,v) if lower else F(v,u)
                ratio*=p**(-30)
                optimistic=ratio*corr(max(D) if sign>0 else min(D))**20
                if (optimistic>bound if lower else optimistic<bound):
                    continue
                # A basic vertex has denominator at most 200 (determinant
                # bound for three columns). Thus MULT makes B secondary.
                rows=[(1,)*120+(0,0),tuple(2*x for x in a)+(-1,0),
                      tuple(2*x for x in bcount)+(0,-1)]
                c=tuple(sign*MULT*d+t for d,t in zip(D,bcount))+(0,0)
                value,x,y=solve(rows,(1,5,5),c)
                check_problem(rows,(1,5,5),c,value,x,y)
                x={j:w for j,w in x.items() if j<120}
                assert sum(x.values())==1 and len(x)<=3
                d=sum(D[j]*w for j,w in x.items())
                ah=sum(a[j]*w for j,w in x.items())
                bh=sum(bcount[j]*w for j,w in x.items())
                assert min(ah,bh)>=F(5,2)
                possible=bh>F(5,2)
                val=ratio*corr(d)**20
                tested+=1
                if choose(bound,val)!=val:
                    continue
                if val==bound and tied and not possible:
                    continue
                tied=possible if val!=bound else possible or tied
                bound=val
                old,new=(v,u) if lower else (u,v)
                result=dict(pure_total_pct=pct(closed),
                            pure_foreign_pct=pct(choose(factor(j,True) for j in range(120))),
                            split_foreign_pct=pct(val),attained=int(tied),weights=encode(x),
                            strict_pivot=name(pivot),A=str(ah),B=str(bh),
                            asset_score=str(d),old_cell=1+next(i for i in range(25)
                                if cells[0][next(j for j,o in enumerate(ORDERS) if o[i//5]==i%5)][i//5]==old),
                            new_cell=1+next(i for i in range(25)
                                if cells[1][next(j for j,o in enumerate(ORDERS) if o[i//5]==i%5)][i//5]==new))
        assert result
        result['lp_checks']=tested
        yield ('lower' if lower else 'upper'),result


def main():
    out=[]
    for m in (125,150):
        for label,b in BASKETS.items():
            for side,r in limits(m,b):
                out.append(dict(markup=m,baskets=label,endpoint=side,**r))
                print(m,label,side,r['pure_total_pct'],r['pure_foreign_pct'],
                      r['split_foreign_pct'],r['attained'],r['weights'],r['lp_checks'],flush=True)
    write('baskets',out)


if __name__=='__main__':
    main()
