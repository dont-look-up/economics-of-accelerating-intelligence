import unittest
from relief import *


def ledger(z,u,weight,smooth):
    budget=.15*z.collect
    places=budget*u*.90
    old=places*z.use*z.prior
    new=places*z.use-old
    joint=old*z.overlap
    types=[(joint,True,True),(old-joint,True,False),
           (A-joint,False,True),(Q-A-old+joint,False,False)]
    assert all(t[0]>=-1e-12 for t in types)
    free, paid, reserves, spend = 0,0,0,0
    for t in range(1,H+1):
        reserves+=budget
        spend+=places+u*budget*.10
        reserves-=u*budget
        gross=(1-u)*budget*H/(H-z.wait) if t>z.wait else 0
        transfer=.92*gross/M
        reserves-=gross
        spend+=.08*gross+A*transfer+(1-Q)*F*transfer
        assert reserves>=-1e-12
        if smooth:
            paid+=transfer
        else:
            free+=sum(m*min(1,w+c*transfer) for m,w,c in types)
    assert abs(reserves)<1e-12 and abs(spend-budget*H)<1e-12
    if smooth:
        free=sum(m*min(H,H*w+c*paid) for m,w,c in types)
    return free+weight*H*new*(1-z.displacement)


class Check(unittest.TestCase):
    def test_bookkeeping(self):
        for z,w,s in product(states(),(0,.5,1,2),(False,True)):
            for u in (0,.05,.5,1,z.knot(s)):
                self.assertAlmostEqual(ledger(z,u,w,s),z.gain(u,w,s))
            t=z.threshold(s)
            self.assertAlmostEqual(z.gain(1,t,s),z.gain(0,t,s))

    def test_idle_service(self):
        z=Case(1,6,0,.75,.75,.55)
        self.assertAlmostEqual(z.gain(1,2),0)
        self.assertAlmostEqual(z.oracle(2,False)[0],z.gain(0,2))

    def test_frontier(self):
        for s,w in product((False,True),(0,.5,1,2)):
            for cases in (states(),[z for z in states() if z.wait==0],
                          [z for z in states() if z.displacement==0]):
                result=solve(cases,w,s)
                oracle={z:z.oracle(w,s)[0] for z in cases}
                def gap(u):
                    values=[best-z.gain(u,w,s) for z,best in oracle.items()]
                    assert min(values)>-1e-9
                    return max(values)
                self.assertAlmostEqual(gap(result['u']),result['regret'])
                grid=min(gap(i/1000) for i in range(1001))
                self.assertGreaterEqual(grid+1e-9,result['regret'])
                self.assertLessEqual(grid,result['regret']+.01)

    def test_archive(self):
        for file,rows in tables().items():
            with (BASE/file).open() as f:
                saved=list(csv.DictReader(f))
            self.assertEqual(len(saved),len(rows))
            for a,b in zip(saved,rows):
                for key,val in b.items():
                    if isinstance(val,str): self.assertEqual(a[key],val)
                    else: self.assertAlmostEqual(float(a[key]),val,9)

if __name__=='__main__':
    unittest.main()
