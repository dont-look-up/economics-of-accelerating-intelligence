import unittest
from audit import band, run, D


class Reconstruction(unittest.TestCase):
    def test_rounding_precision(self):
        self.assertEqual(band('0.200'), (D('0.1995'), D('0.2005')))

    def test_first_and_high(self):
        for key, target in [('first_pct','0.66'), ('high_pct','0.89')]:
            self.assertLess(abs(run()['E03'][key]-D(target)), D('.005'))

    def test_intermediate_precision(self):
        x = run()['E03']
        self.assertEqual(x['mixed_printed_pct'], D('0.5233'))
        self.assertLess(x['mixed_printed_pct'], band('0.53')[0])
        self.assertLess(abs(x['mixed_upstream_pct']-D('0.53')), D('0.005'))
        lo, hi = x['mixed_rounding_outer_pct']
        self.assertLess(lo, D('0.53'))
        self.assertGreater(hi, D('0.53'))

    def test_baselines(self):
        x = run()
        first, third = [x[k]['baseline_implied_by_gain'] for k in ('E08_1','E08_3')]
        self.assertLess(first[1], third[0])
        for lo, hi in (first, third):
            self.assertLess(max(lo, band('1.97')[0]), min(hi, band('1.97')[1]))


if __name__ == '__main__':
    unittest.main()
