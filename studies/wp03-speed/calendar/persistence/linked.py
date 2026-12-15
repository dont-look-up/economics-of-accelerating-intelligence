"""Comparability tests under common versus arbitrary calendar weights."""
import csv
from fractions import Fraction as F
from itertools import product
from functools import lru_cache
from pathlib import Path
from history_chain import HERE, ALL, COUNTS, months
from enclose import unmixed

PARTITIONS = {
    'current': lambda s: s[2],
    'recent': lambda s: ('E' if s[1] == 'E' else 'O')+s[2],
    'last_pair': lambda s: s[1:],
    'either': lambda s: ('E' if 'E' in s[:2] else 'O')+s[2],
    'both_bits': lambda s: ''.join('E' if a == 'E' else 'O' for a in s[:2])+s[2],
}


def read():
    with (HERE/'published.csv').open() as f:
        inp = list(csv.DictReader(f))
    assert len(inp) == 18
    assert {r['history'] for r in inp} == {''.join(x) for x in product('EUN', 'EUN', 'UN')}
    return inp


def groups(sample, partition):
    out = {}
    for row in read():
        s = row['history']
        out.setdefault(PARTITIONS[partition](s), []).append((int(row[sample]), s))
    return out


def equal_weights():
    report = ['sample partition stratum n low_history high_history low_pct high_pct minimax_pp after_round_pp min_weight_tv_pp'.split()]
    for sample in ('modern', 'long'):
        for p in PARTITIONS:
            for key, v in sorted(groups(sample, p).items()):
                a, lo = min(v)
                b, hi = max(v)
                # Common calendar hazards bounded in [0,1] are Lipschitz
                # with constant one in total variation on date weights.
                delta = max(0, b-a-1)
                report.append([sample, p, key, len(v), lo, hi, a, b, (b-a)/2, delta/2, delta])
    return report


@lru_cache(None)
def affine(method, first='1993-12', last='2017-01'):
    # Start at the origin of the first observed transition. Use monthly rows
    # j in month t to construct the reverse propensity, p refers to t+1.
    dates = months(first, last)
    after = months('1990-02','2026-11')
    z = None
    result = {}
    for t in dates:
        c = ALL[t]
        if z is None or method == 'local':
            z = tuple(F(sum(row), sum(map(sum, c))) for row in c)
        z, recent = unmixed(z, c)
        next_counts = ALL[after[after.index(t)+1]]
        q = {}
        for j, r in enumerate(recent, 1):
            p = F(next_counts[j][0], sum(next_counts[j]))
            v0, v1 = max(F(0), r+p-1), min(p, r)
            s = 'EUN'[j]
            q['E'+s] = (v0/r, p, v1/r)
            q['O'+s] = ((p-v0)/(1-r), p, (p-v1)/(1-r))
        result[t] = q
    return result


def cut(y, values):
    # Increasing piecewise-affine curve. Return the least x with f(x)>=y.
    a, b, c = values
    assert a <= b <= c
    if y <= a:
        return F(-1)
    if y > c:
        return F(2)  # empty
    if y <= b:
        return (y-b)/(b-a)
    return (y-b)/(c-b)


def show(value):
    return '.' if value > 1 or value < -1 else f'{float(value):.10f}'


def separate(method):
    results = []
    for k, v in sorted(groups('modern', 'recent').items()):
        sign = 1 if k[0] == 'E' else -1
        floor = F(2*max(v)[0]-1, 200)
        cap = F(2*min(v)[0]+1, 200)
        dates = affine(method)
        curves = {t: a[k][::sign] for t, a in dates.items()}
        lower, low_date = min((cut(floor, f), t) for t, f in curves.items())
        upper, high_date = max((-cut(-cap, tuple(-v for v in f[::-1])), t) for t, f in curves.items())
        if sign < 0:
            lower, upper = -upper, -lower
            low_date, high_date = high_date, low_date
        results.append((k, lower, upper, low_date, high_date))
    for key, include in (('both', 'UN'), ('U', 'U'), ('N', 'N')):
        lo = max(r[1] for r in results[:4] if r[0][1] in include)
        hi = min(r[2] for r in results[:4] if r[0][1] in include)
        results.append((key, lo, hi, '.', '.'))
    return results


def ranges():
    out = ['bridge group feasible lower upper lower_month upper_month zero_allowed'.split()]
    for method in ('linked', 'local'):
        for key, a, b, l, r in separate(method):
            out.append([method, key, int(a <= b), show(a), show(b),
                        l if abs(a) <= 1 else '.', r if abs(b) <= 1 else '.', int(a <= 0 <= b)])
    return out


def run(folder=HERE):
    for file, data in [('memory.csv', equal_weights()), ('admissible.csv', ranges())]:
        with (folder/file).open('w', newline='') as f:
            csv.writer(f, lineterminator='\n').writerows(data)


if __name__ == '__main__':
    run()
