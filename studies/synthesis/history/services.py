"""Philippine IT-BPO service receipts. This is an allocation exercise, not a job-loss estimate."""
from math import sqrt, inf
from durations import emit,number
from geography import read
from fractions import Fraction as Q

def value(row,k):
    n,x,r=row
    assert 0<=x<r and n>0
    if x==0 or k==inf: return 0.
    return n*x/(x+k*(r-x))

def optimize(row0,row1,bound):
    left,right=1/bound,bound
    candidates=[left,right]
    n0,x0,r0=row0
    n1,x1,r1=row1
    if x0 and x1:
        a=(r0-x0)/x0
        b=(r1-x1)/x1
        A=sqrt(n0*a)
        B=sqrt(n1*b)
        if A*b!=B*a:
            pivot=(B-A)/(A*b-B*a)
            if left<pivot<right:
                candidates.append(pivot)
    v=[(value(row1,k)-value(row0,k),k) for k in candidates]
    return min(v),max(v)

def calculate(pair,bound):
    a,b=pair
    lower=value(b,bound)-value(a,1/bound)
    upper=value(b,1/bound)-value(a,bound)
    (lo,x),(hi,y)=optimize(a,b,bound)
    assert lower-1e-6<=lo<=hi<=upper+1e-6
    return dict(y2012_min=value(a,bound),y2012_max=value(a,1/bound),
                y2013_min=value(b,bound),y2013_max=value(b,1/bound),
                varying_min=lower,varying_max=upper,stable_min=lo,stable_max=hi)

def aggregate(sectors,bound):
    result=[calculate(pair,bound) for pair in sectors]
    return {k:sum(row[k] for row in result) for k in result[0]}

def run(data,dest):
    z={(int(r['year']),r['category']):r for r in read(data/'philippines.csv')}
    years=2012,2013
    sectors=['contact','transcription','animation','software','other']
    def raw(y,c,k):
        return int(z[y,c][k].replace('-','0'))
    check=[]; facts=[]
    assert len(z)==12 and [(y,c) for (y,c),r in z.items() if r['usa_m']=='-']==[(2012,'animation')]
    for y in years:
        for f in ('revenue_m','exports_m','usa_m','persons'):
            total=raw(y,'industry',f)
            parts=sum(raw(y,c,f) for c in sectors)
            check.append(dict(year=y,field=f,total=total,parts=parts,error=parts-total,
                         tolerance=0 if f=='persons' else 3))
            assert abs(parts-total)<=check[-1]['tolerance']
        n,r,x,e=[raw(y,'industry',f) for f in ('persons','revenue_m','usa_m','exports_m')]
        share=100*Q(x,e)
        assert abs(share-Q(z[y,'industry']['us_export_pct']))<=Q(1,10)
        facts.append(dict(year=y,usa_exports_pct=number(share),usa_sales_pct=number(100*Q(x,r)),
                     exports_sales_pct=number(100*Q(e,r)),persons=n,
                     headcount_at_equal_per_dollar=number(Q(n*x,r))))
    emit(dest,'bsp_check',check)
    emit(dest,'bsp_shares',facts)
    # If the sole dash marks an undisclosed nonnegative value, the US total imposes an upper bound.
    missing_max=raw(2012,'industry','usa_m')+.5-sum(raw(2012,c,'usa_m')-.5 for c in sectors if c!='animation')
    assert missing_max==1.5
    def inputs(c,variant):
        pair=[]
        for y in years:
            n,x,r,e=[raw(y,c,f) for f in ('persons','usa_m','revenue_m','exports_m')]
            assert 0<=x<=e<=r
            sign=variant if y==2013 else -variant
            x=(missing_max if sign>0 else 0) if y==2012 and c=='animation' else x+sign*.5
            pair.append((n,x,r-sign*.5))
        return pair
    out=[]; detail=[]; breakpoints=[]
    for label,group in [('industry',['industry']),('categories',sectors)]:
        for variant,q in ((0,'printed'),(-1,'adverse')):
            raw_pairs=[inputs(c,variant) for c in group]
            for rule in ('stable','varying'):
                def lower_at(v):
                    return aggregate(raw_pairs,v)[rule+'_min']
                lo,hi=1.,2.
                assert lower_at(lo)>0
                while lower_at(hi)>0 and hi<1000000: hi*=2
                assert lower_at(hi)<=0
                for _ in range(70):
                    mid=(lo+hi)/2
                    if lower_at(mid)>0: lo=mid
                    else: hi=mid
                assert lower_at(lo)>0>=lower_at(hi)
                assert lower_at(hi-1e-8)>0>lower_at(hi+1e-8)
                breakpoints.append(dict(basis=label,measure=q,rule=rule,break_even=number(hi)))
        for k in (1,1.25,2,4,inf):
            ks=k if k!=inf else 'unbounded'
            vals=[inputs(c,0) for c in group]
            r=aggregate(vals,k)
            low=aggregate([inputs(c,-1) for c in group],k)
            hi=aggregate([inputs(c,1) for c in group],k)
            row=dict(basis=label,K=ks,**{key:number(v) for key,v in r.items()})
            for t in ('varying','stable'):
                assert low[t+'_min']<=r[t+'_min']+1e-6 and hi[t+'_max']>=r[t+'_max']-1e-6
                row[t+'_round_lo']=number(low[t+'_min'])
                row[t+'_round_hi']=number(hi[t+'_max'])
            out.append(row)
            if label=='categories':
                for c,pair in zip(group,vals):
                    (lo,a),(up,b)=optimize(*pair,k)
                    detail.append(dict(category=c,K=ks,stable_min=number(lo),stable_max=number(up),
                          r_min=number(a),r_max=number(b),**{key:number(v) for key,v in calculate(pair,k).items()
                                                        if not key.startswith('stable')}))
    emit(dest,'bsp_allocation',out)
    emit(dest,'bsp_detail',detail)
    emit(dest,'bsp_thresholds',breakpoints)
