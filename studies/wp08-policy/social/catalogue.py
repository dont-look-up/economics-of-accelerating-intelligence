"""Arithmetic on public FSD3488 catalogue frequencies, not respondent files."""
from decimal import Decimal,localcontext
from fractions import Fraction as F
from itertools import accumulate
from math import ceil,floor
from pathlib import Path
import csv

ROOT=Path(__file__).resolve().parent


def rows(name):
    with (ROOT/(name+'.csv')).open(newline='',encoding='utf-8') as file:
        return list(csv.DictReader(file))


def dec(x):
    x=F(x)
    return Decimal(x.numerator)/Decimal(x.denominator)


def fmt(q):
    with localcontext() as c:
        c.prec=40
        return f'{dec(q):.9f}'


def save(file,rows):
    path=ROOT/(file+'.csv')
    path.parent.mkdir(exist_ok=True)
    with path.open('w',newline='',encoding='utf-8') as out:
        w=csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def rounded(n,m):
    """Closed intervals deliberately include half-unit ties."""
    if n<1:raise ValueError('Empty group')
    return ceil(n*(m-F(1,200))),floor(n*(m+F(1,200)))


def check_groups(freq,a,b):
    """Every possible split of the no-score responses across the two groups."""
    frames={r['stage']:r for r in rows('evidence/frames')}
    T,C=[int(frames['released'][g]) for g in ('treatment','control')]
    E,G=[int(frames['interviews'][g]) for g in ('treatment','control')]
    total=T+C
    assert sum(freq)==total and all(freq[:11])
    hist=[y for y,count in enumerate(freq[:11]) for _ in range(count)]
    n=len(hist)
    prefix=[0,*accumulate(hist)]
    score=prefix[-1]
    info=[]
    for missing_t in range(freq[11]+1):
        nt=T-missing_t
        nc=n-nt
        assert 0<nt<=T and 0<nc<=C
        bot,top=prefix[nt],score-prefix[n-nt]
        # A fixed-size subsample can achieve each integer between the extremes.
        # Slide from the lowest nt observations to the highest one rank at a time.
        # Every grade occurs so no one-step change in their sum exceeds one.
        tl,th=rounded(nt,a)
        cl,ch=rounded(nc,b)
        both=max(bot,tl,score-ch)<=min(top,th,score-cl)
        left=F(bot,nt)-F(score-bot,nc)
        right=F(top,nt)-F(score-top,nc)
        dist=max(0,tl+cl-score,score-th-ch)
        eligible=0
        for extra_t in range(E-T+1):
            l1,h1=rounded(nt+extra_t,a)
            for extra_c in range(G-C+1):
                l2,h2=rounded(nc+extra_c,b)
                # Extra valid item sums may range from 0 to 10 times their count.
                lo=max(bot,l1-10*extra_t,score-h2)
                hi=min(top,h1,score+10*extra_c-l2)
                eligible+=int(lo<=hi)
        info.append(dict(missing_t=missing_t,n_t=nt,n_c=nc,sum_t_min=bot,sum_t_max=top,
                         gap_min=fmt(left),gap_max=fmt(right),needed_min=tl+cl,needed_max=th+ch,
                         distance=dist,compatible=int(both),compatible_extensions=eligible))
    return info


def calculate():
    inputs={r['measure']:(F(r['estimate_a']),F(r['estimate_b']))
            for r in rows('original/inputs') if r['source']=='FI5'}
    totals=[]
    allocations=[]
    for r in rows('evidence/ratings'):
        key=r['outcome']
        nums=[int(r[str(y)]) for y in (*range(11),99)]
        n=sum(nums)-nums[-1]
        N=sum(nums)
        x=sum(y*k for y,k in enumerate(nums[:11]))
        x2=sum(y*y*k for y,k in enumerate(nums[:11]))
        full=x+99*nums[-1]
        full2=x2+99*99*nums[-1]
        ss=F(full2*N-full*full,N*(N-1))
        sd=dec(ss).sqrt()
        assert abs(F(full,N)-F(r['portal_mean']))<=F(1,200)
        assert abs(sd-Decimal(r['portal_sd']))<=Decimal('.0005')
        info=check_groups(nums,*inputs[key])
        allocations.extend(dict(outcome=key,**v) for v in info)
        totals.append(dict(outcome=key,numeric_count=N,ratings=n,score_sum=x,
                           no_score=nums[-1],all_codes_mean=fmt(F(full,N)),all_codes_sd=fmt(sd),
                           rating_mean=fmt(F(x,n)),mean_0=fmt(F(x,N)),mean_10=fmt(F(x+10*nums[-1],N)),
                           unlinked_gap_low=min((v['gap_min'] for v in info),key=F),
                           unlinked_gap_high=max((v['gap_max'] for v in info),key=F),
                           closest_sum_gap=min(v['distance'] for v in info),
                           compatible_splits=sum(v['compatible'] for v in info),
                           compatible_additions=sum(v['compatible_extensions'] for v in info)))
    return totals,allocations


if __name__=='__main__':
    a,b=calculate()
    for r in a:print(r)
    save('results/catalogue',a)
    save('results/archive_splits',b)
