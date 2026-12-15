"""WP01. Reported technology use, technical rankings and overlap bounds. Python 3.10+."""
import argparse
import csv
from fractions import Fraction as F
from itertools import combinations
from math import sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
TECH = {74:'ai', 80:'robots'}
RATES = ('not_applicable','applicable_untested','test_only','used','unknown')
ROUND = F(1,20)  # one decimal place, percentage points


def csvrows(name):
    with (HERE/name).open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))


def read():
    absdata = {tech:{} for tech in TECH.values()}
    for row in csvrows('abs.csv'):
        base = absdata[TECH[int(row['table'])]]
        code = row['code']
        assert code not in base
        r = {k:F(row[k]) for k in RATES}
        assert min(r.values())>=0 and max(r.values())<=100
        assert abs(sum(r.values())-100)<=len(r)*ROUND
        assert set(row['rse_over_50_columns'].split()) <= {'1','2','3'}
        base[code] = dict(r,companies=int(row['companies']))
    assert {k:v['companies'] for k,v in absdata['ai'].items()}=={
        k:v['companies'] for k,v in absdata['robots'].items()}
    e = {}
    for row in csvrows('exposure.csv'):
        k = row['code']
        assert k not in e
        e[k] = {a:int(v) for a,v in row.items() if a.endswith(('_rank','_jobs','_soc'))}
        e[k].update({a:set(v.split()) for a,v in row.items() if a.endswith('_below')})
        assert 0 < e[k]['matched_jobs'] <= e[k]['title_jobs'] <= e[k]['proxy_jobs'] <= e[k]['oes_jobs']
    assert set(e) == set(base) - {'US','MFG','3253','3256'}
    for col in next(iter(e.values())):
        if col.endswith('_rank'):
            assert sorted(v[col] for v in e.values())==list(range(1,len(e)+1))
    for k,v in e.items():
        assert v['ai_published_rank']==v['ai_rank']
        for t in TECH.values():
            assert all(e[j][t+'_rank']<v[t+'_rank'] for j in v[t+'_forced_below'])
    return absdata,e


def group(i):
    return 'manufacturing' if i.startswith('3') else 'services'


def section(i,j):
    return group(i) if group(i)==group(j) else 'across'


def sign(x):
    return (x>0)-(x<0)


def pair_rows(tech,base,e,order):
    """Industry order is low to high exposure. +1 = concordant."""
    for i,j in combinations(order,2):
        ui,uj = base[i]['used'],base[j]['used']
        ki,kj = base[i]['unknown'],base[j]['unknown']
        # Each sign is +1 or -1 only if forced for the stated uncertainty.
        def forced(unknown,rounding):
            li,lj = ui-rounding,uj-rounding
            hi = ui+rounding+unknown*(ki+rounding)
            hj = uj+rounding+unknown*(kj+rounding)
            return int(hi<lj)-int(hj<li)
        yield dict(tech=tech,low=i,high=j,group=section(i,j),
                   companies=base[i]['companies']*base[j]['companies'],
                   use_sign=sign(uj-ui),use_round=forced(0,ROUND),
                   use_unknown=forced(1,0),use_both=forced(1,ROUND),
                   exposure_forced=int(i in e[j][tech+'_forced_below']))


def tally(rows,company=False):
    """Weighted tau-b on distinct-industry pairs. Exposure has no ties."""
    counts = {-1:0,0:0,1:0}
    for r in rows:
        counts[r['use_sign']] += r['companies'] if company else 1
    c,d,t = (counts[k] for k in (1,-1,0))
    tau = (c-d)/sqrt((c+d+t)*(c+d)) if c+d else None
    return dict(concordant=c,discordant=d,tied=t,tau_b=tau)


def monotone(order,base,delta=F()):
    """Smallest cap theta for nondecreasing rates and a binding pair.

    delta=0 for reported rates, positive for a pessimistic rounding envelope,
    negative for an optimistic envelope. Each ordered pair is stressed separately.
    """
    candidates = [(F(),'', '')]
    for i,j in combinations(order,2):
        den = base[j]['unknown']-delta
        if den<=0:
            raise ValueError('This implementation requires positive unknown rates.')
        gap = base[i]['used']-base[j]['used']+2*delta
        if gap>0:
            candidates.append((gap/den,i,j))
    return max(candidates)


