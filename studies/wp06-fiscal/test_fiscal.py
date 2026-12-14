import csv
import unittest
from pathlib import Path
from fiscal import Economy, path, render


class Stress(unittest.TestCase):
    def test_baseline(self):
        for row in path(1,.5, labor=.6, transfer=0):
            self.assertAlmostEqual(row['closing_ratio'],.6)
            self.assertAlmostEqual(row['loss'],0)

    def test_balances(self):
        for delay in (0,1):
            for a in (0,.25,.46875,.75,1):
                for h in (0,.5,1):
                    for row in path(a,h,delay):
                        self.assertAlmostEqual(row['opening']*1.07,
                                               row['closing_ratio']*1.02+row['primary'])
                        self.assertAlmostEqual(row['worker_consumption']
                                               +row['owner_consumption'], .81)
                        self.assertTrue(0 <= row['loss'] <= .11)
                        self.assertAlmostEqual(row['guarantee'],h*row['loss'])

    def test_local_response(self):
        e = Economy()
        for a in (0,.46875,.75,1):
            for h in (0,.5,1):
                def advance(b):
                    return e.step(b,b,a,h)['closing_ratio']
                slope = (advance(.701)-advance(.700))/.001
                self.assertAlmostEqual(slope,(1.07-.08*(1-a*h))/1.02)

    def test_unit_slope(self):
        for row in path(.75,.5,periods=50):
            self.assertAlmostEqual(row['closing_ratio'],.60+.03*row['year']/1.02)

    def test_regime_selection(self):
        for a in (0,.25,.46875,.5,.75,1):
            x = .03/(.03-.04*a) if a<.46875 else .08/.03
            for lag in (0,1):
                final = list(path(a,.5,lag,periods=2400))[-1]
                self.assertAlmostEqual(final['closing_ratio'],.6+x)
                self.assertAlmostEqual(final['loss'],min(.11,.01+.08*a*x))

    def test_limits(self):
        with self.assertRaises(ValueError):
            next(path(1,1.01))
        with self.assertRaises(ValueError):
            Economy().step(20,20,1,.5)

    def test_saved_output(self):
        with Path(__file__).with_name('synthetic.csv').open() as f:
            recorded = list(csv.DictReader(f))
        self.assertEqual(len(recorded),70)
        for actual, expected in zip(recorded,render()):
            self.assertEqual({k:float(v) for k,v in actual.items()}, expected)
