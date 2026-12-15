"""Reproduce the coverage study in Python 3.10+. All probabilities are fractions.

The inherited CSV layout and definitions are preserved for four comparisons.
The later publication, accounting, feasibility and diagnostic outputs are new.
"""
import argparse
import csv
import io
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ONE = Q(1)
ZERO = Q(0)
SIZES = (Q(1,20), Q(1,10), Q(1,4))
K = (None, 1, 3, 10)
EPS = Q(1,2000)
A, B, C, HF, HP = map(Q, ('.80', '.50', '.40', '1.05', '1.20'))
TIES = dict(reach=B/A, cost=HP*B/(HF*A), relief=C/(HP*A))
SCALES = {
    'aligned': (ONE, ONE),
    'exact20': (Q(4,5), Q(4,5)),
    'up_to20': (Q(4,5), ONE),
    'true_120_reported': (Q(6,5), Q(6,5)),
    'reported_80_true': (Q(5,4), Q(5,4)),
    'reported_120_true': (Q(5,6), Q(5,6)),
}
OLD = 'brief_2025'
NEW = 'trends_2026'


def read(file):
    with (ROOT/file).open(encoding='utf-8', newline='') as handle:
        return list(csv.DictReader(handle))


def old_inputs():
    # The predecessor column name means the benefit ratio, not unemployment incidence.
    return {row['area']: (Q(row['unemployment_2023_pct'])/100,
                         1-Q(row['informal_2024_pct'])/100)
            for row in read('inherited-inputs.csv')}


def revised():
    return {row['area']: 1-Q(row['informal_2024_pct'])/100
            for row in read('vintage.csv') if row['role'] == 'subregion'}


def missed(b0, b1, a):
    if not (0 <= b0 <= b1 <= 1 and 0 < a <= 1):
        raise ValueError('bad population shares')
    return max(ZERO, 1-b1/a), min(ONE, (1-b0)/a)


def stock_rows():
    for place, (r, _) in old_inputs().items():
        for a, d, (stress, (m0, m1)) in product(SIZES, (ZERO, EPS), SCALES.items()):
            b0, b1 = m0*(r-d), m1*(r+d)
            lo, hi = missed(b0, b1, a)
            yield (place, a, d, stress, lo, hi, b0, b1, 'yes' if lo >= Q(1,2) else 'no')


def bounds(f, e, k):
    """Formal share of first-month separations at a fixed employment composition."""
    if not (0 <= f <= 1 and 0 < e <= 1):
        raise ValueError('bad employment shares')
    lo, hi = max(ZERO,(e+f-1)/e), min(ONE,f/e)
    if k is None:
        return lo, hi
    if not (0 < f < 1 and k >= 1):
        raise ValueError('both groups and factor >=1 required')
    return max(lo, f/(f+k*(1-f))), min(hi, k*f/(1-f+k*f))


def interval(f, e, d, k):
    if d < 0:
        raise ValueError('negative display error')
    return bounds(f-d, e, k)[0], bounds(f+d, e, k)[1]


def critical(f, t):
    if not (0 < f < 1 and 0 < t < 1):
        raise ValueError('interior fractions required')
    return t*(1-f)/((1-t)*f)


def pay(q, price, cap=C):
    """Return potential reach, full gross cost and residual gap under equal scaling."""
    if not (0 <= q <= 1 and price >= 1 and cap >= 0):
        raise ValueError('bad delivery parameters')
    return q, price*q, 1-min(q,cap/price)


def finances(q, h, cap=C, e=SIZES[1]):
    """Per displaced receipt, then fiscal flows per person originally employed."""
    if not (0 < e <= 1):
        raise ValueError('invalid shock')
    y = 1-pay(q,h,cap)[2]
    return y, y/q if q else ZERO, e*cap, e*y, e*(h-1)*y, e*(cap-h*y)


def crossings():
    for name, (_, f) in old_inputs().items():
        yield (name, f, critical(f,TIES['reach']), critical(f,TIES['relief']),
               *pay(A*f, HF), pay(B, HP)[2])


