"""Independent power-coordinate tests for smooth fits, plus archive comparisons."""
from fractions import Fraction as F
import csv
import argparse
from pathlib import Path
from itertools import combinations

from data import inputs, panel, variants, VERSIONS, SPLIT, save
from pressure import POWERS
from shapes import smooth


def possible(rows,q,d):
    """Exact feasibility of A+B/x^q for A>=1, B>=0 and a closed response band."""
    x=[v.ratio**q for v in rows]
    l=[(v.rate+d)**(-q) for v in rows]
    h=[(v.rate-d)**(-q) if v.rate>d else None for v in rows]
    if not any(h): return True
    bottom=F(1)
    top=min(k for k in h if k)
    for i,z in enumerate(x):
        for j,v in enumerate(x):
            if not h[j]: continue
            # z(l_i - A) <= v(h_j - A)
            r=v*h[j]-z*l[i]
            if v==z:
                if r<0: return False
            elif v>z: top=min(top,r/(v-z))
            else: bottom=max(bottom,r/(v-z))
    return bottom<=top


def subset(rows,q,fit):
    """Return a short set ruling out an improvement of five 10^-11 units."""
    d=F(max(0,int(fit.error*1e12)-50),10**12)
    opposed=[p for p in rows if abs(fit.predict(p.x)-p.y)>d-F(1,10**9)]
    for n in (2,3):
        for take in combinations(opposed,n):
            if not possible(take,q,d): return list(take)
    # With a near-plateau objective a tiny increase of error can free a
    # support date far from the two printed contacts. Recover it directly.
    for left,right in combinations(opposed,2):
        for candidate in rows:
            take=(left,right,candidate)
            if not possible(take,q,d): return list(take)
    raise AssertionError((q,fit,len(opposed)))


def independent(rows,q,fit):
    take=subset(rows,q,fit)
    # Check all dates without taking fractional roots. The parameters here
    # are the same 12-place fractions a,c printed in the frozen table.
    e=F(f'{fit.error:.12f}')+F(2,10**10)
    a=F(f'{fit.a:.12f}')**q
    c=F(f'{fit.c:.12f}')**q
    assert a<=1 and a>0 and c>=0
    for p in rows:
        yq=a/(1+c/p.ratio**q)
        assert max(F(0),p.rate-e)**q<=yq<=(p.rate+e)**q
    return take


def compare(review):
    first=review/'first'
    with (first/'radii.csv').open() as fh: ref=list(csv.DictReader(fh))
    window={'full':'full',**{'_'.join(v):k for k,v in SPLIT.items()}}
    law={'order':'mono','ratio':'scale','concave':'concave','cap':'cap'}
    from data import ROOT
    with (ROOT/'results/certificates.csv').open() as fh:
        values={(r['input'],r['sample'],r['law']):F(int(r['numerator']),int(r['denominator']))
                for r in csv.DictReader(fh)}
    assert len(ref)>=24
    for r in ref:
        if r['window'] not in window: continue
        k=window[r['window']]
        assert values['main',k,law[r['law']]]==F(r['exact'])
        assert abs(values['origin',k,law[r['law']]]-float(r['using_origin']))<1e-11
    print('Compared central fractions and alternative denominator')


def run(where):
    j,f=inputs()
    out=[]
    for name in VERSIONS:
        for key,rows in variants(panel(j,f,name)[0]):
            for q in POWERS:
                w=smooth(rows,q)
                short=independent(rows,q,w)
                out.append((name,key,q,w.error,'|'.join(p.t for p in short),len(rows)))
    save(where,'smooth_proof','input sample q error ruling_dates verified_upper',out)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    p.add_argument('--review',type=Path)
    opt=p.parse_args()
    run(opt.output)
    if opt.review: compare(opt.review)
