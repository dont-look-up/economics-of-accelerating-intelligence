"""WP01-G. Reproduce estimates and exact deterministic sensitivities offline."""
import argparse
import csv
import json
from collections import Counter, defaultdict
from fractions import Fraction as F
from math import log
from pathlib import Path

from bounds import breakpoint, optimize

HERE = Path(__file__).resolve().parent
A, B = 'q1_26', 'q2_26'
DATES = ['h1_25', 'h2_25', A, B]
SIZE = ['population','age','employment','gdp']
WEIGHTS = ['equal', *SIZE[:3]]
GIANTS = {'USA','CHN','IND','DEU'}


def write(path, rows):
    """The machine tables round only at output."""
    with path.open('w', encoding='utf-8', newline='') as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        out.writeheader()
        for row in rows:
            out.writerow({k:f"{float(v):.10f}" if isinstance(v,(F,float)) else v
                          for k,v in row.items()})


def read(path=HERE/'data/frame.csv'):
    data = {}
    with path.open(encoding='utf-8') as f:
        for r in csv.DictReader(f):
            k = r['code']
            if k in data or (k != 'WLD' and not r['region'] and k not in ('TWN','GUF')):
                raise ValueError(f'not a unique economy: {k}')
            for v in DATES+['prior_'+d for d in DATES[:3]]+SIZE:
                r[v] = F(r[v]) if r[v] else None
                if v in SIZE and r[v] is not None and r[v] <= 0:
                    raise ValueError(f'{k} weight not positive')
            if r['label'] and not all(0 <= r[v] <= 100 for v in DATES):
                raise ValueError("use outside support")
            if r['status'] == 'in frame' and not (r['label'] and r['population'] and r['gdp']):
                raise ValueError("ineligible member")
            r['equal'] = F(1)
            data[k] = r
    return data


def ranked(data):
    return sorted((k for k,r in data.items() if r['status']=='in frame'),
                  key=lambda k:(data[k]['gdp']/data[k]['population'], k))


def bins(order, divisor=4):
    n = len(order)//divisor
    if n < 1:
        raise ValueError("empty tail")
    return order[:n], order[-n:]


def weights(data, ids, field):
    if field == 'unique_paths':
        freq = Counter(data[k]['repeated'] or k for k in ids)
        w = {k:F(1,freq[data[k]['repeated'] or k]) for k in ids}
    else:
        w = {k:data[k][field] for k in ids if data[k][field]}
    norm = sum(w.values())
    if not norm:
        raise ValueError('no eligible weights')
    return {k:x/norm for k,x in w.items()}


def avg(data, w, col, shift=0):
    return sum(v*max(F(0),min(F(100),data[k][col]+shift)) for k,v in w.items())


def measure(data, tails, field='equal', start=A, tag='primary', dropped=''):
    low, high = (weights(data,t,field) for t in tails)
    l0,l1,h0,h1 = [avg(data,w,t) for w in (low,high) for t in (start,B)]
    return dict(case=tag,weight=field,start=start,omit=dropped,n_low=len(low),n_high=len(high),
                low_start=l0,low_end=l1,high_start=h0,high_end=h1,
                gap_start=h0-l0,gap_end=h1-l1,change=(h1-l1)-(h0-l0),
                ratio_start=h0/l0,ratio_end=h1/l1,
                dlog=log(float((h1*l0)/(l1*h0))),
                ratio_change_pct=100*((h1*l0)/(l1*h0)-1))


def errors(data, tails, field):
    """Optimize each endpoint independently. Log-ratio sign uses cross-products."""
    lw,hw = (weights(data,t,field) for t in tails)
    def adverse(e0,e1):
        a,b = avg(data,lw,A,-e0), avg(data,lw,B,e1)
        c,d = avg(data,hw,A,e0), avg(data,hw,B,-e1)
        return d-b-c+a, d*a-c*b
    zabs,zrel = [breakpoint(lambda x: adverse(x,x)[i],100) for i in [0,1]]
    rows = []
    for eps0,eps1 in [('0.005','0.05'),('0.05','0.05'),('0.25','0.25'),('0.5','0.5'),('1','1')]:
        v = [adverse(s*F(eps0),s*F(eps1)) for s in [1,-1]]
        # Log bounds share the monotonicity of the cross-product.
        def relative(s):
            lo0,lo1 = avg(data,lw,A,-s*F(eps0)),avg(data,lw,B,s*F(eps1))
            hi0,hi1 = avg(data,hw,A,s*F(eps0)),avg(data,hw,B,-s*F(eps1))
            return log(float((hi1*lo0)/(hi0*lo1)))
        rows.append(dict(weight=field,e0=eps0,e1=eps1,abs_min=v[0][0],abs_max=v[1][0],
                         log_min=relative(1),log_max=relative(-1),
                         zero_abs=zabs,zero_log=zrel,
                         zero_quarterly_bias_change=adverse(0,0)[0]/2))
    return rows


