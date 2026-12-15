"""Regression tests and separately constructed numerical challenges."""
import csv
from collections import defaultdict
from dataclasses import replace
from decimal import Decimal,localcontext
from fractions import Fraction as Q
from itertools import product,combinations
from math import exp,fsum,sqrt
from random import Random
import unittest

import certificate,critical,crossover,currency,external,groups,history,intervals,lending,macro,placement
from core import ROOT,check,same,mean,dot,least_squares
from ledger import BASE,FRAGILE,run_path,ramp
from experiment import pair,frame
from stability import local_case,dominant

RESULTS={}


def choose(table,**keys):
    return [r for r in RESULTS[table] if all(r.get(k)==v for k,v in keys.items())]


def one(table,**keys):
    x,=choose(table,**keys)
    return x


class Algebra(unittest.TestCase):

    def test_random_exact_minimax(self):
        gen=Random(372601)
        for i in range(160):
            rng=lambda:Q(gen.randint(-16,16),gen.randint(1,12))
            lines=[(str(j),rng(),rng()) for j in range(gen.randint(1,9))]
            truth=intervals.fit(lines)
            vertices=[Q(0),Q(1)]
            for (_,a,b),(_,c,d) in combinations(lines+[("",Q(0),Q(0))],2):
                if b!=d and 0<(a-c)/(d-b)<1:
                    vertices.append((a-c)/(d-b))
            best=min(max([Q(0)]+[a+b*t for _,a,b in lines]) for t in vertices)
            self.assertEqual(best,truth["minimum"])

    def test_rank_deficiency(self):
        self.assertRaises(ArithmeticError,least_squares,[(1.,2.),(1.,2.)],[1.,2.])

    def test_time_and_lag(self):
        self.assertEqual(frame(12,"center")[:3],((12,24),(60,0),120))
        for s in (1,4):
            agg=0.
            z=0.
            for j in range(60*s):
                x,y,z=ramp(j,12,24,s,.5,z)
                agg+=y/(12*s)
                if j<24*s:
                    self.assertEqual((x,y),(0.,0.))
            same(z,(1-exp(-.5))*exp(-1)/.5)
            same(.5*agg,1-z)

    def test_stationary_families(self):
        for f,n,s in product((0.,.3,1.),(1.,.52),(1,4)):
            h=replace(BASE,foreign=f)
            z=run_path(h,0,0,24,s,initial_n=n)[0]
            self.assertEqual(z["status"],"ok")
            same(z["end_n"],n)
            same(z["end_K"],h.k*n*h.b)
            same(z["distributions"],2*h.m*n*h.b)
            same(z["loss"],0)
            same(z["end_foreign"],f*(h.G+h.b*n+(1-n)*h.P0))

    def test_scheduled_principal(self):
        # Conditional on this step's sale decision, repay principal from pay.
        b=Q(3,2); d=Q(1,48); alpha=Q(5,8); k=Q(1,10)
        for sold,g,w in product((Q(0),Q(1,30)), (Q(0),Q(1,250)),
                                (Q(1,1000),Q(1,250),Q(1,200))):
            L=b*(1-sold)
            def flows(amount):
                X=(Q(69,100)-Q(9,100)-amount/d)/(1-alpha)
                return X-Q(69,100),d*(1-alpha)*X
            C0,Y0=flows(0)
            C1,Y1=flows(L*w)
            self.assertEqual(C1>0, w<d*(1-alpha)*C0/L)
            if w==Q(1,200):
                self.assertLess(C1,0)  # Cannot fund this repayment from spending.
                continue
            self.assertGreater(C1,0)
            self.assertEqual(C0-C1,L*w/d/(1-alpha))
            self.assertEqual(Y1-Y0,-L*w)
            B=g*(1-sold)
            K=k*L-b*B
            post=min(K,k*L*(1-w))
            observed=k-post/(L*(1-w))
            self.assertEqual(observed,max(0,(B/(1-sold)-k*w)/(1-w)))
            self.assertEqual((L-K)+(Y1-Y0)+(K-post),L*(1-w)-post)
            if observed>0:
                self.assertEqual((observed-g)/w,-K/(L*(1-w)))

    def test_full_replacement(self):
        b,G=Q(3,2),Q(3,2)
        d,i,k,r0,rho,chi=Q(1,48),Q(1,40),Q(1,10),Q(3,50),Q(1,2),Q(5,3)
        ell=Q(1,10)
        z=d*4*b*rho
        cc=1+d*(i-rho)+(ell-k+d*r0)*z*(1+chi)
        self.assertEqual(cc,Q("0.9903125"))
        self.assertLess(cc,1)
        self.assertGreater(cc+k*z*(1+chi),1)
        for sale,g in product((Q(0),Q(1,25)), (Q(0),Q("0.006"))):
            r=r0+rho*g
            K=b*(k-g)
            D=b+G-K
            bnet=b*(1-sale)
            fee=r0-i*(1-k)
            profit=d*(r*bnet+i*G-i*D-fee*b)
            before=K+profit-ell*sale*b
            B=(k*bnet-before)/b
            reentered=(k*b-before)/b
            self.assertEqual(reentered,B+k*sale)
            self.assertEqual(reentered,(1+(i-rho)*d)*g+(ell+d*r)*sale)
            # Sale payment plus full-price resale. Use deposits before payout.
            owner=D-profit-(1-ell)*sale*b+sale*b
            self.assertEqual(owner,G+b-before)

    def test_transfer_delay(self):
        x=run_path(FRAGILE,12,0,12,4,keep=True)[1]
        same(x[0]["T"],0.)
        same(x[1]["T"],FRAGILE.transfer*(1-x[0]["W"]))

    def test_housing_payment_identity(self):
        h=replace(FRAGILE,rho=0.,beta=0.)
        w=replace(h,mu=0.)
        a=pair(h,4)[0]["fast"][0]
        b=pair(w,4)[0]["fast"][0]
        self.assertGreater(a["writeoff"],0.)
        same(a["loss"],b["loss"])
        same(a["service"],10*h.r0*h.b)

    def test_applied_debt_cap(self):
        row=one("fiscal_room",case="fragile",cap=.05,t=.25,style="fast")
        same(row["end_J"],.05)
        self.assertGreater(row["cap_date"],0.)

    def test_compression_signs(self):
        r=one("censor",metric="end_n")
        self.assertLess(r["mean_high"],0)
        self.assertEqual((r["n"],r["observed"]),(512,483))
        self.assertEqual(len(RESULTS["stops"]),29)
        for r in RESULTS["stops"]:
            self.assertIn("capital",(r["fast"],r["slow"]))

    def test_funding_base(self):
        for case in ("reference","fragile"):
            a=one("funding_diff",case=case,policy="fixed",rho=.50,deposit=1.,tau=0.)
            b=one("frequency",case=case,s=4)
            for k in ("loss","writeoff","peak_gap","end_n"):
                same(a[k],b[k])

    def test_group_swap(self):
        for width in (12,60):
            a=groups.group_path(FRAGILE,width,.025,-.2,"targeted")
            b=groups.group_path(FRAGILE,width,-.025,.2,"targeted")
            same(a["loss1"],b["loss2"])
            same(a["T2"],b["T1"])
            same(a["writeoff"],b["writeoff"])
            same(a["end_K"],b["end_K"])

    def test_lending_limit(self):
        a=lending.loan_path(FRAGILE,12,1.,0.,.025,4)[0]
        b=lending.loan_path(FRAGILE,12,1.,.10,.025,4)[0]
        same(a["issued"],FRAGILE.invest*.775*7.5)
        same(b["issued"],0.)
        same(a["issued"],b["refused"])

    def test_currency_mark(self):
        shock=currency.loan(1.5,.5,.5,.4,.5)
        same(shock["ratio"],.1/1.2)
        same(shock["mark_worker"],-.3)
        self.assertEqual(currency.loan(1.5,0.,.5,.2,.5)["status"],"mark")

    def test_root(self):
        for h in (1,4,16):
            for c in (.1,.2,.25):
                r=dominant(.8,c,h)
                same(r,.8+c/r**h)
                self.assertEqual(r>1,c>.2)

    def test_critical_tail(self):
        rows=RESULTS["critical"]
        self.assertTrue(all(r["reached"] for r in rows))
        for s in (1,4,16):
            errors=[1-r["ratio_lower"] for r in rows if r["s"]==s]
            self.assertTrue(all(a>b>0 for a,b in zip(errors,errors[1:])))

    def test_integer_enclosure(self):
        with localcontext() as c:
            c.prec=92
            for step in range(42):
                val=Q(step,41)
                x=certificate.q(val)
                # The certificate only uses x up to the maximum of one.
                e=certificate.exponential(x)
                truth=(Decimal(step)/41).exp()*certificate.S
                self.assertTrue(e[0]<=truth<=e[1])

    def test_indefinite_survival(self):
        for row in RESULTS["proof"]:
            y=one("long",P=float(row["P"]),s=row["s"])
            if row["outcome"]=="capital":
                self.assertEqual(y["status"],"capital")
                same(Q(row["at_month"]),y["months"])
            else:
                self.assertEqual(row["outcome"],"survives")
                self.assertLess(float(row["R_upper"]),1.)
                self.assertLess(float(row["peak_upper"]),.1)
                self.assertGreater(float(row["forever_floor"]),1e-12)
                self.assertGreater(y["end_share"],float(row["forever_floor"]))


