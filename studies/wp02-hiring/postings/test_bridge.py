"""New designs P4 and the additional continuous-q sensitivity."""
from itertools import product
from fractions import Fraction as Q
from math import prod
from pathlib import Path
import tempfile, unittest
from analyze import HERE, records
import bridge as b


class Shared(unittest.TestCase):
    def test_edge_and_independent_support(self):
        for z in [((1,5,3),(5,1,2),(1,1,1),(1,1,1)),
                  ((13,18,17),(10,31,9),(7,2,8),(5,22,26)),
                  ((12,7),(5,9),(3,4),(4,3))]:
            n = len(z[0])
            cell = tuple(v+b.basis(j,n) for j,v in enumerate(zip(*z)))
            x,y,pi = b.edge_optimum(z)
            a,c,_,_,_ = b.solve(cell,2)
            self.assertTrue(x<=c and a<=y and x<=y<=(1+b.RTOL)*x)
            self.assertEqual(sum(pi),1)
            vals = [sum(u*p for u,p in zip(v,pi)) for v in z]
            self.assertEqual(vals[0]*vals[1]/Q(vals[2]*vals[3]),x)
        x,y,p = b.edge_optimum(((1,5,3),(5,1,2),(1,1,1),(1,1,1)))
        self.assertTrue(x<=9<=y<=x*(1+b.RTOL))
        self.assertEqual(sum(w>0 for w in p),2)

    def test_exhaustive_admissions(self):
        # Enumerate actual common shifts for all 6 origin months, plus
        # both fixed-lag vertices, independently of the cutoff argument.
        v = [(1,7),(11,4),(4,9),(5,3),(2,10),(4,2)]
        start,end = range(1,3),range(4,6)
        def sums(lags,s):
            return [sum(x[j] for i,x in enumerate(v) if i+lag in w)
                    for w in (start,end) for j,lag in enumerate(lags)] if s else [
                    sum(x[j] for i,x in enumerate(v) if i+lags[i] in w)
                    for w in (start,end) for j in (0,1)]
        best_any,upper,_ = b.any_fraction(v,end,start,1)
        self.assertTrue(best_any<=upper<=best_any*(1+b.RTOL))
        for q in (Q(0),Q(1,3),Q(1)):
            top,policy,tied,cap,pol = b.tied_untied(v,end,start,1,q)
            high = same = Q(0)
            for lags in product(range(2),repeat=2):
                fixed = sums(lags,True)
                for route in product(range(2),repeat=6):
                    flex = sums(route,False)
                    a,c,u,w = [(1-q)*m+q*n for m,n in zip(fixed,flex)]
                    if a*w:
                        high = max(high,c*u/(a*w))
                        if lags[0]==lags[1]:
                            same = max(same,c*u/(a*w))
            self.assertEqual(top,high)
            self.assertGreaterEqual(upper,top)
            self.assertGreaterEqual(cap,same)
            if q==1:
                self.assertEqual(tied,top)
        with self.assertRaises(ValueError):
            b.tied_untied(v,end,start,2,Q(1))

    def test_caps_and_reconstruction(self):
        bounds = list(records(HERE/'bridge/any_share.csv'))
        self.assertEqual(len(bounds),132)
        for r in bounds:
            low,high = (Q(r[k]) for k in ('lower','upper'))
            self.assertTrue(0<low<=high<=low*(1+b.RTOL))
            target = (r['weight'],r['window'],r['max_lag'],r['market'])
            for v in self.cache[r['weight']]:
                if (v['weight'],v['window'],v['max_lag'],v['country'])==target and v['direction']=='max':
                    self.assertLessEqual(Q(v['free_product']),high)
        ref = list(records(HERE/'cohorts/assignment.csv'))
        match = lambda r: tuple(r[t] for t in ['weight','window','max_lag','q'])
        for r in records(HERE/'bridge/common.csv'):
            t, = [s for s in ref if match(r)==match(s)]
            if float(r['q'])==0:
                for new,old in [('free_min','minimum'),('free_max','maximum')]:
                    self.assertEqual(r[new],t[old])
            self.assertTrue(float(t['minimum'])<=float(r['free_min'])<=
                            float(r['tied_min'])<=float(r['tied_max'])<=
                            float(r['free_max'])<=float(t['maximum']))

    @classmethod
    def setUpClass(cls):
        cls.cache = {k:list(records(HERE/'bridge'/(k+'_choices.csv'))) for k in b.WEIGHTS}


class Quarter(unittest.TestCase):
    def test_capacity(self):
        self.assertEqual(b.fill([1,2,10],[(5,{0,1}),(2,{0,1,2})]),(5,5,10))
        self.assertEqual(b.fill([1,1,1],[(3,{2}),(1,{0,1})]),(Q(3,2),Q(3,2),4))
        self.assertEqual(b.fill([5,1,3],[(3,{1,2}),(1,{0,1})]),(5,4,4))
        x = [1]*12
        # 3 gain months plus 3 earlier ones all can enter, all can
        # avoid the other quarter, with equalized gain levels feasible.
        low,high,*_ = b.monthly(x,range(9,12),range(3,6),Q(1,2))
        self.assertEqual((low,high),(27,27))

    def test_same_outcome_at_zero(self):
        prior = list(records(HERE/'delays/continuous.csv'))
        for row in records(HERE/'bridge/monthly.csv'):
            if not float(row['q']):
                old, = [r for r in prior if r['max_lag']=='3' and float(r['tv'])==1
                        and r['window']==row['window'] and not float(r['log_error'])]
                for k in ['low','high']:
                    self.assertAlmostEqual(float(row[k]),float(old[k+'_witness_pct']),places=6)
        zero, = [r for r in records(HERE/'bridge/zero.csv') if r['window']=='main']
        self.assertTrue(0<float(zero['hi'])-float(zero['lo'])<1e-5)

    def test_fresh_results(self):
        with tempfile.TemporaryDirectory() as tmp:
            b.run(Path(tmp))
            tables = lambda d: {p.name:p.read_bytes() for p in d.glob('*.csv')}
            self.assertEqual(tables(Path(tmp)),tables(HERE/'bridge'))


if __name__=='__main__':
    unittest.main()
