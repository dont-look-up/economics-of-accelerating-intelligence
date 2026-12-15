"""Policy reach under missing joint exposure. No artificial incomes used."""
from fractions import Fraction as F
from decimal import Decimal,localcontext
from pathlib import Path
import csv

from transport import write

ROOT=Path(__file__).resolve().parent


def rows(name):
    with (ROOT/name).open(encoding='utf-8') as fp:
        yield from csv.DictReader(fp)


def fmt(value):
    q=F(value)
    with localcontext() as c:
        c.prec=40
        return f'{Decimal(q.numerator)/Decimal(q.denominator):.8f}'


def weighted(w,x):
    assert len(w)==len(x)
    return sum(a*b for a,b in zip(w,x))


def bands(w,h,e,r):
    """All rates in percentage points of the bin, w are fractions."""
    assert sum(w)==1 and min(w)>0 and r>=0 and 0<=e<=100 and min(h)>=0 and max(h)<=100
    l,u=max(0,e-r),min(100,e+r)
    required=weighted(w,[max(0,l-v) for v in h])
    cover=weighted(w,[min(u,v) for v in h])
    forced=weighted(w,[max(0,l+v-100) for v in h])
    uncovered=weighted(w,[min(u,100-v) for v in h])
    a,b=max(required,e-cover),min(e-forced,uncovered)
    assert 0<=a<=b<=e
    return a,b


def zero_radius(w,h,e):
    """First possible all-covered allocation, if it exists."""
    if weighted(w,h)<e:
        return None
    # The lowest required exposure must fit in the least-covered bin.
    required=max(0,e-min(h))
    # Progressively saturate all bins with capacity below a common water level.
    remaining=e
    mass=1
    for cap,weight in sorted(zip(h,w)):
        if remaining<=cap*mass:
            r=max(required,F(remaining,mass)-e)
            assert bands(w,h,e,r)[0]==0
            return r
        remaining-=weight*cap
        mass-=weight
    raise AssertionError('insufficient capacity')


def scenarios():
    area=list(rows('evidence/area.csv'))
    for v in ['4.0','4.1','5.1']:
        data=[item for item in area if item['version']==v]
        assert [item['group'] for item in data]==[
            'all','bottom20','20_40','40_60','60_80','80_90','top10']
        w=tuple(F(i,10) for i in (2,2,2,2,1,1))
        for step in (0,-2,2):
            h=tuple(max(F(0),F(z['participation_pct'])+step*F(z['se_pp'])) for z in data[1:])
            yield 'HFCS'+v,step,w,h
    # Banco Central de Chile, EFH 2021/2024 results, section 4, table 4.5, renta variable.
    # Broad participation ceilings in three total-income strata. These are
    # parameters for an outer bound. They do not measure direct holdings.
    for wave,per_mille in [('2021',(34,113,309)),('2024',(29,122,272))]:
        h=tuple(F(x,10) for x in per_mille)
        yield 'EFH'+wave,0,(F(5,10),F(3,10),F(2,10)),h


def results():
    for src,step,w,h in scenarios():
        for e in (5,10,15,25):
            radius=zero_radius(w,h,e)
            for j in (*range(0,301,5),1000):
                r=F(j,10)
                a,b=bands(w,h,e,r)
                yield dict(source=src,shift_se=step,exposure_pct=e,radius_pp=fmt(r),
                           holding_reconstructed_pct=fmt(weighted(w,h)),
                           lower_pp=fmt(a),upper_pp=fmt(b),lower_of_exposed_pct=fmt(100*F(a,e)),
                           zero_radius_pp='' if radius is None else fmt(radius))


def countries():
    for row in rows('evidence/countries.csv'):
        for e in (5,10,15,25):
            for s in (0,2):
                def lower(g):
                    return max(0,e-F(row[g+'_pct'])-s*F(row[g+'_se_pp']))
                yield dict(version=row['version'],code=row['HFCS_code'],exposure_pct=e,shift_se=s,
                           all_lower_pp=fmt(lower('all')),bottom_lower_pp=fmt(lower('bottom')),
                           bottom_exposed_uncovered_pct=fmt(100*F(lower('bottom'),e)))


def thresholds():
    bottom=next(rows('baseline/observed.csv'))
    assert bottom['group']=='usual_income_bottom50'
    m=F(bottom['conditional_median_thousand'])
    mu=F(bottom['conditional_mean_thousand'])
    rate=F(bottom['participation_pct'])
    assert mu>m
    for amount in [1,2,5,8,10,15,25]:
        for cap in [2,5,10]:
            cutoff=F(amount*100,cap)
            h=F(1) if cutoff<=m else min(F(1,2),(mu-m/2)/(cutoff-m))
            # All exposures below are within the lower half, in percentage points.
            for exposure in [10,25,50]:
                un=max(0,exposure-rate*h)
                yield dict(loss_kusd=amount,cap_pct=cap,floor_kusd=fmt(cutoff),
                           fraction_holders=str(h),potentially_covered_pp=fmt(rate*h),
                           exposure_pct=exposure,uncovered_lower_pp=fmt(un),
                           uncovered_exposed_pct=fmt(100*F(un,exposure)))


def main():
    values=list(results())
    country=list(countries())
    write('exposure',values)
    write('geography',country)
    write('payments',list(thresholds()))
    for r in values:
        if r['exposure_pct']==10 and not r['shift_se'] and F(r['radius_pp']) in (0,5,10,15):
            print(r['source'],r['radius_pp'],r['lower_pp'],r['zero_radius_pp'])
    for v in ('4.0','4.1','5.1'):
        for s in (0,2):
            z=[r for r in country if r['version']==v and r['exposure_pct']==10 and r['shift_se']==s]
            assert len(z)==22
            print(v,s,sum(F(r['all_lower_pp'])>0 for r in z),
                  [r['code'] for r in z if F(r['bottom_lower_pp'])==0])


if __name__=='__main__':
    main()
