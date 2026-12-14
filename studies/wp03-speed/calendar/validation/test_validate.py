from validate import *
import unittest

class Geometry(unittest.TestCase):
    def test_triangle(self):
        tri=[(1,0,0),(0,1,0),(0,0,1)]
        for y in [(.4,.1,.5),(.2,.8,0.),tri[0]]:
            self.assertEqual(distance(y,tri),0.)
            self.assertEqual(contam(y,tri),0.)
    def test_singleton(self):
        y=(.5,.4,.1)
        p=[(.4,.4,.2)]
        self.assertAlmostEqual(distance(y,p),.1)
        self.assertAlmostEqual(contam(y,p),.5)
    def test_segment(self):
        p=[(.9,.1,0),(.1,.9,0)]
        y=(.25,.25,.5)
        self.assertAlmostEqual(distance(y,p),.5)
        self.assertAlmostEqual(contam(y,p),.5)
    def test_order(self):
        reset={s+j:float(j=='N') for j in S for s in S}
        job={s+j:float(j=='E') for j in S for s in S}
        self.assertEqual(endpoint([reset,job],'U'),(1,0,0))
        self.assertEqual(endpoint([],'U'),(0,1,0))
    def test_monotonicity(self):
        with open('results.csv') as f:
            d={(x['lag'],x['initial'],x['age']):float(x['min_tv_pp']) for x in csv.DictReader(f)}
        self.assertEqual(len(d),32)
        for (lag,initial,age),v in d.items():
            self.assertLessEqual(d[lag,'EUN',age],v+1e-8)
            self.assertLessEqual(v,d[lag,'U',age]+1e-8)
        self.assertAlmostEqual(d['0','U','20plus'],15.54456739)
