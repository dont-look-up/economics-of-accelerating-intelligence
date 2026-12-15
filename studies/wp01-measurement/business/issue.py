"""Reconstruct the prospective 2027 numbers. Does not read any target-year input."""
from itertools import product
from common import Tables, rows
from cycle import lm, predict
from months import monthly_data
from transfer import MASTER, EXTRA, MODELS, observations


def adoption(out):
    data = rows('ca_use')
    use = {(r['id'],int(r['year'])):float(r['yes_pct']) for r in data}
    plan = {(r['id'],int(r['year'])):float(r['yes_pct']) for r in rows('ca_plans')}
    gain = use['all',2026]-use['all',2025]
    miss = use['all',2026]-plan['all',2025]
    save = out.sheet('use_issue','level id plan flat national_gain linear corrected_plan')
    blank = out.sheet('use_template','level id first_release status grade value_pct official_url')
    for r in data:
        if r['year']!='2026':
            continue
        s = r['id']
        u,p = use[s,2026],plan[s,2026]
        predictions = (p,u,u+gain,2*u-use[s,2025],p+miss)
        save(r['level'],s,*(max(0,min(100,t)) for t in predictions))
        blank(r['level'],s,'','pending','','','')


def wages(out):
    records = monthly_data()
    assert max(k for _,k in records)=='2026-09'
    plans = {(r['id'],int(r['year'])):float(r['yes_pct'])/10 for r in rows('ca_plans')}
    frame = MASTER + EXTRA
    assert all(not r['quality'] for (s,m),r in records.items() if m[:4] in ('2024','2025','2026')
               and m[-2:] in ('07','08','09'))
    data = {(s,t):observations(records,s,t) for s,t in product(frame,(2024,2025,2026))}
    template = out.sheet('labour_template','naics month first_release seph_status seph_grade '
                         'prior_seph_k seph_k jvws_status jvws_grade vacancy_pct seph_url jvws_url')
    for s,m in product(frame,(7,8,9)):
        template(s,f'2027-{m:02}','','pending','','','','pending','','','','')
    key = 'group series weight omit'
    cases = out.sheet('labour_issue',key+' naics weight_value base_vacancy '+' '.join(MODELS))
    fits = out.sheet('labour_models',key+' model constant recent previous plan')
    for group,series,weight in product(('strict','broad'),('payroll','vacancy'),('equal','payroll')):
        sample = MASTER if group=='strict' else frame
        def design(s,t,model):
            row = [1.]
            if model.startswith('history'):
                j = int(series=='payroll')
                row.extend((data[s,t][j],data[s,t-1][j]))
            if model.endswith('plan'):
                row.append(plans[s,t])
            return row
        for omitted in ['all']+sample:
            ids = [s for s in sample if s!=omitted]
            w = [float(records[s,'2025-07']['prior_seph_k']) if weight=='payroll' else 1 for s in ids]
            y = [data[s,2026][1] if series=='payroll' else data[s,2026][0]-data[s,2025][0] for s in ids]
            outputs = {'zero':[0.]*len(ids),'own':y}
            config = group,series,weight,omitted
            for method in MODELS[2:]:
                beta = lm([design(s,2025,method) for s in ids],y,w)
                history = method.startswith('history')
                fits(*config,method,beta[0],beta[1] if history else None,
                     beta[2] if history else None,beta[-1] if method.endswith('plan') else None)
                outputs[method] = [predict(design(s,2026,method),beta) for s in ids]
            for j,s in enumerate(ids):
                cases(*config,s,w[j],data[s,2026][0],*(outputs[m][j] for m in MODELS))


def reconstruct():
    out = Tables()
    adoption(out)
    wages(out)
    return out


if __name__=='__main__':
    from argparse import ArgumentParser
    from pathlib import Path
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('destination',type=Path)
    args = parser.parse_args()
    args.destination.mkdir(parents=True, exist_ok=False)
    reconstruct().write(args.destination)
