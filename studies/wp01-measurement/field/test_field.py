"""Tests additional to the inherited survey and acceptance suites."""
import csv
from fractions import Fraction as Q
from itertools import combinations, product
import unittest
import json

import destinations as d
import extensions as e
import lp
import quality as a
import reading


def table(name):
    with (d.ROOT/'results'/name).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


class Optimization(unittest.TestCase):
    def test_two_variables(self):
        # Enumerate all 2D vertices by intersecting constraint lines.
        for b1,b2,c0,c1 in product((1,3),(2,4),(-2,3),(0,5)):
            A=[[1,2],[3,1],[1,-1]]
            b=[b1,b2,0]
            lines=[(r[0],r[1],h) for r,h in zip(A,b)]+[(-1,0,0),(0,-1,0)]
            vertices=[]
            for (p,q,r),(u,v,w) in combinations(lines,2):
                det=p*v-u*q
                if not det: continue
                x,y=Q(r*v-w*q,det),Q(p*w-u*r,det)
                if all(i*x+j*y<=h for i,j,h in lines):
                    vertices.append(c0*x+c1*y)
            self.assertEqual(lp.optimize([c0,c1],A,b)[0],max(vertices))

    def test_unbounded_and_invalid(self):
        with self.assertRaises(ValueError): lp.optimize([1],[[-1]],[0])
        with self.assertRaises(ValueError): lp.optimize([1],[[1]],[-1])
        for x,y in [(2,1),(1,0),(0,1),(-1,1),(0,-1)]:
            with self.assertRaises(ValueError): lp.check([1],[[1]],[1],[x],[y])

    def test_support(self):
        # Recover extrema directly from the four frequencies and three codes.
        cells=e.expanded(['one'])
        for idx,divisors in enumerate(((65,Q(65,3)),(5,),(1,))):
            for top,brackets in ((0,(Q(15,2),Q(75,2))),(1,(90,))):
                expected=[Q(26*m,j) for j,m in product(divisors,brackets)]
                actual={v.y for v in cells if v.top==top and v.any and v.frequency==idx}
                self.assertEqual(actual,{min(expected),max(expected)})
        self.assertEqual(set(d.SUPPORT),{(0,3),(0,975),(1,36),(1,2340)})

    def test_formula_and_zero_group(self):
        data=d.load()
        lo,hi=d.direct(data['all'],'different')
        self.assertEqual(lo,Q('0.277075'))
        self.assertGreater(hi,Q('.999'))
        bad=dict(data['all'],time=300)
        with self.assertRaises(ValueError): d.direct(bad,'different')
        model=d.build({'all':bad},'different',0,'row','all')
        self.assertIsNone(d.solve(*model,'lo')[0])
        self.assertIsNone(d.solve(*model,'hi')[0])

    def test_primary_witness(self):
        # Recompute rates in minutes and person mass from reported endpoints,
        # without the LP matrices. Non-target overlap is unrestricted.
        data=d.load()
        r=next(x for x in table('destination.csv') if (x['target'],x['widening'],x['restriction'])
               ==('different','1','all'))
        for end in ('lo','hi'):
            selected=[x for x in table('witness.csv') if x['end']==end]
            def amount(x,k): return Q(x['user_mass'])*Q(x[k])
            tot=sum(amount(x,'minutes') for x in selected)
            self.assertEqual(sum(Q(x['user_mass']) for x in selected),1)
            self.assertEqual(sum(Q(x['coded_minute_share']) for x in selected),1)
            for x in selected:
                self.assertEqual(Q(x['coded_minute_share']),amount(x,'minutes')/tot)
            coded=sum(amount(x,'minutes')*int(x['selects_different']) for x in selected)
            self.assertAlmostEqual(float(100*coded/tot),
                        float(r['minimum_pct' if end=='lo' else 'maximum_pct']),8)
            for g,spec in data.items():
                local=[x for x in selected if g=='all' or g==x['group']]
                w=sum(Q(x['user_mass']) for x in local)
                if not w: continue
                n=sum(amount(x,'saver') for x in local)
                metrics={'saves':n/w,'top':sum(amount(x,'long') for x in local)/w,
                     'time':sum(amount(x,'minutes') for x in local)/(480*w),
                     'different':sum(amount(x,'selects_different') for x in local)/n}
                for key,value in metrics.items():
                    self.assertLessEqual(abs(1000*value-spec[key]),Q(1,2))
            for k in ('same','breaks','leisure'):
                implied=sum(data[x['group']][k]*amount(x,'saver') for x in selected)
                n=sum(amount(x,'saver') for x in selected)
                self.assertLessEqual(abs(implied/n-data['all'][k]),1)

    def test_infeasible_centers(self):
        w=a.solve_weights()
        self.assertEqual([x['group'] for x in w if Q(x['fraction'])<0],
                         ['software','legal','office'])
        self.assertEqual(sum(Q(x['fraction']) for x in w),1)
        bad={x['case'] for x in table('extensions.csv') if x['feasible']=='0'}
        self.assertEqual(bad,{'all_E3_0','all_E3_E2_0'})

    def test_nested_constraints(self):
        pts={(r['restriction'],r['widening']):[float(r[k]) for k in ('minimum_pct','maximum_pct')]
              for r in table('destination.csv') if r['target']=='different'}
        def nested(a,b):
            self.assertLessEqual(a[0],b[0])
            self.assertGreaterEqual(a[1],b[1])
        for t in ('row','single','all'):
            nested(pts[t,'1'],pts[t,'0'])
            nested(pts[t,'10'],pts[t,'1'])
        for u in ('0','1','10'):
            nested(pts['row',u],pts['single',u])
            nested(pts['single',u],pts['all',u])
        extra={row['case']:[float(row[k]) for k in ('minimum_pct','maximum_pct')]
               for row in table('extensions.csv') if row['feasible']=='1'}
        nested(pts['all','1'],extra['all_E3_1'])
        nested(extra['all_E3_1'],extra['all_E3_E2_1'])
        nested(extra['all_E3_E2_1'],extra['all_E3_E2_floor'])

    def test_isolated(self):
        major={k:{r['group'] for r in table('isolated.csv') if
               r['scale']==k and r['majority']=='1'} for k in ('0','1','10')}
        self.assertEqual(major['1'],{'marketing','software','hr'})
        self.assertEqual(major['10'],{'marketing'})


