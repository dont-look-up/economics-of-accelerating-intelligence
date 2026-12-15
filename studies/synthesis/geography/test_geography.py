"""Finite examples, metadata tests and adverse cases for SYN-G."""
import itertools
import unittest
from fractions import Fraction as F
from collections import Counter

from common import INPUT, RESULTS, require, read, dec, code
from cohorts import Frame, PRIMARY
from margins import Row, totals, quantities, check_geography, model_rows, policy, crossing, P
from incidence import minimum, restoration, sign
from simplex import Tableau
from polytope import verify_linear
from descriptive import attributes, region
from overlap import base
from certify import document, unpack
from short_proof import proofs


def subsets(s):
    parts = sorted(s)
    for n in range(len(parts)+1):
        for t in itertools.combinations(parts,n):
            yield set(t)


class SmallProperties(unittest.TestCase):
    def test_residual_and_locked_endpoints(self):
        # Two named, one unresolved capacity that can be on either side.
        # Enumerate feasible integer allocations directly, with and without locks.
        cases = 0
        for a, b, hidden in itertools.product(range(1,4), range(1,4), range(3)):
            E = a+b+hidden
            for I in range(E+1):
                r = Row('toy',E,I,{'A':F(a),'B':F(b)},frozenset({'U','V'}),F(hidden))
                s = {'A','U'}
                for locks in [({},{}),({'B':1},{'A':1}),({'A':1},{'B':1})]:
                    fcap, icap = locks
                    outcomes = set()
                    for z in range(hidden+1):
                        size = dict(A=a,B=b,U=z,V=hidden-z)
                        for counts in itertools.product(*(range(n+1) for n in size.values())):
                            i = dict(zip(size,counts))
                            if sum(counts)!=I or any(i[k] < v for k,v in icap.items()):
                                continue
                            if any(size[k]-i[k] < v for k,v in fcap.items()):
                                continue
                            covered_I = i['A'] + i['U']
                            outcomes.add((a+z-covered_I, covered_I))
                    self.assertEqual(bool(outcomes), not any(r.violations(locks)))
                    if outcomes:
                        lo,hi = r.endpoints(s,locks)
                        self.assertIn(lo,outcomes)
                        self.assertIn(hi,outcomes)
                        shares = {F(f, f+j) for f,j in outcomes}
                        self.assertEqual(policy(*lo)[0],min(shares))
                        self.assertEqual(policy(*hi)[0],max(shares))
                        for lam in (F(1,2),F(2)):
                            y = lambda f,j: (f+lam*(E-I-f))/(f+j+lam*(E-f-j))
                            values=[y(*o) for o in outcomes]
                            self.assertEqual(sorted((y(*lo),y(*hi))),[min(values),max(values)])
                        cases+=1
        self.assertGreater(cases,300)

    def test_tolerance_solver(self):
        from margin_solver import initial, minimize
        # z <= 1 + d, z >= 2. The unique minimum is one.
        rules = [({0:1,1:-1},1),({0:-1},-2)]
        solution, fail = minimize(initial(1,rules),1,rules)
        self.assertIsNone(fail)
        self.assertEqual(solution.primal(),[2,1])
        rules2 = [({0:1},1),({0:-1},-2)]
        _, fail = minimize(initial(1,rules2),1,rules2)
        self.assertTrue(fail)

    def test_budget_and_risk(self):
        self.assertEqual(policy(5,7)[2],0)
        self.assertEqual(policy(5,3)[1],0)
        self.assertEqual(policy(0,0),(None,None,None))
        for x in range(1,30):
            for theta in (F(5,8),F(5,12)):
                k = crossing(x,30-x,theta)
                self.assertEqual(policy(x,30-x,k)[0],theta)
                self.assertLess(policy(x,30-x,k/2)[0],theta)

    def test_shortest_and_required(self):
        for v in itertools.product((-3,-1,0,2),repeat=4):
            by = dict(enumerate(v))
            start = sum(v)
            if not start:
                continue
            valid = [t for t in subsets(by) if sign(start-sum(by[k] for k in t))==-sign(start)]
            actual = minimum(start,by,-sign(start),set(by),True)
            self.assertEqual(min(map(len,valid),default=None),
                             None if actual is None else len(actual))
            selected={0}
            if sign(v[0])!=-sign(start):
                continue
            rem = set(by)-selected
            hits = [t for t in subsets(rem) if sign(v[0]+sum(by[k] for k in t))==sign(start)]
            needed, enough, robust=restoration(selected,by,start)
            self.assertEqual(set(needed), set.intersection(*hits))
            self.assertEqual(set(enough),{k for k in rem if {k} in hits})
            self.assertEqual(set(robust),{k for k in rem if all(a in hits for a in subsets(rem) if k in a)})

    def test_solver_and_counterfeit(self):
        rules = [({0:1,1:2},5),({0:2,1:1},5),({1:-1},-1)]
        t=Tableau(2,rules)
        self.assertIsNone(t.feasible())
        score={0:1,1:1}
        value=t.maximize(score)
        self.assertEqual(value,F(10,3))
        verify_linear(rules,2,t.primal(),t.dual(),(score,-value))
        with self.assertRaises(ValueError):
            verify_linear(rules,2,t.primal(),{},(score,-value))
        contradiction=[({0:-1},-2),({0:1},1)]
        t=Tableau(1,contradiction)
        witness=t.feasible()
        verify_linear(contradiction,1,None,witness)
        with self.assertRaises(ValueError):
            verify_linear(contradiction,1,None,{})
        with self.assertRaises(ValueError):
            verify_linear(rules,2,[3,3])

    def test_no_false_residual(self):
        with self.assertRaises(ValueError):
            Row.build('bad',10,3,{'A'},{'A':7})
        with self.assertRaises(ValueError):
            Row.build('bad',10,3,{'A','B'},{'A':12})
        r = Row.build('ok',10,3,{'A','B'},{'A':7})
        self.assertEqual(r.available({'A'}),(7,7))
        self.assertEqual(r.available({'B'}),(3,3))


