"""Recreate the T3 additions. Read only the original files and write in temporary folders."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from math import sqrt
from pathlib import Path
from shutil import copyfile
from subprocess import run
import sys
from tempfile import TemporaryDirectory
import unittest

from network import BASE, read
from integration import decisions, restrict_universe

ADDED = ('classification', 'strata', 'coverage_stress', 'oecd_scope', 'affiliate_check', 'decisions')
SOURCE = ('network.py', 'integration.py', 'margins.csv', 'supplement.csv', 'comparators.csv',
          'review/reverse.csv', 'review/reverse_bounds.csv')
S = tuple(F(d,1955947) for d in (1057968,300642,597337))
ORDERS = {'A': (F('1.25'), F('1.20'), F('1.15')),
          'B': (F('.65'), F('1.10'), F('1.30'))}
BASELINE = F(60,42)
PROBES = ('base','lower','benchmark','upper','retire2','retire_max','control')
NAMES = ('US','UK','rest')


def config(name,fee):
    """Parameters reconstructed separately for each stated alternative."""
    factor = dict(lower=F('1.14'),benchmark=F('1.15'),upper=F('1.16')).get(name,BASELINE)
    retired = dict(retire2=2,retire_max=min(10,fee)).get(name,0)
    internal = F(3,10) if name=='control' else F(0)
    return factor, retired, internal


def independent_ledger(shares,q,fee,factor,retired,internal,actions):
    """Price individual contracts. Compute aggregate income as spending less foreign receipts."""
    y = defaultdict(F)
    for i, take in enumerate(actions):
        y[NAMES[i]] = int(take)
        price = 95 if take else 100
        cost = 10-retired if take else 10
        wage = F(60)/factor if take else 60
        payment = fee if take else 0
        surplus = price-cost-wage-payment
        y['initial_adopting_share'] += shares[i]*take
        volume = shares[i]*(q[i] if take else 1)
        y['adopted_output'] += volume*take
        y['sales'] += price*volume
        y['legacy_spend'] += cost*volume
        y['wages'] += wage*volume
        y['exporter_profit'] += surplus*volume
        y['fee_spend'] += payment*volume
        y['provider_profit'] += F(3,5)*payment*volume
    y['private_gain'] = y['exporter_profit']-30+internal*y['provider_profit']
    y['delta_wages'] = y['wages']-60
    domestic = y['sales']-y['legacy_spend']-y['fee_spend']
    for key, owner in [('stake',internal), ('full',1)]:
        y['delta_Y_'+key] = domestic+owner*y['provider_profit']-90
    return dict(y)


class Integration(unittest.TestCase):
    def close(self, actual, expected, label=''):
        self.assertLessEqual(abs(F(actual)-F(expected)),F(6,10**9),label)

    def test_added_isolated_replay(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/'review').mkdir()
            for f in SOURCE:
                copyfile(BASE/f,root/f)
            run([sys.executable,'-B','integration.py'],cwd=tmp,check=True)
            for name in ADDED:
                f = name+'.csv'
                self.assertEqual((root/f).read_bytes(), (BASE/f).read_bytes(), f)

    def test_complete_strata_enumeration(self):
        # All labels of five distinct units on three binary axes.
        observed = defaultdict(set)
        for rows in product(range(8), repeat=5):
            d = sum(bool(k&1) for k in rows)
            m = sum(bool(k&2) for k in rows)
            r = sum(bool(k&4) for k in rows)
            mr = sum(k>=6 for k in rows)
            observed[(d,m,r,mr)].add(rows.count(7))
        for key, values in observed.items():
            d,m,r,mr = key
            self.assertEqual(values,set(range(max(0,d+mr-5),min(d,mr)+1)))
            for top, expected in [(False,min(values)), (True,max(values))]:
                ((_,a),(_,b)) = restrict_universe(5,*key,top)
                self.assertEqual(a[0],expected)
                self.assertEqual((sum(a),sum(b),a[0]+a[2],b[0]+b[2]),(r,5-r,mr,m-mr))
                self.assertEqual(sum(a[:2]+b[:2]),d)
                self.assertGreaterEqual(min(a+b),0)

    def test_source_strata_witnesses(self):
        witness = read('strata.csv')
        self.assertEqual(len(witness),8)
        endpoints = []
        for row, sup in zip(read('margins.csv')[:2],read('supplement.csv'),strict=True):
            period = row['period']
            self.assertEqual(sup['period'],period)
            R,M,T,Mr = map(F,(row['respondent_total'],row['mode1'],row['total'],sup['reported_m1']))
            D = F(row['US'])+F(row['UK'])
            ends = []
            for target, x in [('lo',max(0,D+Mr-T)), ('hi',min(D,Mr))]:
                stacked = [w for w in witness if w['period']==period and w['reported_target']==target]
                vectors = {w['stratum']:tuple(F(w[k]) for k in ('pair_M1','pair_other','rest_M1','rest_other'))
                           for w in stacked}
                a, b = vectors['reported'], vectors['gap']
                self.assertEqual(a[0],x)
                self.assertEqual((sum(a),sum(b),a[0]+a[2],b[0]+b[2]),(R,T-R,Mr,M-Mr))
                self.assertEqual(sum(a[:2]+b[:2]),D)
                self.assertGreaterEqual(min(a+b),0)
                ends.append(x)
            endpoints.append(ends)
        (l,h),(u,v) = endpoints
        self.assertEqual((u-h,v-l),(-189362,501275))
        stress, = read('coverage_stress.csv')
        self.close(stress['restricted_report_low'],u-h)
        self.close(stress['restricted_report_high'],v-l)

    def test_omissions_reassignment_and_currency(self):
        r, = read('coverage_stress.csv')
        # The adverse endpoint is reached by moving Mode 1 invoices across the buyer boundary.
        lo0, hi0 = 1184878+1568256-1731471,1184878
        lo1, hi1 = 1358610+1790515-1955947,1358610
        gap = lo1-hi0
        self.assertEqual((gap, hi1-lo0), (8300,336947))
        self.close(r['omitted_old_for_zero'],gap)
        self.close(r['omitted_old_pct'],F(100*gap,1731471))
        self.close(r['new_related_increment_pct_of_lower'],F(100*gap,lo1))
        b = F(gap,1731471+1955947)
        self.close(r['both_reassigned_pct_of_annual_totals'],100*b)
        self.close(r['common_cell_at_equality'],lo1-b*1955947)
        for sign in (-1,0,1):
            perturb = b+F(sign,10**7)
            old = min(hi0+1731471*perturb,1568256)
            new = max(0,lo1-1955947*perturb)
            self.assertEqual((new>old)-(new<old), -sign)
        # Cross all corners explicitly. 100 crore rupees is one billion rupees.
        endpoints = [(v/e1-u/e0)/100 for u,v,e0,e1 in
                     product((lo0,hi0),(lo1,hi1),(F('84.55'),F('84.65')),(F('88.25'),F('88.35')))]
        self.close(r['annual_rate_low_USD_bn'], min(endpoints))
        self.close(r['annual_rate_high_USD_bn'],max(endpoints))

    def test_industry_universes(self):
        for r, orig in zip(read('classification.csv'), read('margins.csv'),strict=True):
            self.assertEqual((r['period'],r['unit']), (orig['period'],orig['unit']))
            T,U,C = [F(orig[k]) for k in ('total','US','computer')]
            self.assertGreater(C,U)
            for field,page,expected in [('lo','min',U-(T-C)), ('hi','max',U)]:
                x = F(r['US_computer_'+field])
                self.assertEqual(x,expected)
                self.assertGreaterEqual(min(x,U-x,C-x,T-U-C+x),0)
                self.close(r['share_of_computer_'+page+'_pct'],100*x/C)
        o, = read('oecd_scope.csv')
        self.assertEqual(F(o['industry_pct']),F('19.9'))
        self.assertEqual(F(o['US_all_pct']),F('21.2'))
        for page, x in [('min',F(0)),('max',F('19.9'))]:
            self.assertGreaterEqual(min(x,F('19.9')-x,F('21.2')-x,F('58.9')+x),0)
            self.close(o['share_of_industry_US_'+page+'_pct'],100*x/F('19.9'))

    def test_uk_reverse(self):
        r, = read('affiliate_check.csv')
        older,newer = read('review/reverse.csv')
        decline = F(older['UK'])-F(newer['UK'])
        old_other = F(older['UK'])-sum(F(older[k]) for k in ('IT','products','BPO','engineering'))
        minimum = old_other-F(newer['UK'])
        self.assertEqual((decline, minimum),(32517,30820))
        self.close(r['UK_decline'],decline)
        self.close(r['UK_other_min_fall'],minimum)
        self.close(r['UK_other_fall_min_pct'],100*minimum/decline)
        self.close(r['UK_BPO_fall_max_pct'],7600/decline)

    def test_optimal_contracts_by_exhaustive_search(self):
        rows = read('decisions.csv')
        keys = [(r['pattern'], int(r['fee']), r['probe'], int(r['separate'])) for r in rows]
        self.assertCountEqual(keys,product(ORDERS,(8,20),PROBES,(0,1)))
        for key,r in zip(keys, rows,strict=True):
            tag,fee,name,split = key
            q = ORDERS[tag]
            factor, retire, internal = config(name,fee)
            options = list(product((0,1),repeat=3)) if split else [(0,0,0),(1,1,1)]
            accounts = [independent_ledger(S,q,fee,factor,retire,internal,a) for a in options]
            # Enumerate possible portfolios. Resolve ties in favor of fewer switches.
            best = max(accounts,key=lambda v:(v['private_gain'],-v['initial_adopting_share']))
            all_in = accounts[-1]
            volume = all_in['sales']/95
            max_wage = (all_in['wages']+all_in['private_gain'])/volume
            extra = dict(Q_if_all=volume, bundle_gain_needed_pct=100*(60/max_wage-1),
                         bundle_retirement_needed=retire-all_in['private_gain']/volume,
                         bundle_offer_gain=all_in['private_gain'],
                         bundle_offer_delta_Y_stake=all_in['delta_Y_stake'],
                         bundle_offer_delta_Y_full=all_in['delta_Y_full'])
            exact = decisions(S,q,fee,factor,retire,internal,split)
            self.assertEqual(exact,{**best,**extra},key)
            expected = dict(productivity_factor=factor, retired_per_unit=retire,
                            private_stake=internal, **best, **extra)
            self.assertEqual(set(r)-{'pattern','fee','probe','separate'},set(expected))
            for field,v in expected.items():
                self.close(r[field],v,(key,field))

    def test_participation_boundary(self):
        for q, fee in product(ORDERS.values(),(8,20)):
            Q = sum(a*b for a,b in zip(S,q))
            equality = 60/(85-fee-F(30)/Q)
            threshold = 30/Q-(43-fee)
            for sign in (-1,0,1):
                step = F(sign,10**8)
                private = decisions(S,q,fee,equality+step,0,0,False)
                self.assertEqual(private['US'],int(sign==1))
                self.assertEqual(private['private_gain']>0,sign==1)
                if fee==20:
                    self.assertTrue(0<threshold<10)
                    retire = decisions(S,q,fee,BASELINE,threshold+step,0,False)
                    self.assertEqual(retire['rest'],int(sign==1))
                    self.assertEqual(retire['private_gain']>0,sign==1)
        # If internalized shares just reach the required private margin, retain manual work.
        Q = sum(a*b for a,b in zip(S,ORDERS['A']))
        stake = (30/Q-23)/12
        self.assertTrue(0<stake<F('.3'))
        for h in (F(0),F(1,10**8)):
            z = decisions(S,ORDERS['A'],20,BASELINE,0,stake+h,False)
            self.assertEqual(z['US'],int(h>0))
        with self.assertRaises(AssertionError):
            decisions(S,ORDERS['A'],8,BASELINE,9,0,False)

    def test_contract_review(self):
        # Compare both chosen portfolios with the frozen review calculations.
        report = (BASE/'review/contracts.txt').read_text(encoding='utf-8').splitlines()
        for split in (0,1):
            d = decisions(S,ORDERS['B'],8,BASELINE,0,0,split)
            for number, label in [(3+split,'stake'), (6+split,'full')]:
                row = report[number].split(maxsplit=1)[1].split(', ')
                for printed, field in zip(row,('private_gain','delta_wages','delta_Y_'+label),strict=True):
                    self.close(printed,d[field])
            income = []
            for offsets in product((-1,1),repeat=3):
                perturbed = tuple(q+F(h,100) for q,h in zip(ORDERS['B'],offsets))
                z = decisions(S,perturbed,8,BASELINE,0,0,split)
                self.assertEqual(tuple(z[k] for k in NAMES),(1-split,1,1))
                income.extend([z['delta_Y_stake'], z['delta_Y_full']])
            quoted = report[9+split].replace(',','').split()[-2:]
            self.close(quoted[0],min(income))
            self.close(quoted[1],max(income))
            self.assertEqual(min(income)>0,bool(split))
            self.assertEqual(max(income)<0,not split)

    def test_t2_mapping(self):
        # Apply T2's production identity to T3 inputs, not to the OECD industry.
        # Compare it with the chosen and hypothetical all-adoption accounts separately.
        for tag,fee,name,split in product(ORDERS,(8,20),PROBES,(0,1)):
            q = ORDERS[tag]
            factor,x,stake = config(name,fee)
            d = decisions(S,q,fee,factor,x,stake,split)
            z, u = F(fee,100), F(x,fee)
            p,g = F(95,100), F(10,100)
            self.assertTrue(0<=u<=1 and u*z<=g)
            domestic_per_100 = 100*(p-g-z*(1-u))
            self.assertEqual(domestic_per_100,85-fee+x)
            domestic = 90*(1-d['initial_adopting_share'])+domestic_per_100*d['adopted_output']
            self.assertEqual(domestic,d['wages']+d['exporter_profit'])
            for key,theta in [('stake',stake), ('full',1)]:
                self.assertEqual(d['delta_Y_'+key],domestic+theta*d['provider_profit']-90)
                self.assertEqual(d['bundle_offer_delta_Y_'+key],
                                 (domestic_per_100+theta*F(3,5)*fee)*d['Q_if_all']-90)

    def test_reported_external_estimates(self):
        r = {row['item']:F(row['value']) for row in read('comparators.csv')}
        self.assertEqual((r['average_2024_25'],r['average_2025_26']), (F('84.6'),F('88.3')))
        self.assertEqual((r['buyer_n'],r['linked_suppliers'],r['issues_per_hour_gain']), (32612,1824,15))
        # Revisit normal approximations without an estimated covariance.
        results = (BASE/'review/arithmetic.txt').read_text(encoding='utf-8').splitlines()
        full = [r['buyer_effect']+i*F('1.96')*r['buyer_se'] for i in (-1,1)]
        b = r['low_effect']-r['high_effect']
        s,t = r['low_se'],r['high_se']
        rho = (s*s+t*t-(b/F('1.96'))**2)/(2*s*t)
        radius = F(1.96*sqrt(s*s+t*t))
        contrast = [b,b-radius,b+radius,abs(s-t),s+t,rho]
        for expected, text in zip((full,contrast),results[-2:],strict=True):
            nums = text.replace(',','').split()[-len(expected):]
            for a,z in zip(expected,nums,strict=True):
                self.close(z,a)


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    unittest.main()
