from income import BASE, SETTINGS, ALL, evaluate, market, household, claims, reach, observed
from validation import report
import csv
import unittest


class Study(unittest.TestCase):
    def test_accounting(self):
        for s in SETTINGS:
            for t in (False,True):
                m=market(s,t)
                self.assertAlmostEqual(m['gdp'],m['p']*m['q']-(.13 if t else 0)*m['q'])
                self.assertAlmostEqual(m['gni'],m['cash']+m['saving'])
                self.assertAlmostEqual(m['exports']-m['imports'],m['saving']+m['foreign'])
                self.assertGreater(m['exports'],0)
                for order in ALL:
                    self.assertAlmostEqual(sum(household(m,order,claims(s[2])))*m['index'],m['cash'])

    def test_matching(self):
        for s in SETTINGS:
            r=evaluate(s)
            for name in ('low','high'):
                a=[int(j)-1 for j in r['witness_'+name]]
                x,y=[sorted(household(market(s,t),a,claims(s[2]))) for t in (False,True)]
                self.assertAlmostEqual((y[2]-x[2])*100/x[2],r['median_min' if name=='low' else 'median_max'])

    def test_reach(self):
        for n in range(1,12):
            for m in range(1,12):
                feasible=[n-i for i in range(12) if i<=min(n,m) and n+m-i<=11]
                for x,y in zip(reach(n/11,m/11),(min(feasible),max(feasible))):
                    self.assertAlmostEqual(11*x,y)
        with self.assertRaises(ValueError):
            reach(-.1,.9)

    def test_empirical(self):
        c,overall,_=observed()
        self.assertLess(abs(sum(c)/overall-1),.01)
        self.assertEqual(report(),(BASE/'derived.txt').read_text())

    def test_threshold(self):
        for payout,expected in [(.98388,-1),(.98389,1)]:
            self.assertGreater(expected*evaluate((1.25,1.5,payout,.15))['median_sorted'],0)

    def test_replay(self):
        with (BASE/'synthetic_income.csv').open() as fp:
            archive=list(csv.DictReader(fp))
        self.assertEqual(len(archive),54)
        for s,row in zip(SETTINGS,archive):
            for k,v in evaluate(s).items():
                if isinstance(v,str):
                    self.assertEqual(v,row[k])
                else:
                    self.assertAlmostEqual(v,float(row[k]),places=9)
