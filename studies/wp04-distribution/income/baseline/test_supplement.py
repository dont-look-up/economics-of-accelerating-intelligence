"""Archive checks, feasibility, alternative closure and falsification examples."""
import csv
import io
import hashlib
import math
import unittest
from collections import Counter
from contextlib import redirect_stdout
from fractions import Fraction
from statistics import median

from income import BASE, SETTINGS, ALL, market, household, claims, evaluate
from review.check import income as referee
from split import at_order, arrays, exact, support, lower_median
from supplement import BENCH, assignment, decomposition, demands, evidence, files, sensitivity


def rows(name):
    with (BASE/name).open() as f:
        return list(csv.DictReader(f))


class Supplement(unittest.TestCase):
    def test_archive(self):
        for name, body in files().items():
            self.assertEqual(body, (BASE/name).read_text())

    def test_referee(self):
        f = io.StringIO()
        with redirect_stdout(f):
            referee()
        self.assertTrue((BASE/'review/checks.txt').read_text().startswith(f.getvalue()))
        tests = rows('review/unbundled.csv')
        self.assertEqual(len(tests),len(SETTINGS))
        for s,r in zip(SETTINGS,tests):
            t=sensitivity(s)
            self.assertEqual(s,tuple(float(r[k]) for k in ('markup','elasticity','payout','budget')))
            for side in ('min','max'):
                self.assertAlmostEqual(float(r[side+'_unbundled']), t['free_'+side], places=10)
                self.assertAlmostEqual(float(r[side]), t['median_'+side], places=10)

    def test_income_levels(self):
        for s in SETTINGS:
            m,e,l,b=s
            for o in ALL:
                a = assignment(s,o)
                x,y = [household(market(s,t),o,claims(l)) for t in (False,True)]
                self.assertAlmostEqual(a['median0'],median(x),places=12)
                self.assertAlmostEqual(a['median1'],median(y),places=12)
                self.assertEqual(a['losses'],sum(u>v for u,v in zip(x,y)))
                self.assertAlmostEqual(a['individual_pct'],100*(median(v/u for u,v in zip(x,y))-1))
                self.assertAlmostEqual(a['bottom_pct'],100*(min(y)/min(x)-1))

    def test_endpoints(self):
        for m in (1.25,1.5):
            for l in (0,.4,1):
                lo,hi,flo,fhi,wl,wh = exact(m,l)
                self.assertEqual((lo,hi),(flo,fhi))
                self.assertEqual(lo,Fraction(21,40))
                for witness, target in [(wl,lo),(wh,hi)]:
                    i,j,w=witness
                    z=[]
                    for t in arrays(m,l):
                        x = [at_order(t,tuple(int(k)-1 for k in name)) for name in (i,j)]
                        z.append(lower_median(x, (w,1-w)))
                    self.assertEqual(Fraction(z[1],z[0]),target)
                self.assertGreaterEqual(Fraction(evidence(m,l)['free_max']),hi)
        with self.assertRaises(ValueError):
            arrays(1.4,.4)

    def test_strict_quantile(self):
        # A and B can average exactly 2.5 each. B must strictly exceed it.
        self.assertIsNone(support([1,4],[4,1]))
        self.assertIsNotNone(support([1,4],[5,1]))
        self.assertEqual(lower_median(((1,),(2,)),(Fraction(1,2),Fraction(1,2))),1)
        with self.assertRaises(ValueError):
            lower_median(((1,),(2,)),(1,1))

    def test_foreign_demand(self):
        for s in SETTINGS:
            m,e,l,b = s
            p,a0,a1,q0,q1,rho = demands(s)
            self.assertTrue(0<rho<1)
            for price, alpha, q, hours, f in [(1,a0,q0,.8,0), (p,a1,q1,.42,.13)]:
                profits = q*(price-hours-f)
                self.assertAlmostEqual(alpha*q,hours*q+.4*(1+l)*profits)
                exports = price*price**(-e)
                self.assertAlmostEqual(exports+b*alpha*q,price*q)
                self.assertAlmostEqual(exports-(f+(1-b)*alpha)*q-.2*profits,.4*(1-l)*profits)
            z = sensitivity(s)
            self.assertAlmostEqual(z['foreign_real_gdp_pct'],100*(.87*q1/q0-1))
            self.assertAlmostEqual(z['foreign_cash_pct'],100*(q1*a1/(q0*a0*p**b)-1))
            self.assertAlmostEqual(z['foreign_median_min'],100*(q1*.42/(q0*.8*p**b)-1))
        self.assertAlmostEqual(demands((*BENCH[:3],0))[-1],1)

    def test_turning_point(self):
        p,a0,a1,*_ = demands(BENCH)
        d=a1/p
        top = (a0+d-math.sqrt((a0+d)**2-4*a0*d*(1-(a0-d)/-math.log(p))))/(2*a0*d)
        self.assertAlmostEqual(top,.3533215604,places=9)
        wage = lambda b: .525*p**(-1.5-b)*(1-a0*b)/(1-d*b)
        self.assertAlmostEqual(wage(top),.95700981347,places=10)
        self.assertTrue(all(wage(j/1000)<=wage(top) for j in range(1001)))

    def test_grid_counts(self):
        grid = rows('sensitivity.csv')
        for col,expected in [('paired_class',(11,31,12)),('free_class',(11,31,12)),
                             ('foreign_class',(18,27,9)),('foreign_free_class',(15,30,9))]:
            c=Counter(r[col] for r in grid)
            self.assertEqual(tuple(c[k] for k in ('negative','both','positive')),expected)
        self.assertEqual(sum(r['foreign_class']!=r['paired_class'] for r in grid),10)
        self.assertEqual(sum(int(r['free_wider']) for r in grid),18)
        self.assertEqual(sum(r['foreign_class']=='negative' and
                             float(r['foreign_real_gdp_pct'])>0 for r in grid),15)
        z=sensitivity(BENCH)
        self.assertEqual([z[k] for k in ('switch_median','tie0','opposite_sign')],[36,6,60])
        case=assignment((1.50,1.5,1,.15),(3,0,1,2,4))
        self.assertTrue(case['bottom_pct']<0<case['initial_min_pct'])

    def test_decomposition(self):
        for order in ALL:
            data=list(decomposition(BENCH,order))
            s=lambda key: sum(r[key] for r in data)
            self.assertAlmostEqual(s('tax'),s('rebate'))
            self.assertAlmostEqual(s('real'),s('real_rebate'))
            self.assertAlmostEqual(s('pre')+sum(s(k) for k in ('hours','direct','pension','price')),s('real'))
            self.assertAlmostEqual(s('real')/s('pre'),1+evaluate(BENCH)['real_cash_pct']/100)
            self.assertLess(s('gap'),0)
        data=list(decomposition(BENCH,ALL[0]))
        self.assertTrue(all(r['real_rebate']>r['pre'] for r in data))

    def test_manifest(self):
        for r in rows('manifest.csv'):
            self.assertEqual(hashlib.sha256((BASE/r['file']).read_bytes()).hexdigest(),r['sha256'])
        with (BASE/'search.tsv').open() as f:
            queries=list(csv.DictReader(f,delimiter='\t'))
        with (BASE/'hits.tsv').open() as f:
            hits=list(csv.DictReader(f,delimiter='\t'))
        self.assertEqual((len(queries), len(hits)),(24,95))
        self.assertEqual({r['id']:int(r['returned']) for r in queries},Counter(t['id'] for t in hits))

    def test_paper_conclusions(self):
        grid = [evaluate(s) for s in SETTINGS]
        self.assertTrue(all(r['real_gdp_pct']>0 for r in grid))
        self.assertEqual(sum(r['real_cash_pct']>0 for r in grid),17)
        self.assertEqual(sum(r['real_cash_pct']>0 and r['median_sorted']<0 for r in grid),4)
        self.assertEqual(sum(r['real_cash_pct']>0 and r['median_max']<0 for r in grid),0)
        self.assertEqual(sum(r['bottom_min']>0 for r in grid),12)
        self.assertEqual(sum(r['bottom_max']<0 for r in grid),29)
        self.assertEqual(sum(r['losses_max']==0 for r in grid),12)
        self.assertEqual(sum(r['losses_min']>0 for r in grid),42)
        r=assignment(BENCH,(4,0,1,2,3))
        self.assertEqual(r['losses'],4)
        self.assertEqual(round(r['ranked_pct'],2),13.68)
        self.assertEqual(round(r['individual_pct'],2),-1.53)
        self.assertEqual((r['median_slot0'],r['median_slot1']),('3','1'))
        for s,base in zip(SETTINGS,grid):
            witness=assignment(s,(1,2,0,3,4))
            self.assertAlmostEqual(witness['ranked_pct'],base['median_min'],places=10)

    def test_source_transcription(self):
        scf=rows('observed.csv')[:4]
        hfcs=rows('observed.csv')[4:]
        self.assertEqual([tuple(float(t[k]) for k in
                         ('participation_pct','conditional_mean_thousand','conditional_median_thousand'))
                         for t in scf],[(34,81.5,12.6),(78,217.4,53.2),(95,2138.2,608),(58,491.8,52)])
        self.assertEqual([(float(t['participation_pct']),float(t['se_pp'])) for t in hfcs],
                         [(3,.4),(4.2,.4),(8,.5),(13.8,.6),(19.2,1.1),(31.7,1.3),(10.9,.3)])
        self.assertEqual(rows('observed_direct.csv')[0]['participation_pct'],'21.0')
        for data in (scf,hfcs):
            self.assertAlmostEqual(sum(float(t['weight']) for t in data[:-1]),1)


if __name__ == '__main__':
    unittest.main()
