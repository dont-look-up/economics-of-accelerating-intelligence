"""Focused unit, invariance, accounting, support and adverse-corner checks."""
import csv
from decimal import Decimal as D
from fractions import Fraction as Q
from math import fsum
import unittest

from allocation import end
from certify import D as TICKS, S as SCALE, mul
from experiment import SIGMA, capacity
from extract import ROOT, YEARS, units
from ledger import Accounts, Shock, Table, demand, inverse, dot, multiply, read_csv
import mix
from rivals import frontier, nested


def result(name):
    return read_csv(ROOT/"results",name+".csv")


class Arithmetic(unittest.TestCase):
    def test_parser(self):
        self.assertEqual([units(v) for v in ("1e-04","-0.0102","303","0","-.25")],
                         [1,-102,3030000,0,-2500])
        for v in (".02121","4e-05"):
            with self.assertRaises(ValueError):
                units(v)

    def test_inverse(self):
        # Includes a row swap.
        m=[[0.,-1.],[2.,3.]]
        x=multiply(inverse(m),[8.,2.])
        self.assertEqual(x,[13.,-8.])
        with self.assertRaises(ValueError):
            inverse([[1.,1.],[2.,2.]])

    def test_demand(self):
        b=[.5,.5,0.]
        q,p=demand(b,[.25,1.,9.],1.,1.)
        self.assertEqual(q,[2.,.5,0.])
        self.assertAlmostEqual(p,.5)
        self.assertEqual(demand(b,[.5,2.,9.],0.,0.)[0],b)
        for s in (0.,.5,1.,4.,12.):
            for eta in (0.,1.,2.):
                q,p=demand(b,[.91,.91,.91],s,eta)
                self.assertAlmostEqual(p,.91)
                self.assertAlmostEqual(q[0],.5*p**(-eta))
                self.assertEqual(q[2],0.)
        for w,p in (([1.,1.],[1.,1.]),([0.,1.],[1.,0.]),([-.2,1.2],[1.,1.])):
            with self.assertRaises(ValueError):
                demand(w,p,1.,1.)

    def test_outward(self):
        for x in ((-17,-12),(-13,15),(2,19),(SCALE+1,SCALE+3)):
            for y in ((-7,-4),(-2,0),(0,10),(41,100)):
                a,b=mul(x,y)
                for j in x:
                    for k in y:
                        self.assertLessEqual(a*SCALE,j*k)
                        self.assertGreaterEqual(b*SCALE,j*k)
                self.assertLess(min(j*k for j in x for k in y)-a*SCALE,SCALE)
                self.assertLess(b*SCALE-max(j*k for j in x for k in y),SCALE)

    def test_weight_limits(self):
        # At a factor of two the cheap sector may hold at most 40 percent.
        self.assertAlmostEqual(end([2.,7.],[.2,.8],2.),5.)
        self.assertAlmostEqual(end([2.,7.],[.2,.8],1.),6.)
        self.assertAlmostEqual(-end([-2.,-7.],[.2,.8],2.),6.5)
        costs=[1.,3.,7.]
        w=[.1,.7,.2]
        # Drop 20 percent by 6 and a further 10 percent by 2.
        self.assertAlmostEqual(frontier(costs,w,1.4)[0],.3)
        self.assertAlmostEqual(frontier(costs,w,-.3)[0],.05)
        self.assertEqual(frontier(costs,w,4.),(None,None))

    def test_price_matched_column(self):
        # Re-solve both sides of a small system by general elimination.
        # Allow partial pass-through and partial use of the remaining saving.
        A=[[.10,.20,.12],[.17,.19,.08],[.26,.13,.05]]
        h=.09
        b=[.55,0.,.45]
        n=[9.,1.,17.]
        m=[.1,.3,.6]
        def solve(a):
            return inverse([[float(i==j)-u for j,u in enumerate(r)] for i,r in enumerate(a)])
        L=solve(A)
        lm=multiply(L,m)
        v=[1.-sum(col) for col in zip(*A)]
        for tau in (0.,.25,.6,1.):
            p=[1.-tau*h*z for z in L[0]]
            q,_=demand(b,p,3.,1.)
            x=multiply(L,q)
            for gamma in (0.,.15,.67,1.):
                cost=gamma*(1.-tau)*h
                rho=cost/dot(m,p)
                new=[r[:] for r in A]
                for j,w in enumerate(m):
                    new[j][0]+=rho*w
                V=v[:]
                V[0]-=cost+tau*h
                J=solve(new)
                newp=multiply(list(zip(*J)),V)
                newx=multiply(J,q)
                for j in range(3):
                    self.assertAlmostEqual(newp[j],p[j])
                    pred=x[j]+rho*x[0]*lm[j]/(1.-rho*lm[0])
                    self.assertAlmostEqual(newx[j],pred)
                self.assertAlmostEqual(dot(V,newx),1.)
                if tau==0:
                    old=multiply(L,b)
                    gain=dot(n,newx)-dot(n,old)-.2*n[0]*newx[0]
                    pred=h*old[0]*(gamma*dot(n,lm)-n[0]/(.09/.2))/(1.-gamma*h*lm[0])
                    self.assertAlmostEqual(gain,pred)


