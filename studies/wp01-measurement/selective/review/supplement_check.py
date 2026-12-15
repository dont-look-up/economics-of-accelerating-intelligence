"""Second-pass checks after the primary study's supplements were disclosed."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations
from math import comb, sqrt

from estimates import arms, bounds, forecast, incidence, impute


def histogram(times,h):
    """Count assignments by developer cell, grouping identical durations.

    At each distinct value v_j, let H_j count permissions at or below v_j.
    Let b_j be the last type with 4v_b < 5v_j. The required control count
    is the number of observations through b_j less H_{b_j}. Thus the score
    can be evaluated with a delay, as soon as all b_j outcomes were assigned.
    Multiple assignments to equal durations are weighted by a binomial count.
    """
    n=len(times)
    assert 0<h<n
    freq=Counter(times)
    order=sorted(freq)
    due=[bisect_left([4*x for x in order],5*v)-1 for v in order]
    state={(0,(),0):1}
    seen=0
    deadlines=[]
    for j,v in enumerate(order):
        count=freq[v]
        seen+=count
        deadlines.append(due[j])
        assert due[j]>=j and deadlines==sorted(deadlines)
        release=bisect_right(deadlines,j)
        updated=defaultdict(int)
        choices=[comb(count,r) for r in range(count+1)]
        for (previous,waiting,score),weight in state.items():
            for r in range(max(0,h-(n-seen)-previous),min(h-previous,count)+1):
                now=previous+r
                w=waiting+(now,)
                # For equal deadlines the largest prefix dominates.
                best=max(score,(n-h)*w[release-1]-h*(seen-now)) if release else score
                updated[now,w[release:],best]+=choices[r]*weight
        deadlines=deadlines[release:]
        state=updated
    assert not deadlines and sum(state.values())==comb(n,h)
    return {F(v,(n-h)*h):count for (used,w,v),count in state.items()}


def calibration(rows):
    out=[]
    for key in ("developer","developer_rule"):
        cells=defaultdict(list)
        for x in rows:
            cells[x.who,False if key=="developer" else forecast(x,20)].append(x)
        observed=mu=variance=F(0)
        n=units=0
        for cell in cells.values():
            a,b=arms(cell)
            if not (a and b):continue
            size=len(cell)
            units+=1
            n+=size
            observed+=size*incidence([x.initial for x in a],[x.initial for x in b])[0]
            hist=histogram([x.initial for x in cell],len(b))
            count=sum(hist.values())
            avg=sum(w*p for p,w in hist.items())/count
            second=sum(w*p*p for p,w in hist.items())/count
            mu+=size*avg
            variance+=size*size*(second-avg**2)
        out.append(dict(by=key,overlap_n=n,groups=units,true_under_null=0,
                        empirical=observed/n,mean_under_null=mu/n,
                        sd_under_null=sqrt(variance)/n))
    return out


@lru_cache(None)
def pascal(m):
    return [[comb(i,j) for j in range(i+1)] for i in range(m+1)]


@lru_cache(None)
def crossing(m,h,d):
    """Count strict crossings by the first control step leaving the strip.

    With j permissions a crossing first occurs at c_j controls. Count all
    prefixes reaching (c_j-1,j), subtract earlier first hits with their
    continuations, and append the offending control. Sum over suffix labels.
    """
    l=m-h
    C=pascal(m)
    if d<0:return C[m][h]
    if d>=l*h:return 0
    count=0
    critical=[]
    prefix=[]
    for j in range(h+1):
        c=(d+l*j)//h+1
        if c>l:break
        all_prefixes=C[c-1+j][j]
        for k,c0 in enumerate(critical):
            if c0>=c:break
            all_prefixes-=prefix[k]*C[c-1-c0+j-k][j-k]
        assert all_prefixes>=0
        critical.append(c)
        prefix.append(all_prefixes)
        count+=all_prefixes*C[m-j-c][h-j]
    return count


def quantile(m,h,e):
    lo,hi=-1,h*(m-h)
    while hi-lo>1:
        v=(lo+hi)//2
        if 1000*crossing(m,h,v)>e*comb(m,h):lo=v
        else:hi=v
    return hi


def failure_prob(m,h,r):
    """Chance of reporting k treated among r failures, in common count units."""
    # Draw the r labels of failures from a population of h treated and m-h
    # controls. This uses C(m,r), not C(m,h), as the reference space.
    r=min(m,r)
    counts=[comb(h,i)*comb(m-h,r-i) for i in range(min(r,h)+1)]
    assert sum(counts)==comb(m,r)
    return [sum(counts[i+1:]) for i in range(len(counts))],comb(m,r)


def acceptable(m,h,r,d):
    """Equivalent integer test at d for the exact 51-point split grid."""
    tails,space=failure_prob(m,h,r)
    rounded=lambda num,den:(1000*num+den-1)//den
    for k,tail in enumerate(tails):
        err=rounded(tail,space)
        if err>50:continue
        err+=rounded(crossing(m,h,d-(m-h)*k),comb(m,h))
        if err<=50:return True
    return False


def smallest(m,h,r):
    lo,hi=-1,h*(m-h)+(m-h)*min(h,r)
    while hi-lo>1:
        mid=(lo+hi)//2
        if acceptable(m,h,r,mid):hi=mid
        else:lo=mid
    return hi


def score_floor(x,y,b,g):
    h=len(y)-g
    l=len(x)-b+g
    x=sorted(x)
    y=sorted(y)
    return max([0]+[h*max(0,bisect_right(x,t)-(b-g))-l*min(h,bisect_right(y,t)) for t in set(x)])


def directional(rows):
    results=[]
    f=impute(rows)
    denial,permit=arms(rows)
    for label,mode in (("unbounded","unknown"),("arm_mean","fill")):
        x=[4*bounds(r,mode,f)[1] for r in denial]
        y=[5*bounds(r,mode,f)[0] for r in permit]
        for b in (25,0):
            m=len(rows)-b
            for g in range(b+1):
                h=len(y)-g
                s=score_floor(x,y,b,g)
                u=quantile(m,h,50)
                simple=max(0,(s-u+m-h-1)//(m-h))
                r=0
                while acceptable(m,h,r,s-1):
                    r+=1
                    assert r<=m
                assert r>=simple
                threshold=smallest(m,h,r)
                prev=smallest(m,h,r-1) if r else ""
                assert threshold>=s and (not r or prev<s)
                results.append(dict(review=label,arbitrary=b,arbitrary_allowed=g,score=s,
                                    max_control_minus_allowed=F(s,h*(m-h)),u950=u,
                                    simple_min_failures=simple,min_failures=r,
                                    previous_bound=prev,critical_at_r=threshold))
    return results


def check_examples():
    for times in ([4,5,8,10,10],[3,6,4,5,4,8,5],[5,5,5,5],[1,2,3,4,5,6,7]):
        m=len(times)
        for h in range(1,m):
            direct=Counter()
            maxima=[]
            for chosen in combinations(range(m),h):
                a=[x for i,x in enumerate(times) if i not in chosen]
                b=[x for i,x in enumerate(times) if i in chosen]
                direct[incidence(a,b)[0]]+=1
                maxima.append(max(h*k-m*sum(i<k for i in chosen) for k in range(m+1)))
            assert dict(direct)==histogram(times,h)
            for d in range(-1,h*(m-h)+1):
                assert crossing(m,h,d)==sum(v>d for v in maxima)
            for r in range(m+1):
                tails,space=failure_prob(m,h,r)
                brute=min(quantile(m,h,a)+(m-h)*next(j for j,v in enumerate(tails) if 1000*v<=(50-a)*space)
                          for a in range(51))
                assert brute==smallest(m,h,r)
    x,y=[4,4,8,10,12],[3,5,5,9,12]
    for g in range(3):
        exhaustive=min(score_floor(a,b,0,0) for a in combinations(x,len(x)-2+g)
                       for b in combinations(y,len(y)-g))
        assert score_floor(x,y,2,g)==exhaustive
