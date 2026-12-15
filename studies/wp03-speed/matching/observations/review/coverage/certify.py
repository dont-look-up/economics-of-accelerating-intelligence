"""Verify explicit retained paths, upper certificates and the full cap grid.

The default is independent of the dynamic-programming recurrence. The
optional --frontier replays that calculation with faster dominance tests.
"""
from __future__ import annotations

import argparse
import csv
from fractions import Fraction as Q
from pathlib import Path
from tempfile import TemporaryDirectory

import challenge
import replay
import tests

HERE=Path(__file__).resolve().parent


def read(path):
    with (HERE/path).open(newline="",encoding="utf-8") as f:
        return list(csv.DictReader(f))


def hard(obs,quota):
    # Independent grid enumeration, omitting no candidate pair. For each a
    # split at b*x=a implicitly using the two separate upper tests.
    n=len(obs)
    dates=[1<<i for i in range(n)]
    masks=[sum(m for m,v in zip(dates,obs) if v.phase==k) for k in range(4)]
    cap={Q(0),*[v.l for v in obs]}
    slope={Q(0),*[v.l/v.x for v in obs]}
    def mask(fn):
        return sum(m for m,v in zip(dates,obs) if fn(v))
    # A point survives precisely when both lower tests pass and the
    # observation has not been exceeded simultaneously by both branches.
    low={b:mask(lambda v:v.l<=b*v.x) for b in slope}
    over={b:mask(lambda v:v.u<b*v.x) for b in slope}
    best=(-1,-1)
    for a in cap:
        possible=mask(lambda v:v.l<=a)
        too_high=mask(lambda v:v.u<a)
        for b in slope:
            have=(possible&low[b])&~(too_high&over[b])
            size=have.bit_count()
            floor=min(Q((have&x).bit_count(),d) for x,d in zip(masks,replay.SIZES)) if quota else 0
            best=max(best,(floor,size))
    return best,len(cap)*len(slope)


def verify():
    replay.check_manifest("FIRST.sha256")
    replay.check_manifest("CHALLENGE.sha256")
    records=read("first/results.csv")
    paths={name:read("first/path_"+name+".csv") for name in ("order","ratio","cap")}
    chains=read("first/chains.csv")
    assert len(records)==18
    for r in records:
        pp,sample,law,goal=r["pp"],r["sample"],r["law"],r["objective"]
        quota=goal=="quota"
        take=[v for v in replay.load(int(pp)) if sample=="all" or v.phase>=0]
        candidates={v.date:v for v in take}
        points=[q for q in paths[law] if (q["pp"],q["sample"],q["objective"])==(pp,sample,goal)]
        assert len(points)==len(take)==int(r["n"])
        covered=[]
        prior=None
        for v,q in zip(take,points,strict=True):
            assert v.date==q["date"]
            z=Q(q["fitted"])
            assert 0<=z<=1
            if prior:
                x,y=prior
                assert z>=y and (law=="order" or z*x<=y*v.x)
            if law=="cap":
                assert z==min(Q(r["cap"]),Q(r["slope"])*v.x)
            prior=v.x,z
            assert int(q["retained"])==int(v.l<=z<=v.u)
            if v.l<=z<=v.u:
                covered.append(v)
        counts=[sum(v.phase==k for v in covered) for k in range(4)]
        total=len(covered)
        fraction=min(Q(n,d) for n,d in zip(counts,replay.SIZES,strict=True))
        assert total==int(r["covered"])==len(take)-int(r["remove"])
        assert all(n==int(r["phase"+str(i+1)]) for i,n in enumerate(counts))
        assert int(r["pandemic"])==total-sum(counts)
        assert fraction==Q(r["floor"])
        if law=="cap":
            optimum,grid_size=hard(take,quota)
            assert optimum==(fraction if quota else 0,total)
            assert grid_size==int(r["pairs"])
        elif not quota:
            used=[]
            covers=[z for z in chains if (z["pp"],z["sample"],z["law"])==(pp,sample,law)]
            assert total==int(r["chain_count"])==len(covers)
            for z in covers:
                visits=z["dates"].split()
                assert len(visits)==int(z["length"])
                used+=visits
                for k,d in enumerate(visits):
                    a=candidates[d]
                    for dx in visits[k+1:]:
                        b=candidates[dx]
                        if a.x<=b.x:
                            assert a.l>b.u
                        else:
                            assert law=="ratio" and a.l*b.x>b.u*a.x
            assert sorted(used)==sorted(candidates)
    cases=challenge.calculate()
    assert len(cases)==1034 and all(r["fails"]!="unresolved" for r in cases)
    with TemporaryDirectory() as d:
        replay.write(Path(d),"challenge",cases)
        assert (Path(d)/"challenge.csv").read_bytes()==(HERE/"challenge.csv").read_bytes()
    print("Independent coverage certificates",len(records),"results and",len(cases),"phase challenges")


def frontier():
    import bands
    import efficient
    standard=bands.join
    try:
        # Only the dominance data structure changes. All original parameter,
        # input, path and output digests remain in effect.
        bands.join=efficient.join
        tests.run()
        replay.replay()
    finally:
        bands.join=standard


if __name__=="__main__":
    if not __debug__:
        raise ValueError("Enable assertions")
    p=argparse.ArgumentParser()
    p.add_argument("--frontier",action="store_true")
    opts=p.parse_args()
    tests.run()
    verify()
    if opts.frontier:
        frontier()