class Coverage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t=Table(Accounts.load(2022))
        cls.s=Shock(cls.t)

    def test_labels(self):
        for y in YEARS:
            b=Accounts.load(y)
            self.assertEqual(sum(v is None for v in b.pay),3)
            self.assertEqual(sum(v is None for v in b.emp),39)
            self.assertEqual(sum(b.merged().gfcf),sum(b.gfcf))
            self.assertEqual(sum(b.merged().X),sum(b.X))
            c=read_csv(ROOT/"data"/str(y),"concordance.csv")
            self.assertEqual(sum(int(r["compatible"]) for r in c),4)
            self.assertEqual(sum(int(r["tax_compatible"]) for r in c),400)
            for r in c:
                self.assertEqual(int(r["tax_adjusted_gap_usd100"]),
                                 int(r["icio_usd100"])-int(r["tiva_usd100"])+int(r["tax_usd100"]))

    def test_stationary(self):
        t=self.t
        with self.assertRaises(ValueError):
            Shock(t,origins=("ROW",))
        with self.assertRaises(ValueError):
            Shock(t,tau=1.1)
        for a,tau in ((.20,0.),(0.,1.)):
            s=Shock(t,a=a,tau=tau)
            for k in SIGMA:
                r=s.equilibrium(k)
                self.assertAlmostEqual(r.P,1.)
                self.assertLess(max(map(abs,r.dx)),1e-12)
                self.assertAlmostEqual(fsum(r.pay),-a*t.c[t.D]*r.x[t.D])
                self.assertAlmostEqual(fsum(r.emp),-a*t.n[t.D]*r.x[t.D])
                self.assertAlmostEqual(fsum(r.va),0.)

    def test_capacity_and_nesting(self):
        t,s=self.t,self.s
        for k in SIGMA:
            d=s.equilibrium(k)
            i,_,share,weights,p,pf=nested(s,k,k)
            self.assertAlmostEqual(d.P,p)
            self.assertAlmostEqual(d.q[i]*s.p[t.D],share)
            zero=capacity(t,s,k,1.)
            self.assertAlmostEqual(zero[3],0.)
            self.assertAlmostEqual(zero[6],1.)
            for K in (1.1,1.25,10.):
                row=capacity(t,s,k,K)
                self.assertAlmostEqual(row[6],min(K,d.x[t.D]/s.x0[t.D]))
                self.assertAlmostEqual((K-row[6])*row[4],0.)
                self.assertAlmostEqual(row[4]+row[3]*s.h[t.D],s.h[t.D])

    def test_certificates(self):
        keys=set()
        for r in result("certificate"):
            key=(r["year"],r["measure"],r["block"])
            self.assertNotIn(key,keys)
            keys.add(key)
            kind=r["crossing"]
            self.assertTrue(D(r["dF_hi"])<0 or D(r["dF_lo"])>0)
            for endpoint in ("base","F0","F12","dF"):
                self.assertLessEqual(D(r[endpoint+"_lo"]),D(r[endpoint+"_hi"]))
            if kind in ("up","down"):
                self.assertEqual(int(r["sigma_hi_ticks"])-int(r["sigma_lo_ticks"]),1)
                self.assertTrue(0<=int(r["sigma_lo_ticks"])<12*TICKS)
                a,b=("left_F","right_F") if kind=="up" else ("right_F","left_F")
                self.assertLess(D(r[a+"_hi"]),0)
                self.assertGreater(D(r[b+"_lo"]),0)
            else:
                self.assertIn(kind,("positive","negative"))
                self.assertEqual(r["sigma_lo_ticks"],"")
                self.assertEqual(D(r["F0_lo"])>0,kind=="positive")
                self.assertEqual(D(r["F12_lo"])>0,kind=="positive")
        self.assertEqual(len(keys),132)

    def test_pair_paths(self):
        retained={(r["year"],r["bundle"],r["metric"],r["block"]):r for r in result("retained")
                  if r["technology"]=="main"}
        main={(r["year"],r["sigma"]):r for r in result("scenarios") if r["case"]=="main"}
        for v in result("inputs"):
            for measure in ("pay","emp"):
                for place in ("USA","covered"):
                    field=measure+"_"+place
                    if float(v["tau"])==0.:
                        ref=retained[v["year"],v["bundle"],measure,place]
                        self.assertAlmostEqual(float(v["ret_"+field]),float(ref["retain"]),10)
                        self.assertAlmostEqual(float(v["inp_"+field]),float(ref["all"]),10)
                    if float(v["tau"])==1.:
                        old=float(main[v["year"],v["sigma"]][field])
                        self.assertAlmostEqual(float(v["ret_"+field]),old,10)
                        self.assertAlmostEqual(float(v["inp_"+field]),old,10)

    def test_bilateral_claims(self):
        ref={(r["year"],r["sigma"]):r for r in result("scenarios") if r["case"]=="main"}
        for r in result("claims"):
            d=ref[r["year"],r["sigma"]]
            for a,b in (("low","high"),("high","low")):
                lhs=D(r["claim_US_"+a])+D(r["claim_foreign_"+b])
                self.assertLessEqual(abs(lhs-D(d["va_covered"])),D("2e-12"))
            if D(r["mobile"])==0:
                self.assertEqual(r["claim_US_low"],d["va_USA"])

    def test_import_cap_dual(self):
        # A pair of concrete assignments implies two linear inequalities.
        # Eliminating domestic spending gives a lower bound for every mix.
        for r in result("mix"):
            lo,hi,upper,lower,H,F,D0=mix.bounds(int(r["year"]),r["partition"]=="fine")
            x=Q(r["least_foreign_among_extra_inf"])
            def load(items,choose):
                def val(v):
                    return x.numerator*v[0]+(x.denominator-x.numerator)*v[1]
                assignment=[choose(options,key=val) for options in items]
                return [sum(col) for col in zip(*assignment)]
            u,v=load(upper,max)
            c,d=load(lower,min)
            self.assertGreater(c*v-u*d,0)
            self.assertGreater(c-d,0)
            lower_f=max(Q(hi*v-lo*d,c*v-u*d), Q(hi-d,c-d))
            cutoff=1+H*lower_f/F
            self.assertLessEqual(Q(r["best_cap_lower"]),cutoff)
            self.assertGreaterEqual(Q(r["best_cap_upper"]),cutoff)
            self.assertLess(Q(r["example_cap"])-cutoff,Q(1,1000))
            f,g=Q(r["example_F"]),Q(r["example_D"])
            self.assertLessEqual(1+H*max(f/F,g/D0),Q(r["example_cap"]))
            self.assertLessEqual(f+g,1)
            def test(items,choose):
                return sum(choose(f*a+g*b for a,b in opts) for opts in items)
            self.assertLess(test(upper,max),lo)
            self.assertGreater(test(lower,min),hi)

    def test_discovery(self):
        q={r["query"]:int(r["hits_seen"]) for r in read_csv(ROOT,"queries.csv")}
        hits=read_csv(ROOT,"hits.csv")
        self.assertEqual(set(q),{r["query"] for r in hits}|{i for i,j in q.items() if j==0})
        for k,n in q.items():
            self.assertEqual(sum(r["query"]==k for r in hits),n)
        ids={r["document_id"] for r in read_csv(ROOT,"screen.csv")}
        self.assertEqual({r["document_id"] for r in hits},ids)
        for row in read_csv(ROOT,"claims.csv"):
            for file in (row["implementation"]+" "+row["reproduction"]).split():
                self.assertTrue((ROOT/file).is_file(),file)


if __name__=="__main__":
    unittest.main(verbosity=2)
