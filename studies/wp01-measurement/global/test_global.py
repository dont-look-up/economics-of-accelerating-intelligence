"""Regression, independent identities and adversarial examples."""
from fractions import Fraction as F
import csv
from itertools import combinations
import json
import random
import tempfile
import unittest
from pathlib import Path

import analyze as g
import bounds
import information as info
import survey
from prepare import unique

HERE = Path(__file__).resolve().parent


class Frame(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=g.read()
        cls.order=g.ranked(cls.data)
        cls.tails=g.bins(cls.order)

    def test_denominators(self):
        d=self.data
        self.assertEqual(len(self.order),141)
        self.assertNotIn('WLD',self.order)
        self.assertEqual([len(x) for x in self.tails],[35,35])
        self.assertTrue(set(self.tails[0]).isdisjoint(self.tails[1]))
        self.assertEqual(sum(r['status']=='no use series' for r in d.values()),72)
        self.assertEqual(sum(r['repeated']!='' for r in d.values()),36)
        self.assertEqual(sum(d[k]['age'] for k in self.order),5176830240)
        self.assertEqual(sum(d[k]['age'] for t in self.tails for k in t),1541407911)
        self.assertEqual(sum(d[k]['employment'] is not None for k in self.order),136)
        self.assertNotIn('IND',self.tails[0]+self.tails[1])
        for k,r in d.items():
            if r['label']:
                self.assertTrue(all(r[v]==r['prior_'+v] for v in g.DATES[:3]),k)

    def test_types(self):
        with self.assertRaises(ValueError):
            unique({'A':4},'A',4)
        with self.assertRaises(ValueError):
            g.weights(self.data,['SSD'],'employment')
        with self.assertRaises(ValueError):
            g.bins(['A'])
        with self.assertRaises(ValueError):
            bounds.optimize([1],[0],3,4)
        with self.assertRaises(ValueError):
            bounds.optimize([1],[1],3,4,radius=-1)

    def test_exact_contrast_and_published_changes(self):
        d=self.data
        self.assertEqual(g.measure(d,self.tails)['change'],F(177,175))
        self.assertEqual(g.measure(d,self.tails,'employment')['n_low'],32)
        self.assertLess(g.measure(d,self.tails,start='h1_25')['dlog'],0)
        self.assertGreater(g.measure(d,self.tails)['dlog'],0)
        self.assertEqual(d['JPN'][g.B]-d['JPN'][g.A],F('2.2'))
        self.assertEqual(d['KOR'][g.B]-d['KOR'][g.A],F('3.5'))
        self.assertEqual(max(r[g.B]-r[g.A] for r in d.values() if r['label']),F('3.5'))
        self.assertEqual(d['COD']['label'],'Congo (DRC)')
        self.assertEqual(d['COG']['label'],'Congo')
        self.assertEqual(d['GUF']['status'],'no WDI population')

    def test_rounding(self):
        d=self.data
        point=g.measure(d,self.tails)
        l0,l1,h0,h1=[point[x] for x in ('low_start','low_end','high_start','high_end')]
        z=g.errors(d,self.tails,'equal')[1]
        self.assertAlmostEqual(z['zero_abs'],point['change']/4,places=9)
        self.assertAlmostEqual(z['zero_log'],(h1*l0-h0*l1)/(l0+l1+h0+h1),places=9)
        self.assertLess(z['log_min'],0)
        self.assertGreater(z['abs_min'],0)

    def test_support(self):
        # The average is invariant when the target is proportional to the measure.
        for sign in (-1,1):
            c=[sign*F(v,10) for v in [2,3,5]]
            for mx in [False,True]:
                value,x,z=bounds.optimize(c,[2,3,5],7,8,mx)
                self.assertEqual(value,sign)
        v,x,z=bounds.optimize([1,-1,0],[.27,.02,.95],17,19)
        self.assertEqual(v,z[0]-x[0]-z[1]+x[1])
        self.assertEqual(bounds.optimize([1,-1],None,3,5,radius=1)[0],2)
        self.assertEqual(bounds.optimize([1,-1],[1,1],90,10,monotone=True)[0],40)
        self.assertIsNone(bounds.breakpoint(lambda x:1))
        self.assertEqual(bounds.breakpoint(lambda x:-x),0)

    def test_information_primal(self):
        rng=random.Random(920)
        for _ in range(90):
            ids=list(range(rng.randint(2,7)))
            c={k:F(rng.randrange(-7,8),5) for k in ids}
            w={k:F(rng.randrange(1,11)) for k in ids}
            choices=info.alternatives(ids,c,w)
            for b in range(len(ids)+1):
                best=[]
                for s in combinations(ids,b):
                    rest=[i for i in ids if i not in s]
                    # For zero reported change and symmetric unit cap the
                    # extremum is exactly the half diameter.
                    v=(bounds.optimize([c[i] for i in rest],[w[i] for i in rest],40,40,radius=1)[0]
                       if rest else 0)
                    best.append((v,s))
                m=min(best)[0]
                self.assertEqual(choices[b],(*min(best),sum(v==m for v,s in best)))

    def test_information_global(self):
        def optimum(rule):
            return list(info.allocate(self.data,rule,'age'))
        a,b=optimum('age'),optimum('equal')
        self.assertEqual(a[1]['one_best'],'GHA')
        self.assertEqual(b[1]['one_best'],'NGA')
        self.assertEqual(a[7]['width_at_2pp'],0)
        self.assertGreater(a[6]['width_at_2pp'],0)
        self.assertEqual(a[7]['largest_age_first_width'],a[0]['width_at_2pp'])
        self.assertEqual(b[27]['width_at_2pp'],0)
        self.assertGreater(b[26]['width_at_2pp'],0)
        self.assertEqual(b[27]['minimizers'],720)

    def test_bellman(self):
        pools=[('a','c','e'),('b','d','f')]
        keys=sorted(sum(pools,()))
        coef={k:F(v) for k,v in zip(keys,[1,-1,3,3,0,-1])}
        w={k:F(v) for k,v in zip(keys,[2,1,1,4,3,2])}
        opt=info.combine(*[info.alternatives(p,coef,w) for p in pools])
        for k in range(7):
            all_s=[(sum(info.radius([i for i in p if i not in S],coef,w) for p in pools),S)
                   for S in combinations(keys,k)]
            self.assertEqual(opt[k][:2],min(all_s))
            self.assertEqual(opt[k][2],sum(m==min(all_s)[0] for m,s in all_s))

    def test_survey(self):
        self.assertEqual(survey.ranks([2,4,2,1]),[2.5,4,2.5,1])
        self.assertIsNone(survey.correlation([1,1],[2,4]))
        self.assertEqual(survey.correlation([2,4,6],[9,6,3]),-1)
        with (HERE/'results/survey.csv').open() as f:
            s=next(csv.DictReader(f))
            self.assertEqual([int(s[v]) for v in ['n','discordant','tie_y','overlap']],[22,81,1,2])
        with (HERE/'results/work.csv').open() as f:
            row=next(csv.DictReader(f))
            self.assertEqual(round(float(row['work_population']),1),15.1)
        with (HERE/'results/survey_checks.csv').open() as f:
            self.assertEqual([r['code'] for r in csv.DictReader(f) if float(r['firms_display_difference'])!=0],['NLD'])

    def test_tables(self):
        with tempfile.TemporaryDirectory() as name:
            folder=Path(name)
            g.run(folder)
            info.run(folder)
            survey.supplement(folder)
            expected=HERE/'results'
            self.assertEqual({p.name for p in expected.iterdir() if p.suffix in ('.csv','.json')},
                             {p.name for p in folder.iterdir()})
            for f in folder.iterdir():
                self.assertEqual((expected/f.name).read_bytes(),f.read_bytes(),f.name)


if __name__ == '__main__':
    unittest.main()
