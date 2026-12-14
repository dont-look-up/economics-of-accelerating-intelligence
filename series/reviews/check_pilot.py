"""Independent deterministic synthetic review. Run with Python 3.10+ without -O."""
import csv
from fractions import Fraction as F
from pathlib import Path
import sys

if not __debug__:
    raise RuntimeError("Run without -O")

P = F(1, 10)
D = F(1, 10)
T = 60


def displaced(start, width, rate=P, pulse=P):
    """Sum cohort survivors, changing re-entry once at t=37 for previous stock."""
    def survivors(t, s):
        count = int(s < 37 <= t)
        return (1-rate)**(t-s-count) * (1-pulse)**count
    return [sum((D / width * survivors(t, s)
                 for s in range(start, min(t + 1, start + width))), F(0))
            for t in range(T + 1)]


def check_tables(root):
    ramps = {'slow': (1, 48), 'fast': (19, 12), 'early': (1, 12), 'control': (1, 0)}
    with (root / 'results/monthly.csv').open() as source:
        rows = list(csv.DictReader(source))
        assert len(rows) == 244
        assert {(r['scenario'], int(r['month'])) for r in rows} == {
            (name, t) for name in ramps for t in range(T + 1)}
        for name, (start, width) in ramps.items():
            path = displaced(start, width)
            for r in rows:
                if r['scenario'] != name:
                    continue
                t = int(r['month'])
                coverage = F(min(width, max(0, t-start+1)), 5*width) if width else 0
                assert abs(float(r['exposed_share']) - coverage) < 1e-12
                assert abs(float(r['displaced_share']) - path[t]) < 1e-12
    with (root / 'results/sensitivity.csv').open() as source:
        rows = list(csv.DictReader(source))
        assert len(rows) == 20
        assert {(r['scenario'], F(r['p'])) for r in rows} == {
            (name, q) for name in ramps for q in (0, F(1,20), P, F(1,5), 1)}
        for r in rows:
            rate = F(r['p'])
            path = displaced(*ramps[r['scenario']], rate, rate)
            assert path.index(max(path)) == int(r['month_peak'])
            vals = {'peak_pct': 100*max(path), 'person_months_per_worker': sum(path)}
            vals.update({f'pct{t}': 100*path[t] for t in (6,12,24,60)})
            for key, value in vals.items():
                assert abs(F(r[key]) - value) <= F(1, 20_000_000)
    print('Archived pilot: 244 monthly observations and 20 sensitivity rows verified')


def lifetime(path):
    return sum(path) + path[-1] * (1-P)/P


def review():
    print('Synthetic paths: first month, width, peak %, month 60 %, sum through 60, lifetime')
    for start, width in [(1,48),(19,12),(1,60),(1,12),(25,12),(49,12)]:
        path = displaced(start,width)
        assert lifetime(path) == D/P
        print(start, width, *(f'{float(v):.7f}' for v in
                             (100*max(path),100*path[T],sum(path),lifetime(path))))
    print('Month 37 rate, fast lifetime, slow lifetime, lifetime difference')
    for q in (F(1,20), P, F(3,20)):
        f = displaced(25,12,pulse=q)
        s = displaced(1,60,pulse=q)
        gap = lifetime(f) - lifetime(s)
        assert f[36] > s[36]
        assert gap == (P-q)/P*(f[36]-s[36])
        print(*(f'{float(v):.7f}' for v in (q,lifetime(f),lifetime(s),gap)))


if __name__ == '__main__':
    if len(sys.argv) > 1:
        check_tables(Path(sys.argv[1]))
    review()