class SourceChecks(unittest.TestCase):

    def test_published_margins(self):
        self.assertTrue(all(v["fits"] for v in RESULTS["reconciliation"]))
        self.assertTrue(all(v["overlap"] for v in RESULTS["capital_sum"]))
        self.assertEqual([r["blocked_loan"] for r in RESULTS["stress_summary"]],[12,10,11])
        for r in RESULTS["depletion"]:
            same(r["denominator"]+r["ratio_drop"],r["depletion"])

    def test_support(self):
        for k in (0,1):
            for j in (0,1):
                x=macro.signals(k,j)
                self.assertEqual(len(x),139 if k else 138)
                if not k:
                    self.assertNotIn(2026*4+j,x)
        self.assertEqual(history.label(history.SPLIT),"2020Q1")

    def test_same_forecast(self):
        # Missing October 2025 changes the scoring mask, never this fixed fit.
        for adj in ("NSA","SA"):
            for a in RESULTS["macro_"+adj.lower()]:
                if a["partial"]==1 and a["delay"]==0 and a["scheme"]=="fixed":
                    o=one("predictions",adjustment=adj,omit=0,asset=a["asset"],quarter=a["quarter"])
                    same(a["credit"],o["dynamic"])

    def test_uk_sharp(self):
        for r in RESULTS["uk_collateral"]:
            T=r["min_fixed"]
            v=.72+.1/(r["R"]-1)
            same(T*external.severity(v,.72),r["L1"])
            same(T*external.severity(v,.62),r["L2"])
            self.assertGreater(T,r["grow_v1_end"])
        for j in range(1,401):
            v=j/200
            self.assertLessEqual(external.severity(v,.62),
                       1-.62/.72+(.62/.72)*external.severity(v,.72)+1.e-12)

    def test_brazil_envelopes(self):
        for r in RESULTS["br_ltv"]:
            a,m,V=r["eta"]*(1-r["shock"]),r["mean"],r["V"]
            g=lambda t:external.severity(t,a)
            for i,j in product(range(10),range(1,11)):
                x,y=i*m/10,m+(V-m)*j/10
                w=(y-m)/(y-x)
                debt=w*g(x)+(1-w)*g(y)
                value=(w*max(x-a,0)+(1-w)*max(y-a,0))/m
                self.assertTrue(r["debt_min"]-1.e-10<=debt<=r["debt_max"]+1.e-10)
                self.assertTrue(r["value_min"]-1.e-10<=value<=r["value_max"]+1.e-10)

    def test_annuity(self):
        for r in RESULTS["fr_payment"]:
            i=r["annual_nom"]/12
            same(1.,r["factor"]*fsum((1+i)**(-k) for k in range(1,301)))
            f=r["factor"]
            numeric=mean(max(.12,min(.4,12*f*(3.5+3*(k+.5)/10000))) for k in range(10000))
            same(numeric,r["mean"],1e-8)

    def test_joint_mass(self):
        for j in (40,41):
            grid=[(53-u)/(196-u-v) for u in range(j+1) for v in range(138-j)]
            corners=choose("kr_turnover",start=j/10)
            same(min(grid),min(r["share"] for r in corners))
            same(max(grid),max(r["share"] for r in corners))
            mobile=[(53-u)/(196-t) for u in range(j+1) for t in range(u,138)]
            same(min(mobile),corners[0]["mobile_least"])
            same(max(mobile),corners[0]["mobile_most"])

    def test_calendar_account(self):
        a=crossover.fiscal("advance",0.,4,4)
        same(a[0]["cash"],.8*.054*.45)
        same(a[0]["new"],.5+.06*.075+a[0]["cash"])
        same(a[4]["redeem"],a[0]["new"])
        z=one("buyers",case="fragile",n=4,m=4,f=.70,policy="half")
        self.assertEqual(z["possible"],0)

    def test_upper_envelopes(self):
        trial=Random(601178)
        for _ in range(150):
            groups=[[(trial.random(),trial.random()) for _ in range(14)] for _ in range(2)]
            first,second=groups
            seg=placement.pieces(first,second)
            same(seg[0]["lower"],0.)
            same(seg[-1]["upper"],1.)
            for p in seg:
                r=.75*p["lower"]+.25*p["upper"]
                same(placement.gap(first,second,r),p["intercept"]+p["slope"]*r)
        ex=placement.pieces([(1.,1.),(.5,0.)],[(.9,.5)])
        same(ex[0]["upper"],.2)
        same(ex[-1]["lower"],.8)
        self.assertEqual([v["sign"] for v in ex],[1,-1,-1,1])


