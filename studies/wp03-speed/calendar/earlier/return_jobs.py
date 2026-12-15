"""A 24-month loss window ending fourteen months before a US survey."""
from fractions import Fraction as F
from pathlib import Path
from itertools import product
from math import fsum
import sys
import csv
HERE = Path(__file__).resolve().parent
BASE = HERE.parent
sys.path.insert(0, str(BASE))
sys.path.insert(0, str(BASE/'historical'))
from history import certificates
from flows import entries, months, pooled

DATES = months('1995-01', '1998-02')
K = entries()
P = [pooled([K[d]]) for d in DATES]
I = ((1., 0., 0.), (0., 1., 0.), (0., 0., 1.))


def margins():
    with (HERE/'target.csv').open() as f:
        broad, found = list(csv.DictReader(f))
    assert broad['table'] == '9' and found['table'] == '5'
    p = tuple(F(broad[s])/100 for s in 'EUN')
    assert sum(p) == 1
    d, k = F(broad['total_000']), F(found['total_000'])
    e, u, n = (F(found[s]) for s in 'EUN')
    a, b, c, f = (F(found['under5_'+s+'_000']) for s in ('total', 'E', 'U', 'N'))
    v, g = F(1, 2), F(1, 2000)
    # Lower bounds keep the broad E denominator as large as possible.
    max_e = (p[0]+g)*(d+v)
    min_e = (p[0]-g)*(d-v)
    min_both, max_both = max(u+n-2*v, k-e-2*v), min(u+n+2*v, k-e+2*v)
    min_quick, max_quick = max(c+f-2*v, a-b-2*v), min(c+f+2*v, a-b+2*v)
    assert 0 < min_quick <= max_quick <= min_both <= max_both
    return tuple(map(float, p)), [
        ('table9_E_thousands', min_e, max_e),
        ('E_count_gap_thousands', min_e-e-v, max_e-e+v),
        ('table5_left_thousands', min_both, max_both),
        ('table5_under5_left_thousands', min_quick, max_quick),
        ('table5_under5_pct', 100*(a-v)/(k+v), 100*(a+v)/(k-v)),
        ('table5_left_pct', 100*min_both/(k+v), 100*max_both/(k-v)),
        ('outside_given_ever_pct', 100*min_both/(max_e+min_both), 100*(1-p[0]+g)),
        ('ever_given_outside_pct', 100*min_both/((1-p[0]+g)*(d+v)), F(100)),
        ('left_in_all_pct', 100*min_both/(d+v), 100*(1-p[0]+g)),
        ('quick_left_in_all_pct', 100*min_quick/(d+v), 100*(1-p[0]+g)),
        ('ever_in_all_pct', 100*(p[0]-g+min_both/(d+v)), F(100))]


def endpoint(date_index, status, lag):
    # Return includes a job counted in the assignment month. A possible job
    # in the lag interval is not observed. State order E, Ur, Nr, U0, N0.
    j = 'EUN'.index(status)
    x = [float(k == (j+2 if j else j)) for k in range(5)]
    for p in P[date_index+lag+1:]:
        n = [0.]*5
        for i, source in enumerate((0, 1, 2, 1, 2)):
            for k, fraction in enumerate(p[source]):
                dest = k+(2 if k and i > 2 else 0)
                n[dest] += x[i]*fraction
        x = n
    assert min(x) >= 0 and abs(sum(x)-1) < 1e-12
    return tuple(x+[sum(x[1:3]), sum(x[:3]), sum(x[1:3])/sum(x[:3]), sum(x[1:3])/sum(x[1:])])


def generate(folder=HERE):
    y, info = margins()
    totals = ['quantity lower upper'.split()]+[[s, f'{float(a):.9f}', f'{float(b):.9f}'] for s, a, b in info]
    events = 'employed U_return N_return U_never N_never returned_outside ever outside_given_ever ever_given_outside'.split()
    results = []
    profiles = [['lag','first','date']+events]
    for lag in (0, 1):
        out = {(d, s): endpoint(i, s, lag) for i, d in enumerate(DATES[:24]) for s in 'EUN'}
        for (d, s), path in out.items():
            profiles.append([lag, s, d]+[f'{v:.12f}' for v in path])
        for states in ('U', 'UN', 'EU', 'EUN'):
            all_paths = {k: z for k, z in out.items() if k[1] in states}
            points = {(z[0], z[1]+z[3], z[2]+z[4]): k for k, z in all_paths.items()}
            err, mix, (lb, score, c), fitted, _ = certificates(y, points, 'tv')
            assert abs(err-lb) < 1e-10
            weights = '|'.join('/'.join((*points[p], str(w))) for p, w in mix if w)
            summary = dict(lag=lag, initial=states, TV_pp=100*err, rounding_floor_pp=max(0., 100*err-.05),
                           witness=weights, aE=score[0], aU=score[1], aN=score[2], support=c)
            for j, s in enumerate(events):
                # Ratios of mixtures with strictly positive denominator are
                # convex means of the component ratios with tilted weights.
                v = [q[j] for q in all_paths.values()]
                summary[s+'_lo_pct'] = 100*min(v)
                summary[s+'_hi_pct'] = 100*max(v)
            results.append({k:round(v, 10) if type(v) == float else v for k, v in summary.items()})
    for name, rows in [('rounding', totals), ('profiles', profiles),
                       ('answers', [results[0].keys()]+[r.values() for r in results])]:
        with (folder/(name+'.csv')).open('w', newline='') as f:
            csv.writer(f, lineterminator='\n').writerows(rows)


if __name__ == '__main__':
    generate()
