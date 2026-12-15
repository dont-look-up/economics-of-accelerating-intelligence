"""Independent balances, cross-model checks and tests on the distributed output."""
from collections import deque
from decimal import Decimal as D, localcontext
from itertools import product
from pathlib import Path
import math
import unittest

import arrears as a

OUT=Path(__file__).resolve().parent/'arrears'
ZERO=D('0')
PARAMS=('D','claim','writeoff','finance','eta','maturity','n')


def decimal_budget(contract):
    """Reconstruct full GDP, gross cash and all par holdings from a FIFO debt book.
    No reduced debt law or coupon accumulator from the main implementation.
    Use direct collections up to the income limit and distribute the residue.
    """
    with localcontext() as ctx:
        ctx.prec=55
        gross_weight=D(str(contract.D))/contract.n
        advances=contract.finance=='advance'
        guarantee=D('0.8')
        c=D('.45')*D(str(contract.claim))
        exemption=D('.45')-c-D('.00675')
        positions=deque([(D(2)/contract.maturity,D('.005'))]*contract.maturity)
        u=A=ZERO
        metrics={k:ZERO for k in ('gross_area','net_area','gross_peak','net_peak','arrears_area',
                                 'private_loss','treasury_cash','missed','recovery','premium','max_sale')}
        for t in range(1600):
            u=u*D('.85')+(gross_weight if t<contract.n else ZERO)
            wage=D('.6')*(1-u)
            payroll=wage/D(4)
            rent=D('.15')*(1-wage)
            collection=min(c+A,max(ZERO,wage-payroll-exemption))
            paid=min(c,collection)
            old=A if collection==c+A else collection-paid
            residual=A-old
            miss=c-paid
            if contract.writeoff=='expire':
                loss=miss
                nextA=ZERO
            else:
                loss=residual*D(str(contract.writeoff))
                nextA=A+c-collection-loss
            transfer=guarantee*(miss-old if advances else loss)
            face=sum(amount for amount,_ in positions)
            assets=guarantee*A if advances else ZERO
            levy=(face-assets-2)/25
            coupons=sum(amount*coupon for amount,coupon in positions)
            retiring,_=positions.popleft()
            sale=D('.2')+transfer+coupons+retiring-payroll-rent-levy
            closing=sum(amount for amount,_ in positions)+sale
            positions.append((sale,D('.005')+D(str(contract.eta))*(closing-2)))
            borrower=wage-payroll-collection
            creditor=1-wage-rent-levy+collection+transfer+coupons+retiring-sale
            assert abs(borrower+creditor-D('.8'))<D('1e-49')
            assert min(borrower,creditor,sale)>0
            metrics['gross_area']+=face-2
            metrics['net_area']+=face-assets-2
            metrics['gross_peak']=max(metrics['gross_peak'],face-2)
            metrics['net_peak']=max(metrics['net_peak'],face-assets-2)
            metrics['arrears_area']+=A
            metrics['missed']+=miss
            metrics['recovery']+=old
            metrics['private_loss']+=loss*(1-guarantee)
            metrics['treasury_cash']+=transfer
            metrics['premium']+=coupons-face*D('.005')
            metrics['max_sale']=max(metrics['max_sale'],sale)
            A=nextA
        assert A==0
        return {k:float(v) for k,v in metrics.items()}


def lookup(r):
    return tuple(r[k] for k in PARAMS)


def close(test,u,v,tol=2e-9):
    test.assertTrue(math.isfinite(u) and math.isfinite(v))
    test.assertLess(abs(u-v),tol,(u,v))


class ArrearsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.full=a.read(OUT/'histories.csv.xz')
        cls.cells={lookup(r):r for r in cls.full}
        cls.comparison=a.read(OUT/'contrast.csv')

    def test_exact_grid_and_exceptions(self):
        expected=set(product(('0.03','0.1','0.3'),('0.054','0.157'),
                         ('expire','0','0.025','0.1','0.25','1'),('settle','advance'),
                         ('0','0.004'),('1','4','20'),('2','4','8','20','40','80')))
        self.assertEqual(len(self.full),2592)
        self.assertEqual(set(self.cells),expected)
        self.assertEqual(a.read(OUT/'invalid.csv'),[])
        self.assertEqual(len(self.comparison),432)
        self.assertEqual(len(a.read(OUT/'focus.csv')),96)
        self.assertEqual(len(a.read(OUT/'path.csv')),800)
        self.assertEqual(len(a.read(OUT/'plot.csv')),100)

    def test_decimal_fifo(self):
        cases=[(.1,.157,'expire','settle',.004,1,4),
               (.03,.054,0,'advance',0,20,2),
               (.3,.157,.025,'advance',.004,4,80),
               (.3,.054,1,'settle',0,1,20)]
        cases.extend((.3,.054,.1,s,.004,20,n) for s,n in
                     product(['settle','advance'],[4,20]))
        cases.extend((.3,.054,0,s,0,1,n) for s,n in
                     product(['settle','advance'],[4,20]))
        for values in cases:
            p=a.Contract(*values)
            exact=decimal_budget(p)
            row=self.cells[tuple(map(str,values))]
            for k,v in exact.items(): close(self,float(row[k]),v)

    def test_legacy_intersection(self):
        matched=0
        for r in a.read(OUT.parent/'synthetic_pace.csv'):
            if r['regime']!='guarantee' or float(r['worker_incidence']) or int(r['levy_lag']):
                continue
            key=(format(float(r['D']),'g'),r['claim_ratio'],'expire','settle',
                 format(float(r['eta']),'g'),'1',r['quarters'])
            t=self.cells[key]
            for before,after in [('area','gross_area'),('calls','treasury_cash'),
                                 ('peak','gross_peak'),('credit_loss','private_loss'),
                                 ('nonemployment','nonemployment'),('worker_floor','min_worker'),
                                 ('owner_floor','min_owner')]:
                close(self,float(r[before]),float(t[after]))
            matched+=1
        self.assertEqual(matched,24)

    def test_accounts_and_tail(self):
        for r in self.full:
            b=.8 if r['finance']=='advance' else 0
            x={k:float(v) for k,v in r.items() if k not in PARAMS}
            close(self,x['nonemployment'],float(r['D'])/.15)
            close(self,x['missed'],x['chargeoff']+x['recovery'])
            close(self,x['chargeoff'],x['treasury_cash']+x['private_loss'])
            close(self,x['net_area']+b*x['arrears_area'],x['gross_area'])
            for k,factor in [('net_area',.005),('gross_area',.04)]:
                close(self,.035*x[k],.06*x['nonemployment']+.8*x['chargeoff']+
                      factor*b*x['arrears_area']+x['premium'])
            self.assertGreater(min(x[k] for k in ('min_worker','min_owner','min_sale')),0)
            self.assertLess(x['tail'],1e-9)
            self.assertLess(x['period_error'],2e-11)
            self.assertLess(x['cumulative_error'],2e-9)
            if r['writeoff']=='0': close(self,x['chargeoff'],0)
            if r['writeoff']=='expire': close(self,x['recovery']+x['arrears_area'],0)

    def test_contrasts(self):
        self.assertEqual(len({tuple(r[k] for k in PARAMS[:-1]) for r in self.comparison}),432)
        for r in self.comparison:
            key=tuple(r[k] for k in PARAMS[:-1])
            for k in a.METRICS:
                close(self,float(r[k]),float(self.cells[key+('4',)][k])-float(self.cells[key+('20',)][k]))
            if r['eta']=='0' and r['finance']=='settle' and r['writeoff']=='0':
                close(self,float(r['gross_area']),0)

    def test_first_cure_and_loss_order(self):
        _,seq=a.path(a.Contract(.3,.054,1,'settle',0,4,4),keep=50)
        close(self,seq[0]['loss'],0)
        close(self,seq[1]['loss'],.054*.45)
        for t in seq:
            close(self,t['A_next'],t['miss'])
            if t['miss']>0: close(self,t['rec'],0)

    def test_zero_guarantee_and_zero_rate(self):
        for h,i in [(0.,.005),(.8,0.)]:
            s,r=(a.path(a.Contract(.30,.054,0,scheme,0,20,4),h=h,i=i)[0]
                 for scheme in ['settle','advance'])
            close(self,s['net_area'],r['net_area'])
            close(self,r['gross_area']-s['gross_area'],h*s['arrears_area'])
            close(self,r['treasury_cash'],0)
            if h==0: close(self,r['gross_peak'],s['gross_peak'])

    def test_calendar(self):
        rows=a.read(OUT/'calendar.csv')
        self.assertEqual(len(rows),216)
        p=a.Contract(.30,.054,.10,'advance',0,1,4)
        _,ts=a.path(p,keep=80)
        for r in rows:
            n=int(r['n'])
            shift={'start':0,'end':80-n,'centre':(80-n)//2}[r['align']]
            self.assertEqual(int(r['offset']),shift)
            close(self,float(r['out'])+float(r['not_yet_out']),2)
            if (r['finance'],r['n'],r['maturity'],r['eta'])==('advance','4','1','0'):
                horizon=80-shift
                close(self,float(r['stock_area']),sum(k['x'] for k in ts[:horizon]))
                close(self,float(r['close']),ts[horizon-1]['x_next'])

    def test_bad_inputs(self):
        with self.assertRaises(ArithmeticError):
            a.path(a.Contract(.3,.054,.1,'settle',.004,0,20))
        with self.assertRaises(ArithmeticError):
            a.path(a.Contract(.3,.054,-.1,'settle',.004,4,4))
