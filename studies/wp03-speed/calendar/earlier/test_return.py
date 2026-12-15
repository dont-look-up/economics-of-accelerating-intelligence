import csv
import tempfile
import unittest
from pathlib import Path
from itertools import product
from fractions import Fraction as F
import return_jobs as z


class TestHistory(unittest.TestCase):
    def test_clock(self):
        self.assertEqual(len(z.DATES), 38)
        self.assertEqual(z.DATES[23:25], ['1996-12', '1997-01'])
        self.assertEqual(z.DATES[-1], '1998-02')

    def test_absorbing(self):
        for i, k, lag in product(range(24), range(3), range(2)):
            # Unrestricted status chain and an absorbing first-hit clock.
            free = z.I[k]
            u, n = free[1:]
            for p in z.P[i+lag+1:]:
                free = tuple(sum(x*y for x, y in zip(free, col)) for col in zip(*p))
                u, n = u*p[1][1]+n*p[2][1], u*p[1][2]+n*p[2][2]
            expected = (free[0], free[1]-u, free[2]-n, u, n)
            got = z.endpoint(i, 'EUN'[k], lag)
            for a, b in zip(expected, got[:5]):
                self.assertAlmostEqual(a, b, 12)
            self.assertAlmostEqual(got[6], 1-u-n, 12)

    def test_rounding(self):
        target, body = z.margins()
        v = {k: (a,b) for k,a,b in body}
        self.assertEqual(sum(target), 1)
        self.assertEqual(v['table5_left_thousands'], (119,120))
        self.assertEqual(v['table5_under5_left_thousands'], (33,34))
        self.assertGreater(v['E_count_gap_thousands'][0], 40)
        self.assertGreater(v['ever_given_outside_pct'][0], 30)
        self.assertLess(v['outside_given_ever_pct'][1], 18)

    def test_certificate(self):
        with (z.HERE/'answers.csv').open() as f:
            data = list(csv.DictReader(f))
        self.assertEqual(len(data), 8)
        for r in data:
            a = [float(r['a'+k]) for k in 'EUN']
            self.assertTrue(0 <= min(a) <= max(a) <= 1)
            endpoint = {}
            for i in range(24):
                for s in r['initial']:
                    v = z.endpoint(i, s, int(r['lag']))
                    endpoint[(z.DATES[i],s)] = (v[0],v[1]+v[3],v[2]+v[4])
            score = lambda y: sum(x*b for x,b in zip(y,a))
            upper = max(map(score, endpoint.values()))
            y, _ = z.margins()
            self.assertAlmostEqual(100*(score(y)-upper), float(r['TV_pp']), 7)
            mix = [0.]*3
            for cell in r['witness'].split('|'):
                d,s,w = cell.split('/')
                self.assertGreaterEqual(float(w), 0)
                for k,q in enumerate(endpoint[d,s]):
                    mix[k] += float(w)*q
            self.assertAlmostEqual(sum(mix),1,12)
            self.assertAlmostEqual(50*sum(abs(p-q) for p,q in zip(mix,y)),float(r['TV_pp']),7)

    def test_clean(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            z.generate(root)
            for p in root.iterdir():
                self.assertEqual(p.read_bytes(),(z.HERE/p.name).read_bytes())


if __name__ == '__main__':
    unittest.main()