class Workflows(unittest.TestCase):
    def test_rounding(self):
        self.assertEqual(a.counts(True),[])
        self.assertEqual(a.counts(False),[(109,84,75)])
        self.assertEqual(int(1000*109/129),844)
        self.assertEqual(round(1000*109/129),845)

    def test_screening_table(self):
        for errors in range(1,10):
            for left in range(errors+1):
                inspected=[(errors-left+u)/10 for u in range(11-errors)]
                lo,rnd,hi=a.policies(errors/10,left/10)
                self.assertAlmostEqual(lo,min(inspected))
                self.assertAlmostEqual(hi,max(inspected))
                self.assertAlmostEqual(rnd*errors,errors-left)
        with self.assertRaises(ValueError): a.policies(.1,.12)

    def test_reversal(self):
        for arm in a.ARMS:
            sec,_,d,_=a.H[arm]
            e=1-a.H['control_correct']
            x=a.screen(sec/60,e,e+d,.10,15,30,0)
            self.assertLess(x['random'],0)
            self.assertGreater(x['ranked'],0)
            self.assertLessEqual(x['unrestricted_lo'],x['informative_lo'])
            self.assertGreaterEqual(x['unrestricted_hi'],x['informative_hi'])
            self.assertAlmostEqual(a.screen(sec/60,e,e+d,0,15,30,0)['random'],x['required_base'])

    def test_detection(self):
        rows={(r['arm'],r['level'],r['detection']):r for r in a.detection()}
        self.assertFalse(rows['overview','printed','3/4']['feasible'])
        self.assertTrue(rows['overview','count','3/4']['feasible'])
        self.assertEqual(rows['overview','count','3/4']['required'],'3/4')
        for arm in a.ARMS:
            sec,_,d,_=a.H[arm]
            err=1-a.H['control_correct']
            perfect=a.screen(sec/60,err,err+d,.10,15,30,0)
            for k in ('ranked','random'):
                self.assertAlmostEqual(perfect[k],rows[arm,'printed','1'][k])
            self.assertLess(rows[arm,'printed','9/10']['random'],0)
            self.assertGreater(rows[arm,'printed','9/10']['ranked'],0)

    def test_retry(self):
        rows={r['contrast']:r for r in a.linear()}
        self.assertLess(rows['F07.retrial.eligible_day']['normal_low'],0)
        self.assertAlmostEqual(rows['F07.retrial.eligible_hour']['normal_low'],.00148)

    def test_pointwise(self):
        old=json.loads((d.ROOT/'acceptance/checks.json').read_text())['H01']
        checks,rows,_=a.endpoints(a.audit()['compatible_probability'])
        for x in checks:
            if x['level']=='printed':
                self.assertAlmostEqual(x['break_even'],old[x['arm']]['break_even_min'])
                self.assertLess(x['joint_lower_zero'],x['fixed_lower_zero'])
        for r in rows:
            if r['level']!='printed': continue
            label='repair%d_review%d'%(r['repair'],r['increment'])
            self.assertAlmostEqual(r['low'],old[r['arm']][label]['outer95'][0])
            self.assertAlmostEqual(r['high'],old[r['arm']][label]['outer95'][1])
            self.assertLessEqual(r['simultaneous_low'],r['low'])
            self.assertGreaterEqual(r['simultaneous_high'],r['high'])

    def test_mixture(self):
        for row in a.standardize():
            for key,sgn in [('positive_below',-1),('negative_above',1)]:
                q=row[key]
                r=a.F['ratings']
                def corner(z): return r[z][0]+sgn*row['z']*r[z][1]
                self.assertAlmostEqual(q*corner('eligible')+(1-q)*corner('ineligible'),0)
        x=next(row for row in a.linear() if 'within_outlook' in row['contrast'])
        self.assertAlmostEqual(x['estimate'],-1.04)
        self.assertAlmostEqual(x['normal_high'],-.71072)

    def test_recall(self):
        data=reading.downstream()
        self.assertEqual(len(data),60)
        for r in data:
            core=r['duration']=='paper'
            if r['consensus_pct']==7.2 and r['recall_pct']==4.5:
                want=r['seconds']-46.8
                self.assertAlmostEqual(r['release_per_exam_seconds'],want)
                self.assertEqual(r['table_days_pct']>0,want>0)
            if r['consensus_pct']==7.2 and r['recall_pct']==3.2 and core:
                self.assertAlmostEqual(r['capacity_pct'],reading.execute()[0][0]['one_read_pct'])
            self.assertAlmostEqual(r['threshold_pct'],
                 r['recall_pct']+r['release_per_exam_seconds']/36)
            self.assertLess(abs(r['capacity_pct']-r['other_denominator_pct']),.0002)

    def test_clocks(self):
        rows,counts=reading.execute()
        self.assertEqual(counts['unassigned'],32)
        self.assertEqual(round(rows[0]['total_screen_days']),1177)
        self.assertEqual(round(rows[0]['one_read_pct'],2),4.62)
        for z in rows:
            self.assertAlmostEqual(z['total_screen_years'],2*z['one_read_years'])
            self.assertAlmostEqual(z['one_read_pct']*70.7/100,z['one_read_years'])


if __name__=='__main__':
    unittest.main()
