"""Boundary, infeasibility and mutation tests using artificial inputs."""
import unittest
from itertools import product
from fractions import Fraction as F
from math import sqrt
from catalogue import rounded
from moments import endpoints, shares, score_interval, minimum_square, witness
from work import quant, allowable, extrema
from review.verify import envelope,certificate


class MomentChecks(unittest.TestCase):
    def test_bad_frames(self):
        for completion,f in [(F(0),0),(F(11,10),0),(F(1),F(-1,10)),(F(1),F(21,100))]:
            with self.assertRaises(ValueError):
                shares('reached',completion,f)
        with self.assertRaises(ValueError):
            score_interval(F(1),F(0))

    def test_integer_floor(self):
        self.assertEqual(minimum_square(F(1),F(9,2)),F(41,2))
        with self.assertRaises(ValueError):
            endpoints(F(9,2),F(2,5),F(1,2))
        with self.assertRaises(ValueError):
            witness(F(5),F(6),F(1,2),F(2))
        with self.assertRaises(ValueError):
            minimum_square(F(0),F(1))

    def test_variance_identifies(self):
        for i in range(11):
            z=endpoints(F(i),F(0),F(1,3))
            self.assertEqual([x for x,row in z.values()],[i,i])
        z=endpoints(F(5),F(5),F(1,2))
        self.assertEqual([x for x,row in z.values()],[0,10])

    def test_complete_subgroup(self):
        z=endpoints(F(3),F(1),F(1),F(1,200))
        self.assertEqual(z['lower'][0],F(599,200))
        self.assertEqual(z['upper'][0],F(601,200))

    def test_artificial_grid(self):
        for m in range(1,10):
            for u in range(4):
                for p in (F(1,23),F(1,2),F(5,6),F(1)):
                    out=endpoints(F(m),F(u),p)
                    _,alt=envelope(p,F(m),F(u))
                    self.assertEqual(tuple(v[0] for v in out.values()),alt)

    def test_corrupt_certificate(self):
        row=endpoints(F(3),F(2),F(4,5))['lower'][1]
        certificate(row,F(3),F(2),F(4,5),F(0))
        with self.assertRaises(AssertionError):
            certificate({**row,'always':'2=1'},F(3),F(2),F(4,5),F(0))
        with self.assertRaises(AssertionError):
            certificate({**row,'cut':'support'},F(3),F(2),F(4,5),F(0))


class RoundingChecks(unittest.TestCase):
    def test_inclusive_boundaries(self):
        self.assertEqual(rounded(200,F(3)),(599,601))
        with self.assertRaises(ValueError):
            rounded(0,F(3))

    def test_probabilities(self):
        for t in (-1,1):
            with self.assertRaises(ValueError):quant(t)
        with self.assertRaises(ArithmeticError):
            allowable(F(2),F(1,100),F(1,100),F(1,2),F(0))
        with self.assertRaises(ValueError):
            allowable(F(1,1000),F(1,20),F(1,10),F(1,2),F(1,2000))

    def test_edge_minimum(self):
        lo,hi=extrema(1,2,2,2,1)
        self.assertAlmostEqual(lo,sqrt(3)/2)
        self.assertAlmostEqual(hi,1)


class BudgetChecks(unittest.TestCase):
    def test_equal_cost_identity(self):
        # Arbitrary unit checks of Section 16. No link to experimental costs.
        for N,n,k,w,v,j,d in product((10,50),(0,1,8),(0,2),(1,6),(0,2),(0,1),(F(0),F(1,4))):
            q=F(n,N)
            payroll=n*w
            funding=N*k+payroll+n*v-n*j
            equal_cost=F(funding,N)/(1+d)
            gap=(k+q*(v-j-d*w))/(1+d)
            self.assertEqual(equal_cost-F(payroll,N),gap)
            self.assertEqual(N*(1+d)*equal_cost,funding)
            if n==0:self.assertEqual(equal_cost,k/(1+d))
            if k==0 and j==v and d==0:self.assertEqual(gap,0)

    def test_frame_stage_arithmetic(self):
        self.assertEqual(586+1047,1633)
        self.assertEqual(1869+5161,7030)
        self.assertEqual((586-569,1047-1028),(17,19))
        self.assertEqual([round(163300/n,1) for n in (7030,7049)],[23.2,23.2])


if __name__=='__main__':
    unittest.main()
