"""Protocol adversaries, sample coverage and regression tests."""
import csv
from itertools import product
import math
from pathlib import Path
import tempfile
import unittest

import analyze as a
import prepare

HERE=Path(__file__).resolve().parent


class TestPostings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cats,cls.cells,cls.bad=a.load()
        cls.common=sorted(set.intersection(*(set(xs) for xs in cls.cats.values())))
        cls.table=list(a.records(HERE/'results/windows.csv'))

    def stat(self,name='main',series='new',group=a.I):
        row,=[r for r in self.table if r['window']==name and r['series']==series and r['comparator']==group]
        return row

    def test_calendar(self):
        self.assertEqual(len(a.MONTHS),82)
        self.assertEqual(sum(sum(a.weekdays(m).values()) for m in a.MONTHS),2495)
        self.assertEqual(a.weekdays('2020-02')[5],5)
        self.assertEqual(a.weekdays('2020-02')[6],4)
        self.assertEqual(a.window('2026-09'),['2026-09','2026-10','2026-11'])
        with self.assertRaises(ValueError):
            a.window('2026-10')
        self.assertEqual(len(self.cells),82*550)
        self.assertEqual(len(self.common),27)
        self.assertEqual([k for k in a.MARKETS if a.D in self.cats[k]],['GB','US'])

    def test_scale_and_nonpositive(self):
        for v in ['0','123','100.0','10.19','-0.01','-5.8']:
            self.assertEqual(prepare.hundredths(v),round(float(v)*100))
        with self.assertRaises(ValueError):
            prepare.hundredths('1.111')
        self.assertEqual(len(self.bad),12)
        self.assertEqual(sum(r['days'] for r in self.bad),147)
        for r in self.bad:
            self.assertTrue(r['month'].startswith('2020'))
            self.assertEqual(r['series'],'new')
            self.assertNotIn(r['sector'],[a.S,a.I])
            self.assertIsNone(self.cells[r['market'],r['series'],r['sector'],r['month']])
            self.assertIsNone(a.delta(self.cells,r['market'],r['series'],r['sector'],[r['month']],a.END))

    def test_daily_vs_subsamples(self):
        for (_,_,_,m),values in self.cells.items():
            if values is not None:
                counts=a.weekdays(m)
                self.assertAlmostEqual(values[0],sum(counts[i]*values[i+1] for i in range(7))/sum(counts.values()),10)

    def test_independent_estimates(self):
        for name,value in [('main',-.3323444966),('pre',-.1694916727)]:
            v=self.stat(name)
            self.assertEqual((v['n'],v['negative']),('6','6'))
            self.assertAlmostEqual(float(v['dlog']),value,9)
            # Direct ratio of products from monthly levels, not the log implementation.
            b,e=a.NAMES[name]
            def raw(k,months):
                return math.prod([self.cells[k,'new',a.S,m][0]/self.cells[k,'new',a.I,m][0]
                                  for m in months])**(1/len(months))
            g=math.prod([raw(k,e)/raw(k,b) for k in a.MARKETS])**(1/6)
            self.assertAlmostEqual(100*(g-1),float(v['pct']),8)
        self.assertEqual(float(self.stat('reverse')['dlog']),-float(self.stat()['dlog']))

    def test_baseline_and_stability(self):
        for name,t,s in product(['main','pre'],a.SERIES,[a.I,a.C,a.F]):
            row=self.stat(name,t,s)
            self.assertEqual(int(row['n']),6)
            self.assertLess(float(row['loo_max_pct']),0)
        self.assertGreater(float(self.stat('2023base')['pct']),0)
        self.assertLess(float(self.stat('2023base')['software_pct']),0)
        self.assertEqual(int(self.stat('pre','new',a.D)['n']),2)
        self.assertGreater(float(self.stat('pre','new',a.D)['loo_max_pct']),0)
        self.assertEqual(a.percentile([1,1,2,3],1),25)

    def test_window_chain_identity(self):
        years=[float(self.stat('yoy_'+str(y))['dlog']) for y in range(2023,2027)]
        self.assertAlmostEqual(sum(years),float(self.stat()['dlog']),8)
        self.assertAlmostEqual(float(self.stat('2022q1base')['dlog']),
                               float(self.stat('pre')['dlog'])+float(self.stat()['dlog']),8)
        self.assertEqual(len(list(a.records(HERE/'results/rolling.csv'))),148)

    def test_discrete_lag_gap(self):
        # A hull can contain zero even if no discrete choice attains it.
        self.assertEqual(a.distance_to_zero([[-1,1],[0]]),.5)
        self.assertEqual(a.distance_to_zero([[3,4],[-4,9]]),0)
        cases=[[3,-4,-1],[6,1],[10,-5],[2,-7,11],[-1,0]]
        self.assertEqual(a.distance_to_zero(cases),min(abs(sum(v)) for v in product(*cases))/5)
        path=[r for r in a.records(HERE/'results/identified.csv')
              if r['lag']=='different' and r['window']=='pre' and r['log_cap']=='0']
        self.assertGreater(float(path[0]['upper_log']),0)
        self.assertLess(float(path[0]['lower_log']),0)
        self.assertEqual(path[0]['zero_attainable'],'0')
        self.assertLess(float(path[0]['smallest_log_cap_allowing_zero']),1e-6)

    def test_lag_enumeration(self):
        vals=a.timing(self.cells)
        for name in ('main','pre'):
            by_market=[[r['dlog'] for r in vals if r['window']==name and r['market']==k
                        and r['soft_lag']==r['install_lag']] for k in a.MARKETS]
            exact=[math.fsum(t)/6 for t in product(*by_market)]
            self.assertAlmostEqual(a.distance_to_zero(by_market),min(map(abs,exact)),12)
            self.assertAlmostEqual(min(exact),sum(map(min,by_market))/6,12)

    def test_replication(self):
        with tempfile.TemporaryDirectory() as folder:
            dest=Path(folder)
            a.run(dest)
            expected=HERE/'results'
            self.assertEqual({p.name for p in expected.iterdir() if p.suffix in ('.csv','.json')},
                             {p.name for p in dest.iterdir()})
            for file in dest.iterdir():
                self.assertEqual(file.read_bytes(),(expected/file.name).read_bytes(),file.name)


if __name__=='__main__':
    unittest.main()
