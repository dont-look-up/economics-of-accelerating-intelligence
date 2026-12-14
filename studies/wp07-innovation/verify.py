"""WP07. Direct integration on log knowledge, no random inputs."""
import csv
import io
import itertools
import math
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parent
CAPS = {'none': (math.inf, 0), 'fixed': (1., 0),
        'slow': (1.2, .01), 'fast': (1.2, .06)}


def solve(years, freq, p=0., lag=0., cap='none', b=.5, a=.02, delta=.04):
    """Explicit RK4 on each method-of-steps interval, interpolated history."""
    q = round(lag*freq)
    if (freq <= 0 or lag < 0 or q != lag*freq or b <= 0 or a <= 0
            or p < 0 or years <= 0 or delta <= 0):
        raise ValueError("Check domain and align lag to grid")
    B, c = CAPS[cap]
    if not q and p > 1 and math.isinf(B) and singularity(b,a,delta,p) <= years:
        raise ValueError("Singularity within integration horizon")
    y = [0.]
    h = 1/freq
    for i in range(years*freq):
        def rate(offset, current):
            t = (i+offset)*h
            if q == 0:
                past = current
            else:
                j = i-q
                past = 0. if j < 0 else y[j]*(1-offset)+y[j+1]*offset
            feedback = min(b*p*past, math.log(B)+c*t)
            return delta*math.exp(a*t+feedback-b*current)
        old = y[-1]
        k1 = rate(0, old)
        k2 = rate(.5, old+h*k1/2)
        k3 = rate(.5, old+h*k2/2)
        k4 = rate(1, old+h*k3)
        y.append(old+h*(k1+2*k2+2*k3+k4)/6)
    return y


def singularity(b, a, delta, p):
    return math.log1p(a/(b*delta*(p-1)))/a


def exact(t, p=0., b=.5, a=.02, delta=.04):
    s = b*delta*math.expm1(a*t)/a
    return (s if p == 1 else math.log1p((1-p)*s)/(1-p))/b


def jones():
    for lam, phi in itertools.product((.5, 1.), (-.5, 0., .5)):
        b, a = 1-phi, lam*.02
        y = solve(1000, 12, b=b, a=a, delta=.07)
        estimate = y[-1]-y[-13]
        yield lam, phi, a/b, estimate, abs(estimate-a/b), abs(y[-1]-exact(1000,0,b,a,.07))


def grid():
    for p, lag, cap in itertools.product((0.,.5,1.,1.25),(0,2,5),CAPS):
        paths = {f:solve(25,f,p,lag,cap) for f in (12,24,48)}
        for t in (.5,1,2,5,10,25):
            x,y,z = [paths[f][int(t*f)] for f in paths]
            yield p, lag, cap, t, x,y,z, abs(x-y),abs(y-z)


class Checks(unittest.TestCase):
    def test_jones(self):
        for row in jones():
            self.assertLess(row[-2],2e-6)
            self.assertLess(row[-1],1e-8)

    def test_exact(self):
        for p in (0.,.5,1.,1.25):
            self.assertAlmostEqual(solve(25,12,p)[-1],exact(25,p),places=9)

    def test_fixed_cap(self):
        for lag in (0,2,5):
            self.assertEqual(solve(25,12,1.25,lag,'fixed'),solve(25,12))

    def test_guard(self):
        with self.assertRaises(ValueError):
            solve(100,12,1.25)
        with self.assertRaises(ValueError):
            solve(1,12,1.,.04)
        self.assertTrue(math.isfinite(solve(100,12,1.25,5)[-1]))

    def test_grid(self):
        self.assertLess(max(r[-1] for r in grid() if r[3]==25),1e-5)


def export(name, header, rows, write):
    out = io.StringIO()
    w = csv.writer(out,lineterminator='\n')
    w.writerow(header.split())
    for row in rows:
        w.writerow([f'{v:.12f}' if isinstance(v,float) else v for v in row])
    path = ROOT/name
    if write:
        path.write_text(out.getvalue(),encoding='utf-8')
    else:
        saved = list(csv.reader(path.read_text(encoding='utf-8').splitlines()))
        expected = list(csv.reader(out.getvalue().splitlines()))
        for i,(l,r) in enumerate(zip(saved,expected,strict=True)):
            for x,y in zip(l,r,strict=True):
                if x != y and (not i or not math.isclose(float(x),float(y),abs_tol=1e-10,rel_tol=0)):
                    raise ValueError(f'{name} mismatch at row {i}')
        print(f'{name}: {len(saved)-1} rows verified')


if __name__ == '__main__':
    write = sys.argv[1:] == ['--write']
    if sys.argv[1:] and not write:
        raise SystemExit('Usage: python3 verify.py [--write]')
    export('synthetic_jones.csv','lambda phi bgp numerical abs_error terminal_log_error',jones(),write)
    export('synthetic_feedback.csv','p lag_years cap year log_A12 log_A24 log_A48 change12_24 change24_48',grid(),write)
    unittest.main(argv=[sys.argv[0]],verbosity=2)
