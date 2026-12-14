import unittest
from src.demo import paths, simulate


class Benchmark(unittest.TestCase):
    def test_matched(self):
        r = dict(paths(.1))
        for name in ('fast','slow'):
            self.assertAlmostEqual(r[name][-1][1],.2)
            self.assertAlmostEqual(sum(a for t,a,u in r[name]),7.3)

    def test_exact(self):
        for p in (.01,.1,.5,1):
            for name,n in [('slow',48),('fast',12),('early',12)]:
                rows = dict(paths(p))[name]
                self.assertAlmostEqual(max(u for t,a,u in rows),.1*(1-(1-p)**n)/(n*p))
                self.assertTrue(all(0 <= u <= a+1e-12 <= 1 for t,a,u in rows))
                self.assertAlmostEqual(sum(u for t,a,u in rows)+rows[-1][2]*(1-p)/p,.1/p)

    def test_no_reentry(self):
        for name,r in paths(0):
            self.assertAlmostEqual(r[-1][2],0 if name=='control' else .1)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            list(simulate(0,12,-.1,.5,.2,60))

    def test_zero_displacement(self):
        self.assertEqual(sum(u for t,a,u in simulate(0,12,.1,0,.2,60)),0)
