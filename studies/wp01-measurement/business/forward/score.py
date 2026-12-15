"""Score the issued Canadian forecasts against first releases. No network, no refitting."""
import argparse
import csv
from datetime import date
from hashlib import sha256
from itertools import groupby
import json
import math
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
TOL = 1e-9
USE = ('plan','flat','national_gain','linear','corrected_plan')
LABOUR = ('zero','own','constant','history','plan','history_plan')


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def check_issue():
    for line in (ROOT/'ISSUED.sha256').read_text().splitlines():
        target,name = line.split('  ')
        if digest(ROOT/name)!=target:
            raise ValueError(f'Changed issue file {name}')


def read(path):
    with path.open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))


def load(path, name, keys):
    expected = read(ROOT/(name+'_template.csv'))
    records = read(path)
    def key(r):
        if list(r)!=list(expected[0]) or None in r.values():
            raise ValueError(f'Column mismatch at {r}')
        return tuple(r[j] for j in keys)
    table = {key(r):r for r in records}
    if len(table)!=len(records) or set(table)!={key(r) for r in expected}:
        raise ValueError(f'{name} must retain each template row once, including unavailable cases')
    return table


def number(value):
    v = float(value)
    if not math.isfinite(v) or abs(10*v-round(10*v))>1e-8:
        raise ValueError(f'Expected finite, one-decimal field from release. Got {value}')
    return v


def response(row,status,fields,grade,url):
    state = row[status]
    if state not in ('observed','pending','suppressed','retired','absent'):
        raise ValueError('Invalid status '+state)
    if state!='pending':
        if date.fromisoformat(row['first_release']).year<2027:
            raise ValueError('Release date must be in 2027 or later')
        ref = urlparse(row[url])
        if ref.scheme!='https' or not (ref.hostname=='statcan.gc.ca' or
                                        (ref.hostname or '').endswith('.statcan.gc.ca')):
            raise ValueError('Supply official Statistics Canada release link')
    if state!='observed':
        if any(row[j] for j in fields):
            raise ValueError('Non-observations cannot carry numerical values')
        return None
    if 'F' in row[grade].upper():
        raise ValueError('A suppressed value cannot be scored')
    values = [number(row[j]) for j in fields]
    if len(values)==1 and 0<=values[0]<=100:
        return values[0]
    if len(values)==2 and min(values)>0:
        return 100*math.log(values[1]/values[0])
    raise ValueError('Invalid percent or nonpositive payroll level')


def loss(rows, target, model):
    records = [(float(r.get('weight_value',1)),value-float(r[model]))
               for r in rows if (value:=target(r)) is not None]
    if not records:
        return None
    def avg(f):
        return math.fsum(w*f(x) for w,x in records)/math.fsum(w for w,_ in records)
    bias=avg(lambda x:x)
    return dict(n=len(records),mae=avg(abs),bias=bias,
                rmse=math.sqrt(avg(lambda x:x*x)),
                centred_rmse=math.sqrt(avg(lambda x:(x-bias)**2)),
                ties=sum(abs(x)<=TOL for _,x in records))


def difference(scores, base, addition):
    if scores[base] is None:
        return None
    return {metric:scores[base][metric]-scores[addition][metric] for metric in ('mae','rmse')}


def verdict(statuses, success):
    if any(s in ('retired','absent') for s in statuses):
        return 'retired'
    if any(s=='pending' for s in statuses):
        return 'pending'
    if any(s=='suppressed' for s in statuses):
        return 'incomplete'
    return 'passes' if success else 'fails'


def adoption(path):
    supplied = load(path,'use',('level','id'))
    target = {key:response(r,'status',['value_pct'],'grade','official_url')
              for key,r in supplied.items()}
    result=[]
    for group,items in groupby(read(ROOT/'use_issue.csv'),lambda r:r['level']):
        clean = list(items)
        for omitted in (['all']+[r['id'] for r in clean] if group!='frame' else ['all']):
            rows = [r for r in clean if omitted=='all' or r['id']!=omitted]
            actual = lambda r: target[group,r['id']]
            ids = [r['id'] for r in rows if actual(r) is not None]
            scores={m:loss(rows,actual,m) for m in USE}
            gaps={alt:difference(scores,alt,'plan') for alt in USE[1:]}
            result.append(dict(group=group,omit=omitted,scored=ids,metrics=scores,plan_gain=gaps))
    full = next(item for item in result if item['group']=='sector' and item['omit']=='all')
    statuses = [r['status'] for r in supplied.values() if r['level']=='sector']
    success = all(row is not None and row['mae']>TOL for row in full['plan_gain'].values())
    return dict(input_sha256=digest(path),criterion=verdict(statuses,success),results=result)


def labour(path):
    supplied = load(path,'labour',('naics','month'))
    target = {}
    for (s,m),r in supplied.items():
        target['vacancy',s,m] = response(r,'jvws_status',['vacancy_pct'],'jvws_grade','jvws_url')
        target['payroll',s,m] = response(r,'seph_status',['prior_seph_k','seph_k'],
                                         'seph_grade','seph_url')
    groups=[]
    strict_ids=set()
    config=lambda r: tuple(r[k] for k in ('group','series','weight','omit'))
    for (g,series,weight,omit),cells in groupby(read(ROOT/'labour_issue.csv'),config):
        rows=list(cells)
        if g=='strict':
            strict_ids.update(r['naics'] for r in rows)
        def observed(r):
            values=[target[series,r['naics'],m] for m in ('2027-07','2027-08','2027-09')]
            if any(v is None for v in values):
                return None
            return math.fsum(values)/3-(float(r['base_vacancy']) if series=='vacancy' else 0.)
        ids=[r['naics'] for r in rows if observed(r) is not None]
        scores={m:loss(rows,observed,m) for m in LABOUR}
        groups.append(dict(group=g,series=series,weight=weight,omit=omit,scored=ids,
                           metrics=scores,plan_gain=difference(scores,'constant','plan'),
                           history_gain=difference(scores,'history','history_plan')))
    decision={}
    for series,field in [('vacancy','jvws_status'),('payroll','seph_status')]:
        statuses=[r[field] for r in supplied.values() if r['naics'] in strict_ids]
        gains=[(v['omit'],v['history_gain']) for v in groups if v['group']=='strict'
               and v['series']==series]
        if len(gains)!=26:
            raise ValueError('Wrong number of full and omission fits')
        success=all(x is not None and x['mae']>TOL and (omit!='all' or x['rmse']>TOL)
                    for omit,x in gains)
        decision[series]=verdict(statuses,success)
    return dict(input_sha256=digest(path),criterion=decision,results=groups)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--use',type=Path,help='Completed copy of the Q2 release template')
    parser.add_argument('--labour',type=Path,help='Completed copy of the Q3 release template')
    parser.add_argument('--save',type=Path,help='New JSON file. Defaults to a concise summary.')
    args=parser.parse_args()
    check_issue()
    output={'use':adoption(args.use or ROOT/'use_template.csv'),
            'labour':labour(args.labour or ROOT/'labour_template.csv')}
    if args.save:
        with args.save.open('x',encoding='utf8') as f:
            json.dump(output,f,indent=2,allow_nan=False)
            f.write('\n')
    print(json.dumps({k:v['criterion'] for k,v in output.items()},sort_keys=True))
