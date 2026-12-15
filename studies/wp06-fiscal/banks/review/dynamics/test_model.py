"""Synthetic identity tests, one-sided differences, fixed physical time."""
import unittest
from dataclasses import replace
from math import exp, log

from reconstruct import REF, benchmark, coefficients, critical_price, local, perron, profile, simulate


class Model(unittest.TestCase):
    def test_no_pressure_performing(self):
        for s in (1,4,16):
            for n in (1.,.81,.1):
                v=simulate(REF,s,0,0,12,n)
                self.assertEqual(v["status"],"ok")
                for field,target in [("loss",0),("peak",0),("debt",0),("wages",1),
                                     ("principal",0),("coupons",.09*n),("surviving",n),
                                     ("distributions",REF.margin*REF.b*n)]:
                    self.assertAlmostEqual(v[field],target,places=11)

    def test_integrals(self):
        for s in (1,4,16):
            for duration,start in ((12,24),(60,0)):
                z=area=gap=0.
                for j in range(120*s):
                    x,u,z=profile(j,s,start,duration,.5,z)
                    area+=x/(12*s)
                    gap+=u/(12*s)
                self.assertAlmostEqual(area,7.5,places=11)
                self.assertAlmostEqual(gap,(1-z)/.5,places=11)

    def test_local(self):
        for p in (benchmark(),benchmark(1.35),benchmark(smooth=True),benchmark(margin=.006)):
            for s in (1,4):
                n,g=.9,.001
                old=[0.]*s
                snapshots=[]
                v=simulate(p,s,0,0,9,n,g,snapshots)
                self.assertEqual(v["status"],"ok")
                for t in range(s*9):
                    n,g,w=local(p,s,n,g,old[t%s])
                    old[t%s]=w
                    if (t+1)%s==0:
                        self.assertAlmostEqual(snapshots[t//s]["gap"],g,places=11)
                        self.assertAlmostEqual(snapshots[t//s]["surviving"],n,places=11)
                        self.assertAlmostEqual(1-snapshots[t//s]["wage"],w,places=11)

    def test_derivatives(self):
        for s in (1,2,4,16):
            for n in (1.,.8):
                p=benchmark()
                a,b,h=coefficients(p,s,n)
                dx=1e-7
                self.assertAlmostEqual(local(p,s,n,dx,0.)[1]/dx,a,places=6)
                w=p.alpha/(1-p.alpha)*p.b*p.rho*n*dx
                self.assertAlmostEqual(local(p,s,n,0.,w)[1]/dx,b,places=6)

    def test_neutral_root(self):
        for s in (1,4,16):
            for n in (1.,.9):
                p=benchmark()
                critical=critical_price(p,s,n)
                a,b,h=coefficients(benchmark(critical),s,n)
                self.assertGreater(h,0.)
                self.assertAlmostEqual(a+b,1.,places=13)
                self.assertAlmostEqual(perron(a,b,s),1.,places=13)

    def test_no_settlement_on_gated_positive_equity(self):
        p=replace(REF,P=10.,gated=True,M=1.2)
        r=simulate(p,4,0,0,6)
        self.assertEqual(r["surviving"],1.)

    def test_sale_surface(self):
        p=replace(REF,M=1.10,vw=0,vq=0)
        r=simulate(p,1,0,0,1)
        q=1-exp(-p.mu*(p.M+p.coupon*p.b-1)/12)
        self.assertAlmostEqual(r["surviving"],1-q,places=12)
        self.assertAlmostEqual(r["worker_deposits"],q*(p.eta*p.P-p.b),places=12)
        self.assertAlmostEqual(r["sale_value"],p.eta*p.P*q,places=12)

    def test_failure_and_private_rescue(self):
        p=replace(benchmark(),M=10.,mu=30.)
        failed=simulate(p,1,0,0,1)
        self.assertIn("equity",failed["status"])
        self.assertEqual(failed["completed"],0.)
        self.assertEqual(failed["attempted"],1.)
        # Moderate withdrawal avoids numerical exhaustion in rescued path.
        p=replace(p,mu=2,recap=True)
        rescued=simulate(p,1,0,0,1)
        self.assertEqual(rescued["status"],"ok")
        self.assertGreater(rescued["subscriptions"],0.)
        self.assertAlmostEqual(rescued["shortfall"],0.)

    def test_external(self):
        for f in (0.,.3,1.):
            for fraction in (0.,1.):
                p=replace(REF,foreign=f,local_foreign=fraction,investment=.08)
                r=simulate(p,2,6,0,9)
                self.assertEqual(r["status"],"ok")
                self.assertLess(r["max_identity"],1e-10)


def run():
    tests=unittest.defaultTestLoader.loadTestsFromTestCase(Model)
    if not unittest.TextTestRunner(verbosity=0).run(tests).wasSuccessful():
        raise SystemExit(1)
