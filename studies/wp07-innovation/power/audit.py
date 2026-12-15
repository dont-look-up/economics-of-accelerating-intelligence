"""Deterministic tests and replay of the predecessor. No download or private data."""
from datetime import date, datetime, timezone
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from subprocess import run
import sys
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from bounds import (annual_box, Blocks, check, check_small, excess, gain_checks, hours,
                    overload_duration, quarters, slot_bounds, with_quarters)
from mobility import check_defer, check_nested, limits, nested
from survey import CLOCKS, ROOT, mwh, panel


def digests(file):
    entries=(ROOT/file).read_text(encoding='utf8').splitlines()
    for entry in entries:
        expected,name=entry.split('  ',1)
        check(sha256((ROOT/name).read_bytes()).hexdigest()==expected)
    return len(entries)


def archive(tables):
    # Check the original text and recompute with the separate implementation.
    check(digests('audit-plan.sha256')==8,digests('archive-inputs.sha256')==7,
          (ROOT/'inputs.csv').read_bytes()==(ROOT/'archive/inputs.csv').read_bytes())
    result=run([sys.executable,'-B',str(ROOT/'archive/check.py')],cwd=ROOT,
               text=True,capture_output=True,check=True)
    check(result.stdout==(ROOT/'archive/results.txt').read_text(),not result.stderr)
    for k in tables['blocks']:
        if k['clock']=='calendar':
            vals=limits(k['mwh'],k['hours'],k['cap_mw'],k['assumed_peak_mw'],0,F(1,5),
                        100,F(6,5),200)
            # Compare the displayed four-decimal values, including the full annual row.
            parts=[k['mean_mw'],k['excess_lower_mwh'],k['excess_upper_mwh'],
                   vals['immediate_min_mwh'],vals['immediate_fixed_max_mwh'],
                   vals['immediate_variable_max_mwh']]
            line=' '.join([k['id'],str(k['hours'])]+[f'{float(z):.4f}' for z in parts])
            check(line in result.stdout.splitlines())
    return len(result.stdout.splitlines())


def clocks():
    # Main replication only uses the stated calendar rules.
    check(quarters(2025,'civil')==(2159,2184,2208,2209),
          quarters(2024,'calendar')==(2184,2184,2208,2208),
          sum(quarters(2024,'civil'))==8784,
          hours(date(2024,1,1),date(2025,1,1),'SG','civil')==8784)
    try:
        zones={'IE':ZoneInfo('Europe/Dublin'),'SG':ZoneInfo('Asia/Singapore')}
    except ZoneInfoNotFoundError:
        return 'Optional independent zone database unavailable'
    n=0
    for z,zone in zones.items():
        for y,m in product(range(2015,2026),(1,4,7,10)):
            left=date(y,m,1)
            right=date(y,m+3,1) if m<10 else date(y+1,1,1)
            def midnight(d):
                return datetime(d.year,d.month,d.day,tzinfo=zone).astimezone(timezone.utc)
            physical=(midnight(right)-midnight(left)).total_seconds()
            check(physical==3600*hours(left,right,z,'civil'))
            n+=1
    return f'{n} zoneinfo comparisons passed'


def malformed():
    x=date(2017,1,1)
    y=date(2018,1,1)
    invalid=[
        (hours,(y,x,'IE','civil')),(hours,(x,x,'IE','civil')),
        (hours,(x,y,'US','civil')),(hours,(x,y,'IE','guess')),
        (hours,(date(2014,1,1),x,'IE','civil')),
        (hours,(x,date(2026,1,2),'SG','calendar')),
        (mwh,({'gwh':'-1'},'gwh')),(mwh,({'value_mw':'12'},'value_mw')),
        (slot_bounds,(1,F(1,2),0,5)),(slot_bounds,(1,0,0,5)),
        (excess,(-1,2,3,4)),(excess,(5,1,2,4)),(excess,(0,1,1,-1)),
        (excess,(1,1,-1)),(annual_box,(1,1,5,0)),
        (Blocks,((1,),(4,),(3,),4,4)),(Blocks,((1,),(4,),(5,),4,6)),
        (Blocks,((1,),(1,),(),1,1)),(Blocks,((0,),(1,),(2,),1,1)),
        (with_quarters,(1000,0,1000,(100,200,700),(1,2,3))),
        (with_quarters,(1000,0,1000,(100,100,100,100),(1,1,1,1),0)),
        (nested,((1,4),(1,),2,5,0,1,1,1,1)),
        (limits,(1,1,1,3,2,1,0,1,1)),(limits,(2,1,1,3,0,2,0,1,1)),
        (limits,(2,1,1,3,0,0,0,0,1)),(limits,(2,1,1,3,0,0,2,1,1)),
        (limits,(2,1,1,3,0,0,-1,1,1)),(limits,(4,1,2,3,0,0,1,1,1))]
    for function,args in invalid:
        try:
            function(*args)
        except ValueError:
            continue
        raise AssertionError((function,args))
    return len(invalid)


