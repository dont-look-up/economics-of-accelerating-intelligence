"""Separate clinical workload comparisons. Counts and capacity, no recommendations."""
from argparse import ArgumentParser
from pathlib import Path
import json

from destinations import dump, ROOT
from quality import tidy_rows


def execute():
    s=json.loads((ROOT/'acceptance/inputs.json').read_text())['H02']
    t=json.loads((ROOT/'reading.json').read_text())
    d=t['H14_table1']
    rows=[]
    for days in t['H14_days']:
        for code,seconds in t['H14_duration_seconds'].items():
            one=d['exams']*seconds/(3600*d['hours_per_day'])
            both=one*d['reads_per_exam']
            if code=='paper' and days==d['days_per_position']:
                if abs(both-d['published_days'])>1 or abs(both/days-d['published_years'])>.05:
                    raise ArithmeticError('Norwegian Table 1 mismatch')
            rows.append(dict(scenario=code,seconds=seconds,days_per_position=days,
                        total_screen_days=both,capacity_days=days*d['positions'],
                        total_screen_years=both/days,one_read_years=one/days,
                        one_read_pct=100*one/(days*d['positions'])))
    n,k=s['control'][:2]
    x=t['H02_table2_consensus']['control']
    return rows,dict(reported=k,base_double=2*n,consensus_double=2*x,
                     unassigned=k-2*n-2*x)


def downstream():
    t=json.loads((ROOT/'reading.json').read_text())
    d,k=t['H14_table1'],t['H14_table2']
    worker_day=d['hours_per_day']*60
    total=worker_day*d['days_per_position']*d['positions']
    days=k['stable_consensus_recall_days']
    rows=[]
    for code,sec in t['H14_duration_seconds'].items():
        for p in k['consensus_pct']:
            change=(p-k['consensus_pct'][0])/100
            consensus=change*k['minutes_per_consensus']*k['reviewers']
            margin=sec/60-consensus
            base=k['recall_pct'][0]
            threshold=base+100*margin/k['minutes_per_recall']
            for i,r in enumerate(k['recall_pct']):
                net=margin-(r-base)/100*k['minutes_per_recall']
                alt=100*(margin*d['exams']-worker_day*(days[i]-days[0]))/total
                rows.append(dict(duration=code,seconds=sec,consensus_pct=p,recall_pct=r,
                     threshold_pct=threshold,release_per_exam_seconds=net*60,
                     capacity_pct=100*net*d['exams']/total,
                     other_denominator_pct=100*net*k['other_parts_of_text_exams']/total,
                     table_days_pct=alt if not change else ''))
    return rows


def run(out):
    rows,counts=execute()
    out.mkdir(exist_ok=True,parents=True)
    dump(out/'norway.csv',tidy_rows(rows))
    dump(out/'recall.csv',tidy_rows(downstream()))
    dump(out/'sweden.csv',[counts])


if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('--out',type=Path,default=ROOT/'results')
    run(p.parse_args().out)
