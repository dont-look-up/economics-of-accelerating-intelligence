import math
import unittest
from analyze import read, bounds, Z, Z_FAMILY


class Analysis(unittest.TestCase):
    def test_cells(self):
        data = read()
        expected = {(n, i) for n in ("overall", "qualified", "unskilled", "highly_qualified")
                    for i in range(1, 10)}
        self.assertEqual(set(data), expected | {("highly_complex", 9)})
        self.assertEqual(data["highly_qualified", 1], (.203, .055))
        self.assertEqual(data["overall", 9], (-.030, .045))

    def test_approximate_stars(self):
        data = read()
        self.assertEqual([k for k, (b,s) in data.items() if abs(b/s) > 1.645],
                         [("highly_qualified", 1), ("highly_complex", 9)])
        self.assertTrue(1.95 < Z < 1.97 < Z_FAMILY < .2025/.0555)

    def test_dependence(self):
        d, low, high, left, right, rho = bounds((.037,.059),(.203,.055))
        self.assertAlmostEqual(low, .004)
        self.assertAlmostEqual(high, .114)
        self.assertLess(left, 0)
        self.assertGreater(right, 0)
        self.assertAlmostEqual(abs(d)/math.sqrt(.059**2+.055**2-2*rho*.059*.055), Z)
        self.assertEqual(bounds((0,.1),(0,.1))[1], 0)
