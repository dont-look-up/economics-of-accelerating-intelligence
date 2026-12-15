"""Sensitivity calculations from printed coefficients, without microdata."""
import csv
from collections import defaultdict
from itertools import product
from pathlib import Path
from math import atan, cos, erfc, fsum, pi, sin, sqrt
from decimal import Decimal
import argparse

HERE = Path(__file__).resolve().parent
ARMS = ('recommend', 'vacancy', 'joint')
CATS = ('low', 'medium', 'high')


def load(name):
    with (HERE/name).open(newline='') as f:
        return list(csv.DictReader(f))


def save(root, name, columns, rows):
    root.mkdir(exist_ok=True, parents=True)
    with (root/(name+'.csv')).open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(columns.split())
        for r in rows:
            assert len(r) == len(columns.split())
            writer.writerow([round(x, 11) if isinstance(x,float) else x for x in r])


def point(v):
    return float(v), float(Decimal('0.5')*Decimal(10)**Decimal(Decimal(v).as_tuple().exponent))


def t97(t):
    # t = sqrt(97) tan(theta), two-tail = integral cos(theta)^96 from
    # atan(|t|/sqrt(97)) to pi/2, divided by the same integral from 0.
    theta = atan(abs(t)/sqrt(97))
    tail = pi/2-theta
    total = pi/2
    for j in range(2,97,2):
        tail = ((j-1)*tail-sin(theta)*cos(theta)**(j-1))/j
        total *= (j-1)/j
    assert -1e-12 <= tail/total <= 1 + 1e-12
    return max(0., tail/total)


def gaussian(t):
    return erfc(abs(t)/sqrt(2))


def interval(table, terms):
    # Collapse all contributions to a shared coefficient before bounding.
    use = defaultdict(float)
    for label, field, w in terms:
        use[label, field] += w
    parts = []
    for (label, field), w in use.items():
        row = table[label]
        if w == 0 or (label=='control' and field in ('low','continuous')):
            continue
        y, dy = point(row[field])
        s, ds = point(row[field+'_se'])
        assert s >= ds
        parts.append((w*y, abs(w)*dy, abs(w)*s, abs(w)*ds))
    center = fsum(v[0] for v in parts)
    radius = fsum(v[1] for v in parts)
    sizes = [v[2] for v in parts]
    se_hi = fsum(sizes)
    se_lo = max(0., 2*max(sizes,default=0)-se_hi)
    wide = fsum(x[2]+x[3] for x in parts)
    lo, hi = center-radius-1.96*wide, center+radius+1.96*wide
    assert se_lo <= se_hi+1e-11 and lo <= center <= hi
    return [center,se_lo,se_hi,radius,wide,lo,hi]


def main(root):
    assert abs(t97(0)-1) < 1e-13
    assert abs(gaussian(1.959963984540054)-.05) < 1e-13
    assert .049 < t97(1.985) < .051
    assert t97(2.1) > gaussian(2.1)
    dk = defaultdict(dict)
    for r in load('inputs.csv'):
        assert r['arm'] not in dk[r['estimand']]
        dk[r['estimand']][r['arm']] = r
    assert len(dk)==3
    effects, mixing, test, continuous = [], [], [], []
    for outcome, table in dk.items():
        assert set(table) == {'control', *ARMS}
        for arm in ARMS:
            for cat in CATS:
                direct = [(arm,'low',1)] + ([] if cat=='low' else [(arm,cat,1)])
                effects.append([outcome,arm,cat,'vs_contemporaneous_control',*interval(table,direct)])
                if cat=='low':
                    continue
                vs_low = [('control',cat,1),(arm,cat,1)]
                effects.append([outcome,arm,cat,'vs_treated_in_low',*interval(table,vs_low)])
                y, dy = point(table[arm][cat])
                s, ds = point(table[arm][cat+'_se'])
                z = abs(y)/s
                small = max(0.,abs(y)-dy)/(s+ds)
                large = (abs(y)+dy)/(s-ds)
                for name, f in [('t97',t97),('normal',gaussian)]:
                    p, lower, upper = f(z), f(large), f(small)
                    assert lower <= p <= upper
                    mult = lambda k,x:min(1., k*x)
                    test.append([outcome,arm,cat,name,y,s,p,lower,upper,
                                 mult(9,p) if cat=='high' else '',
                                 mult(9,upper) if cat=='high' else '',
                                 mult(18,p),mult(18,upper)])
            crossing = -float(table[arm]['continuous'])/float(table[arm]['slope'])
            for c in (.30,.65,.86):
                fields = [(arm,'continuous',1),(arm,'slope',c)]
                continuous.append([outcome,arm,c,crossing if .30<=crossing<=.86 else '',
                                   *interval(table,fields)])
        for cat, l, h in product(CATS[1:],(0.,.6,.9,1.),(0.,.6,.9,1.)):
            terms = [('control',cat,1)]
            for arm in ARMS:
                terms += [(arm,cat,h/3),(arm,'low',(h-l)/3)]
            mixing.append([outcome,cat,l,h,*interval(table,terms)])
    cols = 'contrast se_low se_high rounding se_outer lower_outer upper_outer'
    save(root,'direct','outcome arm intensity comparison '+cols,effects)
    save(root,'mixture','outcome intensity share_low share_here '+cols,mixing)
    save(root,'continuous','outcome arm intensity crossing '+cols,continuous)
    save(root,'sensitivity',('outcome arm intensity rule estimate se p p_low p_high '
                             'high9 high9_upper either18 either18_upper'),test)
    follow = []
    for row in load('response.csv'):
        n = int(row['n'])
        y, dy = point(row['no_followup_pct'])
        feasible = [i for i in range(n+1) if abs(100*i/n-y)<=dy+1e-10]
        assert len(feasible)==1
        m, = feasible
        follow.append([row['arm'],n,m,n-m])
    assert sum(e[1] for e in follow)==1117 and sum(e[3] for e in follow)==815
    save(root,'follow','arm baseline absent responded',follow)
    results = []
    for r in load('other.csv'):
        x,a = point(r['estimate'])
        s,b = point(r['se'])
        assert s > b
        results.append([r['id'],r['unit'],x,s,x-1.96*s,x+1.96*s,
                        x-a-1.96*(s+b),x+a+1.96*(s+b)])
    save(root,'comparators','id unit estimate se normal_low normal_high outer_low outer_high',results)
    print('Advice table checks:', len(effects), len(mixing), len(continuous), len(test),
          len(follow), len(results))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    main(p.parse_args().folder)
