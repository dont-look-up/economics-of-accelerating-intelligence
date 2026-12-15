"""Cross the overlapping signed and unsigned cases and test the discount identity."""
from pathlib import Path
import unittest
import arrears as a

ROOT=Path(__file__).resolve().parent


class LevyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.full=a.read(ROOT/'levy/histories.csv')
        cls.pairs=a.read(ROOT/'levy/contrast.csv')

    def test_price_and_faces(self):
        self.assertEqual(len(self.full),40)
        self.assertEqual(len(self.pairs),20)
        for r in self.full:
            self.assertLess(float(r['tail']),1e-9)
            self.assertLess(float(r['error']),1e-49)
            self.assertGreater(min(float(r[k]) for k in ('min_worker','min_owner','min_issue')),0)
            if r['rule']=='settle': continue
            area=float(r['arrears'])
            amount=float(r['share'])*.8*area
            self.assertAlmostEqual(float(r['gross_change']),.04*amount/.035,delta=2e-9)
            self.assertAlmostEqual(float(r['net_change']),.04*amount/.035-.8*area,delta=2e-9)
            self.assertAlmostEqual(float(r['disc_change']),.004*float(r['disc_arrears']),delta=2e-9)

    def test_flag_scope(self):
        for r in self.full:
            signed=r['writeoff']=='0' and r['share'] in ('0','0.5')
            for k in ('x_negative','z_negative','rebate'):
                self.assertEqual(bool(int(r[k])),signed)
        for r in self.pairs:
            if r['share']=='0.875': self.assertLess(abs(float(r['net_change'])),2e-9)
            if r['share']=='0': self.assertLess(abs(float(r['gross_change'])),2e-9)

    def test_intersection(self):
        compare={(r['D'],r['writeoff'],r['n'],r['finance']):r
                 for r in a.read(ROOT/'arrears/histories.csv.xz')
                 if r['claim']=='0.054' and r['maturity']=='1' and r['eta']=='0'}
        n=0
        for r in self.full:
            if r['share'] not in ('na','1'): continue
            n+=1
            other=compare[(r['D'],r['writeoff'],r['n'],r['rule'])]
            for key,base in [('gross','gross_area'),('net','net_area'),
                             ('cash','treasury_cash'),('arrears','arrears_area'),
                             ('min_issue','min_sale')]:
                self.assertAlmostEqual(float(r[key]),float(other[base]),delta=2e-9)
        self.assertEqual(n,16)