def witness(order,base):
    """Least nondecreasing majorant. A fraction over one certifies infeasibility."""
    peak = F()
    for i in order:
        peak = max(peak,base[i]['used'])
        yield dict(code=i,required_use=peak,required_share=(peak-base[i]['used'])/base[i]['unknown'])


def overlap(more,fewer,motive,d=F(),r=F()):
    """Inputs in percentage points. d bounds TV per marginal block, r rounding per cell."""
    a = max(F(),motive-d-r)
    b = min(F(100),motive+d+r)
    unchanged = 100-more-fewer
    lo = max(F(),unchanged-d-2*r)
    hi = min(F(100),unchanged+d+2*r)
    assert a>0 and 0<=more<=more+fewer<=100
    return dict(tv_pp=d,rounding_pp=r,unchanged_lo=lo,unchanged_hi=hi,
                intersection_lo=max(F(),a+lo-100),intersection_hi=min(b,hi),
                unchanged_given_motive_lo=100*max(F(),1-(100-lo)/a),
                no_drop_given_motive_lo=100*max(F(),1-(fewer+d+r)/a))


def stock(stock_end,install,growth):
    """Illustrative rounding envelope. No mixing of reports or use of forecasts."""
    g0,g1 = (growth-F(1,2))/100,(growth+F(1,2))/100
    d0,d1 = stock_end*g0/(1+g0),stock_end*g1/(1+g1)
    return dict(change_lo=d0,change_hi=d1,unexplained_lo=install-d1,
                unexplained_hi=install-d0,net_share_lo=100*d0/install,net_share_hi=100*d1/install)


def hours(m):
    """Conditional log-hours index and extreme SEs under unknown correlations."""
    x = m['employment']+m['average_weekly_hours']
    a,b = m['employment_se'],m['average_weekly_hours_se']
    assert a>b>0
    return dict(index=x,se_min=a-b,se_max=a+b,abs_t_max=abs(x)/(a-b))


def task_thresholds():
    """Compare equal task-row weights with published rounded time shares, all work."""
    raw = {r['tier']:(int(r['task_rows']),int(r['time_share_pct_rounded']))
           for r in csvrows('task_tiers.csv')}
    assert tuple(sum(raw[f'E{i}'][c] for i in range(4)) for c in range(2))==raw['physical']
    for j in (1,2,3):
        rows,share = (sum(raw[f'E{i}'][c] for i in range(j,4)) for c in range(2))
        yield dict(min_tier=f'E{j}',rows=rows,total_rows=raw['all'][0],
                   equal_rows_pct=F(100*rows,raw['all'][0]),published_time_pct_approx=share)


def coverage(t,base,e):
    for ref in ('US','MFG','services'):
        selected = [i for i in e if ref=='US' or ((ref=='MFG')==(group(i)=='manufacturing'))]
        n = sum(base[i]['companies'] for i in selected)
        jobs = sum(e[i]['oes_jobs'] for i in selected)
        def rate(k):
            return sum(base[i][k]*base[i]['companies'] for i in selected)/n
        def mass(k):
            return sum(e[i][k] for i in selected)
        r = dict(tech=t,scope=ref,industries=len(selected),companies=n,
                 reported_use=rate('used'),unknown=rate('unknown'),
                 reference_n='',reference_use='',reference_unknown='',coverage_pct='',
                 implied_rest_use='',implied_rest_unknown='',oes_jobs=jobs,
                 exact_jobs=mass('matched_jobs'),title_jobs=mass('title_jobs'),proxy_jobs=mass('proxy_jobs'))
        if ref in base:
            total = base[ref]['companies']
            def rest(k):
                return (total*base[ref][k]-n*rate(k))/(total-n)
            assert n < total and 0<=rest('used')<=100 and 0<=rest('unknown')<=100
            r.update(reference_n=total,reference_use=base[ref]['used'],reference_unknown=base[ref]['unknown'],
                     coverage_pct=F(100*n,total),implied_rest_use=rest('used'),implied_rest_unknown=rest('unknown'))
        yield r


