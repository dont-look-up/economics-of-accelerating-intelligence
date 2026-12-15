"""Auxiliary no-improvement certificates independent of the quota recurrence."""
from __future__ import annotations

from csv import DictReader
from functools import lru_cache
from itertools import combinations
from pathlib import Path
from fractions import Fraction as Q
from math import floor

from replay import load,write,SIZES

HERE=Path(__file__).resolve().parent


def bound(pp,law,z):
    obs=[v for v in load(pp) if v.phase>=0]
    required=[floor(z*n)+1 for n in SIZES]
    def violation(p,q):
        if p.x<=q.x:
            return p.l>q.u
        return law=="ratio" and p.l*q.x>q.u*p.x
    edges=[{j for j,v in enumerate(obs) if violation(w,v)} for w in obs]
    blockers=[{j for j in range(len(obs)) if i in edges[j] or j in edges[i]}
             for i in range(len(obs))]
    by_phase=[{j for j,w in enumerate(obs) if w.phase==g} for g in range(4)]

    @lru_cache(maxsize=None)
    def cover(active):
        # Match left vertices into a right copy, finding a disjoint set of
        # chains. A chain bound needs only a feasible matching.
        target={}
        def dfs(node,seen):
            for nxt in edges[node]&active:
                if nxt in seen:
                    continue
                seen.add(nxt)
                if nxt not in target or dfs(target[nxt],seen):
                    target[nxt]=node
                    return True
            return False
        for node in active:
            dfs(node,set())
        # Each non-singleton edge closes a distinct gap. Check acyclicity
        # and transitive conflict in every covered chain independently.
        successor={i:j for j,i in target.items()}
        assert len(target)==len(successor)
        visited=set()
        for start in active-set(target):
            history=[]
            item=start
            while True:
                assert item not in visited
                visited.add(item)
                assert all(item in edges[prior] for prior in history)
                history.append(item)
                if item not in successor:
                    break
                item=successor[item]
        assert visited==active
        return len(active)-len(target)

    checks=[]
    for take in combinations(sorted(by_phase[3]),required[3]):
        incompatible=set().union(*(blockers[k] for k in take))
        base=dict(pp=pp,law=law,trial=" ".join(obs[i].date for i in take))
        if incompatible.intersection(take):
            checks.append(dict(**base,fails="phase4",upper="",necessary=required[3]))
            continue
        certificate=None
        for size in (1,2,3):
            for group in combinations(range(3),size):
                allowed=set().union(*(by_phase[g] for g in group))-incompatible
                k=sum(required[g] for g in group)
                high=cover(frozenset(allowed))
                if high<k:
                    s="+".join(str(g+1) for g in group)
                    certificate=dict(**base,fails="phase"+s,upper=high,necessary=k)
                    break
            if certificate is not None:
                break
        checks.append(certificate or dict(**base,fails="unresolved",upper="",necessary=""))
    return checks


def calculate():
    with (HERE/"first/results.csv").open(encoding="utf-8",newline="") as fp:
        cases=[v for v in DictReader(fp) if v["objective"]=="quota" and v["law"]!="cap"]
    checks=[]
    for r in cases:
        checks+=bound(int(r["pp"]),r["law"],Q(r["floor"]))
    return checks


if __name__=="__main__":
    from collections import Counter
    output=calculate()
    write(HERE,"challenge",output)
    print(Counter((r["pp"],r["law"],r["fails"]) for r in output))
