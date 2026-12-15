"""Agreement of selected reports and conditional Gaussian diagnostics."""
from fractions import Fraction as F
from math import sqrt
from statistics import NormalDist
from itertools import product
from catalogue import rows,save,fmt

HALF=F(1,2000)
NORMAL=NormalDist()


def quant(p):
    if not 0<=p<1:raise ValueError('Require a two-sided probability in [0,1)')
    if p==0:return float('inf')
    return NORMAL.inv_cdf(1-float(p)/2)


def correlation(a,b,se):
    return (a*a+b*b-se*se)/(2*a*b)


def extrema(al,ah,bl,bh,se):
    """No interior extremum when se>0. Include derivative roots along the edges."""
    if not (0<al<=ah and 0<bl<=bh and se>=0):raise ValueError('standard errors')
    points=list(product([al,ah],[bl,bh]))
    for u in (al,ah):
        v=sqrt(max(0,u*u-se*se))
        if bl<=v<=bh:points.append((u,v))
    for v in (bl,bh):
        u=sqrt(max(0,v*v-se*se))
        if al<=u<=ah:points.append((u,v))
    rhos=[correlation(u,v,se) for u,v in points]
    return min(rhos),max(rhos)


def allowable(g,a,b,p,r):
    """Treat rounded coefficients and marginal SEs as a closed box, as requested."""
    if g<=2*r:raise ValueError('Expect a positive contrast')
    se_low=float(g-2*r)/quant(max(0,p-HALF))
    se_high=float(g+2*r)/quant(p+HALF)
    box=tuple(map(float,(a-r,a+r,b-r,b+r)))
    lo=max(-1,extrema(*box,se_high)[0])
    hi=min(1,extrema(*box,se_low)[1])
    if hi<lo:raise ArithmeticError('No admissible covariance')
    return lo,hi


def contrasts():
    original={r['measure']:r for r in rows('original/inputs') if r['source']=='BD2'}
    for r in rows('evidence/work'):
        key=r['outcome']
        if key in original:
            assert [F(r[k]) for k in ('work','cash','se_work','se_cash')]==[
                F(original[key][k]) for k in ('estimate_a','estimate_b','sd_or_se_a','sd_or_se_b')]
        g=F(r['work'])-F(r['cash'])
        a,b,p=map(F,[r['se_work'],r['se_cash'],r['equality_p']])
        z=correlation(a,b,g/F('1.96'))
        lo,hi=allowable(g,a,b,p,F(0))
        lo2,hi2=allowable(g,a,b,p,HALF)
        assert lo2<=lo+1e-11 and hi2>=hi-1e-11
        yield dict(outcome=key,difference=fmt(g),se_min=fmt(abs(a-b)),se_max=fmt(a+b),
                   rho_needed=fmt(z),p=r['equality_p'],q=r['sharpened_q'],
                   p_only_lower=fmt(lo),p_only_upper=fmt(hi),round_lower=fmt(lo2),round_upper=fmt(hi2))


def comparison():
    r,=rows('evidence/companion')
    w,c,u,a,b,d,p,q,v=(F(r[k]) for k in ('work','cash','unpaid','work_se','cash_se',
                                          'unpaid_se','p_work_cash','p_work_unpaid','p_work_sum'))
    assert int(r['cases'])==9*int(r['blocks'])==2520
    e,f,h=(float(g)/quant(t) for g,t in [(w-c,p),(w-u,q),(w-c-u,v)])
    ab=correlation(float(a),float(b),e)
    ad=correlation(float(a),float(d),f)
    bd=(h*h-e*e-f*f+float(a*a))/float(2*b*d)
    det=1-ab*ab-ad*ad-bd*bd+2*ab*ad*bd
    assert max(map(abs,[ab,ad,bd]))<=1 and det>0
    out=dict(work_cash=fmt(w-c),work_unpaid=fmt(w-u),work_sum=fmt(w-c-u),
             work_cash_ratio=fmt(w/c),work_unpaid_ratio=fmt(w/u),work_sum_ratio=fmt(w/(c+u)),
             work_cash_ratio_lo=fmt((w-HALF)/(c+HALF)),work_cash_ratio_hi=fmt((w+HALF)/(c-HALF)),
             work_sum_ratio_lo=fmt((w-HALF)/(c+u+2*HALF)),work_sum_ratio_hi=fmt((w+HALF)/(c+u-2*HALF)),
             work_cash_se=fmt(e),work_unpaid_se=fmt(f),work_sum_se=fmt(h),
             rho_wc=fmt(ab),rho_wu=fmt(ad),rho_cu=fmt(bd),determinant=fmt(det))
    return out


if __name__=='__main__':
    x=list(contrasts())
    y=comparison()
    save('results/comparisons',x)
    save('results/companion',[y])
    print(len(x),'contrasts and 1 joint diagnostic')
