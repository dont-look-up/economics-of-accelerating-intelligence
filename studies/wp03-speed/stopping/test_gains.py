import subprocess
import sys
import unittest
from math import exp, log
from pathlib import Path
from compare import read, SAVED
from gains import Gain,source


class Recheck(unittest.TestCase):
    def test_external(self):
        """Recompute the independent series and compare numeric values, including extrema."""
        root=Path(__file__).resolve().parent
        out=subprocess.check_output([sys.executable,'-B',root/'review/shape/check.py'],text=True)
        sections={'same':'onset','nine':'ninety','mean':'mean','half':'half','switch':'switch'}
        bands={(r['clock'],float(r['epsilon'])):r for r in read(SAVED/'gain_bands.csv')}
        pw={float(r['p']):r for r in read(SAVED/'gain_powers.csv') if r['clock']=='mean'}
        seen=set()
        seen_p=set()
        for line in out.splitlines():
            v=line.split()
            if len(v)>1 and v[1]=='linear':
                section=sections[v[0]]
            if line.startswith('band '):
                key=section,float(v[1])
                seen.add(key)
                for tag,z in [('lower',2),('upper',3)]:
                    self.assertAlmostEqual(float(bands[key][tag]),float(v[z]),delta=1e-8)
            if line.startswith('power root '):
                self.assertAlmostEqual(float(v[2]),float(read(SAVED/'shape_root.csv')[0]['p']),delta=1e-8)
            elif line.startswith('power ') and float(v[1]) in pw:
                seen_p.add(float(v[1]))
                self.assertAlmostEqual(float(pw[float(v[1])]['delta']),float(v[2]),delta=1e-8)
        self.assertEqual(seen,set(bands))
        self.assertEqual(seen_p,set(pw))

    def test_limits(self):
        for r in source():
            k=Gain(float(r['delay']))
            self.assertAlmostEqual(k.h(1),0)
            self.assertAlmostEqual(k.band(0)[0],k.area(),delta=1e-8)
            self.assertAlmostEqual(k.band(1)[1],k.h(k.q),delta=1e-8)
            self.assertAlmostEqual(k.band(1)[0],k.h(0),delta=1e-8)
            self.assertGreater(k.h(k.q),max(k.h(.5),k.h(.95)))

    def test_thresholds(self):
        r,=[r for r in read(SAVED/'gain_shapes.csv') if r['clock']=='mean' and float(r['g'])==.1]
        k=Gain(float(r['delay']))
        e=float(r['eps_inf'])
        self.assertLess(.1*k.band(e-.00001)[1],float(r['delta_cost']))
        self.assertGreater(.1*k.band(e+.00001)[1],float(r['delta_cost']))

    def test_clocks(self):
        d={r['clock']:float(r['delay']) for r in source()}
        self.assertTrue(d['onset']<d['half']<d['switch']<d['mean']<d['ninety'])
        self.assertAlmostEqual(d['mean'],(1/.3-1)*log(10)/.9)
        self.assertAlmostEqual(d['half']*2,d['ninety'])


if __name__=='__main__':
    unittest.main()
