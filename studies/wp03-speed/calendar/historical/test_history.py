"""Audit saved certificates directly. No optimization needed to check sharpness."""
import sys
sys.dont_write_bytecode=True
from history import HERE, read, generate, kernels, points, S, dot, mix, tv, distance
from itertools import product
import unittest

class Audit(unittest.TestCase):
    def test_records(self):
        for name,rows in generate().items():
            ref=read(HERE/name)
            self.assertEqual(len(ref),len(rows)-1)
            for record,row in zip(ref,rows[1:]):
                for field,value in zip(rows[0],row):
                    if isinstance(value,float):
                        self.assertAlmostEqual(float(record[field]),value,10)
                    elif field!='mixture_month_state_weight':
                        self.assertEqual(record[field],str(value))
    def test_bounds(self):
        K=kernels()
        src={r['wave']:r for r in read(HERE/'targets.csv')}
        self.assertEqual(list(map(int,src)),list(range(2000,2024,2)))
        def idx(r): return r['wave'],int(r['lag']),r['initial']
        grid={(w,l):points(r,K,l) for w,r in src.items() for l in (0,1)}
        results={idx(r):r for r in read(HERE/'results.csv')}
        self.assertEqual(len(results),96)
        checked=set()
        for r in read(HERE/'proof.csv'):
            w,l,s=idx(r)
            p={k:v for k,v in grid[w,l].items() if k[1] in s}
            self.assertEqual(len(p),36*len(s))
            raw=[float(src[w][j+'_pct'])/100 for j in S]
            y=[v/sum(raw) for v in raw]
            a,x,z=([float(r[k+j]) for j in S] for k in ('a','x','z'))
            self.assertTrue(min(a)>=0 and max(a)<=1)
            c=max(dot(a,v) for v in p.values())
            self.assertAlmostEqual(c,float(r['support']))
            pairs=[v.split(':') for v in r['mixture_month_state_weight'].split('|')]
            weights=[float(v) for m,j,v in pairs]
            self.assertGreaterEqual(min(weights),0.)
            self.assertAlmostEqual(sum(weights),1.)
            self.assertLess(tv(x,mix(weights,[p[m,j] for m,j,v in pairs])),1e-10)
            alpha=r['objective']=='alpha'
            lower=(dot(a,y)-c)/((1-c) if alpha else 1.)
            self.assertAlmostEqual(lower,float(r['lower_bound']))
            self.assertAlmostEqual(lower*100,float(results[w,l,s]['exception_pct' if alpha else 'tv_pp']))
            if alpha:
                self.assertGreaterEqual(min(z),-1e-10)
                self.assertAlmostEqual(sum(z),1.)
                self.assertLess(tv(y,mix([1-lower,lower],[x,z])),1e-10)
            else: self.assertAlmostEqual(tv(x,y),lower)
            checked.add((w,l,s,alpha))
        self.assertEqual(len(checked),192)
    def test_rounding(self):
        # Even the vertices of each feasible rounding polygon are inside
        # the EU hull where the normalized target fits.
        K=kernels()
        for r in read(HERE/'targets.csv'):
            raw=[float(r[j+'_pct'])/100 for j in S]
            for lag in (0,1):
                grid=points(r,K,lag)
                p=[v for (m,j),v in grid.items() if j in 'EU']
                checked=0
                for i,t,u in product(range(3),(-.0005,.0005),(-.0005,.0005)):
                    y=raw.copy()
                    y[(i+1)%3]+=t
                    y[(i+2)%3]+=u
                    y[i]+=1-sum(y)
                    if abs(y[i]-raw[i])<=.00050000001:
                        checked+=1
                        if r['wave']=='2000' and lag==0: self.assertGreater(distance(y,p),.006)
                        else: self.assertLess(distance(y,p),1e-10)
                self.assertGreaterEqual(checked,3)
if __name__=='__main__': unittest.main()
