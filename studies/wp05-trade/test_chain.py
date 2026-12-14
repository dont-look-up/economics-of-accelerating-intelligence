import unittest
from synthetic import chain, grid


class TestChain(unittest.TestCase):
    def test_accounting(self):
        rows = list(grid())
        self.assertEqual(len(rows),360)
        for r in rows:
            self.assertAlmostEqual(r['exports']-r['imports'],r['domestic_va'],delta=1e-10)
            self.assertAlmostEqual(r['resident_income']+r['foreign_income'],r['exports'],delta=1e-10)
            if r['f_star'] is not None:
                self.assertAlmostEqual(r['delta_resident'],r['upstream_profit']*
                                       (r['resident_upstream']-r['f_star']),delta=1e-10)

    def test_boundary_and_rank(self):
        low, high = chain(), chain(f=.25)
        self.assertGreater(low['delta_va'],0)
        self.assertLess(low['delta_resident'],0)
        self.assertGreater(high['delta_resident'],0)
        self.assertAlmostEqual(chain(f=low['f_star'])['delta_resident'],0,delta=1e-10)
        self.assertEqual(low['exports'],high['exports'])

    def test_redeployment(self):
        self.assertGreater(chain(rho=.8)['delta_with_redeployment'],0)
        self.assertEqual(chain(e=3)['delta_resident'],chain(e=3,rho=1)['delta_with_redeployment'])

    def test_no_rent(self):
        self.assertEqual(chain(margin=0),chain(margin=0,f=1))
        self.assertIsNone(chain(fee=.45)['f_star'])
        self.assertAlmostEqual(chain(fee=.45)['delta_resident'],0,delta=1e-10)

    def test_invalid(self):
        for arg in ({'mu':-1},{'f':1.1},{'e':float('nan')},{'k':0}):
            with self.assertRaises(ValueError):
                chain(**arg)

if __name__=='__main__':
    unittest.main()
