"""WP01-B consistency, alternative-solver and failure-mode checks, entirely offline."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from fractions import Fraction
from itertools import combinations_with_replacement, groupby, product
import math
from pathlib import Path
import statistics
from tempfile import TemporaryDirectory

import panels
import routing
import transfer
from forward import score

ROOT = Path(__file__).resolve().parent


def read(path):
    with (ROOT/path).open(newline='', encoding='utf8') as f:
        return list(csv.DictReader(f, delimiter='\t' if path.endswith('tsv') else ','))


def same(value, target, tol=1e-8):
    assert math.isclose(float(value), float(target), abs_tol=tol, rel_tol=1e-10), (value, target)


def paths_and_routes():
    """Exhaust toy binary path tables by brute force, including a restricted middle margin."""
    n = 5
    histories = list(product((0,1), repeat=3))
    for lo,hi in ((0,n),(1,2),(3,3)):
        by_totals = defaultdict(lambda: defaultdict(list))
        for vector in combinations_with_replacement(histories,n):
            first, mid, last = map(sum,zip(*vector))
            if not lo<=mid<=hi:
                continue
            enters = sum((x<y)+(y<z) for x,y,z in vector)
            exits = sum((x>y)+(y>z) for x,y,z in vector)
            t,r = (vector.count(h) for h in [(0,1,0),(1,0,1)])
            never, always = (vector.count(h) for h in [(0,0,0),(1,1,1)])
            up,down = (sum(1 for x,_,z in vector if (x,z)==h) for h in [(0,1),(1,0)])
            by_totals[first,last,enters,exits][t,r,never,always,up,down,n-never-always].append(mid)
        for key, grouped in by_totals.items():
            truth = {k+(min(v),max(v),len(v)) for k,v in grouped.items()}
            assert set(panels.paths(n,*key,hi,lo)) == truth
    assert list(panels.paths(5,2,3,1,0,1))==[]
    # A second proof by enumeration for three-wave-free, two-margin routing.
    for a,b in product(range(6), repeat=2):
        attainable = set()
        for i,j,k,l in product(range(6),repeat=4):
            if i+j+k+l==n and i+j==a and i+k==b:
                attainable.add((n-l,i))
        assert set(routing.possible_union(n,a,b)) == attainable
    for row in read('tables/in_weights.csv'):
        a,b,k = (int(row[f]) for f in ('upper_event','lower_event','overlap'))
        same(float(row['weight_ratio'])*(b-k),a-k)
    assert routing.threshold(5,2,2) is None
    # Keeping system missing responses out, the adverse coding still preserves the order.
    cases = {int(r['variable']):r for r in read('india/counts.csv')}
    possible = lambda i: int(cases[i]['valid'])-int(cases[i]['code2'])
    assert int(cases[77]['code1'])-possible(76)==8
    assert int(cases[75]['code1'])-possible(76)-possible(77)==17


def other_countries():
    # World shares conditional on the frame. Check subtraction, denominators and fractions.
    measured = {r['code']:r for r in read('coverage.csv')}
    accounts = {r['set']:r for r in read('tables/coverage.csv')}
    assert set(measured)=={'CAN','USA','BRA','CHN','IND','WLD'}
    for f in ('population','employment','gdp'):
        def share(name):
            return float(accounts[name][f+'_pct'])
        for k,row in accounts.items():
            q = sum(Fraction(measured[c][f]) for c in row['countries'].split('+'))
            same(share(k),100*q/Fraction(measured['WLD'][f]))
        for c in measured.keys()-{'WLD'}:
            same(share('drop_'+c)+share(c),share('all'))
        same(share('CAN')+share('USA'),share('headcount'))
    # Verify additivity-implied uncertainty in the direction balance using the
    # parallelogram identity and all eight rounded-SE corners.
    ix = {r['weight']:r for r in read('data/us_attribution.csv') if r['wave']=='2025-26'}
    for r in read('tables/us_precision.csv'):
        a = ix[r['weight']]
        u,d,s = (Decimal(a['se_'+field]) for field in ('up','down','same'))
        norm = lambda x,y,z: (2*(x*x+y*y)-z*z).sqrt()
        same(norm(u,d,s),r['se_pp'])
        possible = []
        for deltas in product((-1,1),repeat=3):
            x,y,z = (v+Decimal('.005')*i for v,i in zip((u,d,s),deltas))
            assert abs(x-y)<=z<=x+y
            possible.append(norm(x,y,z))
        same(min(possible),r['se_min'])
        same(max(possible),r['se_max'])
        same(Decimal(a['up'])-Decimal(a['down'])-Decimal('.1')-Decimal('1.96')*max(possible),
             r['envelope_min'])
    # One common set of mixture weights can reproduce the displayed US margins.
    groups = {r['status']:r for r in read('data/us_outcomes.csv')}
    weights = {k: Fraction(r['share'])+Fraction(1,30) for k,r in groups.items() if k!='all'}
    assert sum(weights.values())==100
    for f in groups['all'].keys()-{'share','status'}:
        gap = sum(v*Fraction(groups[k][f]) for k,v in weights.items())/100-Fraction(groups['all'][f])
        assert abs(gap)<Fraction(1,10)
    # Brazilian interview totals give a scale under two hypothetical independent SRSs.
    cases = [int(r['interviews']) for r in read('sources/br_fields.csv')]
    for row in read('tables/br_precision.csv'):
        var = sum(Fraction(row[col])*(100-Fraction(row[col]))/n
                  for n,col in zip(cases,['start','end']))
        same(row['srs_se'],math.sqrt(var))
        same(float(row['size_multiplier'])*float(row['gain'])**2,1.96**2*var)
    for r in read('tables/br_fieldwork.csv'):
        a,b,v,total = (34,66,1,13) if r['year']=='2024' else (36,64,0,17)
        x = a+float(r['fraction'])*b*.11
        for f,g,z in [('eligible_min','conditional_max',x-v),('eligible_max','conditional_min',x)]:
            same(r[f],z)
            same(float(r[g])*float(r[f])/100,total)


def sources():
    plans = {(r['id'],r['year']):float(r['yes_pct']) for r in read('data/ca_plans.csv')}
    use = {(r['id'],r['year']):float(r['yes_pct']) for r in read('data/ca_use.csv')}
    checked = read('sources/checks.csv')
    assert Counter(r['series'] for r in checked)=={'P':38,'U':23,'U_alt':2}
    for r in checked:
        s,t = r['id'],r['year']
        if r['series']=='U_alt':
            assert use[s,t]!=float(r['value_pct'])
            s={'54':'52','52':'54'}[s]
        same((plans if r['series']=='P' else use)[s,t],r['value_pct'])
    for r in read('tables/ca_csls.csv'):
        same(r['span_next'],r['quoted_span_next'])
        same(r['spearman'],r['quoted_spearman'],.005)
        assert (abs(float(r['initial_delta'])-float(r['quoted_initial_delta']))<.005)==(r['order']=='direct')
    for r in read('tables/ca_expectations.csv'):
        same(sum(float(r[k]) for k in ('up','down','same','unknown')),100)
        same(r['planner_pct'],plans['all',r['year']])
    releases = read('monthly/locators.tsv')
    assert len(releases)==78 and max(r['release'] for r in releases)=='20261126'
    for m,items in groupby(releases,lambda r:r['month']):
        rows = list(items)
        assert len(set(r['release'] for r in rows))==1
        assert [r['table'] for r in rows]==['2','3']
    assert max(r['release'] for r in releases if r['month']<='2025-09')==transfer.CUTOFF
    monthly = {(r['naics'],r['month']):r for r in read('monthly/sector.csv')}
    assert len(monthly)==585
    for j in read('data/ca_labour.csv'):
        r = monthly[j['naics'],j['july']+'-07']
        for f in set(j)&set(r):
            if j[f] and r[f] and j[f]!=r[f]:
                same(j[f],r[f])
            else:
                assert j[f]==r[f]


def normal_solution(x,y,w):
    """Solve weighted normal equations by high-precision pivoting, distinct from cycle.lm."""
    a = [[Decimal(str(v)) for v in row+[target]] for row,target in zip(x,y)]
    w = [Decimal(str(v)) for v in w]
    p = len(a[0])-1
    gram = [[sum(v*row[i]*row[j] for row,v in zip(a,w)) for j in range(p+1)]
            for i in range(p)]
    for i in range(p):
        k = max(range(i,p),key=lambda j:abs(gram[j][i]))
        gram[k],gram[i] = gram[i],gram[k]
        gram[i] = [t/gram[i][i] for t in gram[i]]
        for j in range(p):
            if j!=i:
                gram[j] = [v-gram[j][i]*t for v,t in zip(gram[j],gram[i])]
    return [float(r[-1]) for r in gram]


def forecast_values():
    """Rebuild all issued numbers from the displayed rows, without importing issue.py."""
    p = {(r['id'],int(r['year'])):float(r['yes_pct']) for r in read('data/ca_plans.csv')}
    use = {(r['id'],int(r['year'])):float(r['yes_pct']) for r in read('data/ca_use.csv')}
    adoption = read('forward/use_issue.csv')
    assert len(adoption)==21
    for r in adoption:
        s=r['id']
        u,v,q = use[s,2026],use[s,2025],p[s,2026]
        for col,z in zip(score.USE,(q,u,u+7,2*u-v,q+4.7)):
            same(r[col],max(0,min(100,z)))
    months = defaultdict(list)
    weights = {}
    for r in read('monthly/sector.csv'):
        y,m = map(int,r['month'].split('-'))
        if y>=2024 and 7<=m<=9:
            months[r['naics'],y].append(r)
        if y==2025 and m==7:
            weights[r['naics']] = float(r['prior_seph_k'])
    levels = {}
    for key,arr in months.items():
        assert len(arr)==3
        levels['payroll',*key] = statistics.mean(
            100*(math.log(float(r['seph_k']))-math.log(float(r['prior_seph_k'])))
            for r in arr)
        levels['vacancy',*key] = statistics.mean(float(r['vacancy_pct']) for r in arr)
    ids = '21 23 31-33 41 44-45 48-49 51 53 54 56 71 72'.split()
    broad = ids + ['52','62','81']
    key = lambda r:tuple(r[c] for c in ('group','series','weight','omit'))
    predictions = read('forward/labour_issue.csv')
    fits = read('forward/labour_models.csv')
    betas = {(*key(r),r['model']):r for r in fits}
    assert len(betas)==len(fits)==464 and len(predictions)==1476
    for k, block in groupby(predictions,key):
        group,series,weight,omitted = k
        block = list(block)
        sample = [s for s in (ids if group=='strict' else broad) if s!=omitted]
        assert sample==[r['naics'] for r in block]
        w = [1 if weight=='equal' else weights[s] for s in sample]
        h = lambda s,t: levels[series,s,t]
        target = [h(s,2026)-(h(s,2025) if series=='vacancy' else 0) for s in sample]
        for j,row in enumerate(block):
            same(row['zero'],0)
            same(row['own'],target[j])
            same(row['base_vacancy'],levels['vacancy',sample[j],2026])
            same(row['weight_value'],w[j])
        def features(s,t):
            return dict(constant=1,recent=h(s,t),previous=h(s,t-1),plan=p[s,t]/10)
        for model,keys in [('constant',['constant']),('plan',['constant','plan']),
                           ('history',['constant','recent','previous']),
                           ('history_plan',['constant','recent','previous','plan'])]:
            fit = betas.pop((*k,model))
            x = [[features(s,2025)[field] for field in keys] for s in sample]
            beta = normal_solution(x,target,w)
            for field, b in zip(keys,beta):
                same(fit[field],b)
            assert all(not fit[f] for f in set(features(sample[0],2025))-set(keys))
            for s,row in zip(sample,block):
                v = features(s,2026)
                prediction = sum(b*v[field] for field,b in zip(keys,beta))
                same(prediction,row[model])
                if series=='vacancy':
                    assert 0<=levels[series,s,2026]+prediction<=100
    assert not betas


def alternative_shift(e,d,w):
    """Alternate absolute-loss optimization including a free intercept.

    An optimum at any mixture can be supported by at least one observed residual.
    Fix that supporting index j and choose the mixture by a weighted median of
    (e_i-e_j)/(d_i-d_j). This interchanges the two minimizations.
    """
    def avg(x):
        return math.fsum(v*p for v,p in zip(x,w))/sum(w)
    baseline = min(avg([abs(x-b) for x in e]) for b in e)
    options = []
    for a,b in zip(e,d):
        pairs = sorted(((x-a)/(y-b),m*abs(y-b)) for x,y,m in zip(e,d,w) if y!=b)
        half = sum(p for c,p in pairs)/2
        c = 0
        for c,p in pairs:
            half-=p
            if half<=0:
                break
        c = max(0,min(1,c))
        options.append(avg([abs(x-a-c*(y-b)) for x,y in zip(e,d)]))
    return baseline-min(options)


def countercases():
    # Reuses chapter fit vectors. The separate review checks their underlying reconstruction.
    training = transfer.Information()
    final = transfer.releases(False)
    ix = {tuple(r[k] for k in ('group','screen','weight','series','omit')):r
          for r in read('tables/ca_countercase.csv')}
    assert len(ix)==110
    nonzero = []
    for keys,omitted,ids,w,p in transfer.frozen_models(training):
        if keys[-1]!='vacancy':
            continue
        row = ix.pop((*keys,omitted or 'all'))
        d = [a-b for a,b in zip(p['history_plan'][1],p['history'][1])]
        e = [transfer.observations(final,s,2026)[0]-training.r[s,2025]-b
             for s,b in zip(ids,p['history'][1])]
        gain = alternative_shift(e,d,w)
        same(row['median_gain'],gain)
        if gain>1.e-8:
            nonzero.append((*keys,omitted))
        avg = lambda z: math.fsum(t*v for t,v in zip(z,w))/sum(w)
        cov = avg([a*b for a,b in zip(e,d)])-avg(e)*avg(d)
        same(row['centred_ed'],cov)
        assert cov < 0 and float(row['rms_gain'])==0
        for variant in ('joint','rate'):
            lo,hi=[],[]
            for x,s in zip(e,ids):
                ranges=[]
                for m in ('07','08','09'):
                    r = final[s,'2026-'+m]
                    v,j,t = map(float,[r['vacancies_k'],r['jvws_payroll_k'],r['vacancy_pct']])
                    possible = [100*(v+a)/(v+j+a+b)-t for a,b in product([-.05,.05],repeat=2)]
                    bounds = max(-.05,min(possible)),min(.05,max(possible))
                    assert bounds[0]<=bounds[1]
                    ranges.append(bounds if variant=='joint' else (-.05,.05))
                lo.append(x+sum(z[0] for z in ranges)/3)
                hi.append(x+sum(z[1] for z in ranges)/3)
            med = [(a+b)/2 for a,b in zip(lo,hi)]
            rad = [(b-a)/2 for a,b in zip(lo,hi)]
            cross = avg([a*t+b*abs(t) for a,b,t in zip(med,rad,d)])
            assert min(map(abs,lo+hi))>1e-10
            derivative = avg([-abs(t) if a<0<b else -math.copysign(1,a)*t
                              for a,b,t in zip(lo,hi,d)])
            assert cross<0<derivative
            same(row[variant+'_max_ed'],cross)
            same(row[variant+'_min_right'],derivative)
    assert not ix and nonzero==[('strict','clean','payroll','vacancy','54')]


def fixture_tests():
    """Only synthetic, in-memory or temporary checks. They contain no observed outcomes."""
    def write(rows):
        with path.open('w',newline='',encoding='utf8') as f:
            stream = csv.DictWriter(f,fieldnames=list(rows[0]))
            stream.writeheader()
            stream.writerows(rows)
        return path

    def rejects(fn,table):
        try:
            fn(write(table))
        except ValueError:
            return
        raise AssertionError('Invalid release entered scoring')

    def change(rows,i,**kw):
        return [dict(r,**kw) if j==i else r for j,r in enumerate(rows)]

    score.check_issue()
    assert score.adoption(score.ROOT/'use_template.csv')['criterion']=='pending'
    assert set(score.labour(score.ROOT/'labour_template.csv')['criterion'].values())=={'pending'}
    assert score.verdict(['suppressed','pending'],True)=='pending'
    assert score.verdict(['pending','retired'],True)=='retired'
    assert score.verdict(['absent'],True)=='retired'
    # Syntactic checks do not validate URLs or release provenance. URLs are never contacted.
    link = 'https://www.statcan.gc.ca/test-fixture-only'
    with TemporaryDirectory(prefix='business-test-') as folder:
        path = Path(folder)/'fixture.csv'
        use = read('forward/use_template.csv')
        points = {r['id']:r for r in read('forward/use_issue.csv')}
        for r in use:
            r.update(status='observed',first_release='2027-06-15',grade='E',
                     value_pct=points[r['id']]['plan'],official_url=link)
        assert score.adoption(write(use))['criterion']=='passes'
        assert score.adoption(write(list(reversed(use))))['criterion']=='passes'
        assert score.adoption(write(change(use,0,status='absent',value_pct='')))['criterion']=='passes'
        i=next(j for j,r in enumerate(use) if r['level']=='sector')
        for reason,verdict in [('suppressed','incomplete'),('absent','retired'),
                               ('pending','pending'),('retired','retired')]:
            assert score.adoption(write(change(use,i,status=reason,value_pct='')))['criterion']==verdict
        flat = [dict(r,value_pct=points[r['id']]['flat']) for r in use]
        assert score.adoption(write(flat))['criterion']=='fails'
        for fields in [dict(value_pct='0.01'),dict(value_pct='NaN'),dict(status='imputed'),
                       dict(value_pct='100.1'),dict(first_release='2026-01-01'),
                       dict(grade='F'),dict(status='suppressed'),
                       dict(official_url='https://statcan.gc.ca.invalid')]:
            rejects(score.adoption,change(use,i,**fields))
        rejects(score.adoption,use[:-1])
        rejects(score.adoption,use+[use[-1]])
        rows = read('forward/labour_template.csv')
        labour = read('forward/labour_issue.csv')
        def synth(model):
            targets = {(r['naics'],r['series']):r for r in labour
                       if r['group']=='strict' and r['omit']=='all' and r['weight']=='equal'}
            result=[]
            for r in rows:
                s=r['naics']
                if (s,'vacancy') not in targets:
                    result.append(dict(r))
                    continue
                v=targets[s,'vacancy']
                g=targets[s,'payroll']
                result.append(dict(r,first_release='2027-11-30',
                                   jvws_status='observed',jvws_grade='E',
                                   vacancy_pct=f"{float(v['base_vacancy'])+float(v[model]):.1f}",
                                   seph_status='observed',seph_grade='',
                                   prior_seph_k='1000.0',seph_k=f"{1000*math.exp(float(g[model])/100):.1f}",
                                   seph_url=link,jvws_url=link))
            return result
        # Constructive witnesses. The all-deletions decision can pass despite coefficient
        # reversals. These inputs were deliberately chosen to pass it. They are neither
        # predictions nor survey data. All broader-only rows stay pending.
        fake_growth = dict(zip('21 23 31-33 41 44-45 48-49 51 53 54 56 71 72'.split(),
                               [-5.9,.7,1.2,.6,1,5.9,2.8,.7,-3.5,.8,4.4,.6]))
        fake_positive = {'21','44-45','48-49','56','72'}
        base = {r['naics']:float(r['base_vacancy']) for r in labour}
        witness = synth('history_plan')
        # Matching the central equal-weight fit up to display rounding need not pass.
        assert set(score.labour(write(witness))['criterion'].values())=={'fails'}
        for row in witness:
            s=row['naics']
            if s in fake_growth:
                row['seph_k']=f"{1000*math.exp(fake_growth[s]/100):.1f}"
                row['vacancy_pct']=f"{base[s]+(1 if s in fake_positive else -1):.1f}"
        assert score.labour(write(witness))['criterion']=={'payroll':'passes','vacancy':'passes'}
        data = synth('history')
        ans = score.labour(write(data))
        assert ans['criterion']=={'payroll':'fails','vacancy':'fails'}
        # Check the score weights, bias, signs and loss function on a partial-support issue.
        for item in ans['results']:
            assert item['metrics']['history']['n']==len(item['scored'])
            if item['group']!='strict' or item['omit']!='all':
                continue
            cases = [r for r in labour if r['series']==item['series'] and r['group']=='strict'
                     and r['weight']==item['weight'] and r['omit']=='all']
            w=[float(r['weight_value']) for r in cases]
            def target(r):
                block=[d for d in data if d['naics']==r['naics']]
                if item['series']=='payroll':
                    return statistics.mean(100*math.log(float(d['seph_k'])/1000) for d in block)
                return statistics.mean(float(d['vacancy_pct']) for d in block)-float(r['base_vacancy'])
            for model in score.LABOUR:
                errors=[target(r)-float(r[model]) for r in cases]
                avg=lambda z:sum(v*t for v,t in zip(w,z))/sum(w)
                bias=avg(errors)
                mse=avg([e*e for e in errors])
                metrics=item['metrics'][model]
                same(avg(list(map(abs,errors))),metrics['mae'])
                same(bias,metrics['bias'])
                same(math.sqrt(mse),metrics['rmse'])
                same(math.sqrt(max(0,mse-bias*bias)),metrics['centred_rmse'])
            for metric in ('mae','rmse'):
                same(item['history_gain'][metric],item['metrics']['history'][metric]
                     -item['metrics']['history_plan'][metric])
        for reason,verdict in [('suppressed','incomplete'),('retired','retired'),
                               ('absent','retired'),('pending','pending')]:
            partial = change(data,1,jvws_status=reason,vacancy_pct='')
            res = score.labour(write(partial))
            assert res['criterion']=={'payroll':'fails','vacancy':verdict}
            assert all(data[1]['naics'] not in r['scored'] for r in res['results']
                       if r['series']=='vacancy')
        for fields in [dict(seph_grade='F'),dict(jvws_grade='F'),dict(seph_k='0'),
                       dict(prior_seph_k='-1'),dict(vacancy_pct=''),dict(first_release='')]:
            rejects(score.labour,change(data,0,**fields))
        rejects(score.labour,data[:-1])
        rejects(score.labour,data+data[:1])


def run():
    paths_and_routes()
    other_countries()
    sources()
    forecast_values()
    countercases()
    fixture_tests()
    print('Accounting, source checks, 110 countercases, 464 prospective fits and synthetic scoring passed.',flush=True)


if __name__=='__main__':
    run()
