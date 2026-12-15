"""Tests of the financing table arithmetic and the hypothetical rounding witnesses."""
import csv
from decimal import Decimal as D
import unittest
import financing as f


def saved(file):
    with (f.HERE/file).open(encoding='utf-8') as s:
        return list(csv.DictReader(s))


class TableChecks(unittest.TestCase):
    def test_published_levels(self):
        checks=saved('checks.csv')
        self.assertEqual(len(checks),24)
        bad=[(r['vintage'],r['target'],D(r['residual'])) for r in checks if D(r['residual'])]
        self.assertEqual(bad,[('April','remit',D('-.1')),('October','gross',D('-.1')),
                              ('October','remit',D('.1')),('2025-26_budget','redeem',1),
                              ('2025-26_revised','redeem',1)])
        self.assertTrue(all(abs(D(r['residual']))<=D(r['allowance']) for r in checks))
        self.assertEqual(len(saved('revisions.csv')),26)

    def test_independent_witness_eval(self):
        records=saved('witness.csv')
        self.assertEqual(len(records),78)
        grouped={}
        observed=f.read()
        for r in records:
            key=(r['source'],r['vintage'])
            value=D(r['example'])
            delta=abs(value-observed[key][r['item']])
            self.assertLess(delta,D('.05') if key[0]=='U1' else D('.5'))
            if key[1]=='2026-27_plan' and r['item']=='eskom': self.assertEqual(value,0)
            grouped.setdefault(key,{})[r['item']]=value
        for (s,_),a in grouped.items():
            if s=='U1':
                self.assertEqual(a['gross']-a['adjustment']-a['prior_purchases'],
                                 a['central_cash']+a['gilt_due']+a['sukuk_due'])
                self.assertEqual(a['remit']+a['savings']+a['green']+a['other'],a['gross'])
                self.assertEqual(a['remit']-a['bills_net'],a['gilts'])
            else:
                self.assertEqual(a['redeem'],a['dom_due']+a['fx_due'])
                self.assertEqual(a['need']-a['redeem']-a['balance'],a['eskom']+a['gfecra_net'])
                self.assertEqual(a['funded']+a['need'],0)
                self.assertEqual(a['funded']-a['balances'],a['short']+a['long']+a['external'])
                self.assertEqual(a['balances'],a['cash']+a['misc'])

    def test_refuse_inconsistent_rows(self):
        data=f.read()
        data['U1','October']['gross']+=D('2')
        with self.assertRaises(ArithmeticError):
            list(f.joint_rows(data))

    def test_all_small_margins_and_br(self):
        for n in range(1,20):
            for x in range(n+1):
                for y in range(n+1):
                    feasible=[x-z for z in range(n+1) if min(x-z,y-z,n-x-y+z)>=0]
                    self.assertEqual(f.split_bounds(x,y,n),(min(feasible),max(feasible)))
        with self.assertRaises(ValueError): f.split_bounds(-1,5)
        rows=saved('float_after_year.csv')
        self.assertEqual([(D(r['low_percent']),D(r['high_percent'])) for r in rows],
                         [(D('30.8'),D('48.3')),(D('30.70'),D('48.35'))])