def position(lo, hi, t):
    """F minus P direction. Cost signs refer to higher cost, not welfare."""
    if hi < t:
        return 'below'
    if lo > t:
        return 'above'
    if lo == hi:
        return 'tie'
    if hi == t:
        return 'below_or_tie'
    if lo == t:
        return 'above_or_tie'
    return 'both'


def shocks():
    later = revised()
    for pub in (OLD, NEW):
        for place, (_, oldf) in old_inputs().items():
            if pub == NEW and place not in later:
                continue
            f = oldf if pub == OLD else later[place]
            for e, d, k in product(SIZES, (ZERO, EPS), K):
                lo, hi = interval(f, e, d, k)
                rl, cl, gh = pay(A*lo, HF)
                rh, ch, gl = pay(A*hi, HF)
                yield (pub, place, e, d, k or 'free', lo, hi, rl, rh, cl, ch, gl, gh,
                       pay(B, HP)[2], f, *(critical(f,t) for t in TIES.values()),
                       *(position(lo,hi,t) for t in TIES.values()))


def india():
    for r in read('inherited-india.csv'):
        yield r['fiscal_year'], Q(int(r['rupees']), int(r['beneficiaries']))


def comparators():
    original = {r['fiscal_year']:r for r in read('inherited-india.csv')}
    for x in read('india-comparators.csv'):
        base = original[x['fiscal_year']]
        money = Q(base['rupees'])/10**7
        gap = money - Q(x['crore'])
        yield (x['source'], x['fiscal_year'], int(base['beneficiaries'])-int(x['admitted_claims']),
               money, Q(x['crore']), gap*10**7,
               'yes' if abs(gap) <= Q(1,200) else 'no')


def combine():
    data = read('vintage.csv')
    rows = [(Q(r['employment_2024_million']), Q(r['informal_2024_pct'])/100)
            for r in data if r['role']=='region']
    selected = sum(Q(r['employment_2024_million']) for r in data if r['role']=='subregion')
    def total(s, delta):
        return sum((n+dn)*(p+delta) for (n,p), dn in zip(rows,s,strict=True))
    n = sum(r[0] for r in rows)
    informal = total([ZERO]*len(rows),ZERO)
    # Vary all displayed employment totals, taking all rates low or all high.
    vals = [total(s,d)/(n+sum(s))
            for s in product([-Q(1,20),Q(1,20)],repeat=len(rows)) for d in (-EPS, EPS)]
    return (n, informal, informal/n, min(vals), max(vals), selected, selected/n)


def budget_rows():
    f = old_inputs()['Latin America and the Caribbean'][1]
    for name, h, cap in [('benchmark', HP, C), ('price_parity', HF, C),
                         ('budget_tie', HP, HP*A*f), ('wider', HP, Q(1,2))]:
        for channel, q, price in [('F', f*A, HF),('P', B, h)]:
            yield (name, channel, q, price, cap, *finances(q, price, cap))


def render(header, rows):
    buf = io.StringIO(newline='')
    out = csv.writer(buf)
    out.writerow(header.split())
    for row in rows:
        if len(row) != len(header.split()):
            raise ValueError(header)
        out.writerow([f'{float(v):.8f}' if isinstance(v,(Q,int)) else v for v in row])
    return buf.getvalue().encode('utf-8')


