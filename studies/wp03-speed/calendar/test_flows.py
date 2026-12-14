import csv
import hashlib
from itertools import permutations
from math import fsum
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import flows as f
import selection as s
import run
import fetch

I=((1,0,0),(0,1,0),(0,0,1))
E=((1,0,0),)*3
Q=((.8,.1,.1),(.2,.6,.2),(.1,.1,.8))


def read(p):
    with p.open(encoding='utf-8') as file:
        return list(csv.DictReader(file))


class Calendar(unittest.TestCase):
    def test_vintage(self):
        saved=f.HERE/'data/flows.csv'
        self.assertEqual(hashlib.sha256(saved.read_bytes()).hexdigest(),
                         '4c62726f9d2b7f00060176e8d7dae3206a16d196fbc2ac8c3da4d050b12830b2')
        r=f.entries()
        self.assertEqual(len(r),440)
        self.assertNotIn('2025-11',r)
        self.assertNotIn('2025-10',r)
        # BLS recent-month release 4 December 2026, SA, both sexes, Oct to Nov.
        self.assertEqual(r['2026-11'],((157763,1170,4642),(1484,3975,1607),(4351,1695,98732)))
        self.assertEqual(len(read(f.HERE/'data/manifest.csv')),9)
        self.assertEqual(fetch.decode('observation_date,XX\n2024-01-01,10.0\n2024-02-01,\n'),
                         ('XX',{'2024-01':'10','2024-02':'.'}))
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'bad.csv'
            p.write_text(saved.read_text().replace('113650','-123',1))
            self.assertRaises(ValueError,f.entries,p)

    def test_rows(self):
        self.assertRaises(ValueError,f.normalize,(0,0,0))
        self.assertRaises(ValueError,f.normalize,(4,-1,0))
        self.assertRaises(ValueError,f.check,((1,1,1),*I[1:]))
        self.assertRaises(ValueError,f.shift,(.9,.05,.05),1.5)
        self.assertEqual(f.shift((.5,.4,.1),2),(1,0,0))
        self.assertEqual(f.pooled([I,tuple(tuple(3*x for x in row) for row in E)])[1],(.75,.25,0))

    def test_constant(self):
        for p in (0.,.1,.5,1.):
            ps=[(I[0],(p,1-p,0.),I[2])]*119
            expected=fsum((1-p)**t for t in range(60))
            wait,stats=f.precompute(ps)
            self.assertAlmostEqual(stats[60][0][0],expected)
            self.assertAlmostEqual(stats[60][0][4],(1-p)**59)
            for d,alignment,delta,_,fast,err in f.contrasts(wait,stats,0,60):
                self.assertAlmostEqual(delta[0],0)
                self.assertLess(err,1e-12)
                self.assertAlmostEqual(fast[5],fsum((1-p)**t for t in range(d))/d)

    def test_exit_misclassified(self):
        leave=(I[0],I[2],I[1])
        wait,u,n,net=f.life([leave]*4,0,4)
        self.assertEqual(wait,[1]*4)
        self.assertEqual(net,wait)
        self.assertEqual(u,[1,0,1,0])
        self.assertEqual(n,[0,1,0,1])
        self.assertEqual(f.life([leave]*4,0,4,True)[0],[1,0,0,0])

    def test_calendar_boundary(self):
        self.assertEqual(f.offset_for(12,'midpoint'),24)
        self.assertEqual(f.offset_for(6,'end'),54)
        self.assertEqual(f.life([E,I,E],0,3)[0],[1,1,0])
        self.assertRaises(ValueError,f.life,[I]*60,1)
        w,st=f.precompute([I]*119)
        self.assertEqual(len(w),60)
        self.assertRaises(ValueError,f.schedule,w,st,0,12,49,60)
        self.assertEqual(f.schedule(w,st,0,12,48,60)[1][-1],1/12)
        self.assertEqual(f.schedule(w,st,0,12,24,24)[1][-1],0)

    def test_no_lookahead(self):
        dates=f.months('2017-01','2018-03')
        a=list(f.forecasts([I]*15,dates))
        b=list(f.forecasts([I]*12+[E]*3,dates))
        self.assertEqual([x['forecast_ue'] for x in a[:4]],[x['forecast_ue'] for x in b[:4]])
        self.assertTrue(all(x['latest_input']<x['month'] for x in b))
        self.assertEqual([x['forecast_ue'] for x in b if x['method']=='train'],[0]*3)
        self.assertEqual([x['forecast_ue'] for x in b if x['method']=='lag_1'],[0,100,100])
        self.assertRaises(ValueError,lambda:list(f.forecasts([I]*14,dates[:-2]+dates[-1:])))

    def test_independent(self):
        with tempfile.TemporaryDirectory() as td:
            subprocess.run([sys.executable,str(f.HERE/'review/review.py')],cwd=td,check=True,
                           stdout=subprocess.PIPE)
            for key,mainfile in (('comparison','primary'),('forecast','loss')):
                ans=read(Path(td)/(key+'.csv'))
                archived=read(f.HERE/'review'/(key+'.csv'))
                main=read(f.HERE/'results'/(mainfile+'.csv'))
                self.assertEqual(len(ans),len(archived))
                self.assertEqual(len(ans),len(main))
                for i,row in enumerate(ans):
                    for k,v in row.items():
                        try:
                            self.assertAlmostEqual(float(v),float(archived[i][k]),delta=f.EPS)
                        except ValueError:
                            self.assertEqual(v,archived[i][k])
                    if key=='comparison':
                        self.assertEqual(row['start'],main[i]['start'])
                        for tag,metric in [('','wait'),('direct_','exit_as_job'),('unrestricted_','net')]:
                            for kind in ('gap','fast','slow'):
                                field=metric+'_'+kind if tag=='direct_' else kind+'_'+metric
                                self.assertAlmostEqual(float(row[tag+kind]),float(main[i][field]),delta=f.EPS)
                    else:
                        method={'train':'train','lag':'lag_1','year':'lag_12','quarter':'lag_3'}[row['method']]
                        period={'all':'test','early':'pre','pandemic':'shock','late':'later'}[row['period']]
                        match,=[x for x in main if x['method']==method and x['period']==period]
                        for x,y in zip(('months','UE_MAE_pp','UE_RMSE_pp','matrix_MAE_pp'),
                                       ('n','ue_mae','ue_rmse','two_rows_mae')):
                            self.assertAlmostEqual(float(row[x]),float(match[y]),delta=f.EPS)

    def test_run(self):
        run.run()


