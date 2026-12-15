"""Row accounting, calibration tests and common-risk counterfactuals."""
from collections import defaultdict
from common import make, dec, F, require
from margins import (check_geography, model_rows, totals, policy, crossing, calibrate,
                     P, QPORT, PAY_P, PAY_F)
from primary import percent
from certify import document
from cohorts import records, PRIMARY


def accounting(c, rows):
    audit, rates, extra = check_geography(c)
    balances = [dict(area=d, field=v, aggregate=all_, named=part, residual=z,
                     radius=dec(rad,1), suppressed_or_absent=names)
                for d,v,all_,part,z,rad,names in audit]
    tests = [dict(check=label, field=item, gap=value, radius=dec(tol,1))
             for label,item,value,tol in extra]
    ratios = [dict(area=k, rate_minus_level_pct=dec(v,9)) for k,v in rates]
    detail = []
    for mask in ('AX','AXTU','strict','omit_IND'):
        for r in rows:
            selected = c.masks()[mask]
            a,b = r.available(selected)
            lo,hi = r.endpoints(selected)
            detail.append(dict(mask=mask,area=r.name,E=r.E,I=r.I,
                               selected=' '.join(sorted(selected & (r.known.keys()|r.missing))),
                               unknown=' '.join(sorted(r.missing)), E_lo=dec(a,6), E_hi=dec(b,6),
                               F_min=dec(lo[0],6), I_max=dec(lo[1],6),
                               F_max=dec(hi[0],6), I_min=dec(hi[1],6)))
    return dict(balances=make(balances), geography_checks=make(tests),
                rates=make(ratios), endpoints=make(detail))


def calibration(c, rows):
    out, conflicts = [], []
    for version in ('latest','strict'):
        rates = {k:r for k,(t,r) in c.nat['informal'].items() if version == 'latest' or t==2024}
        min_grid = max(calibrate(r, rates) for r in rows)
        for grid in sorted({0, min_grid-1, min_grid, 5000, 10000, 20000}):
            if grid < 0:
                continue
            locks = {r.name:r.locked(rates,grid) for r in rows}
            failed = False
            for r in rows:
                a,b = r.violations(locks[r.name])
                if a or b:
                    failed = True
                    conflicts.append(dict(version=version, grid_pp=dec(F(grid,1000),3),
                                          area=r.name, excess_F=dec(a,5), excess_I=dec(b,5)))
            require(failed == (grid < min_grid), 'calibration monotonicity')
            if failed:
                continue
            values = totals(rows,c.main,locks)
            for point,(f,i) in zip(('lo','hi'),values):
                x,d,b = policy(f,i)
                out.append(dict(version=version,grid_pp=dec(F(grid,1000),3),point=point,
                                formal=percent(x),reach_pp=percent(d),relief_pp=percent(b)))
    return dict(agreement=make(out),rejections=make(conflicts))


def risks(c, rows):
    Fw, Iw = sum(r.F for r in rows), sum(r.I for r in rows)
    out=[]
    for label, keys in c.masks().items():
        for point, (f,i) in zip(('lo','hi'), totals(rows, keys)):
            for lam in (F(1,2),F(1),F(2)):
                world = (f + lam*(Fw-f), i + lam*(Iw-i))
                norm = F(Fw+Iw,10)/sum(world)
                require(0 < norm <= 1 and lam*norm <= 1, 'invalid omitted risk')
                x,d,b = policy(*world)
                out.append(dict(mask=label,selected_endpoint=point,omission_risk=dec(lam,1),
                                included_pct=percent(norm), omitted_pct=percent(lam*norm), world_F=percent(x),
                                world_reach_pp=percent(d), world_relief_pp=percent(b)))
    return dict(omitted_risk=make(out))


def robust():
    # A sharp gap in either marginal interval yields a uniform paired comparison.
    doc = document('qualified')['cases']['0']
    exact = lambda key: F(doc[key]['x'])
    low = exact('AXTU_lo')
    caps = {'strict':exact('strict_hi'), 'outside':exact('outside_hi')}
    hf, hp = F(21,20), F(6,5)
    proof, common = [], []
    for label, high in caps.items():
        for d in (F(0), F(1,100)):
            thetaA, thetaB = (PAY_P+d)/P, (PAY_P-d)/P
            lowR = crossing(low, 1-low, thetaA)
            highR = crossing(high, 1-high, thetaB)
            lowB = max(hp*(P*high+d),d/(1/hf-1/hp))
            highB = hp*(P*low-d)
            require(0<=d<PAY_F-PAY_P and 0<lowR and 0 < highR and
                    highB < hp*QPORT, 'threshold bounds')
            proof.append(dict(lower_group='AXTU',other=label,gap_pp=percent(d),
                              risk_lo=dec(lowR),risk_hi=dec(highR),risk_possible=int(lowR<highR),
                              budget_lo=dec(lowB),budget_hi=dec(highB),budget_possible=int(lowB<highB)))
    for key, data in sorted(doc.items()):
        x = F(data['x'])
        for k in (F(1,3),F(1),F(3)):
            y,reach,relief=policy(x,1-x,k)
            common.append(dict(case=key,risk=str(k),formal_pct=percent(y),
                               reach_pp=percent(reach),relief_pp=percent(relief),
                               pay_cross=dec(crossing(x,1-x,QPORT/P)),
                               relief_cross=dec(crossing(x,1-x,PAY_P/P))))
    return dict(robust=make(proof), risk=make(common))


def mongolia(c):
    # X47 = CHN + MNG on candidate FY25V. The chosen expression matches the 7-row dual.
    m = c.model
    a = lambda k, v: int(m[k][v])
    target = a('X47','I')-a('X01','I')+a('X98','I')+a('X03','I')-a('X99','I')
    E = a('MNG','E')
    # The X47 upper capacity constraint and CHN lower level restrict E_MNG.
    maxe = min(E+F(1,2), a('X47','E')-a('CHN','E')+1)
    low = F(100)*(target-F(5,2))/maxe
    # Outside bound from country floor only.
    high = F(100)*(target+F(5,2))/(E-F(1,2))
    current = c.nat['informal']['MNG'][1]
    b = document('latest')['minimum']
    require(low-current > F(b-1,1000) and low-current <= F(b,1000), 'binding survey mismatch')
    return dict(mongolia_gap=make([dict(reconstruction='FY25V', I_center=target,E_center=E,
                       E_ceil=dec(maxe,1), lower_rate=dec(low), upper_rate=dec(high),
                       national_pct=dec(current,3), outside_tolerance_pp=dec(low-current),
                       first_feasible_pp=dec(F(b,1000),3))]))


def output(c):
    rows = model_rows(c)
    return {**accounting(c,rows), **calibration(c,rows), **risks(c,rows), **robust(), **mongolia(c)}
