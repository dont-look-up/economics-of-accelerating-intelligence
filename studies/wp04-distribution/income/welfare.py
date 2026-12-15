"""Normative comparisons at fixed total demand. No cross-country calibration."""
from decimal import Decimal, localcontext
from fractions import Fraction as F
from itertools import permutations,product
from math import prod
from baskets import pct
from transport import LAB,DIRECT,PENSION,write

ORDERS=tuple(permutations(range(5)))
ETA=(0,1,2,5)
P=F(11,16)
SCALE_20=P**(-33)


def growth_pct(x):
    return pct(x)


def welfare_power(x,y,eta):
    """Common price and output factor. Exact twentieth powers for eta=0,1,2,5."""
    if eta==1:
        return SCALE_20*F(prod(y),prod(x))**4
    if 20%(1-eta)!=0:
        raise ValueError('Incompatible exponent')
    exp=1-eta
    return SCALE_20*(sum(F(i)**exp for i in y)/sum(F(i)**exp for i in x))**(20//exp)


def levels(order,t):
    """t weights the unspent pension income in both states. No induced spending."""
    lam=F(2,5)+F(3,5)*t
    assets=[DIRECT[i]+lam*PENSION[i] for i in order]
    x=[F(8,1000)*lab+F(8,10000)*a for lab,a in zip(LAB,assets)]
    y=[F(42,10000)*lab+F(55,100000)*a for lab,a in zip(LAB,assets)]
    return x,y


def cases():
    for t,order in product((F(0),F(1,2),F(1)),ORDERS):
        x,y=levels(order,t)
        growth=[SCALE_20*(b/a)**20 for a,b in zip(x,y)]
        lorenz=[SCALE_20*(sum(sorted(y)[:k])/sum(sorted(x)[:k]))**20 for k in range(1,6)]
        welfare=[welfare_power(x,y,e) for e in ETA]
        median=SCALE_20*(sorted(y)[2]/sorted(x)[2])**20
        assert lorenz[-1]==welfare[0]
        item=dict(theta=str(t),order=''.join(str(i+1) for i in order),
                  median_pct=pct(median),individual_pct=pct(sorted(growth)[2]),
                  losses=sum(g<1 for g in growth),
                  post_dominates=int(min(lorenz)>=1 and max(lorenz)>1),
                  pre_dominates=int(max(lorenz)<=1 and min(lorenz)<1))
        item.update({'eta'+str(e)+'_pct':pct(w) for e,w in zip(ETA,welfare)})
        item.update({'gl'+str(k)+'_pct':pct(g) for k,g in enumerate(lorenz,1)})
        yield item


def summary(rows):
    for t in ('0','1/2','1'):
        group=[r for r in rows if r['theta']==t]
        for eta in ETA:
            key='eta'+str(eta)+'_pct'
            pairs=[(Decimal(r[key]),r['order']) for r in group]
            assert all(v!=0 for v,_ in pairs)
            yield dict(theta=t,eta=eta,min_pct=min(pairs)[0],min_order=min(pairs)[1],
                       max_pct=max(pairs)[0],max_order=max(pairs)[1],
                       negative=sum(v<0 for v,_ in pairs),
                       sign_conflict_with_median=sum(Decimal(r[key])*Decimal(r['median_pct'])<0
                                                     for r in group),
                       post_dominates=sum(r['post_dominates'] for r in group),
                       pre_dominates=sum(r['pre_dominates'] for r in group))


def counter():
    """Two equal-sized wage slots, economic coefficients as in the larger markup case."""
    cells=tuple(product(range(2),repeat=3))
    def level(z):
        i,j,k=z
        l=F((46,54)[i],100)
        a=F((35,65)[j]+(35,65)[k],100)
        return F(8,10)*l+F(8,100)*a,F(42,100)*l+F(11,100)*a
    pure=[]
    for j,k in product(range(2),repeat=2):
        pure.append([(0,j,k),(1,1-j,1-k)])
    mixed=[x for x in cells if sum(x)%2==0]
    for group in [*pure,mixed]:
        q=(len(group)-1)//2
        old,new=[sorted(z)[q] for z in zip(*(level(z) for z in group))]
        assert all(sum(c[j] for c in group)*2==len(group) for j in range(3))
        yield dict(group='mixed' if group==mixed else 'pure',
                   points='|'.join(''.join(str(i+1) for i in x) for x in group),
                   q0=str(old),q1=str(new),nominal_ratio=str(new/old),
                   growth_pct=pct((new/old)**20*F(33,40)**(-33)),
                   growth_b35_pct=pct((new/old)**20*F(33,40)**(-37)))


if __name__=='__main__':
    rows=list(cases())
    write('welfare',rows)
    write('welfare_summary',list(summary(rows)))
    write('counterexample',list(counter()))
