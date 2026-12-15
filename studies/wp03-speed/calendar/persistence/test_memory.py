"""Finite path checks, perturbations, and independent probability identities."""
from fractions import Fraction as F
from itertools import product
from math import comb, fsum
from pathlib import Path
import csv
import json
import random
import unittest

import history_chain as h
import study
import enclose as e
import linked
import robust
import pooled
import certify


class TestChain(unittest.TestCase):
    def test_population(self):
        for a in h.REFERENCES:
            for s in h.GRID:
                self.assertLess(h.check_distribution(a, s), 1e-12)
        self.assertGreater(max(x.link_error for x in h.references('linked')), 0)

    def test_frechet(self):
        for u, p in product([.01, .2, .55, .98], [0., .01, .2, .51, .99, 1.]):
            for t, b in ((-1, max(0, u+p-1)), (0, u*p), (1, min(u,p))):
                a, c = h.hazards(u, p, t)
                self.assertAlmostEqual(u*a, b)
                self.assertAlmostEqual(u*a+(1-u)*c, p)
        for args in ((0, .25, 0), (1, .7, 0), (.3, 1.1, 0), (.9, .5, -2)):
            with self.assertRaises(ValueError):
                h.hazards(*args)

    def test_enumeration(self):
        for theta in (-1., -.318, 0, .723, 1.):
            rows = h.five('linked', theta)
            curves = h.paths('linked', theta)
            for b in (0, 1, 130, 303):
                for n in (1, 2, 3, 5):
                    v = 0.
                    for post in product(range(5), repeat=n):
                        prob, s = 1., 1
                        for t, j in enumerate(post):
                            prob *= rows[b+t][s][j]
                            s = j
                        if 0 not in post:
                            v += prob
                    self.assertAlmostEqual(v, curves[b][n], 12)

    def test_terminal(self):
        for side in (-1, 1):
            for k in (0, 1, 177, 300):
                m = h.five('linked', side)[k]
                p = certify.matrix(k, side*certify.Q)
                for j in range(5):
                    off = 1 if j == 0 else 3
                    for q in (0,1):
                        self.assertAlmostEqual(m[j][q+off], p[j][q]/certify.S, 12)

    def test_survey_clock(self):
        for d, first, y in h.surveys():
            self.assertEqual(h.DATES.index(d)-h.DATES.index(first), 36+int(d.endswith('02')))
            for k in (-pooled.DEN, pooled.DEN//2, pooled.DEN):
                rows = h.five('linked', k/pooled.DEN)
                pp = pooled.reachable(d, k)
                for j, z in enumerate(h.conditional(d,first,rows)):
                    self.assertLess(h.tv(z,pp[j,'U']),1e-12)

    def test_algebraic_curve(self):
        for side in (1,-1):
            arr = list(e.contrasts(side))
            for f in (.1437, .6405, 1):
                outcomes = list(h.window(h.paths('linked', side*f),60))
                for t in (0, 22, 54, 98, 144, 227, 250):
                    lo, hi = arr[t]
                    weights = [comb(59,i)*f**i*(1-f)**(59-i) for i in range(60)]
                    x = fsum(a*b for a,b in zip(weights,lo))/e.DEN
                    self.assertAlmostEqual(x, outcomes[t][2][0], 11)
                    self.assertLessEqual(max(b-a for a,b in zip(lo,hi)),10**6)
                    self.assertLessEqual(min(lo)/e.DEN-1e-10, x)
                    self.assertGreaterEqual(max(hi)/e.DEN+1e-10, x)

    def test_peak_bound_and_event_switches(self):
        import peak
        rows = list(csv.DictReader((h.HERE/'peak-cover.csv').read_text().splitlines()))
        self.assertEqual(int(rows[0]['left']),-peak.Q)
        self.assertEqual(int(rows[-1]['right']),peak.Q)
        for a,b in zip(rows,rows[1:]):
            self.assertEqual(a['right'],b['left'])
        for i in (0,1,16,35,len(rows)-1):
            r = rows[i]
            d = peak.bound(int(r['left']),int(r['right']))
            self.assertEqual(int(r['min_numerator']),d[0])
        for th in (-1,0,.25,1):
            data = peak.on_grid(int(th*peak.Q))
            for pair, calc in zip(data,h.window(h.paths('linked',th),60),strict=True):
                self.assertAlmostEqual((pair[1][0]-pair[0][0])/peak.SCALE,calc[2][1],11)
        for b,t in ((0,0),(100,125),(250,0),(168,168),(250,250)):
            lo,hi,_,_,_,_ = peak.clash(peak.Q,t,b)
            self.assertAlmostEqual(lo,hi,12)
            mat = [h.rows(v.recent,p,1 if t+24<=j<t+36 else -1)
                   for j,(v,p) in enumerate(zip(h.references('linked'),h.P[1:]))]
            slow, fast = [0.]*119, [0.]*119
            for i in range(60):
                u,n = 1.,0.
                for age in range(60):
                    if age:
                        m = mat[b+i+age-1]
                        p,q = m[1 if age==1 else 3],m[4]
                        u,n = u*p[1]+n*q[1], u*p[2]+n*q[2]
                    slow[i+age] += (u+n)/60
                    if 24 <= i < 36:
                        fast[i+age] += (u+n)/12
            self.assertAlmostEqual(max(fast)-max(slow),lo,11)

    def test_exceptional_roots(self):
        # A zero interval, an exactly representable interior root and a
        # terminal touch exercise detection, not our data-specific solution.
        self.assertEqual(e.count([0,0],[0,0])[0][0],'zero')
        self.assertEqual(e.count([7,0],[7,0])[0][0],'end')
        self.assertIn('unknown',[z[0] for z in e.count([-e.PREC,e.PREC],[-e.PREC,e.PREC])])

    def test_simultaneous_witness(self):
        r = json.loads((h.HERE/'continuous.json').read_text())
        base = [v[2][0] for v in h.window(h.paths('linked',0),60)]
        for name, limit in [('strict',0),('tolerance',1e-9),('material',.1)]:
            for case in r[name]['sides']:
                at = case['witness']
                trial = [v[2][0] for v in h.window(h.paths('linked',at),60)]
                n = sum(a*b<0 and abs(b)>limit for a,b in zip(base,trial))
                self.assertEqual(n, case['simultaneous'])

    def test_global_certificates(self):
        x = certify.check(output=False)
        self.assertEqual(len(x),29)
        for r in x[1:]:
            self.assertTrue(0 <= float(r[4]) <= float(r[5]) <= 100)
            self.assertLess(float(r[-1]),.0001)

    def test_relaxation(self):
        # Relaxed support must dominate any fixed choice in the tile.
        score = (1.,.2,0.)
        q = pooled.DEN
        for w in ('2000-02','2010-01','2024-01'):
            for m in ('U','EU'):
                bd = pooled.support(w, 0, q//2, m, score)
                for z in [0, q//5, q//2]:
                    self.assertLessEqual(bd, pooled.dual(w,z,m)[0]+1e-12)

    def test_calendar_range(self):
        for ref in ('linked','local'):
            g = linked.separate(ref)
            self.assertEqual(len(g),7)
            for k,a,b,_,_ in g[:4]:
                med = linked.groups('modern','recent')[k]
                for theta in (-1.,-.5,0.,.16,.2,.24,.27,.36,1.):
                    values = []
                    for q in linked.affine(ref).values():
                        x, center, y = map(float,q[k])
                        values.append(center+abs(theta)*((y if theta >= 0 else x)-center))
                    fit = all(max(values) >= (v-.5)/100 and min(values) <= (v+.5)/100 for v,_ in med)
                    self.assertEqual(a <= theta <= b, fit)

    def test_shift_inversion(self):
        s,p,h0 = F(9,10),F(1,20),F(1,4)
        x,y,z = robust.shifts(s,p,h0)
        self.assertEqual(s*h0,p+x)
        self.assertEqual((s-y)*h0,p)
        self.assertEqual((s-z)*h0,p+z)
        for rec in robust.rows():
            self.assertTrue(0 <= float(rec[5]) <= 100)
            self.assertAlmostEqual(float(rec[7]),max(0,float(rec[4])-float(rec[5])),7)
            if float(rec[7]) > 0:
                self.assertEqual(rec[2][-1],'N')


if __name__ == '__main__':
    unittest.main()
