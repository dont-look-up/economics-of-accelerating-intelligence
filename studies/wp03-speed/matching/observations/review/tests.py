"""Shape tests independent of study outcomes. No external data."""
from __future__ import annotations

from itertools import combinations,product
from random import Random
import unittest

from shape import CLASSES,Point,Q,ONE,ZERO,cap_bounds,solve,verify


def sample(values):
    return [Point(str(i),Q(x),Q(y)) for i,(x,y) in enumerate(values)]


def exhaustive(support,targets):
    """Slow enumeration of all pair, triple and cap inequalities."""
    o=r=c=d=ZERO
    for t in targets:
        for j in support:
            if j.x<=t.x:
                o=max(o,(j.y-t.y)/2)
            a=min(ONE,t.x/j.x)
            r=max(r,(a*j.y-t.y)/(1+a))
            for k in support:
                if j.x<t.x<k.x:
                    cand=(j.y*(k.x-t.x)+k.y*(t.x-j.x)-(k.x-j.x)*t.y)/(2*(k.x-j.x))
                    c=max(c,cand)
                ba=t.x/k.x
                val=min((j.y-t.y)/2,(ba*k.y-t.y)/(1+ba))
                d=max(d,val)
    return o,r,max(c,r),d


def check(points,targets=None):
    if targets is None:
        targets=points
    exact=solve(points,targets)
    verify(points,targets,exact)
    vals=tuple(exact[k].error for k in CLASSES)
    if len(points)<=7:
        assert vals==exhaustive(points,targets),(points,targets,vals)
    return vals


class Cases(unittest.TestCase):
    def test_empty(self):
        with self.assertRaises(AssertionError):
            solve([])

    def test_single(self):
        self.assertEqual(check(sample([(2,1)])),(0,0,0,0))
        self.assertEqual(check(sample([(5,0)])),(0,0,0,0))

    def test_boundary(self):
        p=sample([(1,0),(1,1),(2,0)])
        self.assertEqual(check(p),(Q(1,2),)*4)
        p=sample([(1,1),(2,0)])
        self.assertEqual(check(p),(Q(1,2),)*4)

    def test_ray(self):
        p=sample([(1,".1"),(2,".5")])
        self.assertEqual(check(p),(0,Q(1,10),Q(1,10),Q(1,10)))

    def test_chord(self):
        p=sample([(1,".3"),(2,".4"),(3,".55")])
        self.assertEqual(check(p),(0,0,Q(1,80),Q(1,15)))

    def test_cap(self):
        p=sample([(1,".3"),(2,".5"),(3,".6")])
        self.assertEqual(check(p),(0,0,0,Q(1,30)))
        e=Q(1,30)
        a,b,ma,mb=cap_bounds(p,p,e)
        self.assertEqual((a,b),(Q(17,30),Q(4,15)))
        self.assertEqual((ma,mb),(Q(19,30),b))
        p=sample([(2,".3"),(5,".3")])
        self.assertEqual(check(p),(0,0,0,0))
        self.assertEqual(cap_bounds(p,p,ZERO)[-1],None)

    def test_all_equal(self):
        p=sample([(1,".5"),(2,".5"),(4,".5")])
        self.assertEqual(check(p),(0,0,0,0))

    def test_collinear_and_ties(self):
        p=sample([(1,".1"),(2,".2"),(3,".3"),(3,".3"),(4,".3")])
        self.assertEqual(check(p),(0,0,0,0))

    def test_nonpositive_input(self):
        with self.assertRaises(AssertionError):
            solve(sample([(0,".1")]))

    def test_grid(self):
        for yy in product((ZERO,Q(1,3),Q(2,3),ONE),repeat=3):
            p=sample(list(zip((1,2,3),yy)))
            v=check(p)
            self.assertEqual(v,check(p[::-1]))

    def test_mixed_targets(self):
        rng=Random(492)
        def draw(n):
            return sample([(rng.randrange(1,10),Q(rng.randrange(9),8)) for _ in range(n)])
        for _ in range(80):
            p=draw(rng.randrange(1,7))
            q=draw(rng.randrange(1,7))
            check(p,q)

    def test_corner_enclosures(self):
        p=sample([(1,".2"),(2,".3"),(3,".55"),(4,".52")])
        def perturbed(s):
            return [Point(z.time,z.x-Q(s,8),z.y+Q(s,50)) for z in p]
        l,h=perturbed(-1),perturbed(1)
        low,high=check(l,h),check(h,l)
        for positions in product((0,1),repeat=4):
            actual=[(l[j],h[j])[k] for j,k in enumerate(positions)]
            self.assertTrue(all(a<=b<=c for a,b,c in zip(low,check(actual),high)))

    def test_witness_deletions(self):
        p=sample([(1,".2"),(2,".3"),(3,".7"),(4,".52"),(4,".51")])
        for k,w in solve(p).items():
            for v in p:
                after=solve([z for z in p if z!=v])[k].error
                self.assertLessEqual(after,w.error)
                if v.time not in (w.at,w.left,w.right):
                    self.assertEqual(after,w.error)


def run():
    s=unittest.defaultTestLoader.loadTestsFromTestCase(Cases)
    result=unittest.TextTestRunner().run(s)
    if not result.wasSuccessful():
        raise RuntimeError("Independent matching tests failed")


if __name__=="__main__":
    run()
