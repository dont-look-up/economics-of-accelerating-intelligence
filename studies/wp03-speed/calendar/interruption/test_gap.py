"""Run with assertions enabled. All cases use fixed public inputs."""
import csv
from fractions import Fraction as F
import json
from pathlib import Path
import tempfile
import unittest
from itertools import permutations
import gap
import concentration as con
import verify as v


class TestGap(unittest.TestCase):
    def test_rounding(self):
        q, = gap.targets('point')
        self.assertGreater(abs(q[0]-.661), .0005)
        self.assertEqual(gap.targets('round'), [tuple(map(float, p)) for p in v.BOX['round']])

    def test_extrema(self):
        for base in v.REF['pool']:
            for r in map(F, ('0', '.002', '.21', '.77', '1')):
                all_rows = v.vertices(base, r)
                for order in permutations(range(3)):
                    a = [0, 0, 0]
                    for i, k in enumerate(order):
                        a[k] = 2-i
                    new = gap.optimal(tuple(map(float, base)), float(r), order)
                    self.assertAlmostEqual(gap.dot(a, new), float(max(v.dot(a, p) for p in all_rows)), 12)

    def test_exact_cuts(self):
        v.check()

    def test_exact_date_certificate(self):
        a = json.loads((gap.HERE/'concentration.json').read_text())
        self.assertEqual(len(a), 12)
        for z in a:
            lag = z['lag']
            n, A, d = con.equations(lag, z['kind'])
            x = tuple(map(F, z['x']))
            lam = [F(z['multipliers'].get(str(i), '0')) for i in range(len(d))]
            a = tuple(z['sign']*(k == z['variable']) for k in range(n))
            self.assertGreaterEqual(min(lam), 0)
            self.assertEqual(v.mix(lam, A), a)
            self.assertEqual(-v.dot(lam, d), v.dot(a, x))
            weights, p, y = con.witness(lag, z['kind'], x)
            self.assertEqual(weights, list(map(F, z['loss_weights'])))
            self.assertEqual(p, tuple(map(F, z['November_rows'])))
            self.assertEqual(y, tuple(map(F, z['y'])))
            if z['goal'] == 'min_peak':
                self.assertGreater(x[0], F(2, 36))

    def test_damage(self):
        s = (gap.HERE/'proof.jsonl').read_text().splitlines()
        upper = json.loads(s[1], parse_float=F)
        upper['exact_basis'][0][1] = 'NUE'
        with self.assertRaises((AssertionError, StopIteration, ZeroDivisionError)):
            v.exact(upper)
        z = json.loads(s[0], parse_float=F)
        z['cut'] = v.Z
        self.assertEqual(v.support(z), 0)

    def test_scale(self):
        profile = v.read(gap.HERE/'scale.csv')
        self.assertEqual(len(profile), 90)
        self.assertEqual(con.benchmark(), (53336, 1651, (1805, '2025-05')))
        self.assertLess(max(float(r['TV_pp']) for r in profile if r['reference'] == 'pool'), 6.065)

    def test_clean(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            gap.run(p)
            con.generate(p)
            self.assertEqual(len(list(p.iterdir())), 5)
            for item in p.iterdir():
                self.assertEqual(item.read_bytes(), (gap.HERE/item.name).read_bytes(), item.name)


if __name__ == '__main__':
    unittest.main()
