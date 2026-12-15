import csv
from math import fsum
from fractions import Fraction as F
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import decompose as a


class Test(unittest.TestCase):
    def test_kernel(self):
        self.assertEqual((sum(a.WEIGHT), sum(i*v for i,v in enumerate(a.WEIGHT))), (0,0))
        self.assertEqual(sum(a.K),144)
        self.assertEqual(a.K,tuple(reversed(a.K)))
        for i in range(60):
            v=tuple(int(j==i) for j in range(60))
            self.assertAlmostEqual(a.curved(v),float(a.WEIGHT[i]),13)
        for k,w in ((0,0),(1,0),(2,-288)):
            self.assertAlmostEqual(a.curved([i**k for i in range(60)]),w,10)

    def test_full_inputs(self):
        for base in a.BASES.values():
            for p in a.DATA:
                for mask,q in ((0,base),(15,p)):
                    for actual,r in zip(a.mix(base,p,mask),q[1:],strict=True):
                        self.assertLess(max(abs(u-v) for u,v in zip(actual,r[1:])),1e-14)
                for mask in range(16):
                    v=a.mix(base,p,mask)
                    for i,row in enumerate(v):
                        ref=(p if mask & (1<<i) else base)[1+i][0]
                        self.assertAlmostEqual(ref,1-sum(row),14)

    def test_all_orders(self):
        # Pure k-way interactions split equally among active factors.
        for k in range(1,16):
            contrib=a.contrib([int((mask&k)==k) for mask in range(16)])
            for i,(v,low,high,_) in enumerate(contrib):
                self.assertAlmostEqual(v,int(bool(k&(1<<i)))/k.bit_count(),14)
                self.assertTrue(low<=v<=high)

    def test_uniform_and_age(self):
        full=a.BASES['full']
        for m in range(16):
            z=a.waits(full,m,[full]*60)
            self.assertEqual(len(z),1)
            self.assertTrue(1<=z[0]<=60)
        immediate=((1.,0.,0.),(.5,.5,0.),(.5,.25,.25))
        r=a.waits(immediate,15,[immediate]*60)[0]
        self.assertAlmostEqual(r,2*(1-.5**60))

    def test_original(self):
        # Identical data at full inclusion for any pooled reference.
        v=a.waits(a.BASES['full'],15)
        self.assertEqual(v,a.waits(a.BASES['early'],15))
        self.assertEqual(len(v),310)
        for t,score in enumerate(a.gaps(v)):
            self.assertAlmostEqual(a.curved(v[t:t+60]),score,12)
            blocks=[fsum(v[j:j+12])/12 for j in range(t,t+60,12)]
            self.assertAlmostEqual(blocks[2]-fsum(blocks)/5,score,12)

    def test_replay(self):
        with TemporaryDirectory() as tmp:
            a.produce(Path(tmp))
            files=list(Path(tmp).glob('*.csv'))
            self.assertEqual(len(files),6)
            for f in files:
                self.assertEqual(f.read_bytes(),(a.HERE/f.name).read_bytes(),f.name)


if __name__=='__main__':
    unittest.main()
