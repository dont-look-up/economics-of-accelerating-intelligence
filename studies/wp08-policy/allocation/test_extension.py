"""Identity, stress and witness checks for the allocation paper."""
import csv
from dataclasses import replace
from fractions import Fraction as R
from itertools import product
from pathlib import Path
from random import Random
import unittest

from algebra import (BASE,FAIL,ZERO,ONE,YEAR,K,Q,CARE,CASH,Values,Profile,
                     loss,reduced,unique_rows)
from allocation import (X,Y,FLOOR,OPEN,BREAK,cap_mix,game,uniform,finite,
                        shape,two_states,bound)
from incidence import pass_through,reach,maximin_row,local_slice
from information import verify,CUT,VALUE,EPS_STAR,cost
from source_audit import read,reconstruct,contrasts

HERE=Path(__file__).resolve().parent


def book(z,u,v=Values(),smooth=False,tau=ZERO):
    """Rebuild monthly funds and each type's shortfall without polynomials."""
    n=int(12*z.m)
    assert n==12*z.m
    reserve=spent=ZERO
    booked=z.r*u*CARE
    waived=booked*z.v*z.h
    used=booked*z.v-waived
    total_gap=1+tau*z.r/Q
    both=waived*z.rho
    families=[(both,True,True),(waived-both,True,False),
              (z.s*Q-both,False,True),(Q*(1-z.s)-waived+both,False,False)]
    assert sum(x[0] for x in families)==Q
    payment_total=income=ZERO
    for t in range(1,13):
        gross=z.r*(1-u)*12/n if t>12-n else ZERO
        paid=CASH*gross/(Q*z.s+(1-Q)*z.f)
        reserve+=z.r-u*z.r-gross
        check=(1-u)*z.r*(t if t<=12-n else R((12-n)*(12-t),n))
        assert reserve==check>=0
        spent+=z.r*u/10+booked+gross*(1-CASH)+(Q*z.s+(1-Q)*z.f)*paid
        payment_total+=paid
        if not smooth:
            for mass,fee,approved in families:
                assert mass>=0
                income+=mass*min(total_gap,fee+approved*paid)*(1 if approved else v.rejected)
    assert reserve==0 and spent==12*z.r
    if smooth:
        for mass,fee,approved in families:
            income+=mass*min(12*total_gap,fee*12+approved*payment_total)*(1 if approved else v.rejected)
    return income+12*(used*v.access*(1-v.lost*z.delta)-tau*z.r)


