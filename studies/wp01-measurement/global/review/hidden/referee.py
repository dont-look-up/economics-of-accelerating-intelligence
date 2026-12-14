"""Independent exact calculation for WP01-G4. Python 3.10+, no study imports."""
import argparse
import csv
import hashlib
from fractions import Fraction as Q
from itertools import product
from math import lcm
from pathlib import Path

HERE = Path(__file__).resolve().parent
FRAME = 'e60cccc0eb94eb3474beb565523802fea29b8558dd0bba16b99bda82918d4ad3'
STEP = 20                     # 1 unit = .05 percentage points
R = 2 * STEP
TOLS = (0, 1, 5, 20)          # integer ticks
RULES = 'ABC'


def panel(filename=None):
    if filename is None:
        folders = [*HERE.parents, HERE.parent.parent/'economics-of-accelerating-intelligence/studies/wp01-measurement/global']
        filename = next(p/'data/frame.csv' for p in folders if (p/'data/frame.csv').is_file())
    assert hashlib.sha256(filename.read_bytes()).hexdigest() == FRAME
    with filename.open(encoding='utf-8-sig') as f:
        raw = list(csv.DictReader(f))
    labels = {x['code']: x for x in raw if x['label']}
    def income(i):
        return Q(labels[i]['gdp'])/Q(labels[i]['population']), i
    rank = sorted([i for i in labels if labels[i]['gdp'] and labels[i]['population']], key=income)
    assert (len(labels), len(rank)) == (147, 141)
    tails = [set(rank[:35]), set(rank[-35:])]
    # Infer repeated trajectories directly, without the supplied group indicator.
    series = {}
    for i, row in labels.items():
        path = tuple(Q(row[t]) for t in ('h1_25','h2_25','q1_26','q2_26'))
        series.setdefault(path, []).append(i)
    pools = []
    for path, group in sorted(series.items()):
        if len(group) > 1:
            assert 2 <= path[-1] <= 98
            assert not all(set(group) & tail for tail in tails)
            pools.append(tuple(sorted(group)))
    assert list(map(len, pools)) == [3,8,5,4,12,4]
    age = {i: int(row['age']) if row['age'] else None for i,row in labels.items()}
    assert {i for p in pools for i in p if age[i] is None} == {'GUF'}
    return pools, tails, age


def problem(pools, tails, age, target):
    result = []
    for pool in pools:
        tail, = [s for s in tails if s.intersection(pool)]
        # All nonzero coefficients within one pool have the same sign. The
        # paired-history feasible set is centrally symmetric, so magnitudes suffice.
        income_sign = -1 if tail == tails[0] else 1
        unit = {i: age[i] if target=='age' else 1 for i in tail}
        denom = STEP * sum(unit.values())
        q = tuple(unit.get(i, 0) for i in pool)
        a = tuple(age[i] for i in pool)
        assert None in a or len(set(a)) == len(a)
        result.append((pool, q, a, denom, income_sign))
    return result


def pair_prices(q,u,v):
    """Price vertices for two specified conservation vectors."""
    h = set(Q(c,x) for c,x in zip(q,u))
    k = set(Q(c,y) for c,y in zip(q,v))
    if u == v:
        # Equality-constrained differences have one price.
        return {(p,p) for p in h}
    slopes = {Q(x,y) for x,y in zip(u,v)}
    return ({(Q(0),Q(0))} | set(product(h,k)) |
            {(p,p*s) for p,s in product(h,slopes)} |
            {(p/s,p) for p,s in product(k,slopes)})


def pair_table(q, u, v):
    """Exact upper supports in target numerator times ticks for all queried sets."""
    n = 1 << len(q)
    nums = [None] * len(TOLS)
    dens = [None] * len(TOLS)
    for lam, mu in sorted(pair_prices(q,u,v)):
        d = lcm(lam.denominator,mu.denominator)
        la, mb = int(d*lam), int(d*mu)
        base, cut = 0, [0]
        for c,x,y in zip(q,u,v):
            left, right = c*d-la*x, c*d-mb*y
            free = abs(left)+abs(right)
            base += R*free
            discount = free-abs(left-right)
            cut += [value+discount for value in cut]
        for j, e in enumerate(TOLS):
            factor = R-e
            if nums[j] is None:
                nums[j] = [base-factor*z for z in cut]
                dens[j] = [d]*n
            else:
                num, den = nums[j], dens[j]
                for i, z in enumerate(cut):
                    candidate = base-factor*z
                    if candidate*den[i] < num[i]*d:
                        num[i], den[i] = candidate, d
    return {e: [Q(x,y) for x,y in zip(num,den)] for e,num,den in zip(TOLS,nums,dens)}


