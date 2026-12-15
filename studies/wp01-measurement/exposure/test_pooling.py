"""Alternative finite checks for the hypothetical block restriction."""
from fractions import Fraction as F
from itertools import combinations,product
from collections import defaultdict
import os
import unittest
from inputs import ROOT, read, indexed, world_folder
from pooling import affordable,allocate


class MassTests(unittest.TestCase):
    def test_exhaustive_subsets(self):
        for n in [2,3,4]:
            S=set(range(n))
            for ww in product((1,3,10),repeat=n):
                w=dict(enumerate(ww))
                for t,base in [(F(70),F(35)),(F('33.3'),F('10.4')),(F(100),F(5))]:
                    for eligible in [S,S-{0}]:
                        feasible=[]
                        for k in range(len(eligible)+1):
                            for chosen in combinations(eligible,k):
                                # Alternative oracle. Necessary and sufficient total range.
                                low=sum(t*w[i] for i in chosen)
                                high=sum((100 if i in chosen or i not in eligible else t)*w[i] for i in w)
                                if low<=sum(ww)*base<=high:
                                    feasible.append(k)
                        taken=affordable(t,base,eligible,w)
                        self.assertEqual(max(feasible),len(taken))
                        candidate=allocate(t,base,eligible,w,taken)
                        self.assertEqual(sum(ww)*base,sum(w[i]*v for i,v in candidate.items()))
    def test_ledger(self):
        d=indexed(read(world_folder(os.environ.get('WP01_GLOBAL'))/'data/frame.csv'))
        baseline=[r for r in read(ROOT/'results/join.csv') if r['main']=='1']
        rates={r['code']:F(r['q2_26']) for r in baseline if r['marker']=='0'}
        x={r['code']:F(r['x']) for r in baseline}
        ledger=defaultdict(dict)
        for r in read(ROOT/'extension/allocations.csv'):
            case=r['mode'],int(r['k']),r['goal']
            i=r['code']
            assert i not in ledger[case]
            ledger[case][i]=r
        self.assertEqual(len(ledger),24)
        for (mode,k,goal),rows in ledger.items():
            self.assertEqual(len(rows),36)
            row=next(p for p in read(ROOT/'extension/pooled.csv') if p['mode']==mode and int(p['k'])==k)
            weighted=defaultdict(F)
            S={i for i in rows if rows[i]['selected']=='1'}
            self.assertEqual(len(S),int(row['max_marked']) if goal=='min' else 0)
            Y=dict(rates)
            for i,r in rows.items():
                q=F(int(r['num']),int(r['den']))
                if i in x: Y[i]=q
                if r['weight']:
                    weighted[r['block']]+=int(r['weight'])*(q-F(d[i]['q2_26']))
                    if mode=='equal': self.assertEqual(r['weight'],'1')
                    else: self.assertEqual(int(r['weight']),int(d[i]['age'] or 0))
            self.assertFalse(any(weighted.values()))
            top=set(sorted(x,key=x.get,reverse=True)[:k])
            assert not top.intersection(rows)
            pref=1 if goal=='min' else -1
            picked=S|set(sorted(rates,key=lambda i:(-rates[i],pref*(i in top),i))[:k-len(S)])
            self.assertGreaterEqual(min(Y[i] for i in picked),max(Y[i] for i in set(x)-picked))
            self.assertEqual(len(top&picked),int(row[goal+'imum']))


if __name__=='__main__':
    unittest.main()
