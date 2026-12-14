from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import csv
import unittest

import uncertainty as u


class Diameter(unittest.TestCase):
    def test_small_integral(self):
        # With unit masses the LP matrix is an incidence matrix with
        # box rows. Therefore integer enumeration is exact at these radii.
        for c in [(F(-1),F(2),F(0)),(F(3),F(3),F(1))]:
            v=(F(1),)*3
            feasible=[x for x in product(range(-2,3),repeat=3) if sum(x)==0]
            for e,table in zip((F(0),F(1),F(2)),u.envelope(c,v,v,[F(0),F(1),F(2)])):
                for m,bound in enumerate(table):
                    best=max(sum(z*(xj-yj) for z,xj,yj in zip(c,x,y))
                             for x,y in product(feasible,repeat=2)
                             if all(abs(x[j]-y[j])<=2*e for j in range(3) if m&(1<<j)))
                    self.assertEqual(best,bound)

    def test_weight_switch(self):
        # Two unknown member histories. x2=-x1/2 and y2=-y1.
        # Observe the first exactly. The second can still differ by 1.
        a=(F(1),F(2))
        b=(F(1),F(1))
        c=(F(0),F(1))
        self.assertEqual(u.envelope(c,a,b,[F(0)])[0][1],1)
        self.assertEqual(u.envelope(c,a,a,[F(0)])[0][1],0)
        self.assertEqual(u.envelope(c,b,b,[F(0)])[0][1],0)

    def test_small_primal(self):
        c=(F(-1),F(0),F(2))
        v=(F(5),F(2),F(3))
        w=(F(1),F(1),F(1))
        a=u.envelope(c,w,v)
        self.assertEqual(a,u.envelope(c,v,w))
        for k,e in enumerate(u.ERRORS):
            for m,d in enumerate(a[k]):
                selected=tuple(m&(1<<j) for j in range(3))
                score,price=u.candidate(c,w,v,selected,e)
                h=u.witness(c,w,v,selected,e,price)
                self.assertEqual(d,score)
                self.assertEqual(sum(z*(x-y) for z,(x,y) in zip(c,h)),d)

    def test_certificates(self):
        # Parse serialized output, independently check common answer,
        # level support, rule restrictions, and total objective.
        with (u.HERE/'disclosure/certificates.csv').open() as f:
            cert=defaultdict(list)
            for r in csv.DictReader(f):
                cert[r['target'],r['mode'],r['error']].append(r)
        raw=u.read()
        with (u.HERE/'disclosure/robust.csv').open() as f:
            plans=[r for r in csv.DictReader(f) if r['budget']=='7']
        self.assertEqual(len(plans),24)
        for p in plans:
            lo,hi=[u.weights(raw,g,p['target']) for g in u.bins(u.ranked(raw))]
            total=0
            balance=defaultdict(F)
            ids=set()
            records=cert[p['target'],p['mode'],p['error']]
            self.assertEqual(len(records),36)
            for r in records:
                k=r['code']
                g=r['group']
                x,y=F(r['x_exact']),F(r['y_exact'])
                self.assertTrue(0<=raw[k]['q2_26']+x<=100 and 0<=raw[k]['q2_26']+y<=100)
                self.assertLessEqual(max(abs(x),abs(y)),2)
                if r['selected']=='1':
                    ids.add(k)
                    z=F(r['answer_exact'])
                    self.assertLessEqual(max(abs(x-z),abs(y-z)),F(p['error']))
                rule=r['rule']
                if rule=='free':
                    self.assertEqual(g,'C4')
                else:
                    balance[g,0]+=x*(1 if rule=='equal' else raw[k]['age'])
                    balance[g,1]+=y*(raw[k]['age'] if rule=='age' else 1)
                total+=(hi.get(k,0)-lo.get(k,0))*(x-y)
            self.assertEqual(ids,set(p['best'].split('+')))
            self.assertTrue(all(x==0 for x in balance.values()))
            self.assertLess(abs(total-F(p['diameter'])),F(6,10**11))

    def test_archive(self):
        with TemporaryDirectory() as td:
            u.run(Path(td))
            for p in Path(td).glob('*.csv'):
                self.assertEqual(p.read_bytes(),(u.HERE/'disclosure'/p.name).read_bytes())


if __name__=='__main__':
    unittest.main()
