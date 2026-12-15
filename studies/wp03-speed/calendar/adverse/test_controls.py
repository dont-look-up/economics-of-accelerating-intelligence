"""Audit identities, covers, short clock optima and long forward paths."""
from itertools import product
from math import fsum
import unittest
import csv
import tempfile
from pathlib import Path

from control import HERE, ZERO, S, UNIT, Q, DATES, apply, choices, vertices
from separate import bound, direct, odds, simulate
from hull import grow, partial, frontier, advance
from produce import CASES, paths, family, sequence, output
from history_chain import P, references, five, full, replace, hazards


def forward(k,coupled,path,at):
    # Origin-by-origin conditioning. Five states and termination at first E.
    ref=references('linked')
    matrices=[]
    for t,(a,b) in enumerate(sequence(coupled,path),at):
        pp=P[t+1]
        cr,co=[],[]
        for status,control in enumerate((a,b),1):
            u,v=hazards(ref[t].recent[status-1],pp[status][0],k*control/Q)
            cr.append(replace(pp[status],u))
            co.append(replace(pp[status],v))
        matrices.append(full((pp[0],*cr,*co)))
    def path_stock(first,size):
        # Sum individual entry-cohort paths including all observations for
        # which a peak can occur.
        stocks=[0.]*60
        for birth in range(first,first+size):
            z=(0.,1.,0.,0.,0.)
            stocks[birth]+=1/size
            for t in range(birth,59):
                v=tuple(fsum(q*j for q,j in zip(z,column))
                        for column in zip(*matrices[t]))
                z=(0.,)+v[1:]
                stocks[t+1]+=fsum(z)/size
                assert 0 <= fsum(z) <= 1+1e-14
        return max(stocks), DATES[at+stocks.index(max(stocks))]
    return path_stock(0,60), path_stock(24,12)


class Checks(unittest.TestCase):
    def test_witnesses(self):
        for c,m,k,s,seq in CASES:
            self.assertEqual(len(seq),59)
            v=paths(k+1,c,seq,s,s)
            (d,j),(f,i)=forward(k+1,c,seq,s)
            self.assertLess(v[1],-m*UNIT//100)
            self.assertAlmostEqual(d,v[2]/UNIT,places=13)
            self.assertAlmostEqual(f,v[4]/UNIT,places=13)
            self.assertEqual((j,i),v[6:])

    def test_short_envelopes(self):
        # Exhaustive fixed terminal problems. Integer floor/ceil of affine
        # steps may change support values by a few units of 1/S.
        for flag,start,up in product((False,True),(0,120,244),(False,True)):
            rows=vertices(Q*5//8,flag,up)[start:start+4]
            line=[(ZERO,())]
            all_pts=[ZERO]
            for row in rows:
                line=advance(line,row,up)
                all_pts=[apply(r,p,up) for p in all_pts for r in row]
                for a,b in [(1,1),(0,1),(1,0),(1,5),(3,1),(4,11)]:
                    opt=max if up else min
                    exact=opt(a*q+b*v for q,v in all_pts)
                    val=opt(a*q+b*v for (q,v),_ in line)
                    self.assertLessEqual(abs(exact-val),150)

    def test_frontier_dominance(self):
        points=[(0,4),(1,3),(2,3),(2,2),(3,1),(1,1),(4,0),(5,0),(0,5)]
        for up in (True,False):
            line=frontier([(pt,()) for pt in points],up)
            pick=max if up else min
            for a,b in product(range(11),repeat=2):
                self.assertEqual(pick(x*a+y*b for x,y in points),
                                 pick(x*a+y*b for (x,y),_ in line))

    def test_joint_inequality(self):
        # A short 5/3 comparison with one pre-arrival and one final slow
        # arrival. Check the two relaxations by enumeration. The fast
        # comparison date is fixed at its last arrival, offset 3.
        for flag,start in product((False,True),(10,120,244)):
            k=Q//2
            lo,hi=[vertices(k,flag,up)[start:start+4] for up in (False,True)]
            d=grow([(ZERO,())],hi[:1],True)[1]
            f=grow([(ZERO,())],lo[1:3],False)[1]
            for rows in hi[1:3]:
                d=frontier([(apply(rows[-1],pt,True,False),()) for pt,_ in d],True)
            relax=min(5*(S+sum(y))-3*max(grow([((x[0]+y[0],x[1]+y[1]),())],hi[3:],True)[0])[0]
                      for x,_ in d for y,_ in f)
            for controls in product(range(len(lo[0])),repeat=4):
                v=w=ZERO
                for i in range(3):
                    v=apply(lo[i][controls[i]],v,False)
                    if i:
                        w=apply(hi[i][controls[i]],w,True)
                end=apply(lo[3][controls[3]],v,False)
                feasible=5*(sum(w)+S)-3*(max(sum(v),sum(end))+S)
                self.assertLessEqual(relax,feasible)

    def test_odds_direction(self):
        # At equal stratum proportions changing the allocation preserves
        # all exits. Perturb by half the critical amount in either direction.
        lo=vertices(Q//2,False,False)
        for j,(v,r) in enumerate(zip(lo,odds())):
            for m in (1,2,3):
                pt=(r*m//2,0)
                a,b=apply(v[1],pt,False),apply(v[5],pt,False)
                if m==2:
                    self.assertLess(abs(sum(a)-sum(b)),100)
                else:
                    self.assertEqual(sum(a)>sum(b),m==1)

    def test_identity(self):
        # With no history conditioning, all choices collapse to C.
        for s in (0,120,244,250):
            high=vertices(0,True,True)
            self.assertTrue(all(len(set(t))==1 for t in high))
            a=paths(0,True,'0'*59,s,s)
            b=paths(0,False,'4'*59,s,s)
            self.assertEqual(a,b)
            with (HERE.parent/'results'/'primary.csv').open() as f:
                row=list(csv.DictReader(f))[s]
            self.assertAlmostEqual(float(row['gap_peak']),a[1]/UNIT,places=10)

    def test_branch_counts(self):
        for c,m,k,s,seq in CASES:
            if not c:
                g,_,_,_,r,_=bound(k,s,m*UNIT//100)
                self.assertEqual(r['nodes'],r['leaves']+r['certified']+r['reduced']+r['other'])
                self.assertEqual(r['nodes'],1+2*r['reduced']+6*r['other'])
                self.assertGreater(g,-m*UNIT//100)

    def test_conditional_mixture(self):
        for c,m,k,s,path in CASES:
            for t,(u,n) in enumerate(sequence(c,path),s):
                for j,a in enumerate((u,n),1):
                    r=references('linked')[t].recent[j-1]
                    p=P[t+1][j]
                    h0,h1=hazards(r,p[0],a*(k+1)/Q)
                    mixture=[r*a0+(1-r)*a1 for a0,a1 in zip(replace(p,h0),replace(p,h1))]
                    self.assertLess(max(abs(v-w) for v,w in zip(mixture,p)),1e-14)


if __name__ == '__main__':
    unittest.main()
