import unittest
import hashlib
from pathlib import Path
from reproduce import half, thresholds, joint, buyer_bounds, reconcile, vintages, results, sector_orders
from reproduce import calc, payroll, read, estimate, resident


class Checks(unittest.TestCase):
    def test_base(self):
        for row in read('inputs.csv'):
            D,F=float(row['D']),float(row['F'])
            self.assertAlmostEqual(estimate(D,F,p=1,z=0)['delta'],0,delta=1e-10)
            no,full=estimate(D,F),estimate(D,F,1)
            self.assertLess(no['delta'],0)
            self.assertGreater(full['delta'],0)
            self.assertAlmostEqual(estimate(D,F,no['break_u'])['delta'],0,delta=1e-10)
            self.assertAlmostEqual(estimate(D,F,k=full['break_k'],u=1)['delta'],0,delta=1e-10)
            self.assertAlmostEqual(full['delta']-no['delta'],no['foreign_ai'],delta=1e-10)
            self.assertAlmostEqual(resident(D,F,0,1,0,0,0,0,no['break_u']),0,delta=1e-10)
            self.assertLess(resident(D,F,1,.8,.2,.2,0,0,1),0)
            self.assertGreater(estimate(D,F,k=1.03)['delta'],0)

    def test_intervals(self):
        grid=list(calc())
        self.assertEqual(len(grid),16)
        for t in grid:
            self.assertLess(t['min_delta'],t['delta'])
            self.assertLess(t['delta'],t['max_delta'])
            self.assertGreater(t['min_delta']*t['max_delta'],0)
            if t['k']==.8:self.assertGreater(t['break_u'],1)

    def test_wages(self):
        a,b,c=list(payroll())
        self.assertAlmostEqual(b['net_pay_loss_share'],.1,delta=1e-10)
        self.assertLess(a['wage_bill_loss_share'],.1)
        self.assertGreater(c['wage_bill_loss_share'],.1)
        for x in read('jobs.csv'):
            implied=12*float(x['monthly_tax_nis'])*float(x['jobs_thousands'])/1e6
            self.assertAlmostEqual(implied,float(x['annual_tax_bn_nis']),delta=.05)

    def test_infeasible(self):
        with self.assertRaises(ValueError):estimate(20,.01,1)
        with self.assertRaises(ValueError):resident(16,2,1,1,0,0,0,0,1.1)

class Revision(unittest.TestCase):
    def test_original_lock(self):
        for file,digest in [
            ('design.md','49e688766d6cd065994663dc63be48953cf4d1921c8f64a99751d8078e104930'),
            ('inputs.csv','28754eac462f8f50cb59205e7ee383eed6a9c2fabc7e96a0cbe61fc20f1f9f0b'),
            ('scenario.csv','7e8e4fdaf40573801f10e22ede4f317a86849caa058533cf1da03f206e49d025'),
            ('incidence.csv','8f2073b059cc6170474d52e75cabde900e08b2eba126912a91a3a524d7b8d365')]:
            self.assertEqual(hashlib.sha256(Path(__file__).with_name(file).read_bytes()).hexdigest(),digest)

    def test_reproducible_outputs(self):
        for name,expected in results().items():
            self.assertEqual(Path(__file__).with_name(name).read_bytes(),expected.encode())

    def test_full_grid(self):
        rows=list(calc('current.csv',(1.,.8,1.03)))
        self.assertEqual(len(rows),24)
        for row in rows:
            positive=(row['k']==1 and row['u']==1) or row['k']>1
            self.assertEqual(row['min_delta']>0,positive)
            self.assertEqual(row['max_delta']>0,positive)
            if row['k']==.8:
                self.assertGreater(row['break_u'],1)
            if row['k']==1.03:
                self.assertLess(row['break_u'],0)

    def test_limited_budget(self):
        self.assertEqual(half('21'),.5)
        self.assertEqual(half('21.0'),.05)
        rows=list(thresholds())
        self.assertEqual(len(rows),8)
        self.assertLess(rows[0]['cap_min'],0)
        self.assertGreater(rows[0]['cap_max'],0)
        self.assertLess(rows[0]['cap_delta'],0)
        for row in rows[1:]:
            self.assertLess(row['cap_max'],0)
        for row in rows:
            self.assertLess(row['loss_best'],0)
            self.assertLess(row['legacy_offset'],0)
            self.assertGreater(row['legacy_add'],0)
        self.assertGreater(rows[4]['u_max'],rows[5]['u_min'])
        self.assertLess(rows[0]['u_max'],rows[1]['u_min'])

    def test_comparative_statics_and_zeros(self):
        for k in (0, .7, .9**1.5, 1, 1.1):
            x,y=estimate(19,2,k=k),estimate(16,5,k=k)
            if k==0:
                self.assertIsNone(x['break_u'])
                self.assertEqual(x['delta'],-19)
            else:
                self.assertAlmostEqual(y['break_u']-x['break_u'],
                    (1-1/x['quantity'])*3/21/.05,delta=1e-10)
        self.assertIsNone(estimate(19,2,z=0)['break_u'])
        for key in ('p','e','z','k','D','F','u'):
            params=dict(D=19,F=2)
            params[key]=float('nan')
            with self.assertRaises(ValueError):
                estimate(**params)

    def test_t1_translation(self):
        from itertools import product
        ell,fee,m,e,s=.55,.25,.4,2.25,.8
        p=ell+fee
        for k,b,f in product((1.,.8),(0.,.8),(0.,.25)):
            q=k*p**(-e)
            direct=q*(ell+(1-b)*m*p+f*s*fee)-(1+(1-b)*m)
            transformed=resident(1+m,0,0,k,b*m/(1+m),b*m*p/(ell+m*p),0,0,f*s,
                                 p=p,z=fee/(1+m),e=e)
            self.assertAlmostEqual(transformed,direct,delta=1e-10)

    def test_destination_capacity(self):
        individual=list(sector_orders())
        self.assertTrue(all(i['h_low']==0 and i['h_high']==1 for i in individual))
        india,israel,costa=list(buyer_bounds())
        self.assertAlmostEqual(israel['first_us'],22.9)
        self.assertAlmostEqual(israel['second_us'],.4)
        self.assertLess(israel['min_delta_unconstrained'],israel['min_delta_flexible'])
        self.assertLess(israel['min_delta_flexible'],israel['min_delta'])
        self.assertLess(israel['corner_high'],0)
        for i in (india,costa):
            self.assertAlmostEqual(i['min_delta_unconstrained'],i['min_delta'])
        self.assertAlmostEqual(sum(i['proportional_delta'] for i in individual[1:3]),
                               israel['proportional_delta'])
        with self.assertRaises(ValueError):
            joint([(50,10)],45)

    def test_same_year(self):
        a,b,c=list(vintages())
        self.assertAlmostEqual(a['same_year_vs_cache'],2082.1)
        self.assertAlmostEqual(b['same_year_vs_cache'],-131.7)
        self.assertAlmostEqual(c['same_year_vs_cache'],-3.6)
        self.assertTrue(a['nov_2024_minus_2022']<0<c['nov_2024_minus_2022'])

    def test_reconciliation(self):
        local,foreign=list(reconcile())
        self.assertAlmostEqual(local['tax_error_vs_d19_mn'],5.572)
        self.assertAlmostEqual(foreign['tax_error_vs_d19_mn'],-25.748)
        self.assertLess(abs(foreign['inferred_jobs_thousands']-68),.5)


if __name__=='__main__':
    unittest.main()
