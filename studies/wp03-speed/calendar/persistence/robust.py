"""Outer restrictions on individual history averages, with no common theta."""
import csv
from fractions import Fraction as F
from functools import lru_cache
from history_chain import ALL, HERE, months
from linked import read


def shifts(s, p, h):
    if not 0 < s <= 1 or not 0 <= p <= 1 or not 0 < h <= 1:
        raise ValueError('support')
    miss = max(F(0), s*h-p)
    return miss, miss/h, miss/(1+h)


@lru_cache(2)
def probabilities(ref):
    z, out = None, {}
    dates = months('1993-12', '2017-02')
    for t, d in enumerate(dates[:-1]):
        m = ALL[d]
        if z is None or ref == 'local':
            z = tuple(F(sum(row), sum(map(sum, m))) for row in m)
        joint = [[x*F(k, sum(row)) for k in row] for x, row in zip(z, m)]
        z = tuple(sum(q) for q in zip(*joint))
        for j, status in ((1, 'U'), (2, 'N')):
            p = ALL[dates[t+1]][j]
            a = {s: joint[i][j]/z[j] for i, s in enumerate('EUN')}
            assert sum(a.values()) == 1
            a['O'] = a['U']+a['N']
            out[d, status] = F(p[0], sum(p)), a
    return out


def rows():
    for ref in ('linked', 'local'):
        panel = probabilities(ref)
        for r in read():
            history = r['history']
            h = F(2*int(r['modern'])-1, 200)
            for mode in ('recent', 'last_pair'):
                tag = 'O' if mode == 'recent' and history[1] != 'E' else history[1]
                seq = []
                for (d, status), (p, s) in panel.items():
                    if status != history[-1]:
                        continue
                    seq.append((d, min(F(1), p/s[tag]), *shifts(s[tag], p, h)))
                assert len(seq) == 278
                rate, t = max((z[1], z[0]) for z in seq)
                row = [ref, mode, history, tag+history[-1], h, rate, t, max(F(0), h-rate)]
                for k in (2, 3, 4):
                    amount, best = min((z[k], z[0]) for z in seq)
                    row.extend([amount, best])
                yield [f'{float(cell*100):.9f}' if isinstance(cell, F) else cell for cell in row]


def run(folder=HERE):
    with (folder/'relax.csv').open('w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(('bridge partition history group target_lo_pct cap_pct cap_month '
                    'gap_pp next_pp next_month share_pp share_month both_pp both_month').split())
        w.writerows(rows())


if __name__ == '__main__':
    run()
