import math
import unittest
from speed import simulate, DURATIONS, rate


class Checks(unittest.TestCase):
    def test_linear(self):
        for n in DURATIONS:
            x = simulate(n,.1,.1,0)
            self.assertAlmostEqual(max(x),(1-.9**n)/n,12)
            self.assertAlmostEqual(math.fsum(x),1,10)

    def test_curvature_and_shift(self):
        for b in (-.8,-.4,0,.4,.8):
            for D in (.01,.1,.3):
                for p in (.05,.1,.2):
                    for n in DURATIONS:
                        W = [math.fsum(simulate(n,D,p,b,d)) for d in (0,(240-n)//2,240-n)]
                        self.assertLess(max(W)-min(W),2e-11)
                        if n < 240 and b:
                            self.assertLess(b*(W[0]-math.fsum(simulate(240,D,p,b))),0)

    def test_jensen_pointwise(self):
        for b in (-.8,.8):
            f = simulate(12,.1,.1,b)
            s = simulate(60,.1,.1,b)
            for t in range(1,241):
                avg = sum(f[t-12*k] for k in range(5) if t>=12*k)/5
                self.assertGreaterEqual(b*(s[t]-avg),-1e-14)

    def test_calendar_identity(self):
        f,s = (simulate(n,.1,.1,0,(60-n)//2) for n in (12,60))
        for t in range(1,121):
            for q in (.05,.1,.15):
                a,c = (math.fsum(simulate(n,.1,.1,0,(60-n)//2,(t,q))) for n in (12,60))
                self.assertAlmostEqual(a-c,(.1-q)/.1*(f[t-1]-s[t-1]),10)

    def test_domain(self):
        with self.assertRaises(ValueError):
            simulate(60,.1,.1,-1)