def design():
    data,e = read()
    tables = {name:[] for name in ('coverage','pairs','association','sensitivity','thresholds','witnesses',
                                    'robustness','overlap','stock')}
    for t,base in data.items():
        tables['coverage'].extend(coverage(t,base,e))
        order = sorted(e,key=lambda i:e[i][t+'_rank'])
        pairs = list(pair_rows(t,base,e,order))
        tables['pairs'].extend(pairs)
        for g in ('all','manufacturing','services','across'):
            pp = [r for r in pairs if g=='all' or r['group']==g]
            for company in (False,True):
                tables['association'].append(dict(tech=t,scope=g,company_weights=int(company),**tally(pp,company)))
            for measure in ('use_sign','use_round','use_unknown','use_both'):
                for force in (0,1):
                    keep=[r[measure] for r in pp if not force or r['exposure_forced']]
                    tables['robustness'].append(dict(tech=t,scope=g,usage=measure,
                        require_exposure_forced=force,pairs=len(pp),aligned=keep.count(1),
                        inverted=keep.count(-1),other=len(pp)-keep.count(1)-keep.count(-1)))
            if g=='across':
                continue
            for direction in ('up','down'):
                ids = [i for i in order if g=='all' or group(i)==g]
                if direction=='down':
                    ids.reverse()
                theta,i,j = monotone(ids,base)
                ws = list(witness(ids,base))
                assert theta==max(r['required_share'] for r in ws)
                tables['thresholds'].append(dict(tech=t,scope=g,direction=direction,
                   theta=theta,prefix=i,target=j,feasible=int(theta<=1),
                   outer_lo=monotone(ids,base,-ROUND)[0],outer_hi=monotone(ids,base,ROUND)[0]))
                tables['witnesses'].extend(dict(tech=t,scope=g,direction=direction,**r) for r in ws)
        prefix = 'ai' if t=='ai' else 'rob'
        for col in e[order[0]]:
            if col.endswith('_rank') and col.startswith(prefix):
                ids=sorted(e,key=lambda i:e[i][col])
                tables['sensitivity'].append(dict(tech=t,scenario=col,omit='',
                    n=len(ids),**tally(pair_rows(t,base,e,ids))))
        for cutoff in (50,75):
            ids=[i for i in order if 100*e[i]['matched_jobs']>=cutoff*e[i]['oes_jobs']]
            tables['sensitivity'].append(dict(tech=t,scenario=f'coverage_{cutoff}',omit='',
                n=len(ids),**tally(pair_rows(t,base,e,ids))))
        for k in sorted(order):
            ids=[i for i in order if i!=k]
            tables['sensitivity'].append(dict(tech=t,scenario='leave_one_out',omit=k,
                n=len(ids),**tally(pair_rows(t,base,e,ids))))
    m = {row['item']:F(row['value']) for row in csvrows('marginals.csv')}
    for d in (0,5):
        for r in (0,ROUND):
            tables['overlap'].append(overlap(m['more_workers'],m['fewer_workers'],m['automation_motive'],d,r))
    tables['stock'].append(stock(m['stock_2025'],m['installed_2025'],m['stock_growth_2025']))
    tables['japan'] = [hours(m)]
    tables['task_thresholds'] = list(task_thresholds())
    return tables


def export(out):
    tables = design()
    out.mkdir(parents=True,exist_ok=True)
    def value(x):
        return f'{float(x):.9f}' if isinstance(x,(F,float)) else x
    for name,rows in tables.items():
        with (out/(name+'.csv')).open('w',newline='',encoding='utf-8') as f:
            writer = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows({k:value(v) for k,v in r.items()} for r in rows)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Use Python with assertions enabled.')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,default=HERE/'tables')
    export(p.parse_args().out)