def groups(data):
    pools = defaultdict(list)
    for k,r in data.items():
        if r['repeated']:
            pools[r['repeated']].append(k)
    for name,ids in pools.items():
        if len(ids)<2 or len({tuple(data[k][d] for d in DATES) for k in ids})!=1:
            raise ValueError('invalid duplicate history')
    if set(pools['C2']) != set('BDI ERI ETH SDN SOM SSD TZA UGA'.split()):
        raise ValueError("technical paper example no longer matches")
    return dict(pools)


def pool_case(data, tails, estimand, model, mass_field, omit=()):
    """Vary the latent country changes while holding published pools fixed."""
    lo,hi = [weights(data,[k for k in ids if k not in omit],estimand) for ids in tails]
    c = {k:hi.get(k,0)-lo.get(k,0) for k in data}
    pools = groups(data)
    if model=='example':
        pools = {'C2':pools['C2']}
    if model=='except_missing':
        pools = {p:ids for p,ids in pools.items() if all(data[k]['age'] for k in ids)}
    selected = set(k for ids in pools.values() for k in ids)
    fixed = sum(c[k]*(r[B]-r[A]) for k,r in data.items() if c[k] and k not in selected)
    def extremum(maximize, mono=False, radius=200, witness=None):
        value = fixed
        for pool,ids in pools.items():
            coef = [c[k] for k in ids]
            mass = [data[k][mass_field] for k in ids]
            if not all(mass):
                mass = None
            r = data[ids[0]]
            contribution,x,z = optimize(coef,mass,r[A],r[B],maximize,mono,radius)
            value += contribution
            if witness is not None:
                for i,k in enumerate(ids):
                    witness.append(dict(estimate_weight=estimand,scenario=model,remove='+'.join(omit),
                        pool_weight=mass_field,bound='upper' if maximize else 'lower',
                        assumption='monotone' if mono else 'free',pool=pool,code=k,
                        coefficient=c[k],mass=int(mass[i]) if mass else None,
                        published_start=r[A],published_end=r[B],possible_start=x[i],possible_end=z[i]))
        return value
    return extremum


def pooling(data, tails, dest):
    rows, certs = [], []
    for field in WEIGHTS:
        for model in ['example','all','except_missing']:
            for mass in ['age','equal']:
                if model=='except_missing' and mass=='equal':
                    continue
                for omit in [(),('GUY',)] if model=='all' and mass=='age' else [()]:
                    fn = pool_case(data,tails,field,model,mass,omit)
                    point = fn(False,radius=0)
                    assert point == fn(True,radius=0)
                    for mono in [False,True]:
                        low,up = [fn(direction,mono,witness=certs) for direction in (False,True)]
                        assert low <= point <= up
                        sign = breakpoint(lambda r: fn(False,mono,r)) if low<=0 else None
                        grid = {'min_at_'+str(d):fn(False,mono,F(d)) for d in ('0.5','1','2','5')}
                        rows.append(dict(estimate_weight=field,scenario=model,remove='+'.join(omit),
                                         pool_weight=mass,assumption='monotone' if mono else 'free',
                                         printed=point,minimum=low,maximum=up,
                                         radius_allowing_zero=sign,**grid))
    write(dest/'pools.csv',rows)
    write(dest/'witnesses.csv',certs)


