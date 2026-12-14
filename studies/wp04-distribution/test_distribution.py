from itertools import product
import unittest
from distribution import experiment, summarize, BUDGET, WAGE, DOWN, UP, EQUAL


class DistributionTests(unittest.TestCase):
    def test_accounts(self):
        for v in [WAGE, DOWN, UP, EQUAL]:
            self.assertAlmostEqual(sum(v),1)
        for p,t,flat in product((.75,1,1.15),(0,.5,1),(False,True)):
            acct, rows = experiment(p,t,flat)
            spending = sum(r['nominal'] for r in rows)
            self.assertAlmostEqual(sum(r['baseline'] for r in rows),1.08)
            self.assertAlmostEqual(sum(r['tax']-r['transfer'] for r in rows),0)
            self.assertAlmostEqual(spending,acct['resident_income'])
            npi = .25*acct['upstream_profit']-.8*acct['downstream_profit']
            self.assertAlmostEqual(acct['exports']+npi,acct['imports']+spending)
            for x in rows:
                self.assertAlmostEqual(x['real']-x['baseline'],x['labor_change']+
                    x['downstream_change']+x['upstream_change']-x['tax']+
                    x['transfer']+x['price_effect'])

    def test_compensation(self):
        for p in (.75,1,1.15):
            rows = experiment(p)[1]
            summary = summarize(rows)
            share = summary['need']/summary['surplus']
            self.assertEqual(share<=1,p<=1)
            receipts = [max(0,r['need'])-share*max(0,-r['need']) for r in rows]
            self.assertAlmostEqual(sum(receipts),0)
            if share<=1:
                for r,z in zip(rows,receipts):
                    self.assertGreaterEqual((r['pre']+z)/r['price_index']+1e-12,r['baseline'])

    def test_signs(self):
        self.assertLess(summarize(experiment()[1])['median_level_change_pct'],0)
        self.assertGreater(summarize(experiment(equal=True)[1])['median_level_change_pct'],0)
        metric = summarize(experiment(.75)[1])
        self.assertLess(metric['median_level_change_pct'],0)
        self.assertGreater(metric['median_individual_pct'],0)
        self.assertEqual(summarize(experiment(levy=1)[1])['losers'],2)

    def test_invariance(self):
        self.assertEqual(summarize(experiment(equal=True)[1]),summarize(experiment(levy=1,equal=True)[1]))

    def test_bounds(self):
        for kw in [{'levy':2},{'price':0},{'budget':BUDGET[:-1]}]:
            with self.assertRaises(ValueError):
                experiment(**kw)


if __name__=='__main__':
    unittest.main()