def special():
    check(excess(0,1,2,0)==(0,0),excess(9,10,5)==(0,9),
          overload_duration(0,1,0,0)==(0,0,True),
          overload_duration(3,2,0,3)==(1,2,True),
          overload_duration(4,2,2,3)==(0,2,False),
          overload_duration(2,2,2,3)==(0,1,False),
          overload_duration(5,2,2,3)==(1,2,True),
          slot_bounds(F(17,2),3,1,4)==(F(11,2),6),
          limits(0,1,0,0,0,0,0,1,0)['window_max_mwh']==0,
          limits(12,3,1,4,4,1,1,1,1)['immediate_variable_max_mwh']==9,
          limits(12,3,0,4,0,1,4,1,4)['immediate_variable_max_mwh']==0)
    # Case where individual block lower values fit yet the annual constraint binds.
    w=Blocks((1,1,1),(0,0,0),(1,9,9),11,12)
    check(w.minimum_peak()==5,w.min_excess(4)==2,w.largest_required_peak()==9)
    # Explicit continuous witnesses for both endpoints and all one-sided limits.
    count=0
    for H,M,C in product(range(1,5),range(1,7),range(8)):
        for E in range(H*M+1):
            lo,hi=excess(E,H,C,M)
            t,v,attained=overload_duration(E,H,C,M)
            check(H*max(0,F(E,H)-C)==lo,F(E,M)*max(0,M-C)==hi,0<=t<=v<=H)
            if E>H*C:
                check(M>C,E==t*M+(H-t)*C)
            if attained:
                check(v==(H if E>H*C else 0))
            else:
                # approach from above at two admissible levels
                x=(F(M)+C)/2
                y=(x+C)/2
                check(0<C<y<x<=M,E/x<E/y<v)
            count+=1
    return count


def empirical(t):
    p=panel()
    z=p[2025,2025]
    base={v['id']:v for v in t['blocks'] if v['clock']=='calendar'}
    check(base['IE25']['mwh']==z.A,base['IE25Q4']['mwh']==z.Q[3],
          base['SG24']['mwh']==6500000,base['SG24']['slack_mwh']==-351200,
          excess(6450000,8784,700)[0]==301200,
          F(900*2208,1991000)==F(9936,9955),F(700*8784,6500000)==F(15372,16250))
    check(len(t['thresholds'])==102,len(t['cells'])==484,len(t['revisions'])==40)
    for clock in CLOCKS:
        col=lambda key:sum(u[clock+'_'+key] for u in t['cells'])
        check(col('annual_reject')==187,col('quarterly_reject')==201,
              col('extra')==col('robust')==col('possible')==14)
        check(sum(r[clock+'_annual_flips'] for r in t['revisions'])==1,
              sum(r[clock+'_q_flips'] for r in t['revisions'])==0)
        for r in t['revisions']:
            if r[clock+'_annual_flips']:
                a=p[r['first'],r['year']]
                b=p[r['next_edition'],r['year']]
                check((a.edition,a.year)==(2022,2022),
                      a.box(clock).amax<600*8760<b.box(clock).amin,
                      a.box(clock).minimum_peak()>600,
                      r['total_revision_mwh']==324000)
        check(z.box(clock).min_excess(900)==(2400 if clock=='civil' else 3300))
        for group,n,k in (('centres',10,5),('total',9,0),('residual',9,0)):
            rows=[v for v in t['trend'] if v['clock']==clock and v['series']==group]
            check(len(rows)==n,sum(r['sign_certain']==1 for r in rows)==k,
                  all(r['sign_certain'] for r in rows))
        for m in t['timing']:
            check(m['q4_centre_margin_min_mw']>0)
            if m['year']>2015:
                check(m['q1_total_margin_min_mw']>0,m['q1_other_margin_min_mw']>0,
                      m['sum_max_minus_max_sum_mw']==m['q4_minus_q1_centre_mw'])
    changes=[v[f'q{i}_revision_mwh'] for v in t['revisions'] for i in range(1,5)]
    check(changes.count(0)==97,len(changes)==160,max(changes)==8000,min(changes)==0)
    check(all(v['always_extra']==v['ever_extra'] for v in t['cells']))
    check(all(v['dc_lower_pct']>v['tariff_upper_pct'] for v in t['tariff'][1:]))
    check(all(v['dc_growth_lower_pct']>v['other_growth_upper_pct'] for v in t['growth']))
    check(len(t['mobility'])==576,len(t['trend'])==56,len(t['timing'])==22)
    check(all(row['min_fixed_low_mwh']>0 and row['min_targeted_high_mwh']==0
              for row in t['destination'] if row['mean_host_mw']==1))


def test(t):
    result=[('predecessor_replay_lines',archive(t)),('invalid_cases_rejected',malformed()),
            ('continuous_witness_checks',special())]
    empirical(t)
    for name in ('schedules','schedule_thresholds','energy_thresholds'):
        result.append((name,sum(x[name] for x in t['enumeration'])))
    boxes,ntest=check_small()
    result.extend((('rounding_boxes',boxes),('rounding_box_tests',ntest)))
    for name in ('paired_tests','energy_pairs','lower_cases','fixed_upper_cases','variable_upper_cases'):
        result.append((name,sum(x[name] for x in t['paired'])))
    result.append(('host_budget_tests',check_nested()))
    result.append(('same_path_gain_tests',gain_checks()))
    slots,windows=check_defer()
    result.extend((('queue_slots',slots),('queue_boxes',windows)))
    return [dict(test=name,count=count) for name,count in result]
