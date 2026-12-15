"""Unit, boundary and reversal tests for the dated agreement."""
import unittest
from dataclasses import replace
from fractions import Fraction as F

from settlement import Case,account,constraints,threshold

BASE=Case('start',12,F(1),6,3,1,'free',0)


class Finance(unittest.TestCase):

    def test_same_total_different_stock(self):
        for h,cap,stock in [(12,'free',3),(60,'free',F(3,5)),(12,'1/5',F(51,5)),(60,'1/5',F(3,5))]:
            case=replace(BASE,months=h,cap=cap)
            path,k,t=account(case)
            self.assertEqual((path[-1][-1],k),(F(63,5),stock))

    def test_expiring_claims(self):
        for share in [0,F(7,12),1]:
            for cap in ['1','1/5','free']:
                for opening in [0,2,12]:
                    c=replace(BASE,duration=6,cap=cap,outage=1)
                    path,k,_=account(c,F(share),F(opening))
                    self.assertEqual(k,max(d-y for _,d,_,_,y in path))

    def test_calendar_change(self):
        for h,stock in [(12,0),(60,F(57,25))]:
            for align in ['mid','start']:
                c=replace(BASE,delay=0,months=h,outage=1,alignment=align)
                self.assertEqual(account(c)[1],stock)
                self.assertEqual(account(replace(c,outage=0))[1],0)

    def test_minimum_shares(self):
        case=replace(BASE,collection=F(3,4))
        limits=list(constraints(account(case)[0]))
        self.assertEqual(threshold(limits,6,case.net)[:3],('stock_only',F(80,81),''))
        limits=list(constraints(account(BASE)[0]))
        self.assertEqual(threshold(limits,6,BASE.net)[:3],('both',F(40,63),F(20,21)))
        self.assertEqual(threshold(limits,0,BASE.net)[0],'dates')
        self.assertEqual(threshold(limits,12,BASE.net)[:3],('both',F(0),F(20,21)))

    def test_persistent_gap(self):
        case=replace(BASE,collection=F(2,5),delay=0)
        self.assertEqual(account(case)[1],F(51,5))
        self.assertEqual(threshold(list(constraints(account(case)[0])),6,case.net)[0],'share')

    def test_complete_block_at_due_date(self):
        self.assertEqual(account(replace(BASE,delay=12))[1],12)
        self.assertEqual(account(BASE,0)[1],12)
        self.assertEqual(account(replace(BASE,prior=20))[1],12)

    def test_invalid_contract(self):
        for args in [(BASE,F(-1,4)),(BASE,F(5,4)),(BASE,F(1),F(-4)),
                     (replace(BASE,delay=-1),),(replace(BASE,prior=21),),
                     (replace(BASE,duration=0),)]:
            with self.assertRaises(ValueError):
                account(*args)


if __name__=='__main__':unittest.main()
