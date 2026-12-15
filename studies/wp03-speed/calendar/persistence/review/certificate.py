"""Exploratory exact C3 derivation after the unconstrained numerical reconstruction."""
from fractions import Fraction as F
from decimal import Decimal as D
from pathlib import Path
import sys

from history import advance, check, date_index, dot, flows, normalize, read
def support(pooled,v,radius):
    # Optimize over the rational coordinate box intersected with the simplex.
    # For three states the box and a TV ball give the same feasible rows.
    score=[]
    for row in pooled:
        x=[max(F(0),p-radius) for p in row]
        for j in sorted(range(3), key=v.__getitem__,reverse=True):
            x[j]+=min(1-sum(x),row[j]+radius-x[j])
        assert sum(x)==1 and min(x)>=0 and sum(abs(q-p) for p,q in zip(row,x))<=2*radius
        score.append(dot(x,v))
    return tuple(score)

UNIT_U=(F(0),F(1),F(0))


def exact(root):
    check(root)
    raw,_=flows(root)
    def normalized(m):
        return tuple(normalize(tuple(F(x) for x in row)) for row in m)
    kernels={t:normalized(x) for t,x in raw.items()}
    first=date_index('2025-10')
    pooled=normalized([[x+y for x,y in zip(a,b)]
                       for a,b in zip(raw[first-1],raw[first+2])])
    Dm,J=kernels[first+2],kernels[first+3]
    data,=read(root,'interruption/target.csv')
    y=normalize(tuple(F(data[j]) for j in 'EUN'))
    ref=J[1]
    e,u,n=[advance(row,J) for row in Dm]
    # Decompose y = alpha e + beta u + (1-alpha-beta) ref.
    def area(a,b):
        return (a[0]-ref[0])*(b[1]-ref[1])-(a[1]-ref[1])*(b[0]-ref[0])
    alpha,beta=area(y,u)/area(e,u),area(e,y)/area(e,u)
    weight=alpha+beta
    assert min(alpha,beta,1-weight)>0
    assert tuple(alpha*v+beta*w+(1-weight)*h for v,w,h in zip(e,u,ref))==y
    remain_squared=beta/weight
    b=1-pooled[1][0]
    # Use two rational bounds from the blind support run.
    record=Path(__file__).with_name('missing.txt').read_text().splitlines()[0]
    lower,upper=map(F,record.split(' | ')[1:])
    assert max(1-pooled[0][0],pooled[1][2])<lower<upper<b
    assert (b-upper)**2<remain_squared<(b-lower)**2
    f=((ref[1]-y[1])/(y[0]-ref[0]),F(1),F(0))
    v=tuple(dot(h,f) for h in (e,u,n))
    assert 0<f[0]<1 and v[0]>v[1]>v[2]
    target=dot(y,f)
    assert target==dot(ref,f)==v[0]+remain_squared*(v[1]-v[0]) and ref!=y
    # Exact rational support at a radius strictly above the candidate.
    post_oct=support(pooled,v,upper)
    assert post_oct[2]<v[1]<post_oct[1]<post_oct[0]==v[0]
    post_sep=support(pooled,post_oct,upper)
    assert post_sep[1]>target
    alternatives=[post_oct[1],v[1]]
    for d in range(date_index(data['loss_dates'].split('/')[0]),first-1):
        x=UNIT_U
        for month in range(d+1,first):
            x=advance(x,kernels[month])
        alternatives.append(dot(x,post_sep))
    assert max(alternatives)<target
    # September optimum in the active region is v_E - (b-r)^2 (v_E-v_U).
    def dec(x): return D(x.numerator)/D(x.denominator)
    print('C3 exact formula, radius (probability)',f'{dec(b)-dec(remain_squared).sqrt():.16f}')
    print('Only September and December, shares',f'{dec(weight):.15f}',f'{dec(1-weight):.15f}')
    print('All other dates separated by at least',f'{dec(target-max(alternatives)):.12f}')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    exact(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent.parent)
