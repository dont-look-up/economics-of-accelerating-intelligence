"""Independent arithmetic, feasibility, stress and exact-file checks for WP01 robotics."""
import csv
from fractions import Fraction as F
import hashlib
import io
from itertools import combinations,permutations,product
import math
import os
from pathlib import Path
import random
import tempfile
import unittest

import analysis as a
import construct
import strict

ROOT = Path(__file__).resolve().parent


def direct_order(bounds,order):
    """Independent strict feasibility check on an integer grid with n+1 substeps."""
    n = len(order)
    last = -10**9
    for k in order:
        lo,hi = bounds[k]
        last = max((n+1)*lo,last+1)
        if last>(n+1)*hi:
            return False
    return True


class Study(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data,cls.e = a.read()
        cls.tab = a.design()
        cls.s = strict.results()

    def test_design_hashes(self):
        for name in ('DESIGN','AMENDMENT','EXTENSION'):
            sha,path = (ROOT/(name+'.sha256')).read_text().split()
            self.assertEqual(hashlib.sha256((ROOT/path).read_bytes()).hexdigest(),sha)

    def test_reference_totals_and_coverage(self):
        self.assertEqual(len(self.e),18)
        self.assertEqual({r['code']:int(r['all_occupations']) for r in a.csvrows('bls_check.csv')},
                         {k:v['oes_jobs'] for k,v in self.e.items()})
        for t,b in self.data.items():
            self.assertEqual(len(b),22)
            self.assertEqual((b['US']['companies'],b['MFG']['companies']),(4937279,206906))
            self.assertEqual(sum(b[i]['companies'] for i in self.e),767347)
            self.assertEqual(sum(b[i]['companies'] for i in self.e if i.startswith('3')),29202)
        self.assertEqual(sum(v['matched_jobs'] for v in self.e.values()),8991630)
        self.assertEqual(sum(v['proxy_jobs']-v['title_jobs'] for v in self.e.values()),823960)
        self.assertEqual([k for k,v in self.e.items() if v['matched_jobs']*2<v['oes_jobs']],['5112','5415'])
        for r in self.tab['coverage']:
            if r['reference_n']:
                n,nt = r['companies'],r['reference_n']
                self.assertEqual(n*r['reported_use']+(nt-n)*r['implied_rest_use'],nt*r['reference_use'])

    def test_tally_by_double_sum(self):
        # Independent sign correlation on all ordered off-diagonal pairs.
        for row in self.tab['association']:
            t,g = row['tech'],row['scope']
            b = self.data[t]
            xy,xx,yy = 0,0,0
            for i,j in permutations(self.e,2):
                if g!='all' and g!=a.section(i,j):
                    continue
                w = b[i]['companies']*b[j]['companies'] if row['company_weights'] else 1
                x = 1 if self.e[i][t+'_rank']>self.e[j][t+'_rank'] else -1
                y = a.sign(b[i]['used']-b[j]['used'])
                xy += w*x*y
                xx += w*x*x
                yy += w*y*y
            self.assertAlmostEqual(xy/math.sqrt(xx*yy),row['tau_b'],places=13)
            self.assertEqual(xy,2*(row['concordant']-row['discordant']))
        main = [(r['concordant'],r['discordant'],r['tied']) for r in self.tab['association']
                if r['scope']=='all' and not r['company_weights']]
        self.assertEqual(main,[(107,45,1),(116,36,1)])

    def test_paired_uncertainty(self):
        r = self.tab['pairs']
        self.assertTrue(all(x['use_unknown']==x['use_both']==0 for x in r))
        for t,expected in [('ai',(9,10)),('robots',(18,0))]:
            self.assertEqual(tuple(sum(x['exposure_forced'] for x in r if x['tech']==t
                                        and x['use_sign']==s) for s in (1,-1)),expected)

    def test_weak_thresholds(self):
        for row in self.tab['thresholds']:
            t,g,d = row['tech'],row['scope'],row['direction']
            b = self.data[t]
            w = [r for r in self.tab['witnesses'] if (r['tech'],r['scope'],r['direction'])==(t,g,d)]
            self.assertEqual(w,sorted(w,key=lambda r:r['required_use']))
            cap = row['theta']
            self.assertLessEqual(row['outer_lo'],cap)
            self.assertGreaterEqual(row['outer_hi'],cap)
            for r in w:
                z = b[r['code']]
                self.assertEqual(z['used']+r['required_share']*z['unknown'],r['required_use'])
                self.assertTrue(0<=r['required_share']<=cap<=1)
            i,j = row['prefix'],row['target']
            self.assertEqual(b[i]['used'],b[j]['used']+b[j]['unknown']*cap)
        ex = {'a':{'used':F(31),'unknown':F(2)},'b':{'used':F(1),'unknown':F(10)}}
        self.assertEqual(a.monotone('ab',ex)[0],3)
        self.assertEqual(a.monotone('ba',ex)[0],0)

    def test_strict_against_enumeration(self):
        randomizer = random.Random(1701)
        examples = [[(1,2),(0,1)],[(0,2),(0,1),(1,3)],[(0,5)]*4]
        for n in range(2,7):
            for _ in range(12):
                examples.append([tuple(sorted(randomizer.sample(range(8),2))) for _ in range(n)])
        for bounds in examples:
            inv = [sum(x>y for x,y in combinations(p,2)) for p in permutations(range(len(bounds)))
                   if direct_order(bounds,p)]
            x,y = strict.optimize(bounds)
            self.assertEqual((x[0],y[0]),(min(inv),max(inv)))
            for m,p in (x,y):
                self.assertTrue(direct_order(bounds,p))
                self.assertEqual(m,sum(u>v for u,v in combinations(p,2)))

    def test_all_strict_witnesses(self):
        for r in self.s['strict_ranges']:
            t = r['technology']
            for end in ('min','max'):
                w = [x for x in self.s['strict_allocations'] if x['technology']==t and
                     x['case']==r['case'] and x['cap']==r['cap'] and x['end']==end]
                self.assertEqual(set(x['code'] for x in w),set(self.e))
                for x in w:
                    b = self.data[t][x['code']]
                    self.assertEqual(F(x['rate_pp']),b['used']+F(x['share'])*b['unknown'])
                    self.assertTrue(0<=F(x['share'])<=F(x['cap']))
                self.assertTrue(all(F(x['rate_pp'])<F(y['rate_pp']) for x,y in combinations(w,2)))
                signed = sum(1 if x['exposure_rank']<y['exposure_rank'] else -1 for x,y in combinations(w,2))
                self.assertAlmostEqual(signed/153,r[end+'_tau'])
        self.assertEqual([x['infimum'] for x in self.s['sign_boundary']],['31/250','22/61'])
        for r in self.s['strict_ranges']:
            if r['case']=='at_boundary':
                self.assertGreater(r['min_tau'],0)
            if r['case']=='after_boundary':
                self.assertLess(r['min_tau'],0)

    def test_motive_endpoints_and_stress(self):
        # All feasible joint tables in tenths of a percentage point.
        cells = [508-i-d for i,d in product(range(96),range(82)) if 0<=508-i-d<=824]
        r = self.tab['overlap'][0]
        self.assertEqual((10*r['intersection_lo'],10*r['intersection_hi']),(min(cells),max(cells)))
        self.assertEqual(r['unchanged_given_motive_lo'],F(100*332,508))
        self.assertEqual(r['no_drop_given_motive_lo'],F(100*427,508))
        self.assertEqual(self.tab['overlap'][-1]['intersection_lo'],F('23.05'))

    def test_flow_and_hours(self):
        r = self.tab['stock'][0]
        self.assertEqual(r['unexplained_hi']+r['change_lo'],603307)
        for end,g in [('lo',F('0.085')),('hi',F('0.095'))]:
            self.assertEqual(5079078/(5079078-r['change_'+end])-1,g)
        j = self.tab['japan'][0]
        for corr,k in [(-1,'se_min'),(1,'se_max')]:
            self.assertEqual(1+F('.585')**2+2*corr*F('.585'),j[k]**2)
        self.assertLess(j['abs_t_max'],F('.61'))

    def test_task_environment(self):
        r = self.tab['task_thresholds']
        self.assertEqual([x['rows'] for x in r],[7594-2419,1103+105,105])
        self.assertEqual([x['published_time_pct_approx'] for x in r],[34,11,1])
        self.assertTrue(all(x['total_rows']==18796 for x in r))

    def test_rebuild_tables(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as folder:
            p = Path(folder)
            a.export(p)
            strict.export(p)
            ref = ROOT/'tables'
            self.assertEqual(sorted(x.name for x in ref.glob('*.csv')),sorted(x.name for x in p.glob('*.csv')))
            for f in p.glob('*.csv'):
                self.assertEqual(f.read_bytes(),(ref/f.name).read_bytes(),f.name)

    @unittest.skipUnless(os.getenv('ROBOT_INPUTS'),'Set ROBOT_INPUTS for the three raw public files.')
    def test_original_files(self):
        buf = io.StringIO()
        csv.writer(buf,lineterminator='\n').writerows(construct.reconstruct(Path(os.environ['ROBOT_INPUTS'])))
        self.assertEqual(buf.getvalue().encode(),(ROOT/'exposure.csv').read_bytes())


if __name__=='__main__':
    unittest.main()
