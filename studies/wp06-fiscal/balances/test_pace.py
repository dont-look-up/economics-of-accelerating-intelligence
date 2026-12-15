import csv
import math
import unittest
import fiscal_pace as f


class FiscalTests(unittest.TestCase):
    def test_baseline(self):
        for c in f.cases():
            state, obs = f.step(c,(0,0,0),0)
            self.assertEqual(state,(0,0,0))
            self.assertEqual(obs[3],0)
            self.assertAlmostEqual(obs[8],f.Y*(1-c.claim_ratio))

    def test_local_response(self):
        for c in f.cases():
            eps=1e-7
            now=f.step(c,(eps,0,0),0)[0][0]/eps
            lag=f.step(c,(eps,eps,0),0)[0][0]/eps-now
            self.assertAlmostEqual(now,1+f.I+c.eta*f.B-f.K*(1-c.levy_lag))
            self.assertAlmostEqual(lag,-f.K*c.levy_lag)

    def test_jury_and_envelope(self):
        for c in f.cases():
            h,b,_=f.REGIMES[c.regime]
            k=f.K*(1-h*c.worker_incidence)
            A=1+f.I+c.eta*(f.B+f.CAP)
            self.assertTrue(A-1 < k < 1 and A*A>4*k)
            self.assertLess(1.1*(f.F+(b+h)*f.Y)*c.D/(1-f.RHO),f.CAP)
        # A stable immediate rule can destabilize after one period of delay.
        A,k=1.013,1.05
        self.assertLess(abs(A-k),1)
        self.assertGreater(math.sqrt(k),1)
        self.assertLess(A*A,4*k)

    def test_no_default_benchmark(self):
        c=f.Case(.03,.054,'private',0.,0,0.)
        x=f.run(c,20)
        self.assertAlmostEqual(x['area'],c.D*f.F/(1-f.RHO)/(f.K-f.I))

    def test_replay_and_contrasts(self):
        with (f.BASE/'synthetic_pace.csv').open() as fp:
            archived=list(csv.DictReader(fp))
        fresh=list(f.records())
        self.assertEqual(len(fresh),480)
        self.assertEqual(len(fresh),len(archived))
        for row,old in zip(fresh,archived):
            for key,val in row.items():
                if key=='regime':
                    self.assertEqual(val,old[key])
                else:
                    self.assertAlmostEqual(val,float(old[key]),places=10)
        for a,b in zip(fresh[::2],fresh[1::2]):
            gap=lambda key:a[key]-b[key]
            self.assertAlmostEqual(gap('transfer'),0)
            self.assertAlmostEqual(gap('area')*(f.K-f.I-a['eta']*f.B),
                                   gap('calls')+gap('convex_cost'))
            if a['clipped']==0 and b['clipped']==0:
                self.assertGreaterEqual(gap('area'),-1e-10)
            if a['regime'] in ('insurance','private') and a['eta']==0:
                self.assertAlmostEqual(gap('area'),0)

    def test_infeasible_break(self):
        c=f.Case(.1,.054,'late',.5,1,.004)
        with self.assertRaises(ArithmeticError):
            f.step(c,(f.CAP,0,.4),.2)

    def test_calendar(self):
        c=f.Case(.30,.054,'guarantee',.5,1,.004)
        areas=[]
        for offset in (0,8,16):
            state=(0,0,0)
            path=[]
            for t in range(20):
                state,obs=f.step(c,state,c.D/4 if offset<=t<offset+4 else 0)
                path.append(obs[0])
            areas.append(sum(path)-f.run(c,20)['area20'])
        self.assertGreater(areas[0],0)
        self.assertLess(areas[-1],0)

if __name__=='__main__':
    unittest.main()
