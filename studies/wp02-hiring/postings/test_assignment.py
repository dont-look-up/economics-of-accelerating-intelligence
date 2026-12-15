"""Numerical and analytical tests of the two additional timing designs."""
import tempfile, unittest
from fractions import Fraction as Q
from itertools import product
from math import exp,log
from pathlib import Path
import distributed as p
import cohorts as c
from analyze import records,HERE

class Mixtures(unittest.TestCase):
    def test_tangent_and_interior_solution(self):
        # At both pure lags the ratio is 4. The compound objective peaks
        # at an interior mixture. All denominators equal one.
        u=(1,4)+(1,)*10
        v=(4,1)+(1,)*10
        cell=((u,v),)
        self.assertEqual(p.value(u),p.value(v))
        x,sol,y,n=p.optimize(cell)
        self.assertEqual(x,Q(25,4))
        self.assertEqual(x,y)
        self.assertGreater(n,1)
        self.assertEqual(p.optimize(cell,True)[0],Q(1,4))
        simple=((p.mul(v,23),p.mul(u,23)),)
        self.assertEqual(p.optimize(simple)[0],x)
        self.assertEqual(p.optimize(((u,u),))[0],Q(4))
        self.assertEqual(p.optimize(((v,),))[2],Q(4))

    def test_every_grid_point(self):
        raw=p.read_signal()
        tab=list(records(HERE/'results/lags.csv'))
        self.assertEqual(len(tab),192)
        for row in tab:
            z=p.inputs(raw,row['market'],row['window'],3)
            v=p.add(z[int(row['soft_lag'])][0],z[int(row['install_lag'])][1])
            self.assertAlmostEqual(log(p.value(v))/3,float(row['dlog']),places=9)

    def test_certificates(self):
        raw=p.read_signal()
        rows=list(records(HERE/'delays/certificates.csv'))
        self.assertEqual(len(rows),264)
        for row in rows:
            z=p.inputs(raw,row['market'],row['window'],int(row['max_lag']))
            weights=[list(map(Q,row[n].split())) for n in ['soft','install']]
            self.assertTrue(all(len(z)==len(a) and min(a)>=0 and sum(a)==1 for a in weights))
            tv=sum(abs(a-b) for a,b in zip(*weights))/2
            self.assertLessEqual(tv,Q(row['cap']))
            seq=[sum(t*v[s][j] for s,w in enumerate(weights) for t,v in zip(w,z))
                 for j in range(12)]
            lo=p.value(seq)
            self.assertEqual(lo,Q(row['attained']))
            hi=Q(row['enclosure'])
            if row['direction']=='min': lo,hi=hi,lo
            self.assertTrue(lo<=hi<=lo*(1+p.TARGET))
        for row in records(HERE/'delays/bisection.csv'):
            u,v=Q(row['attained']),Q(row['outer'])
            if int(row['yes']): self.assertGreaterEqual(u,1)
            else: self.assertLess(v,1)

    def test_overlap_and_scales(self):
        data=p.read_signal()
        z=p.inputs(data,'US','main',3)
        for rho in (Q(0),Q(1,3),Q(1)):
            x=p.optimize(p.space(z,rho))
            huge=[(p.mul(a,17),p.mul(b,7)) for a,b in z]
            self.assertEqual(p.optimize(p.space(huge,rho))[0],x[0])
        for k in data:
            data[k]=1
        self.assertEqual(p.sides(data,'main',3,Q(3,4))[:2],(1,1))
        with self.assertRaises(ValueError):
            p.space(z,Q(5,4))


class Conservation(unittest.TestCase):
    def test_exhaustive(self):
        # Delay=2, two windows with overlapping admissions. Exhaustive
        # routing includes a cohort with no forced destination in either.
        data=[1,3,2,5,1,4,2]
        for w in (1,2,3):
            b=range(2,2+w)
            e=range(2+w,2+2*w)
            a=data+[5] if w==3 else data
            l=2
            model=c.Flow.build(a,b,e,l)
            flexible=set()
            for route in product(range(l+1),repeat=len(a)):
                def total(r):
                    return sum(z for i,(z,h) in enumerate(zip(a,route)) if i+h in r)
                flexible.add((total(b),total(e)))
            self.assertIn(model.minimize,flexible)
            self.assertIn(model.maximize,flexible)
            for q in (Q(0),Q(2,5),Q(1)):
                for maximize in (False,True):
                    x,y,_=model.ratio(q,maximize)
                    for (m,n),(j,k) in product(model.fixed,flexible):
                        r=x*((1-q)*m+q*j)-y*((1-q)*n+q*k)
                        self.assertGreaterEqual(r if maximize else -r,0)
        with self.assertRaises(ValueError):
            c.Flow.build([1,2,0,4],range(2,3),range(3,4),1)

    def test_boundaries(self):
        data=[1]*11
        for L in (0,1,2,3):
            f=c.Flow.build(data,range(3,6),range(7,10),L)
            self.assertEqual(f.fixed[0],(3,3))
            self.assertEqual(f.minimize,(3+L,3-L))
            self.assertEqual(f.maximize,(3-L,3+L))
            self.assertEqual(c.hit({'A':(f,f)},['A']),(0,0))
        self.assertEqual(c.percent((1,0)),'+inf')
        self.assertEqual(c.percent((0,1)),-100)
        with self.assertRaises(ValueError):
            f.ratio(Q(-1),True)

    def test_regenerate_both(self):
        with tempfile.TemporaryDirectory() as t:
            for folder,fn in (('delays',p.run),('cohorts',c.run)):
                fn(Path(t)/folder)
                def contents(d):
                    return {x.name:x.read_bytes() for x in d.glob('*.csv')}
                self.assertEqual(contents(Path(t)/folder),contents(HERE/folder))

if __name__=='__main__':
    unittest.main()
