"""Member information and minimax width when observed changes are revealed."""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import argparse

from analyze import read, ranked, bins, groups, weights, write, pool_case

HERE = Path(__file__).resolve().parent
ZERO = F(0)


def radius(members, coefficients, mass):
    """Support of the symmetric unit box intersected with pool conservation.

    On the unobserved subset the dual optimum is a weighted median.
    A pool lacking a known demographic denominator uses mass=None.
    """
    if mass is None:
        return sum((abs(coefficients[i]) for i in members),ZERO)
    if not members:
        return ZERO
    order = sorted(members, key=lambda i:coefficients[i]/mass[i])
    total = sum(mass[i] for i in members)
    partial = 0
    for i in order:
        partial += mass[i]
        if 2*partial>=total:
            price = coefficients[i]/mass[i]
            return sum(abs(coefficients[j]-mass[j]*price) for j in members)
    raise ArithmeticError('positive weights required')


def keep(table, key, value, labels, count):
    if key not in table or value<table[key][0]:
        table[key] = (value,labels,count)
    elif value==table[key][0]:
        table[key] = (value,min(labels,table[key][1]),table[key][2]+count)


def alternatives(members, c, w):
    result = {}
    for budget in range(len(members)+1):
        for labels in combinations(sorted(members),budget):
            rem = [j for j in members if j not in labels]
            keep(result,budget,radius(rem,c,w),labels,1)
    return result


def combine(table, choices):
    out = {}
    for i, (v,s,n) in table.items():
        for j,(z,t,m) in choices.items():
            keep(out,i+j,v+z,tuple(sorted(s+t)),n*m)
    return out


def allocate(data,target,conservation):
    tails = bins(ranked(data))
    lo,hi = [weights(data,t,target) for t in tails]
    c = {k:hi.get(k,ZERO)-lo.get(k,ZERO) for k in data}
    pools = groups(data)
    mass = {p:({k:data[k][conservation] for k in ids} if all(
        data[k][conservation] for k in ids) else None) for p,ids in pools.items()}
    ranked_pop = sorted((k for ids in pools.values() for k in ids),
                        key=lambda k:(-(data[k]['age'] or 0),k))
    table = {0:(ZERO,(),1)}
    for p,ids in pools.items():
        if not all(2<=data[k]['q2_26']<=98 for k in ids):
            raise ValueError('symmetric stress outside support')
        table = combine(table,alternatives(ids,c,mass[p]))
    def cost(labels):
        return sum(radius([k for k in ids if k not in labels],c,mass[p])
                   for p,ids in pools.items())
    # At zero data acquisition the level LP with a 2 pp change cap agrees.
    fn = pool_case(data,tails,target,'all',conservation)
    assert fn(True,radius=2)-fn(False,radius=2) == 4*table[0][0]
    for b,(v,ids,n) in sorted(table.items()):
        assert cost(ids)==v and (not b or table[b-1][0]>=v)
        largest = tuple(ranked_pop[:b])
        assert cost(largest)>=v
        yield dict(target=target,pool_weight=conservation,budget=b,
                   radius_per_point=v,width_at_2pp=4*v,minimizers=n,
                   one_best='+'.join(ids),largest_age_first_width=4*cost(largest),
                   largest_age_first='+'.join(largest))


def run(out):
    data = read()
    out.mkdir(exist_ok=True,parents=True)
    write(out/'information.csv',[r for target in ['equal','age'] for rule in ['age','equal']
                               for r in allocate(data,target,rule)])


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,default=HERE/'results')
    run(p.parse_args().out)
