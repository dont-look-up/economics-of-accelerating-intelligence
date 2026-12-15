"""Independent without-replacement simultaneous bands for WP01-S."""
from functools import lru_cache
from math import comb, inf
from fractions import Fraction as F

from estimates import forecast, bounds, impute, avg, arms, ideal, incidence


def ceil_ratio(a,b):
    return -((-a)//b)


def allowed(m,h,d):
    """Count paths within an integer rank box. Use ascending rank k."""
    if d<0:return 0
    prior=[1]+[0]*h
    for k in range(1,m+1):
        nxt=[0]*(h+1)
        lo=max(0,k-(m-h),ceil_ratio(k*h-d,m))
        hi=min(k,h,(k*h+d)//m)
        for j in range(lo,hi+1):
            nxt[j]=prior[j]+(prior[j-1] if j else 0)
        prior=nxt
    return prior[h]


@lru_cache(None)
def critical(m,h):
    assert 0<h<m
    if h>m-h:return critical(m,m-h)
    total=comb(m,h)
    a,b=-1,h*(m-h)
    while b-a>1:
        v=(a+b)//2
        if allowed(m,h,v)*120>=119*total:b=v
        else:a=v
    less,inside=allowed(m,h,b-1),allowed(m,h,b)
    assert less*120<119*total<=inside*120
    return b,less,inside,total


def rank_range(m,h,b,blocks,d,a):
    """Return an outer count band on N=M+B from a observed <= t."""
    assert 0<=a<=h+b
    s_low=max(0,a-b)
    s_hi=min(h,a)
    left=a+max(0,ceil_ratio((m-h)*s_low-d,h))
    right=a+(blocks-b)+min(m-h,((m-h)*s_hi+d)//h)
    assert a<=left<=right<=m+blocks-(h+b-a)
    return left,right


def invert(m,h,b,blocks,d,ordered,upper_times,top,known_zeros,observed_zeros):
    """Form lower (upper_times=False) or upper outcome quantiles directly.

    Quantile endpoint zero can mean an infimum attained only in closure.
    top=inf means no upper bound. Only one side reaches either endpoint
    in the incidence comparison. known_zeros uses issue-level eligibility.
    """
    total=m+blocks
    assert len(ordered)==h+b
    quant=[]
    for a in range(observed_zeros,h+b+1):
        lo,hi=rank_range(m,h,b,blocks,d,a)
        # For t>=0 all fixed zeros, including unobserved zeros, are included.
        if known_zeros:
            lo=max(lo,known_zeros+(a-observed_zeros))
        if a==observed_zeros and known_zeros:
            assert lo==known_zeros<=hi
        limit=lo if upper_times else hi
        assert lo<=hi and limit>=len(quant)
        quant.extend([(0 if a==0 else ordered[a-1])]*(limit-len(quant)))
    quant.extend([top]*(total-len(quant)))
    assert len(quant)==total and quant==sorted(quant)
    return tuple(quant)


def outcomes(rows,mode,side):
    fill=impute(rows)
    result=[]
    for part in arms(rows):
        times=[bounds(x,mode,fill)[side] for x in part]
        dat=[]
        for cls in (None,True,False):
            values=times if cls is None else [
                min(t,240) if forecast(x,20)==cls else 0 for t,x in zip(times,part,strict=True)]
            zeros=0 if cls is None else sum(forecast(x,20)!=cls for x in rows)
            dat.append((sorted(values),inf if cls is None else 240,zeros,values.count(0)))
        result.append(dat)
    return result


def project(pair):
    # pair indexed by treatment, outcome family, lower/upper potential quantile.
    (denied,perm)=pair
    a,b=denied[0]
    c,d=perm[0]
    eligible0,rest0=denied[1:]
    eligible1,rest1=perm[1:]
    cap=lambda x:[min(v,240) for v in x]
    return dict(inc_min=incidence(a,d)[0],inc_max=incidence(b,c)[1],
                gain_min=ideal(cap(a),cap(d))[0],gain_max=ideal(cap(b),cap(c))[1],
                vs_never_min=avg(eligible0[0])-avg(eligible1[1]),
                vs_never_max=avg(eligible0[1])-avg(eligible1[0]),
                vs_always_min=avg(rest1[0])-avg(rest0[1]),
                vs_always_max=avg(rest1[1])-avg(rest0[0]))


def band(rows,mode,blocks,fixed_zeros=True):
    n=len(rows)
    m=n-blocks
    observed=[outcomes(rows,mode,j) for j in (0,1)]
    ns=tuple(map(len,arms(rows)))
    allpairs=[]
    for b0 in range(blocks+1):
        pair=[]
        for z,b in enumerate((b0,blocks-b0)):
            h=ns[z]-b
            d=critical(m,h)[0]
            out=[]
            for j in range(3):
                for_side=[]
                for upper in (0,1):
                    values,cap,zeros,nzero=observed[upper][z][j]
                    for_side.append(invert(m,h,b,blocks,d,values,upper,cap,
                                           zeros if fixed_zeros else 0,nzero if fixed_zeros else 0))
                assert all(a<=b for a,b in zip(*for_side))
                out.append(tuple(for_side))
            pair.append(out)
        allpairs.append(pair)
    # 1. Union of CDFs before forming endpoint contrasts.
    union=[[[tuple(op(column) for column in zip(*(p[z][j][side] for p in allpairs)))
             for side,op in enumerate((min,max))] for j in range(3)] for z in (0,1)]
    broad=project(union)
    # 2. Match the unknown split across both arms before taking a union.
    candidates=list(map(project,allpairs))
    jointly={name:(min if name.endswith("_min") else max)(c[name] for c in candidates) for name in broad}
    for k in broad:
        assert broad[k]<=jointly[k] if k.endswith("_min") else broad[k]>=jointly[k]
    return broad,jointly


def compute(rows):
    counts=[]
    records=[]
    for blocks in (25,0):
        m=len(rows)-blocks
        for h in range(110-blocks,111):
            d,less,inside,total=critical(m,h)
            counts.append(dict(blocks=blocks,fair=m,fair_denied=h,fair_permitted=m-h,d=d,
                               below=less,within=inside,total=total))
        for mode in ("unknown","fill","bounded","initial"):
            for zeros in (True,False):
                both=band(rows,mode,blocks,zeros)
                for method,answer in zip(("union_first","projection_first"),both):
                    records.append(dict(blocks=blocks,mode=mode,force_zeros=int(zeros),method=method,**answer))
    return dict(confidence=records,paths=counts)