class Bookkeeping(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c=Frame()

    def test_universe(self):
        c=self.c
        self.assertEqual(len(c.codes),225)
        self.assertEqual(len(c.main),47)
        self.assertFalse(c.codes & {'WLD','ROW','CHA','KOS'})
        self.assertTrue({'CHI','XKX','TWN','ESH','HKG','MAC','CHN'} <= c.codes)
        self.assertEqual(c.main, set.intersection(*(c.gate[k] for k in PRIMARY)))
        self.assertEqual(len(c.samples),32)
        self.assertEqual(c.alternatives['strict'],c.alternatives['Urecent'])
        self.assertIn('IND',c.main)
        self.assertEqual(c.nat['U']['IND'][1],0)
        self.assertEqual(code('KOS'),'XKX')
        self.assertEqual(code('CHA'),'CHI')

    def test_observation_keys(self):
        data=read(INPUT/'origins.csv')
        keys={(r['year'],r['sigma'],r['code']) for r in data}
        self.assertEqual(len(keys),len(data))
        self.assertEqual(len(keys),972)
        for by in self.c.io.values():
            self.assertEqual(sum(v['emp'] is not None for v in by.values()),68)
            self.assertEqual(sum(v['pay'] is not None for v in by.values()),80)
        self.assertTrue(all(r['first'] for r in read(INPUT/'history.csv')))
        model=read(INPUT/'model.csv')
        self.assertEqual(sum(bool(v['I']) for v in model),87)
        self.assertEqual(len(check_geography(self.c)[1]),87)

    def test_unknown_is_not_zero(self):
        c=self.c
        meta,s,_,un=attributes(c)
        self.assertEqual(len(s),len(c.codes))
        self.assertNotIn('GGY',s)
        self.assertIn('GGY',{r['code'] for r in un})
        self.assertEqual(s['CHN']['informal'],'?')
        self.assertEqual(s['IND']['benefits'],'below_ten')
        self.assertEqual(region(c,'DEU'),'DEU')
        self.assertEqual(region(c,'JPN'),'JPN')
        self.assertTrue(all(k in s for k in c.main))

    def test_tolerance_witnesses(self):
        # Decode archived variables directly in persons, separately from the LP matrix.
        c=self.c
        codes=sorted(c.detail)
        core=set(base(c,'partition'))
        memberships={r['area']:r['members'].split() for r in read(RESULTS/'hypotheses.csv')
                     if r['hypothesis']=='qualified'}
        self.assertEqual(len(memberships),84)
        valid=document('slack')
        self.assertEqual(len(valid),8)
        for name,w in valid.items():
            group,mask,gap=name.split('_')
            p=list(map(F,w['v']))
            d=p[-1]
            e={k:((F(c.model[k]['E'])-F(1,2)) if k in c.model else F(0))+p[j]/2
               for j,k in enumerate(codes)}
            i={k:p[j+len(codes)]/2 for j,k in enumerate(codes)}
            self.assertTrue(all(0<=i[k]<=e[k] for k in codes))
            self.assertTrue(all(abs(e[k]-int(c.model[k]['E']))<=F(1,2) for k in codes if k in c.model))
            worst=F()
            for g,members in memberships.items():
                ge,gi=map(int,[c.model[g]['E'],c.model[g]['I']])
                self.assertLessEqual(abs(sum(e[k] for k in members)-ge),F(1,2))
                mismatch=abs(sum(i[k] for k in members)-gi)-F(1,2)
                if group=='all' or g not in core:
                    worst=max(worst,mismatch/ge)
                else:
                    self.assertLessEqual(mismatch,0)
            self.assertEqual(d,worst)
            selected=c.main if mask=='AXTU' else c.alternatives['strict']
            x=1-sum(i[k] for k in selected)/sum(e[k] for k in selected)
            actual=min(F(4,5)*x,F(8,21))-F(1,3)
            self.assertEqual(actual, F(int(gap),100)*(1 if mask=='AXTU' else -1))

    def test_controls(self):
        c=self.c
        split=model_rows(c)
        all_E=sum(r.E for r in split)
        self.assertEqual(quantities(split,c.codes),(all_E,all_E))
        total=totals(split,c.codes)[0]
        for s in c.samples.values():
            a,b=totals(split,s)
            x,y=totals(split,c.codes-s)
            self.assertEqual(tuple(i+j for i,j in zip(a,y)),total)
            self.assertEqual(tuple(i+j for i,j in zip(b,x)),total)

    def test_nesting(self):
        c=self.c
        a,b=base(c,'partition'),base(c,'qualified')
        self.assertLess(a.keys(),b.keys())
        self.assertTrue(all(a[k]==b[k] for k in a))
        self.assertEqual(len(b),84)
        core=document('qualified')['cases']['0']
        for method in ('partition','regional','clubs','geographic','arithmetic'):
            extra=document(method)['cases']['0']
            for name in ('AXTU','outside','minusIND'):
                for q,sgn in [('_lo',1),('_hi',-1)]:
                    x,y=F(core[name+q]['x']),F(extra[name+q]['x'])
                    self.assertGreaterEqual(sgn*(y-x if method in ('geographic','arithmetic') else x-y),0)
        self.assertEqual(document('latest')['minimum'], document('strict')['minimum'])
        self.assertTrue(proofs(c))


if __name__ == '__main__':
    unittest.main()
