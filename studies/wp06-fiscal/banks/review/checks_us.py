"""Small exact examples and independent checks on the separate calculations."""
from itertools import product
import unittest

import capital as b
import outcomes as a
from tools_us import Q, clip, fit


def bank(x=20,k=200,shift=0):
    return dict(year=0, ix=1, cet0=200, cet1=k, cmin=k-20, rwa0=2000, rwa1=2000+shift,
                loan=x, first=x, junior=0, card=0, consumer=0, pretax=-x, provision=x,
                ppnr=0, aoci1=x, aoci0=0)


class Rules(unittest.TestCase):
    def test_clipped(self):
        self.assertIsNone(clip([(2,0)]))
        self.assertEqual(clip([(1,-2),(-3,4)]),(Q(1,2),Q(3,4)))
        self.assertIsNone(clip([(2,-1)]))
        self.assertEqual(fit([1,2],[-1,-4]),0)
        self.assertEqual(fit([1,2],[3,3]),1)

    def test_rounding(self):
        r = bank(30,181,-123)
        for rule in ("all_loss","household","income_aoci"):
            g = b.line_sets(r,rule,1)
            for coeff in (Q(0),Q(1,3),Q(1)):
                values = []
                for dr in product((-1,1), repeat=7):
                    row = r.copy()
                    for key, d in zip(("cet0","cet1","rwa0","rwa1","aoci0","aoci1"),dr[:6]):
                        row[key] += d
                    x,z = b.level(row,rule)
                    if rule=="household":
                        x += 4*dr[-1]
                    else:
                        x += dr[-1]
                    values.append(b.detail(row)["z_pct"]+100*(z-coeff*x)/row["rwa0"])
                self.assertEqual(b.need(g,coeff),max(Q(0),min(values),-max(values)))

    def test_shared_denominator(self):
        r = bank(20,210,-250)
        q = b.detail(r)
        self.assertGreater(q["z_pct"],0)
        self.assertLess(q["ratio_change"],0)
        self.assertEqual(q["shortfall_positive"],0)
        self.assertNotEqual(q["min_drop"],q["ratio_change"])

    def test_minimax(self):
        groups = [b.line_sets(bank(20,200),"all_loss",0),
                  b.line_sets(bank(20,180),"all_loss",0)]
        self.assertEqual(b.minimax(groups),(Q(1,2),Q(1,2)))
        self.assertIsNone(b.feasible(groups))
        self.assertEqual(b.feasible([groups[0]]),(0,0))

    def test_sign_change(self):
        r = bank(30,220)
        r["pretax"] = 20
        g = b.line_sets(r,"income",0)
        self.assertEqual(b.feasible([g]),(1,1))
        g = b.line_sets(r,"all_loss",1)
        self.assertIsNone(b.feasible([g]))

    def test_rank(self):
        r, s = bank(30,200), bank(20,180)
        s["ix"]=2
        ranked = b.conflicts([r,s],"all_loss",1)
        self.assertEqual(ranked[0][:2],(2,1))

    def test_negative_net(self):
        d = a.severity([(-2,120)])
        self.assertFalse(d["compatible"])
        self.assertEqual(d["smallest_error"],Q(1,200))
        self.assertTrue(a.severity([(0,2)])["compatible"])

    def test_conversion(self):
        data = [(40,10),(0,10)]
        d = a.severity(data,0)
        self.assertEqual(d["smallest_error"],Q(1,10))
        self.assertEqual(d["least_feasible_slope"],Q(1,2))
        self.assertEqual(a.severity([(2,3),(4,6)],0)["compatible"],1)

    def test_exact_fit(self):
        self.assertEqual(a.dynamic([([1,0],3),([1,1],8),([1,2],13)]),[3,5])
        with self.assertRaises(ArithmeticError):
            a.dynamic([([1,1],1),([1,1],2)])

    def test_calendar(self):
        self.assertEqual(a.label(a.quarter("2021Q4")+1),"2022Q1")
        sample = {t:1 for t in range(1991*4,2022*4)}
        for width in (1,4):
            whole = list(a.support(sample,False,width))
            clear = list(a.support(sample,True,width))
            self.assertEqual(len(whole)-len(clear),2*(width+1))


def run():
    res = unittest.TextTestRunner(verbosity=0).run(unittest.defaultTestLoader.loadTestsFromTestCase(Rules))
    if not res.wasSuccessful():
        raise SystemExit(1)