def independent_aggregate(out):
    """Raw-file date masks and a separate QR projection for the macro comparison."""
    with (ROOT/"data"/"ffiec.csv").open(encoding="utf8") as f:
        credit=[r for r in csv.DictReader(f) if r["adjustment"]=="NSA" and r["res_chg"]]
    with (ROOT/"data"/"macro.csv").open(encoding="utf8") as f:
        rows=list(csv.DictReader(f))
    covars={}
    for t in range(8,len(rows)):
        prev=rows[t-1]
        old=rows[t-5]
        if not all(v for r in [prev,old] for v in r.values()):
            continue
        change=fsum(float(prev[k])-float(old[k]) for k in prev if "month" in k)/3
        ratio=100*(float(rows[t-2]["us_at_index"])/float(rows[t-6]["us_at_index"])-1)
        covars[rows[t]["quarter"]]=(change,ratio)
    def qr_predict(X,y,test):
        # Project onto mutually orthogonal columns, extend each column to one new row.
        vectors=[]
        fit=0.
        for col in zip(*(X+[test])):
            x=list(col)
            for z in vectors:
                multiple=dot(x[:-1],z[:-1])
                x=[a-multiple*b for a,b in zip(x,z)]
            norm=sqrt(dot(x[:-1],x[:-1]))
            z=[v/norm for v in x]
            fit+=z[-1]*dot(y,z[:-1])
            vectors.append(z)
        return fit
    scores=[]
    targets=0
    for asset in ("res","card","other"):
        training=[]
        y=[]
        for lag,now in zip(credit,credit[1:]):
            q=now["quarter"]
            if q not in covars:
                continue
            du,dh=covars[q]
            base=[1.,float(lag[asset+"_chg"]),float(lag[asset+"_del"])]
            full=base+[float(q.endswith(k)) for k in ("2","3","4")]+[du,dh]
            actual=float(now[asset+"_chg"])
            if int(q[:4])>=2007:
                r=one("macro_nsa",partial=0,delay=0,scheme="expanding",quarter=q,asset=asset)
                old=qr_predict([x[:6] for x in training],y,full[:6])
                plus=qr_predict(training,y,full)
                same(old,r["credit"])
                same(plus,r["both"])
                scores.append(abs(plus-actual)-abs(old-actual))
                targets+=1
            training.append(full)
            y.append(actual)
    r=one("macro_deletion",adjustment="NSA",asset="all",delay=0,partial=0,
           scheme="expanding",rule="both")
    same(mean(scores),r["change"])
    check(targets==234)
    return targets


def test(out):
    global RESULTS
    RESULTS=out
    suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromTestCase(c)
                             for c in (Algebra,SourceChecks))
    result=unittest.TextTestRunner(verbosity=1).run(suite)
    check(result.wasSuccessful(),"chapter regression test failed")
    number=independent_aggregate(out)
    print("Secondary QR check passed for",number,"paired macro predictions",flush=True)

