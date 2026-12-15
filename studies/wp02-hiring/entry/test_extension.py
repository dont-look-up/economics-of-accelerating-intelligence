"""Independent arithmetic and finite support checks against the released files."""
from fractions import Fraction as F
import csv
import itertools
import math
import unittest
from pathlib import Path
from smoothing import Shares, Failure

ROOT=Path(__file__).resolve().parent


def rows(filename):
    with (ROOT/filename).open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))


Y={r['date']:{k:F(t) for k,t in r.items() if k!='date'} for r in rows('canada.csv')}
MONTHS=list(Y)
H=F('0.05')


def stack(g,a,i,j,w):
    # Calculate by time-specific contrasts, independently of extend.py.
    def age(t):
        h=Y[MONTHS[t]]
        return (h['y_'+g]-h[a+'_'+g])-(h['y_le']-h[a+'_le'])
    return sum(age(j-r)-age(i-r) for r in range(0,w,6))/(w//6)


class ConstraintTests(unittest.TestCase):
    def test_exhaustive(self):
        # Every candidate of a four-period integer system. Check overlapping,
        # disjoint and zero changes for every fully constrained feasible display.
        points=list(itertools.product(range(4),repeat=4))
        designs=checks=0
        for h in itertools.product(range(4),repeat=3):
            for rad in [0,1]:
                good=[a for a in points if all(abs(a[j]+a[j+1]-2*d)<=2*rad for j,d in enumerate(h))]
                args=dict(ceiling=3,width=2,rad=rad)
                if not good:
                    with self.assertRaises(Failure) as exc:
                        Shares([0,*h],**args)
                    cycle=exc.exception.cycle
                    self.assertLess(sum(r[2] for r in cycle),0)
                    self.assertTrue(all(x[1]==y[0] for x,y in zip(cycle,cycle[1:]+cycle[:1])))
                    continue
                graph=Shares([0,*h],**args)
                other=Shares(h,leading=True,**args)
                designs+=1
                for i,j in itertools.combinations_with_replacement([1,2,3],2):
                    for k in range(1,i+2):
                        v=[sum(z[j-k+1:j+1])-sum(z[i-k+1:i+1]) for z in good]
                        target=(F(min(v),20*k),F(max(v),20*k))
                        self.assertEqual(graph.interval(i,j,k,True)[0],target)
                        self.assertEqual(other.interval(i-1,j-1,k),target)
                        checks+=1
        self.assertGreater(designs,50)
        self.assertGreater(checks,900)

    def test_bad_windows(self):
        graph=Shares([1]*6)
        with self.assertRaises(ValueError):
            graph.interval(2,3,4)
        with self.assertRaises(ValueError):
            graph.interval(2,6,1)
        with self.assertRaises(ValueError):
            graph.interval(2,1,1)

    def test_witnesses(self):
        paths=rows('results/witnesses.csv')
        self.assertEqual(len(paths),96)
        goals={(r['series'],r['months'],t):F(r[t+'_pp']) for r in rows('results/margins.csv')
               if r['floor_pct']==r['leading']=='0' for t in ['min','max']}
        self.assertEqual(len(goals),96)
        for r in paths:
            tag=(r['series'],r['months'],r['goal'])
            k=int(r['months'])
            v=[int(r[month]) for month in MONTHS]
            self.assertTrue(0<=min(v)<=max(v)<=2000)
            target=[int(Y[m][tag[0]]*120) for m in MONTHS]
            for j in range(5,len(v)):
                self.assertLessEqual(abs(sum(v[j-5:j+1])-target[j]),6)
            self.assertEqual(F(sum(v[-k:])-sum(v[203-k:203]),20*k),goals.pop(tag))
        self.assertFalse(goals)

    def test_output_support(self):
        self.assertEqual(rows('results/failures.csv'),[])
        series=rows('results/windows.csv')
        self.assertEqual(len(series),1056)
        look={(r['start'],r['months'],r['group'],r['ref'],r['floor_pct'],r['leading']):
              (F(r['min_pp']),F(r['max_pp'])) for r in series}
        self.assertEqual(len(look),1056)
        for r in series:
            i,j=MONTHS.index(r['start']),MONTHS.index(r['end'])
            self.assertTrue(j-i==45 and 192<=i<=202)
            g,a,s,k=r['group'],r['ref'],r['start'],r['months']
            lo,hi=F(r['min_pp']),F(r['max_pp'])
            self.assertEqual(r['status'],'feasible')
            self.assertLessEqual(lo,hi)
            if int(k)%6==0:
                center=stack(g,a,i,j,int(k))
                self.assertEqual(F(r['center_pp']),center)
                self.assertGreaterEqual(lo,center-8*H)
                self.assertLessEqual(hi,center+8*H)
            else:
                self.assertEqual(r['center_pp'],'')
            if r['floor_pct']=='0':
                ll,uu=look[s,k,g,a,'-100',r['leading']]
                self.assertTrue(ll<=lo<=hi<=uu)
            if r['leading']=='1':
                ll,uu=look[s,k,g,a,r['floor_pct'],'0']
                self.assertTrue(ll<=lo<=hi<=uu)

    def test_individual_bounds_sum(self):
        margins=rows('results/margins.csv')
        lookup={(r['months'],r['floor_pct'],r['leading'],r['series']):
                (F(r['min_pp']),F(r['max_pp'])) for r in margins}
        self.assertEqual(len(lookup),192)
        for r in rows('results/windows.csv'):
            if r['start']!='2022-11':
                continue
            a,g=r['ref'],r['group']
            def val(t,k):
                return lookup[r['months'],r['floor_pct'],r['leading'],t+'_'+k]
            corners=[y+ol-yl-o for y,ol,yl,o in itertools.product(
                        val('y',g),val(a,'le'),val('y','le'),val(a,g))]
            self.assertEqual((min(corners),max(corners)),(F(r['min_pp']),F(r['max_pp'])))


class TableTests(unittest.TestCase):
    def test_scales(self):
        seq=rows('results/fixed45.csv')
        self.assertEqual(len(seq),66)
        def close(x,y):
            if x is None:
                self.assertEqual(y,'')
            else:
                self.assertLess(abs(x-F(y)),F('0.00000006'))
        for r in seq:
            s,t,g,a=r['start'],r['end'],r['group'],r['ref']
            vals=[Y[d][b+'_'+c] for d,b,c in itertools.product([s,t],['y',a],[g,'le'])]
            def metric(v):
                lhs=v[4]*v[1]*v[2]*v[7]
                rhs=v[0]*v[5]*v[6]*v[3]
                return (lhs/rhs-1)*100 if rhs else None
            close(metric(vals),r['ratio_pct'])
            candidates=[metric(v) for v in itertools.product(
                *[(max(F(0),b-H),min(F(100),b+H)) for b in vals])]
            good=[q for q in candidates if q is not None]
            close(min(good),r['ratio_lo'])
            close(max(good) if len(good)==256 else None,r['ratio_hi'])

    def test_annual_scale(self):
        d=rows('results/annual_scale.csv')
        self.assertEqual(len(d),66)
        for r in d:
            g,a=r['group'],r['ref']
            trial=[]
            for bias in [0,-1,1]:
                def ratio(i,b):
                    sign=bias if b==a else -bias
                    sign=sign if i==MONTHS.index(r['start']) else -sign
                    def rate(k,z):
                        return sum(max(F(0),Y[MONTHS[j]][b+'_'+k]+z*H) for j in [i,i-6])/2
                    return rate(g,sign)/rate('le',-sign)
                def balance(t):
                    return ratio(t,'y')/ratio(t,a)
                trial.append(100*(balance(MONTHS.index(r['end']))/balance(MONTHS.index(r['start']))-1))
            for k,est in zip(['ratio_pct','ratio_lo','ratio_hi'],trial):
                self.assertLess(abs(F(r[k])-est),F('0.00000006'))
        for g,neg in [('code',11),('helc',8),('hehc',10)]:
            self.assertEqual(sum(F(r['ratio_hi'])<0 for r in d if r['ref']=='m' and r['group']==g),neg)
            self.assertEqual(sum(F(r['ratio_hi'])<0 for r in d if r['ref']=='o' and r['group']==g),0)

    def test_entry(self):
        seq=rows('results/entry_factors.csv')
        self.assertEqual(len(seq),20)
        for r in seq:
            a,b=(Y[t]['y_'+r['group']] for t in ['2022-11','2026-08'])
            denominator=F(r['employee_index'])/100
            for key,err in zip(['lower','break_even','upper'],[-H,0,H]):
                self.assertLess(abs((a+err)/(b-err)/denominator-F(r[key])),F('0.00000006'))

    def test_history(self):
        recent=rows('results/fixed45.csv')
        early=rows('results/history45.csv')
        self.assertEqual(len(early),942)
        for r in early+recent:
            i,j=MONTHS.index(r['start']),MONTHS.index(r['end'])
            self.assertEqual(j-i,45)
            self.assertEqual(F(r['T_pp']),stack(r['group'],r['ref'],i,j,6))
        ys=rows('results/chronology.csv')
        later=rows('results/later.csv')
        self.assertEqual((len(ys),len(later)),(576,66))
        for r in ys+later:
            i,j=MONTHS.index(r['start']),MONTHS.index(r['end'])
            pair=[stack(r['group'],a,i,j,12) for a in 'mo']
            self.assertEqual(pair,[F(r['T_m']),F(r['T_o'])])
            self.assertEqual(max(pair)+8*H,F(r['upper_both']))
            if 'gap' in r:
                self.assertTrue(12<=j-i<=33 and i-11>202 and j==247)
                self.assertEqual(min(pair)-8*H,F(r['lower_both']))
            else:
                self.assertEqual(j-i,45)
        yc=[r for r in ys if r['group']=='code']
        flags=[F(r['upper_both'])<0 for r in yc]
        self.assertEqual((sum(flags[:146]),sum(flags[146:-11]),sum(flags[-11:])),(6,5,11))
        self.assertEqual(yc[-16]['start'],'2021-08')
        self.assertTrue(all(flags[-16:]) and not flags[-17])
        self.assertEqual(sum(F(r['upper_both'])<0 for r in later if r['group']=='code'),14)
        for g in ('code','hehc','helc'):
            selected=[r for r in ys if r['group']==g]
            for period,index in [('prior',slice(0,146)),('focus',slice(-11,None))]:
                v=[F(r['upper_both']) for r in selected[index]]
                checks=[max(v[i:i+11]) for i in range(len(v)-10)]
                published=[r for r in rows('results/runs.csv') if r['group']==g and r['period']==period]
                self.assertEqual(checks,[F(r['max_upper']) for r in published])
                self.assertEqual([b<0 for b in checks],[bool(int(r['all_negative'])) for r in published])

    def test_decomposition(self):
        for r in rows('results/halves.csv')+rows('results/cells.csv'):
            s,u,t,v=[F(r[k]) for k in ('may22','nov22','feb26','aug26')]
            self.assertEqual(F(r['annual']),(t+v-s-u)/2)
            self.assertEqual(F(r['late']),v-u)
            self.assertEqual(F(r['early']),t-s)
            self.assertEqual(F(r['baseline_shift']),(u-s)/2)
            self.assertEqual(F(r['endpoint_shift']),(t-v)/2)

    def test_published(self):
        src={r['id']:r for r in rows('comparisons.csv')}
        for r in rows('results/published_gaps.csv'):
            u,v=src[r['left']],src[r['right']]
            s=F(u['se'])+F(v['se'])
            z=F(r['z'])
            d=F(u['beta'])-F(v['beta'])
            self.assertEqual(d,F(r['gap']))
            self.assertEqual(s,F(r['se_max']))
            self.assertEqual(F(r['hi_outer']),d+F('.001')+z*(s+F('.001')))
            self.assertEqual(F(r['lo_outer']),d-F('.001')-z*(s+F('.001')))
        x={r['diagnostic']:float(r['value']) for r in rows('results/published_checks.csv')}
        self.assertAlmostEqual(x['US_stock_relative_pct'],100*(.89/1.10-1))
        self.assertAlmostEqual(x['US_Q5_min_pct'],100*math.expm1(-.068))
        self.assertAlmostEqual(x['BR_required_end_share_pct']*167/194,21)
        self.assertAlmostEqual(x['US_event_lo'],-2.264)
        self.assertAlmostEqual(x['US_event_hi'],1.264)


if __name__=='__main__':
    unittest.main()