def figure():
    """Display five pre-specified places with diagnostic caps chosen after review."""
    cases = [
        ('Southern Asia', 'Southern Asia', Q(1,10), 10),
        ('Sub-Saharan Africa', 'Sub-Saharan Africa', Q(1,4), None),
        ('Latin America and the Caribbean', 'Latin America, Caribbean', Q(1,10), 3),
        ('Northern America', 'Northern America', Q(1,10), None),
        ('Northern, Southern and Western Europe', 'N., S. and W. Europe', Q(1,10), None)
    ]
    g = [r'% Generated by calculate.py. Keep figure.tex beside paper.tex.',
         r'\begin{tikzpicture}[x=.096cm,y=1cm,font=\sffamily\footnotesize,text=ink]',
         r'\node[anchor=west,font=\sffamily\footnotesize\bfseries] at (-45,5.96) {Group and selection};',
         r'\node[anchor=west,font=\sffamily\footnotesize\bfseries] at (-1,5.96) {Formal channel reach (\%)};',
         r'\node[anchor=east,font=\sffamily\footnotesize\bfseries] at (110,5.96) {Range (\%)};',
         r'\draw[slate!70] (0,.22)--(80,.22);']
    for tick in range(0,81,10):
        style = 'coral,thick,dashed' if tick == 50 else 'faint'
        g.append(rf'\draw[{style}] ({tick},.22)--({tick},5.58);')
        g.append(rf'\node[below] at ({tick},.21) {{{tick}}};')
    g.append(r'\node[anchor=west,coral] at (51,5.62) {Portable};')
    for i,(place, short, e, k) in enumerate(cases):
        y = 5.10-i*1.10
        spec = 'free' if k is None else rf'$K={k}$'
        g.append(rf'\node[anchor=west] at (-45,{y+.17:.2f}) {{{short}}};')
        g.append(rf'\node[anchor=west,slate] at (-45,{y-.17:.2f}) {{{int(100*e)}\% displaced, {spec}}};')
        for side, f, color in [(1,old_inputs()[place][1],'blue'),(-1,revised()[place],'sea')]:
            y1 = f'{y+.17*side:.2f}'
            lo, hi = (float(100*A*v) for v in bounds(f,e,k))
            style = 'line width=1.25pt' if side==1 else 'line width=2.1pt'
            g.append(rf'\draw[{color},{style}] ({lo:.5f},{y1})--({hi:.5f},{y1});')
            for edge in (lo,hi):
                if side==1:
                    g.append(rf'\draw[{color},fill=white,line width=.8pt] ({edge:.5f},{y1}) circle[radius=1.8pt];')
                else:
                    g.append(rf'\fill[{color}] ({edge:.5f},{y1}) circle[radius=2pt];')
            g.append(rf'\node[anchor=east,{color}] at (110,{y1}) {{{lo:.1f}--{hi:.1f}}};')
    return ('\n'.join(g+[r'\end{tikzpicture}'])+'\n').encode('utf-8')


def outputs():
    stock = list(stock_rows())
    shock = list(shocks())
    s0 = 'area stock_share rounding discordance missed_min missed_max'
    s1 = ('area displaced_share rounding risk_cap x_min x_max reach_min reach_max '
          'cost_min cost_max formal_gap_min formal_gap_max portable_gap')
    return {
        'stock.csv': render(s0, (r[:6] for r in stock if r[3] in ('aligned','exact20'))),
        'shock.csv': render(s1, (r[1:14] for r in shock if r[0]==OLD)),
        'crossings.csv': render('area f R_reach R_relief independent_reach independent_cost '
                                'independent_gap portable_gap', crossings()),
        'payments.csv': render('fiscal_year INR_per_beneficiary',india()),
        'stock-stress.csv': render(s0+' b_min b_max half_guaranteed',stock),
        'selection.csv': render('publication '+s1+' f R_reach R_cost R_relief '
                                'reach_F_vs_P cost_F_vs_P relief_F_vs_P',shock),
        'weights.csv': render('employment_million informal_million informal_share '
                              'display_low display_high selected_million selected_share',[combine()]),
        'budget.csv': render('scenario channel potential_reach price cap relief award_if_paid '
                             'levy transfers administration refund',budget_rows()),
        'india-check.csv': render('source fiscal_year count_difference pib_crore esic_crore '
                                  'pib_minus_esic_INR within_nearest_0.01_crore',comparators()),
        'figure.tex': figure()
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true',help='regenerate output files')
    options = parser.parse_args()
    for name, data in outputs().items():
        path = ROOT/name
        old = ROOT/('inherited-'+name)
        if old.exists() and data != old.read_bytes():
            raise SystemExit('legacy difference in '+name)
        if options.write:
            path.write_bytes(data)
        if not path.exists() or data != path.read_bytes():
            raise SystemExit('changed or missing output '+name)
        print('PASS', name, 'legacy match' if old.exists() else 'review calculation')


if __name__ == '__main__':
    main()
