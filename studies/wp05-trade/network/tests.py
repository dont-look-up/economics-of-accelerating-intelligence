"""Independent checks for the sharpness and closure claims. Run with python3 tests.py."""
from network import *
from itertools import combinations
from unittest import TestCase,main
a,b=map(source,read("margins.csv")[:2])
def extreme_points(cap):
    C=[b[k]*cap/b['BPO'] for k in buyers]
    for i,j in combinations(range(3),2):
        for x,y in product((0,C[i]),(0,C[j])):
            k=3-i-j
            if 0<=1-x-y<=C[k]:
                v=[0]*3
                v[i],v[j],v[k]=x,y,1-x-y
                yield tuple(v)

class Checks(TestCase):
    def test_hist(self):
        for d in (a,b):
            self.assertEqual(sum(d[k] for k in buyers),d['total'])
        self.assertEqual(b['combined']-(b['total']-b['mode1'])-a['combined'],8300)
        self.assertEqual(b['combined']-(b['total']-b['offsite'])-a['combined'],10751)
        self.assertEqual(b['BPO']-a['BPO'],22968)
        self.assertEqual(b['imputed_bpo']-a['imputed_bpo'],10691)

    def test_intersections(self):
        # Exhaustive 3-way contingency via subsets on five unit atoms.
        vals={}
        for i,j,k in product(range(32),repeat=3):
            key=tuple(bin(z).count('1') for z in (i,j,k))
            vals.setdefault(key,[]).append(bin(i&j&k).count('1'))
        for key,x in vals.items():
            self.assertEqual(interval(5,*key),(min(x),max(x)))

    def test_transport(self):
        for pct in range(26,101):
            cap=F(pct,100)
            pts=list(extreme_points(cap))
            self.assertTrue(pts)
            for q in quantity.values():
                def obj(x):return sum(u*v for u,v in zip(q,x))
                vals=list(map(obj,pts))
                self.assertEqual(min(vals),obj(allocation(b,q,cap,False)))
                self.assertEqual(max(vals),obj(allocation(b,q,cap,True)))
        for q in quantity.values():
            with self.assertRaises(ValueError):allocation(b,q,F(1,4),False)
            self.assertEqual(allocation(b,q,b['BPO']/b['total'],True),tuple(b[i]/b['total'] for i in buyers))

    def test_ledger(self):
        for s,q,f,m,o,t in product(extreme_points(F(2,5)),quantity.values(),(8,20),(3,6,9),(5,10),(0,5,10)):
            initial=ledger(s,q,f,F(m,10),F(o,10),F(t,10),True)
            d=ledger(s,q,f,F(m,10),F(o,10),F(t,10))
            for z in (initial,d):
                self.assertEqual(z['india_resident']+z['net_US']+z['net_UK']+z['net_rest'],0)
                self.assertEqual(z['india_wages']+z['india_firm_profit']+z['fee_flow']+z['legacy'],z['gross_sales'])
            self.assertEqual(initial['india_resident'],60+3*o)
            self.assertEqual(initial['gross_sales'],100)
            self.assertEqual(d['india_resident'],d['order_factor']*(42+F(o,10)*(43-f)+F(m*t,100)*f))
            self.assertLess(d['india_wages'],60)

    def test_zero_change(self):
        for s in extreme_points(F(1)):
            for o in (F(0),F(1,2),F(1)):
                a0=ledger(s,(100,)*3,0,F(0),o,0,True)
                self.assertEqual(a0['india_resident'],60+30*o)
                self.assertEqual(a0['net_rest']+a0['net_UK']+a0['net_US'],-60-30*o)

    def test_transition(self):
        # Where even full upstream ownership just offsets high fees.
        cap=(F(90,77)-F(65,100))*b['BPO']/(F(45,100)*b['UK']+F(65,100)*b['rest'])
        q=quantity['dominance']
        for e in (-1,0,1):
            s=allocation(b,q,cap+F(e,10000),True)
            delta=ledger(s,q,20,F(3,5),1,1)['india_resident']-90
            self.assertEqual((delta>0)-(delta<0),e)
        print('Dominance critical cap',float(cap))
        print('Growth share due to change in reported-final gap',float(F(10691,22968)))

if __name__=='__main__':main()
