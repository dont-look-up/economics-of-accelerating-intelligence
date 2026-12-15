"""Check reported contrasts directly from generated files. No fitting."""
from collections import Counter
import unittest
import arrears as a


def rows(file):
    return a.read(a.ROOT/file)


def sample(data,**params):
    return [r for r in data if all(r[k]==str(v) for k,v in params.items())]


class ReadoutTests(unittest.TestCase):
    def test_collection_table(self):
        core=rows('synthetic_pace.csv')
        pairs=rows('pair_bounds.csv')
        for loss,all_workers,paired in [(0.1,1.30988,-.00783),(.3,-4.05979,-.07044)]:
            pool=sample(core,D=loss,regime='guarantee',claim_ratio=.054,
                        worker_incidence=0.,levy_lag=0,eta=0.)
            area={r['quarters']:float(r['area']) for r in pool}
            self.assertEqual(round(area['4']-area['20'],5),all_workers)
            observed=sample(pairs,D=loss,claim_ratio=.054,sorting='independent',
                            timing='rank_independent')
            self.assertEqual(len(observed),1)
            self.assertEqual(round(float(observed[0]['gap']),5),paired)

    def test_grid_count(self):
        r=rows('arrears/contrast.csv')
        categories=Counter((float(x['gross_area'])>1e-9)-(float(x['gross_area'])<-1e-9) for x in r)
        self.assertEqual(categories,Counter({1:348,0:18,-1:66}))
        opp=[x for x in r if float(x['gross_area'])< -1e-9 and float(x['max_sale'])>1e-9]
        self.assertEqual(len(opp),22)

    def test_large_placement(self):
        conditions=dict(finance='advance',eta=.004,maturity=20,claim=.054,D=.3,writeoff=.1)
        p=sample(rows('arrears/path.csv'),**conditions)
        full=sample(rows('arrears/histories.csv.xz'),**conditions)
        r=sample(rows('arrears/contrast.csv'),**conditions)[0]
        self.assertEqual(round(float(r['gross_area']),2),-7.66)
        for n,t,sale in [(4,3,.1331),(20,21,.1243)]:
            seq=sample(p,n=n)
            peak=max(seq,key=lambda v:float(v['new']))
            self.assertEqual(int(peak['t']),t)
            self.assertEqual(round(float(peak['new']),4),sale)
            self.assertEqual(peak['new'],sample(full,n=n)[0]['max_sale'])
            for j,point in enumerate(seq):
                self.assertEqual(float(point['redeem']),.1 if j<20 else float(seq[j-20]['new']))

    def test_mid_and_long_windows(self):
        traj=rows('trajectory.csv')
        self.assertEqual(min(int(v['N']) for v in traj if float(v['area'])<0),34)
        data=sample(rows('arrears/calendar.csv'),finance='advance',eta=0,maturity=1,D=.3)
        actual={r['n']:round(float(r['stock_area']),3) for r in data if r['align']=='start'}
        self.assertEqual(actual,dict(zip(['2','4','8','20','40','80'],
                                        [11.600,12.322,13.474,16.992,16.513,7.841])))