def run(dest, data=None):
    if data is None:
        data = read()
    dest.mkdir(exist_ok=True,parents=True)
    order = ranked(data)
    tails = bins(order)
    def omit(ids, groups=tails):
        return [[k for k in g if k not in ids] for g in groups]
    common = [k for k in order if all(data[k][v] for v in SIZE)]
    published = [k for k,r in data.items() if r['label']]
    repeated = {k for k in published if data[k]['repeated']}
    regions = sorted({data[k]['region'] for k in data if data[k]['region']})
    frame = [dict(code=k,rank=i+1,gdp_per_resident=data[k]['gdp']/data[k]['population'],
                  bin='low' if k in tails[0] else 'high' if k in tails[1] else 'middle',
                  common=int(k in common),repeated=data[k]['repeated']) for i,k in enumerate(order)]
    write(dest/'members.csv', frame)
    cov = []
    for group,ids in [('all_labels',published),('frame',order),('strict',common),
                      ('tails',tails[0]+tails[1]),('low',tails[0]),('high',tails[1]),
                      ('frame_without_repeats',[k for k in order if k not in repeated])]:
        for col in SIZE:
            num = [data[k][col] for k in ids if data[k][col]]
            world = data['WLD'][col]
            cov.append(dict(sample=group,mass=col,n=len(ids),observed=len(num),amount=sum(num),
                            world=world,share_pct=100*sum(num)/world))
    write(dest/'coverage.csv',cov)
    reg = []
    for region in regions:
        ids = [k for k in data if data[k]['region']==region]
        covered = [k for k in ids if k in order]
        row = dict(region=region,wdi_labels=len(ids),matched=len(covered),
                   lower=len(set(covered)&set(tails[0])),upper=len(set(covered)&set(tails[1])),
                   duplicates=len(set(covered)&repeated))
        for col in SIZE:
            total = sum(data[k][col] or 0 for k in ids)
            avail = sum(data[k][col] or 0 for k in covered)
            row[col+'_coverage_of_observed_pct'] = 100*avail/total
            row[col+'_missing_n'] = sum(data[k][col] is None for k in ids)
        reg.append(row)
    write(dest/'regions.csv',reg)
    ans,errs = [],[]
    powers = sorted(order,key=lambda k:-data[k]['population'])[:4]
    for w in WEIGHTS:
        for v in [A,'h1_25','h2_25']:
            ans.append(measure(data,tails,w,v,'primary' if v==A else 'earlier'))
        for d in [3,2]:
            ans.append(measure(data,bins(order,d),w,tag='thirds' if d==3 else 'halves'))
        for tag,drop in [('common',set(order)-set(common)),('powers',GIANTS),
                         ('largest_populations',set(powers)),('without_repeats',repeated),
                         ('without_example',set(groups(data)['C2']))]:
            ans.append(measure(data,omit(drop),w,tag=tag,dropped='+'.join(sorted(drop))))
        ans.append(measure(data,bins([k for k in order if k not in GIANTS]),w,tag='rerank_powers'))
        for s,ids in groups(data).items():
            ans.append(measure(data,omit(ids),w,tag='leave_pool',dropped=s))
        errs.extend(errors(data,tails,w))
    ans.append(measure(data,tails,'unique_paths',tag='one_per_path_within_bin'))
    write(dest/'contrasts.csv',ans)
    write(dest/'errors.csv',errs)
    loo = [measure(data,omit([k]),w,tag='leave_label',dropped=k)
           for w in WEIGHTS for k in order]
    write(dest/'deletions.csv',loo)
    checks = dict(labels=len(published),unique_paths=len(set(tuple(data[k][v] for v in DATES)
                                                           for k in published)),
                  repeated_rows=len(repeated),pooled_lower=len(repeated&set(tails[0])),
                  pooled_upper=len(repeated&set(tails[1])),
                  common=len(common),matched=len(order),
                  exclusions={k:data[k]['status'] for k in published if k not in order},
                  vintage_comparisons=3*len(published),
                  revisions=[(k,d) for k in published for d in DATES[:3]
                             if data[k][d]!=data[k]['prior_'+d]],
                  countries_by_change=dict(Counter('up' if data[k][B]>data[k][A] else
                      'down' if data[k][B]<data[k][A] else 'unchanged' for k in published)))
    for k in ['JPN','KOR','SAU']:
        r = data[k]
        checks[k] = dict(change=float(r[B]-r[A]),relative_pct=round(float(100*(r[B]/r[A]-1)),6),
                         ranks=[1+sum(data[s][d]>r[d] for s in published) for d in [A,B]])
    for ids,label in [(published,'all'),(order,'frame')]:
        w = weights(data,ids,'age')
        checks['age_'+label] = {d:round(float(avg(data,w,d)),8) for d in DATES}
        checks['n_age_'+label] = len(w)
    (dest/'checks.json').write_text(json.dumps(checks,indent=2,sort_keys=True)+'\n')
    pooling(data,tails,dest)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,default=HERE/'results')
    run(p.parse_args().out)