class Selection(unittest.TestCase):
    def test_tv(self):
        # On an integer simplex all vertices are on this grid when the
        # row and radius are multiples of one tenth.
        grid=[(i/10,j/10,(10-i-j)/10) for i in range(11) for j in range(11-i)]
        for row in ((.1,.2,.7),(0.,1.,0.),(.3,.4,.3)):
            for v in permutations([0,2,7]):
                def value(q):
                    return fsum(x*y for x,y in zip(q,v))
                for r in [0,.1,.3,.7,1]:
                    valid=[value(q) for q in grid if fsum(abs(x-y) for x,y in zip(row,q))<=2*r+1e-12]
                    for up in (False,True):
                        self.assertAlmostEqual(value(s.vertex(row,v,r,up)),(max if up else min)(valid))

    def test_overlap(self):
        self.assertEqual(s.signed_bounds([1]*60,[6]*60),[(-4,4)])
        self.assertRaises(ValueError,s.vertex,Q[0],(0,1,1),1.1,True)

    def test_small(self):
        # After the first U->N, a choice is possible at each of two dates.
        p=(I[0],I[2],(.5,.5,0))
        choices=((1,0,0),(.5,.5,0), (0,1,0), (.5,0,.5),(0,.5,.5))
        ref=[fsum(f.life([p,p,(I[0],I[2],q),(I[0],I[2],r)],0,4)[0]) for q in choices for r in choices]
        for up in (False,True):
            self.assertAlmostEqual(s.continuation([p]*4,.5,up,4,True)[0],(max if up else min)(ref))

    def test_run(self):
        s.experiment()
