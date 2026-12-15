"""Pre-run checks independent of any reported outcome in a fitted schedule."""
from __future__ import annotations

from math import exp,log
from random import Random
import unittest

from field import B,H,D,CASES,ZERO,rates,rk,values,observe,tail_bound
from limits import exact,fixed,full


class Algebra(unittest.TestCase):
    def test_stationary(self):
        for p in CASES.values():
            self.assertEqual(rates(p,ZERO,0.),(0.,)*17)
            self.assertEqual(rk(p,ZERO,0.,1/16),(ZERO,(0.,)*12))
            self.assertEqual(tail_bound(p,ZERO),0.)

    def test_direct_ledger(self):
        rng=Random(4380)
        for p in CASES.values():
            for _ in range(50):
                f=rng.uniform(0,.030)
                a=rng.uniform(0,.030)
                vec=(rng.uniform(-.01,.04),f,a,.070-f-a,rng.uniform(-.02,.074))
                c=rng.choice([0.,1/9])
                u,_,_,y,q=vec
                s=B+u+p.w*(f+p.k*a)
                target=B+p.beta*(s-B)+p.rho*(f+a)**2/(B+f+a)+p.eta*c/H
                v=B+q if p.tau else target
                matches=2*H*s*v/(s+v)
                m=matches/s
                entered=p.r*c*y
                result=rates(p,vec,c)
                du,df,da,dy,dq=result[:5]
                self.assertAlmostEqual(du,H*B-m*(B+u),14)
                self.assertAlmostEqual(df,D*c+entered-(p.w*m+p.z)*f,14)
                self.assertAlmostEqual(da,p.z*f-p.k*p.w*m*a,14)
                self.assertAlmostEqual(dy,m*p.w*(f+p.k*a)-entered,14)
                self.assertAlmostEqual(target-v,p.tau*dq,14)
                self.assertAlmostEqual(df+da+dy,D*c,14)
                self.assertAlmostEqual(du+df+da,H*B+D*c+entered-matches,14)

    def test_ordinary_identity(self):
        rng=Random(567)
        for p in CASES.values():
            for _ in range(20):
                x=(rng.uniform(-.01,.05),rng.random()*.04,rng.random()*.02,.01,
                   rng.uniform(-.02,.05))
                c=.05
                v=rates(p,x,c)
                b=B+x[0]
                vacancy=observe(p,x,c)["V"]
                self.assertAlmostEqual(x[0],v[11]+B*p.tau*v[4]/(2*vacancy)
                                   -b*v[0]/(H*B)-v[12],13)

    def test_exact_step(self):
        # Synthetic pulse in an algebraic market.
        x=ZERO
        for j in range(32):
            x,_=rk(CASES["exact"],x,.1,1/32)
        self.assertAlmostEqual(x[1],D*.1*(1-exp(-H))/H,13)
        self.assertAlmostEqual(x[1]+x[3],.1*D,14)

    def test_tail_fixed(self):
        x=(.005,.003,0.,.092,0.)
        g=sum(x[:3])
        self.assertAlmostEqual(tail_bound(CASES["fixed"],x),(2*g+g*g/(2*B))/H,14)

    def test_ordinary_peak_late(self):
        T=12
        v=fixed(T,T)
        w=min(1.,v["total"]/(2*v["exposed"]))
        peak=T+(v["total"]*(1-w)-2*B*log(w))/(H*B)
        self.assertGreater(peak,T)
        f=fixed(T,peak)["ordinary"]
        self.assertGreater(f,v["ordinary"])
        self.assertGreater(f,fixed(T,peak+.1)["ordinary"])
        self.assertGreater(f,fixed(T,peak-.1)["ordinary"])

    def test_closed_solutions(self):
        for T in (7,20,50):
            for t in (2,T+1,T+3):
                for func,market in [(exact,"exact"),(fixed,"fixed")]:
                    prior,now,nxt=(func(T,t+d) for d in (-1e-4,0.,1e-4))
                    v=(now["ordinary"],now["exposed"],0.,0.,0.)
                    ds=values(rates(CASES[market],v,1/T if t<T else 0.))
                    for name,x in zip(("ordinary","exposed","total"),ds):
                        self.assertAlmostEqual(x,(nxt[name]-prior[name])/.0002,9)
            self.assertGreater(full(T)["total"],2*D/H)


def run():
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(Algebra)
    checks=unittest.TextTestRunner().run(suite)
    if not checks.wasSuccessful():
        raise RuntimeError("Dynamic checks failed")


if __name__=="__main__":
    run()
