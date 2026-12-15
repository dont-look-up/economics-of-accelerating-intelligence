"""Compare frozen calculations to the distributed history chapter after unblinding."""
from fractions import Fraction as Q
from pathlib import Path
from collections import Counter,defaultdict
from math import log
import csv

from blind import read, OLD, TESTS

EU=set("AUT BEL BGR HRV CYP CZE DNK EST FIN FRA DEU GRC HUN IRL ITA LVA LTU LUX MLT NLD POL PRT ROU SVK SVN ESP SWE".split())
REN={'eligible':'complete','left_and_right':'both'}
WIN={'band':'band','near':'band_near','band_full':'band_no_gaps','first':'date','last':'date_last',
     'median':'date_median','shared_band':'date_band','shared_full':'date_no_gaps'}


def close(left,right,tol=6e-9):
    if abs(float(left)-float(right))>tol: raise AssertionError((left,right))


def indexed(rows,fields):
    result={tuple(r[k] for k in fields.split()):r for r in rows}
    assert len(result)==len(rows)
    return result


def eligible_rows(path):
    return {(r['measure'],Q(r['threshold']),r['code']):r for r in read(path)}


def compare(root,before):
    t=root/'tables'
    old=eligible_rows(before/'events.csv')
    converted=eligible_rows(before/'fixed.csv')
    current=read(t/'episodes.csv')
    assert len(old)==len(current)==2464
    checks=0
    for r in current:
        key=r['measure'],Q(r['start']),r['code']
        a=old[key]
        assert REN.get(a['state'],a['state'])==r['state'],(key,a,r)
        for k,j in [('first_lo','L'),('first_hi','U'),('gap_lo','free_min'),('gap_hi','free_max'),
                     ('local_lo','local_min'),('local_hi','local_max'),('marked','recorded_min'),
                     ('back_lo','lower_dip'),('back_hi','upper_dip')]:
            if a[k]!='': assert a[k]==r[j],(key,k,j,a[k],r[j])
            checks+=a[k]!=''
    print('episodes',len(current),'nonblank comparisons beyond state',checks)
    for r in read(t/'website.csv'):
        web=next(v for v in read(before/'web.csv') if v['measure']==r['measure'])
        assert int(web['elapsed'])==int(r['target'])+int(r['delta'])
        assert (web['mark10'],web['mark500'],web['left_censored'])==(r['L'],r['U'],r['left'])
        close(float(web['first_value'])/10,r['first_per100'])
        assert (web['within_tolerance']=='True')==bool(int(r['within_two']))
    pairs=eligible_rows(before/'pairs.csv')
    published=read(t/'differences.csv')
    assert len(published)==len(pairs)
    for r in published:
        a=pairs[r['older'],Q(r['start']),r['code']]
        for k,j in [('mark','recorded_min'),('gap_min','free_min'),('gap_max','free_max'),
                    ('persistent_min','local_min'),('persistent_max','local_max')]:
            assert a[k]==r[j],(a,r)
    converted_pairs=read(t/'fixed.csv')
    for r in converted_pairs:
        u=converted[r['older'],Q(r['start']),r['code']]
        v=converted['pc',Q(r['start']),r['code']]
        assert REN.get(u['state'],u['state'])==r['fixed_old']
        assert REN.get(v['state'],v['state'])==r['fixed_pc']
        if u['marked'] and v['marked']:
            assert int(u['marked'])-int(v['marked'])==int(r['fixed'])
    expected={(r['phase'],r['code']) for r in read(before/'phase.csv')}
    observed={(r['phase'],r['code']) for r in read(t/'phases.csv') if r['pc']==r['tractors']=='complete'}
    assert expected==observed
    print('website, initial and fixed-population pairs, all calendar phases',len(pairs),len(converted_pairs),len(expected))
    memberships=defaultdict(set)
    for v,limit,c in pairs:
        memberships[v,limit].add(c)
    frame={r['code']:r for r in read(root/'data'/'frame.csv')}
    def subset(r):
        v,limit=r['older'],Q(r['start'])
        allmembers=memberships[v,limit]
        if 'excluded' in r:return allmembers-{r['excluded']}
        return {'full':allmembers,'EU27':allmembers&EU,
                'without_USA_CHN':allmembers-{'USA','CHN'},'without_DEU_RUS':allmembers-{'DEU','RUS'},
                'same_technologies':set.intersection(*(memberships[u,Q(1)] for u in OLD)),
                'same_threshold_members':set.intersection(*(memberships[v,l] for l in TESTS))}[r['sample']]
    for r in read(t/'reach.csv'):
        members=subset(r)
        assert set(r['members'].split())==members
        for field in ('population','employment','gdp'):
            present=[Q(frame[c][field]) for c in members if frame[c][field]]
            assert len(present)==int(r[field+'_n'])
            if present: close(sum(present)/Q(frame['WLD'][field]),r[field+'_world'])
    rows=read(t/'shares.csv')+read(t/'drop_largest.csv')
    for r in rows:
        keys=subset(r)
        field=r['weight']
        region=Counter(frame[c]['region'] for c in keys)
        if field=='equal': w={c:Q(1) for c in keys}
        elif field=='region': w={c:Q(1,region[frame[c]['region']]) for c in keys}
        else: w={c:Q(frame[c][field]) for c in keys if frame[c][field]}
        assert int(r['n'])==len(w)
        assert int(r['regions'])==len({frame[c]['region'] for c in w})
        if not w:
            assert r['lower']==r['upper']==''
            continue
        a,b={'free':('gap_min','gap_max'),'local':('persistent_min','persistent_max'),
             'recorded':('mark','mark')}[r['model']]
        for column,which in [('lower',a),('upper',b)]:
            ok={c for c in w if int(pairs[r['older'],Q(r['start']),c][which])>=int(r['at_least'])}
            close(sum(w[c] for c in ok)/sum(w.values()),r[column])
            assert len(ok)==int(r['certain_n' if column=='lower' else 'possible_n'])
    print('weighted duration tests including exclusions',len(rows))
    growth={(r['measure'],WIN[r['sample']],r['code']):r for r in read(before/'growth.csv')}
    theirs=indexed(read(t/'windows.csv'),'older sample code')
    common={k for k in theirs if k[1] in WIN.values()}
    assert set(growth)==common,(set(growth)-common,common-set(growth))
    for key,w in growth.items():
        v=theirs[key]
        assert (v['pc_year'],v['old_year'],v['pc_ahead'])==(w['pc_start'],w['other_start'],w['faster'])
        close(float(w['ln_gap'])/log(2),v['difference'])
        if w['pc_ge4']!='': assert (v['pc_four'],v['old_four'])==(w['pc_ge4'],w['other_ge4'])
    print('five-year windows including both date selections, median and band screens',len(growth))


if __name__=='__main__':
    import sys
    compare(Path(sys.argv[1]),Path('first'))
