"""Sharp bounds among distinct latent use rates under industry-specific unknown shares."""
import argparse
import csv
from fractions import Fraction as F
from functools import lru_cache
from itertools import permutations
from pathlib import Path

from analysis import HERE,read

CAPS = (F(1,20),F(1,10),F(1,4),F(1,2),F(1))


def intervals(order,base,cap):
    assert 0<cap<=1 and all(base[k]['unknown']>0 for k in order)
    return [(base[k]['used'],base[k]['used']+cap*base[k]['unknown']) for k in order]


def optimize(bounds):
    """Minimum and maximum inversions versus input order and two attaining permutations."""
    n = len(bounds)
    assert all(a<b for a,b in bounds)
    before = [sum(1<<i for i,(_,u) in enumerate(bounds) if u<=l) for l,_ in bounds]
    if not any(before):
        return (0,tuple(range(n))), (n*(n-1)//2,tuple(reversed(range(n))))
    all_bits = (1<<n)-1

    @lru_cache(None)
    def dp(remaining):
        if remaining==0:
            return 0,-1,0,-1
        best,worst = n*n,-1
        options = remaining
        while options:
            bit = options & -options
            options ^= bit
            j = bit.bit_length()-1
            if remaining & before[j]:
                continue
            extra = (remaining & (bit-1)).bit_count()
            lo,_,hi,_ = dp(remaining^bit)
            if lo+extra < best:
                best,first_best = lo+extra,j
            if hi+extra > worst:
                worst,first_worst = hi+extra,j
        return best,first_best,worst,first_worst

    def trace(p):
        out = []
        r = all_bits
        while r:
            j = dp(r)[p+1]
            out.append(j)
            r ^= 1<<j
        return dp(all_bits)[p],tuple(out)
    answer = trace(0),trace(2)
    dp.cache_clear()
    return answer


def allocate(bounds,positions):
    """Strict increasing rates from feasible prefix maxima plus a common small step."""
    maxima = []
    for j in positions:
        maxima.append(max(bounds[j][0],maxima[-1] if maxima else bounds[j][0]))
    slack = min(bounds[j][1]-m for j,m in zip(positions,maxima))
    assert slack>0
    step = slack/(len(positions)+1)
    return [m+p*step for p,m in enumerate(maxima,1)]


def breaks(order,base):
    """Potential releases q. A constraint is removed only for cap strictly above q."""
    q = {(base[i]['used']-base[j]['used'])/base[j]['unknown']
         for i,j in permutations(order,2)}
    return sorted({F(),F(1)}|{p for p in q if 0<p<1})


def results():
    data,e = read()
    ranges,allocations,signs = [],[],[]
    for t,base in data.items():
        ids = sorted(e,key=lambda i:e[i][t+'_rank'])
        n = len(ids)
        p = n*(n-1)//2

        @lru_cache(None)
        def solve(cap):
            bounds = intervals(ids,base,cap)
            low,high = optimize(bounds) # low inversions -> high correlation
            return bounds,high,low

        def report(cap,what):
            bounds,high,low = solve(cap)
            ranges.append(dict(technology=t,case=what,cap=str(cap),max_inversions=high[0],
                min_inversions=low[0],min_tau=float(F(p-2*high[0],p)),max_tau=float(F(p-2*low[0],p))))
            for end,(inv,order) in (('min',high),('max',low)):
                values = allocate(bounds,order)
                for rank,(j,x) in enumerate(zip(order,values),1):
                    k = ids[j]
                    share = (x-base[k]['used'])/base[k]['unknown']
                    assert 0<=share<=cap
                    allocations.append(dict(technology=t,case=what,cap=str(cap),end=end,use_rank=rank,
                         code=k,exposure_rank=j+1,rate_pp=str(x),share=str(share)))

        for cap in CAPS:
            report(cap,'fixed')
        points = breaks(ids,base)
        left,right = 0,len(points)-1
        def negative(k):
            return 2*solve(points[k])[1][0]>p
        assert negative(right)
        while right-left>1:
            mid = (left+right)//2
            if negative(mid):
                right = mid
            else:
                left = mid
        q = points[left]
        after = (q+points[right])/2
        assert q>0 and not negative(left)
        assert solve(after)[1][0]==solve(points[right])[1][0]
        signs.append(dict(technology=t,infimum=str(q),pct=float(100*q),attained=0,
                          next_break=str(points[right]),witness_cap=str(after)))
        report(q,'at_boundary')
        report(after,'after_boundary')
        solve.cache_clear()
    return dict(strict_ranges=ranges,strict_allocations=allocations,sign_boundary=signs)


def export(out):
    out.mkdir(parents=True,exist_ok=True)
    for name,rows in results().items():
        with (out/(name+'.csv')).open('w',newline='',encoding='utf-8') as f:
            writer = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Use Python with assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=HERE/'tables')
    export(parser.parse_args().out)