class Arithmetic(unittest.TestCase):
    def test_two_ledgers(self):
        for z in BASE+FAIL:
            for weights in (Values(),Values(ZERO,R(2)),Values(lost=R(2))):
                for smooth in (True,False):
                    p=loss(z,weights,smooth)
                    for u in {ZERO,ONE,K,R(1,2),p.k}:
                        self.assertEqual(p.gain(u),book(z,u,weights,smooth))
        for z in BASE:
            for t in (ZERO,R(1,4),R(1,2),ONE):
                p=pass_through(z,t)
                for u in {*p.points,K,R(1,2)}:
                    self.assertEqual(p.gain(u),book(z,u,tau=t))
                if t==ONE:
                    self.assertLess(p.best,0)

    def test_formula_and_archive(self):
        self.assertEqual(len(read('synthetic_states.csv')),512)
        for r in read('synthetic_states.csv'):
            z=BASE[int(r['id'])]
            val=Values(R(r['weight']))
            sm=bool(int(r['smoothing']))
            p=loss(z,val,sm)
            m=ONE if sm else z.m
            cutoff=(z.A*min(m,z.flow)-z.old)/(z.new*(1-z.delta))
            self.assertEqual(loss(z,Values(cutoff),sm).gain(0),
                             loss(z,Values(cutoff),sm).gain(1))
            for key,check in [('threshold',cutoff),('cash',p.gain(0)),
                              ('care',p.gain(1)),('best',p.best)]:
                self.assertLess(abs(R(r[key])-check),R(1,10**9))
            self.assertLess(p(R(r['share'])),R(1,10**9))
        self.assertEqual(len(read('synthetic_frontier.csv')),24)
        for r in read('synthetic_frontier.csv'):
            group=r['scenario']
            cases=tuple(z for z in BASE if group=='full' or
                        (group=='fast' and z.m==1) or (group=='spare' and not z.delta))
            rows=reduced(cases,Values(R(r['weight'])),bool(int(r['smoothing'])))
            u,lb,ub=uniform(rows)
            self.assertLess(ub-lb,R(1,10**14))
            self.assertLess(abs(ub-R(r['regret'])),R(1,10**9))
            self.assertLess(abs(ub-bound(rows,R(r['u']))),R(1,10**9))
        for r in read('synthetic_district.csv'):
            rows=reduced(BASE,Values(R(r['weight'])),bool(int(r['smooth'])))
            self.assertLess(abs(game(rows)[0]-R(r['worst'])),R(1,10**9))

    def test_roster(self):
        with self.assertRaises(AssertionError):
            replace(BASE[60],rho=R(1,2))
        d,lo,hi=reach(BASE[41],K)
        self.assertEqual(d,hi)
        self.assertEqual(lo,d-K*BASE[41].new)
        for u in [ZERO,R(1,4),R(999,1000),ONE]:
            for z in BASE+FAIL:
                d,lo,hi=reach(z,u)
                self.assertTrue(0<d<=Q and 0<=lo<=hi<=d)
                for reject_new in (d-lo,d-hi):
                    if u==ONE:
                        continue
                    j_approved=z.new*u-reject_new
                    self.assertTrue(0<=j_approved<=z.A-z.rho*z.old)
                    self.assertTrue(0<=reject_new<=Q-z.A-(1-z.rho)*z.old)
        self.assertEqual(max(reach(z,K)[0] for z in BASE),R('.05'))
        self.assertEqual(max(reach(z,ONE)[0] for z in BASE),R('.23903125'))
        self.assertEqual(min(Q-z.A-(1-z.rho)*z.old for z in BASE),R('.0044375'))

    def test_stresses(self):
        p=loss(BASE[60],Values(ZERO))
        self.assertGreater(p.gain(K),max(p.gain(0),p.gain(1)))
        self.assertGreater(p.gain(K),p.gain(0)*(1-K)+p.gain(1)*K)
        self.assertLess(loss(BASE[44],Values(ZERO)).gain(1),loss(BASE[44],Values(ZERO)).gain(0))
        self.assertEqual(loss(BASE[44],Values(ZERO,R(2))).gain(1),R('1.76175'))
        self.assertEqual(loss(BASE[43]).gain(1),R('.70875'))
        self.assertEqual(loss(BASE[43],Values(lost=R(2))).gain(1),-R('.2025'))
        self.assertEqual(loss(replace(BASE[44],v=ZERO)).gain(1),0)
        self.assertEqual(loss(replace(BASE[44],c=ZERO)).best,0)
        self.assertEqual(uniform(reduced(BASE+FAIL))[2],FLOOR)
        self.assertEqual(uniform({i:maximin_row(z) for i,z in enumerate(BASE)})[0],0)

    def test_continuous_box(self):
        # Deterministic interior checks, independent of the analytic proof.
        rng=Random(8842)
        for weights in (Values(),Values(ZERO,R(2)),Values(lost=R(2)),
                        (Values(ZERO),Values(R(2)))):
            plans=({ZERO:ONE},{ONE:ONE},{K:ONE},{R(1,5):R(1,3),R(7,8):R(2,3)})
            rows=unique_rows(BASE,weights)
            caps=[max(sum(w*p(x) for x,w in plan.items()) for p in rows.values()) for plan in plans]
            for i in range(180):
                c,m,v,h,d,rho=[R(rng.randint(a,b),1000) for a,b in
                    ((500,1000),(500,1000),(650,1000),(250,750),(0,750),(550,1000))]
                z=Profile(c,m,v,h,d,rho)
                judge=Values(R(rng.randint(0,2000),1000)) if isinstance(weights,tuple) else weights
                p=loss(z,judge)
                for plan,ceiling in zip(plans,caps):
                    self.assertLessEqual(sum(w*p(x) for x,w in plan.items()),ceiling)
        z=BASE[17]
        self.assertTrue(z.m==R(1,2) and z.c==R(1,2))
        middle=replace(z,c=z.c*z.m/z.flow)
        self.assertGreater(loss(middle,Values(ZERO))(ONE),
                           max(loss(replace(z,c=c),Values(ZERO))(ONE) for c in [z.c,ONE]))


class Policy(unittest.TestCase):
    def test_district_limits(self):
        self.assertTrue(shape())
        self.assertEqual(len(two_states()),64)
        with self.assertRaises(ValueError):
            cap_mix(FLOOR-R(1,1000))
        self.assertEqual(cap_mix(BREAK)[3],FLOOR)
        self.assertEqual(cap_mix(OPEN)[3],game(reduced())[0])
        self.assertEqual(local_slice(FLOOR/OPEN),(0,FLOOR))
        self.assertEqual(local_slice(ZERO)[1],cap_mix(OPEN)[3])
        for n in range(1,21):
            v,a,b,c,u,lb,vertex,*_=finite(n)
            self.assertEqual(a+b+c+1,n)
            self.assertLess(v-lb,R(1,10**14))
            self.assertLessEqual(v,vertex)
            self.assertGreaterEqual(v,cap_mix(OPEN)[2])
            if n<=10:
                self.assertLessEqual(finite(2*n)[0],v+R(1,10**14))
        self.assertLess(finite(4)[0],finite(4)[6])
        self.assertLess(finite(8)[0],finite(9)[5])

    def test_information(self):
        self.assertTrue(verify())
        self.assertEqual(VALUE,R(141813,852400))
        self.assertEqual(CUT,R(3683471,4858680))
        self.assertEqual(cost(EPS_STAR)[1],FLOOR)
        for name in ('v','h','rho','delta','m','c'):
            vals={getattr(z,name) for z in BASE}
            self.assertEqual(max(uniform(reduced(tuple(z for z in BASE if getattr(z,name)==a)))[1]
                                 for a in vals),FLOOR)

    def test_source_arithmetic(self):
        c=reconstruct()
        self.assertEqual(c['returned_C'],231)
        self.assertEqual(c['resp_employed_anyV'],291)
        self.assertLess(c['diff_lower'],0)
        self.assertGreater(c['diff_upper'],0)
        self.assertGreater(c['diff_if_all_missing_yes'],0)
        self.assertLess(c['implied_high'],111)
        a=list(contrasts())
        self.assertEqual(a[0]['cash_minus_care'],R('35.55'))
        self.assertEqual(a[0]['both_minus_sum'],R('-6.68'))
        self.assertEqual(a[2]['cash_minus_care'],R('-23.14'))
        self.assertEqual(a[3]['cash_minus_care'],R('.36'))


if __name__=='__main__':
    unittest.main()
