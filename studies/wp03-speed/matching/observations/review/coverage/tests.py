"""Brute enumeration on small test cases independent of both dynamic programs."""
from itertools import combinations
from random import Random
import unittest
from bands import (Q,interval,partition,cap_sweep,scalar,simultaneous,summary,floor,join,ranges)


def fits(obs,law):
    if not obs:
        return True
    if law=="cap":
        a=max(v.l for v in obs)
        b=max(v.l/v.x for v in obs)
        return all(min(a,b*w.x)<=w.u for w in obs)
    for w in obs:
        for v in obs:
            k=min(Q(1),w.x/v.x) if law=="ratio" else Q(int(v.x<=w.x))
            if k*v.l>w.u:
                return False
    return True


def brute(obs,law):
    sizes=partition(obs)
    best=(Q(0),0)
    count=0
    for j in range(len(obs)+1):
        for keep in combinations(obs,j):
            if fits(keep,law):
                count=max(j,count)
                best=max(best,(floor(partition(keep),sizes),j))
    return count,best


def verify(obs):
    for law in ("order","ratio","cap"):
        count,(share,n)=brute(obs,law)
        if law=="cap":
            level,_=cap_sweep(obs)
            quota,_=cap_sweep(obs,True)
        else:
            level,_=scalar(obs,law)
            quota,_=simultaneous(obs,law)
        assert summary(obs,level)[0]==count
        total,_,value=summary(obs,quota)
        assert (total,value)==(n,share)


class Cases(unittest.TestCase):
    def test_boundaries(self):
        verify([interval(str(i),i,Q(1),Q(v),Q(1,2)) for i,v in enumerate((0,1,0,1))])

    def test_duplicates(self):
        verify([interval(str(i),i,Q(1),Q(v),Q(0)) for i,v in enumerate((0,1,0,1))])

    def test_ordering(self):
        verify([interval(str(i),i,Q(i+1),Q(4-i,4),Q(1,10)) for i in range(4)])

    def test_tolerance(self):
        p=[interval("a",0,Q(1),Q(".4"),Q(".01")),interval("b",1,Q(2),Q(".38"),Q(".01"))]
        verify(p)
        self.assertEqual(summary(p,scalar(p,"order")[0])[0],2)

    def test_queue(self):
        rng=Random(827)
        old=[frozenset([tuple(rng.randrange(30) for _ in range(4))]) for _ in range(80)]
        arcs=[(0,3),(2,5),(5,5),(8,13),(9,25),(13,27),(16,28),(21,64),(62,72),(66,80)]
        for (a,b),res in zip(arcs,ranges(old,arcs,join),strict=True):
            correct=frozenset()
            for v in old[a:b]:
                correct=join(correct,v)
            self.assertEqual(res,correct)

    def test_random(self):
        rng=Random(717)
        for _ in range(42):
            e=Q(rng.randrange(4),20)
            data=[interval(str(i),i%4,Q(rng.randrange(1,8),3),Q(rng.randrange(11),10),e)
                  for i in range(7)]
            verify(sorted(data,key=lambda v:v.x))


def run():
    result=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromTestCase(Cases))
    if not result.wasSuccessful():
        raise RuntimeError("Coverage checks failed")


if __name__=="__main__":
    run()
