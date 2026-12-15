"""F2-P tests. All tables are checked in place before optional regeneration."""
from itertools import permutations
from fractions import Fraction as Q
import csv
import math
import unittest

import fiscal_pace as f
import diagnostics as d
import pair_bounds as p


def read(name):
    with (p.ROOT / name).open() as file:
        return list(csv.DictReader(file))


class AssignmentTests(unittest.TestCase):
    def test_exhaustive(self):
        for n in range(1, 7):
            for costs in ([[((i+1)*(j+4)+i**3-2*j) % 9-5 for j in range(n)]
                            for i in range(n)], [r[:n] for r in p.rank_cost()[:n]]):
                objective = lambda perm: sum(costs[i][j] for i, j in enumerate(perm))
                best = max(map(objective, permutations(range(n))))
                perm, a, b = p.assignment(costs)
                self.assertEqual(objective(perm), best)
                self.assertEqual(sum(a)+sum(b), best)

    def test_archived_dual_direct_rational(self):
        rows = read('pair_certificate.csv')
        self.assertEqual(len(rows),20)
        self.assertEqual(sorted(int(r['paired_j']) for r in rows),list(range(20)))
        total = Q(0)
        # Independent of the primal/dual optimizer and its scaled cost function.
        for i,r in enumerate(rows):
            self.assertEqual(int(r['i']), i)
            self.assertEqual(int(r['scale']),20**19)
            for j,s in enumerate(rows):
                cost = Q(17,20)**abs(i//5-j//5)-Q(17,20)**abs(i-j)
                upper = Q(int(r['row_dual'])+int(s['col_dual']),20**19)
                self.assertGreaterEqual(upper,cost)
                self.assertGreaterEqual(cost,0)
                if j == int(r['paired_j']):
                    self.assertEqual(upper,cost)
                    self.assertEqual(cost,Q(int(r['selected']),20**19))
                    total += cost
        self.assertAlmostEqual(float(total/20),.5477705092508042,places=14)

    def test_reject_bad_inputs(self):
        with self.assertRaises(ValueError):
            p.assignment([[1,2]])
        with self.assertRaises(ArithmeticError):
            p.verify_assignment([[3]], [0], [1], [1])
        law = [(i,i) for i in range(4)]
        for prob,datepairs in [(.31,law),(.1,law[1:]),(-.01,law)]:
            with self.assertRaises(ValueError):
                p.calendar(4,.3,prob,.054,datepairs)

    def test_pair_replay(self):
        old = read('pair_bounds.csv')
        new = list(p.records())
        self.assertEqual(len(new),108)
        self.assertEqual(len(new),len(old))
        for a,b in zip(new,old):
            for key,val in a.items():
                if isinstance(val, str):
                    self.assertEqual(val,b[key])
                else:
                    self.assertAlmostEqual(val,float(b[key]),delta=1e-12)
            scale = .8*.45*a['claim_ratio']*a['p']/(.035*(1-.85**2))
            if a['timing'] == 'free_low':
                self.assertAlmostEqual(a['gap'], scale*(.85**10-1))
            elif a['timing'] == 'free_high':
                self.assertAlmostEqual(a['gap'], scale*(1-.85**2))
            else:
                self.assertLessEqual(a['gap'],0.)
                self.assertGreaterEqual(a['gap'],-scale*.547770509250805)
            if not a['p']:
                self.assertEqual(a['gap'],0.)

    def test_household_unit(self):
        individual, pool = [], []
        for n in (4,20):
            r = p.calendar(n,.3,.09,.054,[(i,i) for i in range(n)],individual=True)
            self.assertAlmostEqual(r['calls'],.03888,places=12)
            self.assertAlmostEqual(r['area'],(.06*2+.03888)/.035)
            individual.append(r['area'])
            c = f.Case(.3,.054,'guarantee',0.,0,0.)
            pool.append(f.run(c,n)['area'])
        self.assertAlmostEqual(individual[0]-individual[1],0)
        self.assertAlmostEqual(pool[0]-pool[1],-4.0597933588,places=9)


class CalendarTests(unittest.TestCase):
    def test_timing_signs(self):
        for mass, prompt, late in [(.1,.0283004800,.0349742506),(.3,.1748956544,.1609883830)]:
            for label,target in [('both',prompt),('late',late)]:
                c = f.Case(mass,.054,label,0.,0,0.)
                self.assertAlmostEqual(f.run(c,4)['calls'],target,places=9)
        c = f.Case(.1,.054,'private',0.,0,0.)
        self.assertAlmostEqual(f.run(c,4)['area'],8/7)
        fast, slow = [sum(x[0] for x in d.path(c,n,0)[:4]) for n in (4,20)]
        self.assertAlmostEqual(fast,5*slow)

    def test_severe_window(self):
        tab, plot = d.contrasts()
        for name,rows in [('window.csv',tab),('trajectory.csv',plot),('summary.csv',d.summary())]:
            old = read(name)
            self.assertEqual(len(old),len(rows))
            for a,b in zip(old,rows):
                for k in b:
                    self.assertAlmostEqual(float(a[k]),b[k],delta=1e-12)
        self.assertEqual([round(r['area'],7) for r in tab if r['horizon']==20],
                         [1.3897636,-1.2318872,-2.8631496])
        self.assertEqual(next(r['N'] for r in plot if r['area']<0),34)
        self.assertEqual([round(r['area'],7) for r in tab if r['horizon']==4000],
                         [-6.8197159]*3)
        self.assertAlmostEqual(tab[3]['direct'],.026759674628,places=11)
        self.assertAlmostEqual(tab[3]['boundary'],.010763943298,places=11)
        self.assertAlmostEqual(tab[6]['direct'],-.184132330399,places=11)
        self.assertEqual([d.summary()[0][k] for k in ('positive','zero','negative','positive20')],
                         [156,64,20,240])

    def test_cash_identity_late(self):
        # Include only cash paid to date. The lagged last entitlement remains outside.
        c = f.Case(.1,.054,'late',.5,1,.004)
        xs = d.path(c,4,0)
        for n in (1,2,8,20,200):
            x,u,t,h,j = [math.fsum(v) for v in zip(*xs[:n])][:5]
            self.assertAlmostEqual(t,.55*.45*(u-xs[n-1][1]))
            self.assertAlmostEqual(.027*x, .06*u+t+h+j-xs[n-1][6]+.04*xs[n-1][0])

    def test_feedback_criterion(self):
        # All three rows have sum one at d = 1/2. The row sums of M^2
        # independently locate the spectral radius relative to one.
        b = af = cb = v = Q(1,4)
        eb, g, mb, r = Q(1,2), Q(1,8), Q(1,8), Q(3,4)
        db = (1-eb)*(1-r)-v*mb
        self.assertGreater(db,0)
        for d0 in [Q(3,8), Q(1,2), Q(5,8)]:
            mat = [[d0,b,af],[cb,eb,v],[g,mb,r]]
            gamma = d0+(b*((1-r)*cb+v*g)+af*(mb*cb+(1-eb)*g))/db
            self.assertEqual(gamma, d0+Q(1,2))
            sums = [sum(row) for row in mat]
            for row in mat:
                twice = sum(x*y for x,y in zip(row,sums))
                self.assertEqual((twice>1,twice<1),(gamma>1,gamma<1))

    def test_source_arithmetic(self):
        now = d.source_checks()
        self.assertEqual(read('source_checks.csv'),[{k:str(v) for k,v in r.items()} for r in now])
        vals = {r['quantity']:r['value'] for r in now}
        self.assertEqual(vals['both_unemployed_upper_2025'],365)
        self.assertAlmostEqual(float(vals['rounded_upper_share_2025']),100*367/1781.5)
        self.assertEqual(vals['population_mismatch_2025'],7661)
        self.assertEqual({float(vals['claim_scale_'+cc]) for cc in ('de','au')},
                         {c.claim_ratio for c in f.cases()})
        self.assertTrue({r['source'] for r in read('inputs.csv')} <=
                        {r['id'] for r in read('evidence.csv')})


if __name__ == '__main__':
    unittest.main()
