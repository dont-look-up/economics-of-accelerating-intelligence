"""Offline regression and independent endpoint checks. No external dependencies."""
import unittest
from pathlib import Path
import importlib.util
spec=importlib.util.spec_from_file_location('wp01_employment',Path(__file__).with_name('weights.py'))
w=importlib.util.module_from_spec(spec)
spec.loader.exec_module(w)

class TestMass(unittest.TestCase):
    def test_hashes_and_outputs(self):
        for file,h in [('levels.csv','4332f7e89b31af3864cdf349fa47a5335278fc96b802564b819c4a955d69ca82'),
                       ('roster.csv','6abbf93b04637de38c6a2ca03e74e3bc2102343ba172ec0dbfe7f9d222e6ae9a')]:
            w.read(w.HERE/file,h)
        for file,rows in w.generate().items():
            expected=[dict(zip(rows[0],map(str,r))) for r in rows[1:]]
            self.assertEqual(expected,w.read(w.HERE/file))
    def test_primary(self):
        rows=w.read(w.G/'results/contrasts.csv')
        base,=[r for r in rows if r['case']=='primary' and r['weight']=='employment']
        rows=w.read(w.HERE/'bounds.csv')
        direct={r['metric']:r['min'] for r in rows if r['sample']=='tails' and r['case']=='direct'}
        self.assertEqual(base['change'],direct['gap_change_pp'])
        self.assertEqual(base['ratio_change_pct'],direct['ratio_change_pct'])
        d,geo,g,known,f=w.inputs()
        self.assertEqual([len(x&known.keys()) for x in g.values()],[138,136,32,35])
        self.assertEqual(g['low']-known.keys(),{'AFG','SDN','CAF'})
        self.assertEqual(g['matched']-known.keys(),{'AFG','SDN','CAF','UKR','LBN'})
    def test_allocations(self):
        audit,cases,g,known,world,f=w.restrictions()
        self.assertEqual([len(list(w.vertices(case))) for case in cases.values()],[1,14,24,4])
        self.assertEqual(world-sum(known.values()),69836502)
        rows=w.read(w.HERE/'bounds.csv')
        for case,blocks in cases.items():
            raw=[r for r in w.read(w.HERE/'allocations.csv') if r['case']==case]
            self.assertEqual(len(raw),len(list(w.vertices(blocks))))
            self.assertEqual(len(set(r['nonzero_residual_allocations'] for r in raw)),len(raw))
            for r in raw:
                v={k:int(n) for k,n in (s.split(':') for s in r['nonzero_residual_allocations'].split())}
                self.assertEqual(len(v),len(blocks))
                for n,keys in blocks: self.assertEqual(sum(v.get(k,0) for k in keys),n)
                m=known|v
                def rate(t,b):
                    return sum(m.get(k,0)*float(f[k][t]) for k in sorted(g[b]))/sum(m.get(k,0) for k in g[b])
                a,b,c,d=[rate(t,s) for t in ('q1_26','q2_26') for s in ('high','low')]
                for key,val in [('gap_change_pp',(c-d)-(a-b)),('ratio_change_pct',100*((c/d)/(a/b)-1))]:
                    row,=[q for q in rows if q['case']==case and q['metric']==key]
                    self.assertLessEqual(float(row['min'])-1e-9,val)
                    self.assertLessEqual(val,float(row['max'])+1e-9)
                    for tag in ('min','max'):
                        if r['id']==row[tag+'_witness']: self.assertAlmostEqual(val,float(row[tag]),9)
    def test_rounding_budget(self):
        a,cases,g,k,world,f=w.restrictions()
        radii={r[0]:r[-1] for r in a[1:]}
        budget=len(k)/2+sum(radii[key] for key in w.inputs()[1])+2*sum(radii[j] for j in ('X11','X16','X94'))
        self.assertLess(budget,200)
        self.assertGreater(min(sum(k.get(i,0) for i in x) for x in g.values()),500000200)
        self.assertLess(100*( ((1+.00004/9)/(1-.00004/9))**2-1 )*1.01,.002)
        for row in w.read(w.HERE/'bounds.csv'):
            if row['sample'] in ('high','low') and row['metric'] in ('q1_pct','q2_pct'):
                self.assertGreater(float(row['min']),9.)
            if row['metric']=='ratio_change_pct': self.assertLess(float(row['max']),1.)
if __name__=='__main__': unittest.main()