def local(block):
    pool,q,a,denom,_ = block
    masks = range(1<<len(pool))
    names = [tuple(i for j,i in enumerate(pool) if mask & (1<<j)) for mask in masks]
    out = {}
    if None in a:
        for e in TOLS:
            vals = [Q(2*sum(c*(e if (1<<j)&mask else R) for j,c in enumerate(q)),denom)
                    for mask in masks]
            for t in RULES:
                out[t,e] = vals
    else:
        ones = (1,)*len(pool)
        aa, bb, ab = (pair_table(q,u,v) for u,v in [(a,a),(ones,ones),(a,ones)])
        for e in TOLS:
            out['A',e] = [x/denom for x in aa[e]]
            out['B',e] = [max(x,y)/denom for x,y in zip(aa[e],bb[e])]
            out['C',e] = [max(x,y,z)/denom for x,y,z in zip(aa[e],bb[e],ab[e])]
    return names, out


def put(table, budget, value, labels, ways):
    if budget not in table or value < table[budget][0]:
        table[budget] = value,labels,ways
    elif value == table[budget][0]:
        _,old,count = table[budget]
        table[budget] = value,min(labels,old),ways+count


def frontiers(local_tables, case, e):
    total = {0:(Q(),(),1)}
    for names,widths in local_tables:
        small = {}
        for labels, value in zip(names,widths[case,e]):
            put(small,len(labels),value,labels,1)
        nxt = {}
        for k,(v,s,n) in total.items():
            for j,(u,r,m) in small.items():
                put(nxt,k+j,v+u,tuple(sorted(s+r)),n*m)
        total = nxt
    return total


def evaluate(local_tables, case, e, labels):
    width = Q()
    for names,widths in local_tables:
        idx = sum(1<<i for i,x in enumerate(names[-1]) if x in labels)
        width += widths[case,e][idx]
    return width


def decimal(x):
    return f'{float(x):.12f}'


def calculate(target, source):
    blocks = problem(*source,target)
    tables = [local(block) for block in blocks]
    front = {(case,e): frontiers(tables,case,e) for case in RULES for e in TOLS}
    rows = []
    for case in RULES:
        for e in TOLS:
            for k in range(37):
                val,labels,n = front[case,e][k]
                old = front['A',0][k][1]
                transfer = evaluate(tables,case,e,old)
                assert transfer >= val >= 0
                if k:
                    assert val <= front[case,e][k-1][0]
                if e:
                    assert val >= front[case,TOLS[TOLS.index(e)-1]][k][0] and val > 0
                if case != 'A':
                    assert val >= front[RULES[RULES.index(case)-1],e][k][0]
                rows.append([target,case,decimal(Q(e,STEP)),k,decimal(val),n,' '.join(labels),
                             decimal(transfer),decimal(transfer-val),' '.join(old)])
        threshold = next(k for k in range(37) if not front[case,0][k][0])
        assert threshold == (7 if case=='A' and target=='age' else 27)
    return blocks, tables, front, rows


def save(path, header, rows):
    with path.open('w',encoding='utf-8',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(header)
        out.writerows(rows)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--frame',type=Path)
    p.add_argument('--out',type=Path,default=HERE)
    args = p.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    data = panel(args.frame)
    full = []
    for target in ['age','equal']:
        b,t,f,rows = calculate(target,data)
        full += rows
        for row in rows:
            if row[3] == 7:
                print(*row)
    save(args.out/'frontier.csv',
         'target case tolerance_pp budget width_pp multiplicity disclosures transferred_pp regret_pp original'.split(),
         full)
