"""Small exact witnesses and deliberately irregular cases, without simulation."""
from fractions import Fraction as F
from itertools import product,combinations
from random import Random
from pathlib import Path
from unittest import TestCase,main
import csv

from data import inputs,panel,Point,ROOT,lag
from shapes import raw,exact,cap_range,smooth,verify
from seal import possible
from removal import bands,certify,graph,balanced,valid,quality,cap,years
from adaptive import scale


def laws(r):
    """All vertex restrictions with one or two support points."""
    mono=scale_bound=chord=limit=F(0)
    x=[p.ratio for p in r]
    p=[p.rate for p in r]
    for i,vi in enumerate(x):
        for j,vj in enumerate(x):
            u=(p[j]-p[i])/2
            b=(vi*p[j]-vj*p[i])/(vi+vj)
            if vj<=vi: mono=max(mono,u)
            scale_bound=max(scale_bound,u if vj<=vi else b)
            for k,vk in enumerate(x):
                if vj<vi<vk:
                    alpha=(vi-vj)/(vk-vj)
                    chord=max(chord,((1-alpha)*p[j]+alpha*p[k]-p[i])/2)
                limit=max(limit,min(b,(p[k]-p[i])/2))
    return {'mono':mono,'scale':scale_bound,'concave':max(chord,scale_bound),'cap':limit}


def toy(n=32):
    rng=Random(73)
    for _ in range(n):
        yield [Point(str(2020+i//2)+'-0'+str(i%2+1),rng.randrange(1,6),3,
                     rng.randrange(1,6),6) for i in range(8)]


class Tables(TestCase):
    def test_period(self):
        self.assertEqual(lag('2026-01',25),'2023-12')
        self.assertEqual(lag('2025-12',-1),'2026-01')

    def test_gap(self):
        j,f=inputs()
        expected={'main':308,'origin':309,'lag2':306,'hires':308,'conditional':308}
        for method,n in expected.items():
            r,missing=panel(j,f,method)
            self.assertEqual(len(r),n)
            self.assertNotIn('2025-11',{p.t for p in r})
            self.assertEqual(('2025-12' in {p.t for p in r}),method=='origin')

    def test_two_concepts(self):
        j,f=inputs()
        obs=panel(j,f)[0]
        p=obs[0]
        self.assertEqual(p.ratio,F(5088,5602))
        self.assertEqual(p.rate,F(1784,5633))
        self.assertNotEqual(p.stock,p.risk)

    def test_forecasts(self):
        h=[Point('D',1,1,j,10) for j in (1,5,9,7)]
        self.assertEqual(scale(h,[1.]*4,'lad'),(.5,0))
        self.assertEqual(scale(h,[1.]*4,'flow'),(.55,0))
        self.assertEqual(scale(h,[.1]*4,'flow'),(1.,1))

    def test_rounding(self):
        j,f=inputs()
        r=panel(j,f)[0][0]
        xl,xh,yl,yh=r.boxes()
        for z in product([-.5,.5],repeat=7):
            x=(r.offers+z[0])/(r.stock+sum(z[1:4]))
            y=(r.hits+z[4])/(r.risk+sum(z[4:7]))
            self.assertTrue(xl<=x<=xh and yl<=y<=yh)


class Geometry(TestCase):
    def test_vertices(self):
        for r in toy(120):
            v=raw(r,True)
            for k,d in laws(r).items():
                self.assertEqual(exact(r,k,v[k]),d)

    def test_exact_smooth(self):
        for r in toy(14):
            for q in (1,2,4,16,64):
                w=smooth(r,q)
                d=F(int(w.error*1e10),10**10)
                self.assertTrue(possible(r,q,d+F(1,10**8)))
                if d>F(1,10**8): self.assertFalse(possible(r,q,d-F(1,10**8)))

    def test_linear_sample(self):
        r=[Point(str(i),i,10,i,20) for i in range(1,10)]
        d=raw(r,True)
        for k in ('mono','scale','concave','cap'):
            self.assertEqual(exact(r,k,d[k]),0)
        self.assertEqual(cap_range(r,d['cap']),(F(9,10),F(2)))

    def test_flat_sample(self):
        r=[Point(str(i),i,10,3,20) for i in range(1,10)]
        d=raw(r,True)
        self.assertEqual(cap_range(r,d['cap']),(0,F(1,10)))

    def test_feasible_knot(self):
        for r in toy(30):
            fit=raw(r)['cap']
            d=exact(r,'cap',fit)
            lo,hi=cap_range(r,fit)
            for s in (lo,(lo+hi)/2,hi):
                if s==0: continue
                a=max((p.rate-d)/min(F(1),p.ratio/s) for p in r)
                self.assertLessEqual(a,1)
                self.assertTrue(all(abs(a*min(F(1),p.ratio/s)-p.rate)<=d for p in r))


class Selection(TestCase):
    def test_colored(self):
        e=F(1,12)
        tags=(0,1,2,3,0,1,2,3)
        count=(2,2,2,2)
        def measure(keep):
            return quality(tuple(sum(tags[i]==k for i in keep) for k in range(4)),count)
        for r in toy(16):
            for name in ('mono','scale','cap'):
                rec=[]
                for bits in range(256):
                    keep=[i for i in range(8) if (bits>>i)&1]
                    if valid(r,e,keep,name): rec.append(keep)
                if name=='cap':
                    sel=cap(r,e)[0]
                    fair=cap(r,e,tags,count)[0]
                else:
                    rr=bands(r,e,name)
                    edges=graph(rr)
                    sel=certify(edges)[0]
                    fair=balanced(rr,tags,count)[0]
                    yr,accepted=years(r,edges)
                    self.assertTrue(valid(r,e,accepted,name))
                    admissible=[v for v in rec if all((i in v)==((i^1) in v) for i in range(8))]
                    self.assertEqual(len(accepted),max(map(len,admissible)))
                self.assertTrue(valid(r,e,sel,name))
                self.assertTrue(valid(r,e,fair,name))
                self.assertEqual(len(sel),max(map(len,rec)))
                self.assertEqual(measure(fair),max(map(measure,rec)))

    def test_equal_values(self):
        r=[Point(str(i),1,1,i,10) for i in range(1,6)]
        for h in ('mono','scale'):
            kept,c=certify(graph(bands(r,F(1,10),h)))
            self.assertEqual(len(kept),3)
        self.assertEqual(len(cap(r,F(1,10))[0]),3)

    def test_contact_certificate(self):
        for r in toy(15):
            d=raw(r)
            for k in ('mono','scale'):
                e=exact(r,k,d[k])
                self.assertEqual(len(certify(graph(bands(r,e,k)))[0]),len(r))
                if e>0:
                    self.assertLess(len(certify(graph(bands(r,e/2,k)))[0]),len(r))


if __name__=='__main__': main()
